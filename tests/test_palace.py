"""Palace (FEM in frequenza): maglia Gmsh dalla geometria, palace.json e lettura dei risultati (senza Palace)."""
import json
import math

import numpy as np
import pytest

from feedlab import geometry, openems_sim, palace_sim


def _w2imu():
    geometry.COAX.update(connector="SMA", ports=1)
    try:
        return geometry.build("w2imu", 5.76, fD=0.6)
    finally:
        geometry.COAX.update(connector="auto", ports=1)


def test_mesh_and_config(tmp_path):
    try:
        import gmsh  # noqa: F401
    except (ImportError, OSError) as e:  # es. libGLU.so.1 mancante sul runner
        pytest.skip(f"gmsh non disponibile: {e}")
    info = palace_sim.mesh_from_geometry(_w2imu(), tmp_path, div_air=4, div_metal=8, port_h=0.5)
    assert info["n_tets"] > 1000 and len(info["ports"]) == 1 and (tmp_path / "mesh.msh").exists()
    cfg = json.loads(palace_sim.write_config(tmp_path, band=(5.5, 6.0, 11)).read_text())
    assert cfg["Boundaries"]["LumpedPort"][0]["R"] == 50.0
    assert cfg["Solver"]["Linear"]["ComplexCoarseSolve"] is True
    assert cfg["Solver"]["Driven"]["Samples"][0]["Type"] == "Linear"


def test_post_short_dipole(tmp_path):
    """Far field of a short dipole along z (U ~ sin^2 theta): directivity 1.76 dBi."""
    (tmp_path / "postpro").mkdir()
    (tmp_path / "mesh_info.json").write_text(json.dumps({"f0_ghz": 1.0, "z_ref": 0.0, "kind": "dipolo"}))
    (tmp_path / "postpro" / "port-S.csv").write_text("f, s11db, s11arg\n1.0, -20.0, 10.0\n")
    rows = []
    tp = {(t, p) for p in palace_sim.PHIS for t in range(0, 181)} | {(t, p) for t in range(0, 181, 3)
                                                                      for p in range(0, 360, 6)}
    for t, p in sorted(tp):
        th, ph = math.radians(t), math.radians(p)
        a = math.sin(th)                               # E = sin(theta) * theta_hat
        ex, ey, ez = a * math.cos(th) * math.cos(ph), a * math.cos(th) * math.sin(ph), -a * math.sin(th)
        rows.append(f"1.0, 1, {t}, {p}, {ex}, 0, {ey}, 0, {ez}, 0")
    (tmp_path / "postpro" / "farfield-rE.csv").write_text("header\n" + "\n".join(rows) + "\n")
    res = palace_sim.post(tmp_path)
    assert abs(res["Dmax_dbi"] - 1.76) < 0.05 and abs(res["s11_f0_db"] + 20) < 1e-6
    r = openems_sim.load_results(tmp_path / "results.json")
    assert np.allclose(np.abs(r["pattern"].E[[0, 90]]) ** 2, [0.0, 1.5], atol=0.02)   # D(90°) = 1.5
