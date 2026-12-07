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
    d = db.RibDish(D_mm=5000, F_mm=2500, sec_b_mm=25, sec_h_mm=25)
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
            "rib_template_A4.pdf", "mesh_cutting_plan.dxf", "bom.csv", "bom.pdf"} == set(z.namelist())
    assert z.read("drawings.pdf")[:4] == b"%PDF"
    big = zipfile.ZipFile(io.BytesIO(db.package_zip(db.RibDish(D_mm=5000, F_mm=2500))))
    assert "rib_template_A4.pdf" not in big.namelist()           # 5 m: the template is drawn from the table


def test_sections_and_mechanics():
    # square tube 20x20x2: A = 20² - 16² = 144 mm², I = (20⁴ - 16⁴)/12
    p = db.section_props("tubo quadro", 20, 20, 2)
    assert p["A"] == pytest.approx(144) and p["I"] == pytest.approx((20 ** 4 - 16 ** 4) / 12)
    p = db.section_props("tondo pieno", 10, 10, 0)
    assert p["A"] == pytest.approx(math.pi * 25) and p["I"] == pytest.approx(math.pi * 10 ** 4 / 64)
    d = db.RibDish(D_mm=2500, F_mm=1125, n_ribs=24, f_ghz=1.296)
    a, t = db.suggest_section(d)
    m = db.rib_mechanics(replace(d, sec_b_mm=a, sec_h_mm=a, sec_t_mm=t))
    assert m["ok"] and m["tip_mm"] <= m["tol_mm"]
    # a bigger tube bends less
    assert db.rib_mechanics(replace(d, sec_b_mm=40, sec_h_mm=40, sec_t_mm=2))["tip_mm"] < \
        db.rib_mechanics(replace(d, sec_b_mm=15, sec_h_mm=15, sec_t_mm=1.5))["tip_mm"]


def test_mesh_wind_and_cutting():
    d = db.RibDish(D_mm=3000, F_mm=1200, n_ribs=24, f_ghz=1.296, mesh_g_mm=6, mesh_d_mm=0.6)
    assert db.mesh_solidity(d) == pytest.approx(1 - (5.4 / 6) ** 2)
    w = db.wind_load(d)
    assert [x["v"] for x in w] == list(db.WIND_KMH)
    assert all(0 < x["F_mesh_N"] < x["F_solid_N"] for x in w)
    assert w[-1]["q"] == pytest.approx(0.5 * 1.25 * (150 / 3.6) ** 2)
    cp = db.cutting_plan(d)
    A = db.mesh_area(d)
    assert cp["roll_len"] * cp["roll_w"] > A and 0 <= cp["waste"] < 1
    assert cp["pieces"] == (2 * d.n_ribs if cp["halves"] else d.n_ribs)
    sl = db.shopping_list(d)
    assert sl["total_kg"] > sl["mesh_kg"] > 0 and sl["mesh_buy_m2"] >= sl["mesh_net_m2"]
    assert db.cutting_dxf(d).rstrip().endswith("EOF")


def test_bom_and_pressure_strip():
    d = db.RibDish(D_mm=3000, F_mm=1200, n_ribs=16, f_ghz=1.296, sec_b_mm=20, sec_h_mm=20)
    assert db.strip_dims(d) == (20.0, 3.0)
    assert db.strip_dims(replace(d, D_mm=2000, F_mm=800))[1] == 2.0
    items = [r[0] for r in db.shopping_list(d)["rows"]]
    assert "Piattina di spinta" in items and not any("Legature" in i for i in items)
    csv = db.bom_csv(d)
    assert "Piattina di spinta" in csv and csv.count("\n") > 15
    assert db.bom_pdf(d)[:4] == b"%PDF"


def test_mesh_fixing_options():
    d = db.RibDish(D_mm=2500, F_mm=1125, n_ribs=24, f_ghz=1.296, sec_b_mm=10, sec_h_mm=10, sec_t_mm=1)
    for k in db.MESH_FIX:
        rows = db.fix_rows(replace(d, mesh_fix=k))
        assert rows and all(r[3] > 0 for r in rows)
        assert db.fix_note(replace(d, mesh_fix=k))
    assert "1,5 mm" in db.fix_rows(replace(d, mesh_fix="autoforanti"))[0][2]


def test_pressing_rings():
    """Ivan 7/12/2026: pressing rings in front of the mesh, 2 or 3 depending on the dish, at computed radii."""
    d = db.RibDish(D_mm=3000.0, F_mm=1050.0, n_ribs=24, f_ghz=1.296)
    e0 = db.mesh_error(d)
    n = db.suggest_press_n(d)
    assert 2 <= n <= 3
    rr = db.press_rings(d, n)
    assert len(rr) == n and all(d.r_in < r <= d.R for r in rr) and list(rr) == sorted(rr)
    dp = replace(d, press_r=rr)
    e1 = db.mesh_error(dp)
    assert e1["rms_path_fit_mm"] <= 0.55 * e0["rms_path_fit_mm"]
    # on a ring the mesh is on the paraboloid; far from the rings the flat-mesh error is untouched
    a = 100.0
    assert db.press_factor(dp, rr[0], 0.0, a) < 1e-6
    assert db.press_factor(replace(d, press_r=(1400.0,)), 400.0, 0.0, a) > 0.999
    # more rings, smaller error
    errs = [db.mesh_error(replace(d, press_r=db.press_rings(d, k)))["rms_path_fit_mm"] for k in range(0, 4)]
    assert errs == sorted(errs, reverse=True)
    # tables, bill of materials, shopping list, drawings
    t = db.press_table(dp)
    assert len(t) == n and all(abs(q["D"] - 2 * q["r"]) < 1e-9 and q["cut"] > q["circ"] for q in t)
    assert 6 <= db.press_rod(dp) <= 12
    assert sum(1 for r in db.bill_of_materials(dp) if r[0].startswith("Anello pressore")) == n
    assert any(r[0] == "Anelli pressori" for r in db.shopping_list(dp)["rows"])
    assert not any(r[0] == "Anelli pressori" for r in db.shopping_list(d)["rows"])
    assert db.drawing_pdf(dp)[:4] == b"%PDF"


def test_mesh_frequency_limit():
    """Ivan 7/12/2026: up to which frequency the mesh works; in general up to 6 cm, never 3 cm."""
    d = db.RibDish(D_mm=3000.0, F_mm=1050.0, n_ribs=24, mesh_g_mm=6.0, mesh_d_mm=0.6)
    mb = db.mesh_bands(d)
    v = {q["band"]: q["verdict"] for q in mb["rows"]}
    assert v["23 cm"] == "sì" and v["6 cm"] == "no" and v["3 cm"] == "no"
    assert 1296 < mb["f_good"] < mb["f_ok"]
    fine = db.mesh_bands(replace(d, mesh_g_mm=2.0, mesh_d_mm=0.5, press_r=db.press_rings(d, 3)))
    vf = {q["band"]: q["verdict"] for q in fine["rows"]}
    assert vf["6 cm"] == "sì" and vf["3 cm"] == "no"
    # the largest opening for 20 dB really gives 20 dB
    from feedlab.reflector import mesh_transmission_db
    q = mb["rows"][3]
    assert abs(mesh_transmission_db(q["g_max_mm"], 0.6, 299.792458 / 5.76) - 20.0) < 0.05
