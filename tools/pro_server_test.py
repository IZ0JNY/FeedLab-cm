"""End-to-end check of a cm-FeedLab PRO server (workflow pro-server-test.yml), on a clean Linux machine:

    python tools/pro_server_test.py build palace|openems     the program's own installation script
    python tools/pro_server_test.py run palace|openems       W2IMU at 5.76 GHz with its SMA probe

The second solver run is compared with the first one (feedlab.deep_analysis, the numbers of ④ Risultati).
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("FEEDLAB_EDITION", "PRO")
HOME = Path.home()
JOBS = Path("/tmp/pro-server-test")
CELLS = 50            # enough to compare the solvers; the program's results use 100 cells per wavelength


def build(what: str) -> None:
    from feedlab_core import openems_remote, palace_remote
    mod = {"palace": palace_remote, "openems": openems_remote}[what]
    d = HOME / mod.BUILD_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / "build.sh").write_text(mod.build_script(), encoding="utf-8")
    t = time.time()
    with open(d / "build.log", "w") as log:
        subprocess.run(["sh", str(d / "build.sh")], stdout=log, stderr=subprocess.STDOUT)
    print("\n".join((d / "build.log").read_text(errors="replace").splitlines()[-40:]))
    print("minuti:", round((time.time() - t) / 60, 1))
    assert (d / "STATE").read_text().strip() == "ok", f"{what}: compilazione non riuscita"


def run(what: str) -> None:
    from feedlab import geometry, openems_sim
    from feedlab_core import openems_remote, palace_remote, palace_sim
    g = geometry.build("w2imu", 5.76, fD=0.4)
    jd = JOBS / what
    jd.mkdir(parents=True, exist_ok=True)
    if what == "palace":
        info = palace_sim.mesh_isolated(palace_sim.plain_feed(g, openems_sim.geometry_payload(g)), jd, fn="mesh_coax",
                                        coax=openems_sim.coax_payload(g), div_air=6, div_metal=20)
        print("maglia:", info["n_tets"], "tetraedri")
        palace_sim.write_config(jd, 5.76)
        cmd = palace_remote.palace_run_sh(str(HOME / palace_remote.REMOTE_ROOT), os.cpu_count() or 4, 1)
    else:
        cfg = openems_sim.DeepConfig(f_lo=5.47, f_hi=6.05, cells_per_lambda=CELLS, ff_freqs=[5.76], n_freq=101)
        script = openems_sim.make_deep_script(g, jd, cfg)
        cmd = openems_remote.run_sh(str(HOME / openems_remote.REMOTE_ROOT), script.name)
    t = time.time()
    rc = subprocess.run(["sh", "-c", cmd], cwd=jd).returncode
    log = jd / ("palace.log" if what == "palace" else "run.log")
    print("\n".join(log.read_text(errors="replace").splitlines()[-25:]))
    print("codice", rc, "minuti", round((time.time() - t) / 60, 1))
    assert rc == 0
    if what == "palace":
        print(palace_sim.post(jd))
    compare()


def compare() -> None:
    from feedlab import deep_analysis
    rs = [(p.parent.name, deep_analysis.load(p)) for p in sorted(JOBS.glob("*/results.json"))]
    rows = deep_analysis.compare(rs, deep_analysis.DishSpec("prime", 1200.0, 0.4))
    for r in rows:
        print("RISULTATO", json.dumps({k: round(float(r[k]), 3) for k in ("s11_f0_db", "D_dbi", "eta", "xpol_db", "pc_mm")}),
              r["solver"])
    if len(rows) == 2:
        a, b = rows
        assert abs(a["D_dbi"] - b["D_dbi"]) < 0.5 and abs(a["eta"] - b["eta"]) < 0.04, "i due solutori non concordano"
        print("I due solutori concordano")


if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]](sys.argv[2])
