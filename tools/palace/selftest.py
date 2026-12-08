"""Prova dell'archivio Palace (workflow palace.yml): feed W2IMU 5760 MHz con sonda SMA, maglia grossa, una frequenza.
Uso: python tools/palace/selftest.py <cartella palace scompattata>"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ["FEEDLAB_PALACE_DIR"] = str(Path(sys.argv[1]).resolve())
os.environ.setdefault("FEEDLAB_HOME", "/tmp/feedlab-home")
from feedlab import efficiency, geometry, openems_sim, palace_local, palace_sim  # noqa: E402

print(palace_local.find(), palace_local.self_test())
geometry.COAX.update(connector="SMA", ports=1)
geo = geometry.build("w2imu", 5.76, fD=0.6)
jd = palace_local.create_job("selftest", lambda d: palace_sim.mesh_from_geometry(geo, d, div_air=5, div_metal=10,
                                                                                 port_h=0.3), 5.76, kind="w2imu")
t = time.time()
rc = palace_sim.run_job(jd)
print(Path(jd, "palace.log").read_text()[-3000:])
assert rc == 0, Path(jd, "status.json").read_text()
r = openems_sim.load_results(jd / "results.json")
eta = efficiency.dish_efficiency(r["pattern"], 0.6).total
out = dict(seconds=time.time() - t, Dmax_dbi=r["Dmax_dbi"], eta=eta, **json.loads(Path(jd, "palace_stats.json").read_text()))
print(json.dumps(out, indent=1))
# riferimento openEMS 100 celle/λ: Dmax 11,79 dBi, η 76,6 %
assert 11.0 < r["Dmax_dbi"] < 12.6 and 0.70 < eta < 0.82, out
