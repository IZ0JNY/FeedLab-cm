"""Rebuild the example projects of «📘 Apri esempio» (folder esempi/ of the public repository, one feed per band).

The examples are not in the installer: cm-FeedLab downloads esempi/index.json and the chosen file from
raw.githubusercontent.com (feedlab_core.examples). Every file carries its author («Progettato da», "designer").

    python tools/build_examples.py            # from the repository root
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["FEEDLAB_CONFIG"] = tempfile.mkdtemp(prefix="feedlab_examples_")   # the author below, not the PC's
import feedlab  # noqa: E402,F401  (FeedLab-core on the path)
from feedlab_core import author  # noqa: E402

AUTHOR = {"name": "Ivan", "callsign": "IZ0JNY"}
OUT = ROOT / "esempi"
MAT = "Alluminio 6082/6061 T6"
# band, MHz, feed, dish (prime focus): Ø mm, f/D, surface, mesh / wire mm, rms mm; title it/en
EXAMPLES = [
    ("23 cm", 1296.0, "kb2sa", 3000.0, 0.40, "mesh", 12.7, 1.0, 3.0,
     ("Feed KB2SA (choke profondo), parabola a rete 3 m f/D 0,40, uscita N",
      "KB2SA feed (deep choke), 3 m mesh dish f/D 0.40, N output")),
    ("13 cm", 2320.0, "ve4ma", 2400.0, 0.40, "mesh", 6.35, 0.8, 2.0,
     ("Feed VE4MA (choke), parabola a rete 2,4 m f/D 0,40, uscita N",
      "VE4MA feed (choke), 2.4 m mesh dish f/D 0.40, N output")),
    ("9 cm", 3400.0, "chaparral", 2400.0, 0.40, "mesh", 6.35, 0.8, 1.5,
     ("Feed Chaparral 3 anelli, parabola a rete 2,4 m f/D 0,40, uscita SMA",
      "3-ring Chaparral feed, 2.4 m mesh dish f/D 0.40, SMA output")),
    ("6 cm", 5760.0, "w2imu", 1800.0, 0.55, "solid", None, None, 1.0,
     ("Feed W2IMU dual-mode, parabola piena 1,8 m f/D 0,55, uscita SMA",
      "W2IMU dual-mode feed, 1.8 m solid dish f/D 0.55, SMA output")),
    ("3 cm", 10368.0, "ve4ma", 1200.0, 0.40, "solid", None, None, 0.5,
     ("Feed VE4MA (choke), parabola piena 1,2 m f/D 0,40, guida WR-90 con piastrina λ/4",
      "VE4MA feed (choke), 1.2 m solid dish f/D 0.40, WR-90 waveguide with λ/4 plate")),
]
CONNECTOR = {"23 cm": "N", "13 cm": "N", "9 cm": "SMA", "6 cm": "SMA"}


def build_one(band, mhz, kind, D, fD, surface, mesh, wire, rms):
    f = mhz / 1000.0
    x = band == "3 cm"
    pkg = __import__("feedlab_x" if x else "feedlab", fromlist=["geometry", "project", "wizard"])
    geometry, project, wizard = pkg.geometry, pkg.project, pkg.wizard
    d = wizard.dish_from_prime(D, fD)
    if not x:
        d.surface, d.mesh_mm, d.wire_mm, d.rms_mm = surface, mesh, wire, rms
        if surface == "mesh":
            d.mesh_kind, d.mesh_dims = "square", {"A": mesh, "d": wire}
    geo = geometry.build(kind, f, fD=fD)
    S = {"f_ghz": f, "dish": d, "feed_kind": kind, "material": MAT, "overrides": {}, "fd_design": fD,
         "lab_scenario": {"elev_deg": 30.0, "rms_mm": rms}}
    if x:
        S["wr_wg"] = "WR-90"
        S["plate_rf"] = ["V", float(round(2 * geo.r_input, 3)), 2.0, True]
    else:
        S["coax_con"], S["coax_ports"] = CONNECTOR[band], 1
    return project.build(S, geo, fD)


def main():
    author.save(**AUTHOR)
    OUT.mkdir(exist_ok=True)
    index = []
    for band, mhz, kind, D, fD, surface, mesh, wire, rms, (t_it, t_en) in EXAMPLES:
        p = build_one(band, mhz, kind, D, fD, surface, mesh, wire, rms)
        assert p["designer"] == AUTHOR and "error" not in p.get("results", {}), p.get("results")
        p.pop("openems", None)                                      # simulations of this PC: not in an example
        name = f"{band.replace(' ', '')}_{mhz:.0f}MHz_{kind}_{D / 1000:g}m_fD{fD:.2f}.feedlab.json"
        (OUT / name).write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        r = p["results"]
        index.append({"file": name, "f_mhz": mhz, "band": band, "feed_kind": kind,
                      "title": {"it": t_it, "en": t_en},
                      "description": {"it": (f"Efficienza {100 * r['eta']:.0f} %, guadagno {r['gain_dbi']:.1f} dBi, "
                                             f"G/T {r['g_over_t']:.1f} dB/K a 30° di elevazione.").replace(".", ",")
                                      .rstrip(",") + ".",
                                      "en": f"Efficiency {100 * r['eta']:.0f} %, gain {r['gain_dbi']:.1f} dBi, "
                                            f"G/T {r['g_over_t']:.1f} dB/K at 30° elevation."},
                      **AUTHOR})
        print(name, f"eta {100 * r['eta']:.1f} %  G {r['gain_dbi']:.1f} dBi")
    (OUT / "index.json").write_text(json.dumps({"examples": index}, indent=1, ensure_ascii=False) + "\n",
                                    encoding="utf-8")


if __name__ == "__main__":
    main()
