"""Prova dell'installazione vera di Palace come la fa l'app (feedlab.palace_local.install) da un archivio, poi un
feed W2IMU 5760 MHz con sonda SMA (maglia grossa). Linux: installazione nativa; Windows: dentro WSL.
Uso: python tools/palace_test/install_test.py <palace-...-linux-x86_64.tar.gz>"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ.setdefault("FEEDLAB_HOME", str(Path.home() / "feedlab-test-home"))
from feedlab import efficiency, geometry, openems_sim, palace_local, palace_sim  # noqa: E402

print("prima:", json.dumps(palace_local.find(), default=str), flush=True)
if os.name == "nt":
    print("controlli:", json.dumps(palace_local.checks(), indent=1, ensure_ascii=False), flush=True)
try:
    r = palace_local.install(sys.argv[1], log=lambda m: print("install:", m, flush=True))
except RuntimeError as e:
    # i runner GitHub non hanno la virtualizzazione annidata: senza WSL2 si prova WSL1 (solo per la prova)
    if os.name != "nt" or os.environ.get("FEEDLAB_WSL_VERSION") == "1":
        raise
    print("WSL2 non disponibile qui:", e, "-> riprovo con WSL1", flush=True)
    os.environ["FEEDLAB_WSL_VERSION"] = "1"
    r = palace_local.install(sys.argv[1], log=lambda m: print("install:", m, flush=True))
print("dopo:", json.dumps(r, default=str), flush=True)
assert r["ok"] and r.get("test", {}).get("ok"), r
geometry.COAX.update(connector="SMA", ports=1)
geo = geometry.build("w2imu", 5.76, fD=0.6)
jd = palace_local.create_job("installtest", lambda d: palace_sim.mesh_from_geometry(
    geo, d, div_air=5, div_metal=10, port_h=0.3), 5.76, kind="w2imu")
t = time.time()
rc = palace_sim.run_job(jd)
log = Path(jd, "palace.log")
print(log.read_text(errors="ignore")[-2500:] if log.exists() else "(palace.log mancante)", flush=True)
print(Path(jd, "run.log").read_text(errors="ignore")[-1500:] if Path(jd, "run.log").exists() else "", flush=True)
assert rc == 0, Path(jd, "status.json").read_text()
res = openems_sim.load_results(jd / "results.json")
eta = efficiency.dish_efficiency(res["pattern"], 0.6).total
out = dict(seconds=time.time() - t, Dmax_dbi=res["Dmax_dbi"], eta=eta, **json.loads(Path(jd, "palace_stats.json").read_text()))
print(json.dumps(out, indent=1))
assert 11.0 < res["Dmax_dbi"] < 12.6 and 0.70 < eta < 0.82, out
print("OK: installazione e simulazione riuscite")
