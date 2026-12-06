"""Tab «Costruisci la parabola»: mesh dish on radial ribs (feedlab.dish_build)."""
import io
import math
import zipfile
from dataclasses import replace

import numpy as np
import pytest

from feedlab import dish_build as db


def test_profile_as_the_spreadsheet():
    """Ivan's sheet «480 cm f/D 0,5»: Y = X² / (4F), F = 240 cm; X = 10 cm → 0.104 cm, X = 240 cm → 60 cm."""
    d = db.RibDish(D_mm=4800, F_mm=2400)
    rows = {round(r["r"]): r for r in db.profile_table(d, 100.0)}
    assert rows[100]["z"] == pytest.approx(1.0417, abs=1e-3)
    assert rows[2400]["z"] == pytest.approx(600.0)
    assert rows[2400]["below_rim"] == pytest.approx(0.0)
    csv = db.profile_csv(d).splitlines()
    assert len(csv) == 1 + 241 and csv[11].startswith("10.0;0.104")


def test_arc_length():
    d = db.RibDish(D_mm=3000, F_mm=1200)
    r = np.linspace(0, 1500, 20001)
    num = float(np.sum(np.hypot(np.diff(r), np.diff(r ** 2 / 4800))))
    assert d.arc(1500) == pytest.approx(num, rel=1e-6)
    assert d.r_of_arc(d.arc(900)) == pytest.approx(900, abs=1e-3)


def test_mesh_error_falls_with_more_ribs_and_half_ribs():
    d = db.RibDish(f_ghz=2.32)
    e = [db.mesh_error(replace(d, n_ribs=n))["rms_path_mm"] for n in (12, 24, 48)]
    assert e[0] > e[1] > e[2]
    assert e[0] / e[1] == pytest.approx(4, rel=0.15)                 # error ∝ (π/N)²
    assert db.mesh_error(replace(d, n_ribs=12, half_ribs=True))["rms_path_mm"] < e[0]
    # the mesh between the ribs makes a shorter paraboloid; the corrected ribs give back F
    m = db.mesh_error(replace(d, n_ribs=24))
    assert m["F_mesh"] < d.F_mm and m["loss_fit_db"] > m["loss_db"]
    c = replace(d, n_ribs=24, correct_ribs=True)
    assert c.F_rib > d.F_mm
    assert db.mesh_error(c)["F_mesh"] == pytest.approx(d.F_mm, rel=1e-4)


def test_peak_error_at_the_rim():
    """Mid-gap at the rim the mesh is deeper by R²·sin²(π/N) / 4F (the chord of the two ribs)."""
    d = db.RibDish(D_mm=4800, F_mm=2400, n_ribs=24)
    assert db.mesh_error(d)["dz_rim_mm"] == pytest.approx(2400 ** 2 * math.sin(math.pi / 24) ** 2 / 9600, rel=1e-9)


def test_suggested_ribs_grow_with_frequency():
    n = [db.suggest_ribs(db.RibDish(f_ghz=f)) for f in (1.296, 2.32, 5.76, 10.368)]
    assert n == sorted(n) and n[0] >= 8 and n[0] % 4 == 0
    for f, k in zip((1.296, 2.32, 5.76, 10.368), n):
        assert -db.mesh_error(db.RibDish(f_ghz=f, n_ribs=k))["loss_fit_db"] <= 0.1


def test_template_table_and_frame():
    d = db.RibDish(D_mm=5000, F_mm=2500, rib_w_mm=25)
    t = db.template_table(d)
    assert t["step"] == 100 and t["rows"][-1]["x"] == pytest.approx(2500)
    assert all(q["back"] is None or 0 < q["back"] < q["front"] for q in t["rows"])
    assert t["rows"][-1]["front"] == pytest.approx(d.depth + t["edge"])
    assert t["board"][0] >= d.R and t["board"][1] >= d.depth + t["edge"]
    s = db.strut_table(replace(d, strut_fracs=(0.6,), strut_back_mm=600))[0]
    assert s["L"] == pytest.approx(math.hypot(1500, 1500 ** 2 / 10000 + 600))
    assert db.feed_legs(d)["L"] == pytest.approx(math.hypot(2500, 2500 - 625))
    assert db.mesh_area(d) > math.pi * 2500 ** 2


def test_files():
    d = db.RibDish(D_mm=1200, F_mm=480, n_ribs=12, half_ribs=True, rib_kind="plate", f_ghz=5.76)
    for txt in (db.rib_dxf(d), db.gore_dxf(d), db.hub_dxf(d)):
        assert txt.startswith("0\nSECTION") and txt.rstrip().endswith("EOF") and "LINE" in txt
    assert db.hub_dxf(d).count("CIRCLE") == 2 + 2 * 12
    z = zipfile.ZipFile(io.BytesIO(db.package_zip(d)))
    assert {"README.txt", "rib_1to1.dxf", "gore_1to1.dxf", "hub_plate.dxf", "profile.csv", "drawings.pdf",
            "rib_template_A4.pdf"} == set(z.namelist())
    assert z.read("drawings.pdf")[:4] == b"%PDF"
    big = zipfile.ZipFile(io.BytesIO(db.package_zip(db.RibDish(D_mm=5000, F_mm=2500))))
    assert "rib_template_A4.pdf" not in big.namelist()           # 5 m: the template is drawn from the table
