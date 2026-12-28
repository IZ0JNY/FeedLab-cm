"""Installs Palace as the app does (feedlab_core.palace_local: native on Linux, in WSL on Windows), then simulates the
W2IMU at 5760 MHz with its SMA probe, «Buona» mesh, and compares it with openEMS (workflow palace.yml).

    python tools/palace/install_test.py <archive>
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ.setdefault("FEEDLAB_HOME", str(Path.home() / "feedlab-test-home"))
os.environ.setdefault("FEEDLAB_CONFIG", str(Path.home() / "feedlab-test-cfg"))
from feedlab import deep_analysis, geometry, openems_sim  # noqa: E402
from feedlab_core import app_palace, palace_local, palace_sim  # noqa: E402

OPENEMS = {"D_dbi": 11.79, "eta": 0.766}       # same feed with openEMS, 100 cells per wavelength (8/12/2026)


def install(archive: str) -> dict:
    if os.name == "nt":
        print("controlli:", json.dumps(palace_local.checks(), indent=1, ensure_ascii=False), flush=True)
    try:
        return palace_local.install(archive, log=lambda m: print("install:", m, flush=True))
    except RuntimeError as e:
        # a GitHub runner without nested virtualization has no WSL2: WSL1, only for this test
        if os.name != "nt" or os.environ.get("FEEDLAB_WSL_VERSION") == "1":
            raise
        print("WSL2 non disponibile qui:", e, "-> WSL1", flush=True)
        os.environ["FEEDLAB_WSL_VERSION"] = "1"
        return palace_local.install(archive, log=lambda m: print("install:", m, flush=True))


def main() -> None:
    assert palace_local.where() == "pc"
    r = install(sys.argv[1])
    print("installato:", json.dumps(r, default=str), flush=True)
    assert r["ok"] and r.get("test", {}).get("ok"), r
    geometry.COAX.update(connector="SMA", ports=1)
    geo = geometry.build("w2imu", 5.76, fD=0.6)
    da, dm = app_palace.QUALITY["Buona"]
    coax = openems_sim.coax_payload(geo)
    feed = palace_sim.plain_feed(geo, openems_sim.geometry_payload(geo))
    t = time.time()
    jd = palace_local.create_job("prova", lambda d: palace_sim.mesh_isolated(feed, d, fn="mesh_coax", coax=coax, div_air=da,
                                                                             div_metal=dm), 5.76, kind="w2imu")
    rc = palace_sim.run_job(jd)
    log = Path(jd, "palace.log")
    print(log.read_text(errors="ignore")[-2500:] if log.exists() else "(palace.log mancante)", flush=True)
    assert rc == 0, Path(jd, "status.json").read_text()
    row = deep_analysis.compare([("Palace", deep_analysis.load(jd / "results.json"))],
                                deep_analysis.DishSpec("prime", 1200.0, 0.6))[0]
    out = {k: round(float(row[k]), 3) for k in ("s11_f0_db", "D_dbi", "eta", "xpol_db")}
    print("RISULTATO", json.dumps({**out, "minuti": round((time.time() - t) / 60, 1),
                                   **json.loads(Path(jd, "palace_stats.json").read_text())}), "openEMS:", OPENEMS)
    assert abs(out["D_dbi"] - OPENEMS["D_dbi"]) < 0.4 and abs(out["eta"] - OPENEMS["eta"]) < 0.03, out
    print("OK: installazione riuscita, Palace e openEMS concordano")


if __name__ == "__main__":
    main()
