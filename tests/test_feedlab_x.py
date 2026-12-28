"""cm-FeedLab, 3 cm: the copy of FeedLab 1.1.0 (feedlab_x) imports only itself, uses cm-FeedLab's folders,
log, updates and Credits, and gives metric M4/M3 screws on WR-90/WR-75 (Ivan: metric default at 10 GHz)."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_no_import_of_feedlab_engine():
    """Every engine module of feedlab_x imports feedlab_x, never the 23-6 cm package (different geometry rules)."""
    bad = []
    for p in (ROOT / "feedlab_x").glob("*.py"):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.match(r"\s*(from|import) feedlab(\.|\s)", line) and "_sys" not in p.read_text(encoding="utf-8")[:400]:
                if "import APP_DIR" not in line and "BAND_LABELS" not in line and "import freqlock" not in line \
                        and "import author_examples" not in line \
                        and "import lnb_fit" not in line and "import fullwave as _f" not in line:  # shared UI of both
                    bad.append(f"{p.name}:{n}: {line.strip()}")
    assert not bad, bad


def test_program_modules_are_lscx():
    import feedlab
    from feedlab import credits, diagnostics, outdir, updates
    import feedlab_x
    from feedlab_x import credits as c2, diagnostics as d2, outdir as o2, updates as u2
    assert (c2, d2, o2, u2) == (credits, diagnostics, outdir, updates)
    assert feedlab_x.__version__ == feedlab.__version__ and "IZ0JNY/FeedLab-cm" == updates.product.REPO


def test_x_band_feedlab_110():
    from feedlab_x import flanges, geometry, wizard
    assert len(geometry.FEED_TYPES) == 10
    assert flanges.screw_for("WR-90") == "M4" and flanges.screw_for("WR-75") == "M3"
    c = wizard.recommend(wizard.dish_from_prime(1200, 0.6), 10.368, quick_sim=False)
    assert c and all(x.kind in geometry.FEED_TYPES for x in c)
