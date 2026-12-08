"""Prova dell'installazione vera di Palace come la fa l'app, con il codice di FeedLab-core (feedlab_core.palace_local),
poi una W2IMU a 24,048 GHz alimentata dalla sua guida circolare (maglia grossa). Linux: installazione nativa;
Windows: dentro WSL (distribuzione FeedLabPalace). Uso: python install_test_core.py <cartella core> <archivio>"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
os.environ.setdefault("FEEDLAB_HOME", str(Path.home() / "feedlab-test-home"))
os.environ.setdefault("FEEDLAB_CONFIG", str(Path.home() / "feedlab-test-cfg"))
from feedlab_core import geometry, openems_sim, palace_local, palace_sim, product  # noqa: E402

product.configure(name="mm-FeedLab Pro", dirname="mm-FeedLab")
print("prima:", json.dumps(palace_local.find(), default=str), flush=True)
if os.name == "nt":
    print("controlli:", json.dumps(palace_local.checks(), indent=1, ensure_ascii=False), flush=True)
try:
    r = palace_local.install(sys.argv[2], log=lambda m: print("install:", m, flush=True))
except RuntimeError as e:
    # i runner GitHub non hanno la virtualizzazione annidata: senza WSL2 si prova WSL1 (solo per la prova)
    if os.name != "nt" or os.environ.get("FEEDLAB_WSL_VERSION") == "1":
        raise
    print("WSL2 non disponibile qui:", e, "-> riprovo con WSL1", flush=True)
    os.environ["FEEDLAB_WSL_VERSION"] = "1"
    r = palace_local.install(sys.argv[2], log=lambda m: print("install:", m, flush=True))
print("dopo:", json.dumps(r, default=str), flush=True)
assert r["ok"] and r.get("test", {}).get("ok"), r
geo = geometry.build("w2imu", 24.048, fD=0.4)
jd = palace_local.create_job("installtest", lambda d: palace_sim.mesh_from_geometry(geo, d, div_air=5, div_metal=10),
                             24.048, kind="w2imu")
t = time.time()
rc = palace_sim.run_job(jd)
log = Path(jd, "palace.log")
print(log.read_text(errors="ignore")[-2500:] if log.exists() else "(palace.log mancante)", flush=True)
assert rc == 0, Path(jd, "status.json").read_text()
res = openems_sim.load_results(jd / "results.json")
st = json.loads(Path(jd, "status.json").read_text())
out = dict(seconds=time.time() - t, Dmax_dbi=res["Dmax_dbi"], s11_db=st.get("s11_f0_db"),
           **json.loads(Path(jd, "palace_stats.json").read_text()))
print(json.dumps(out, indent=1))
# riferimento (cloud, 8/12/2026, stessa maglia): S11 -18,8 dB, D 11,35-11,39 dBi
assert 10.9 < res["Dmax_dbi"] < 11.9 and st["s11_f0_db"] < -15, out
print("OK: installazione e simulazione riuscite")
