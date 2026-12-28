"""Palace next to openEMS in cm-FeedLab, on this PC only (feedlab/fullwave.py)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _run(tmp_path, code: str, lang: str = "it") -> str:
    """Python code in a new process (its own settings folders)."""
    env = {**os.environ, "FEEDLAB_LANG": lang, "FEEDLAB_NO_UPDATE_CHECK": "1",
           "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8", "FEEDLAB_CONFIG": str(tmp_path / "cfg"),
           "FEEDLAB_HOME": str(tmp_path / "home"), "FEEDLAB_DOWNLOADS": str(tmp_path / "dl")}
    env.pop("OPENEMS_INSTALL_PATH", None)
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=600,
                       encoding="utf-8")
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-6000:]
    return r.stdout


def test_names_and_folders(tmp_path):
    out = _run(tmp_path, """
from feedlab import desktop, openems_local, outdir
from feedlab_x import openems_local as ox
from feedlab_core import geometry, i18n, openems_local as core, product
assert product.NAME == product.DIRNAME == "cm-FeedLab" and product.FULL_WAVE and not product.SERVERS
for m in (openems_local, ox):
    assert m.config_dir() == core.config_dir() and m.work_dir() == core.work_dir()
    assert m.start_batch is core.start_batch and m.create_job is not core.create_job
once = i18n.tr("Apri mm-FeedLab, scheda «Full-wave openEMS», file mm-FeedLab_x.pdf")
assert once == "Apri cm-FeedLab, scheda «Simulazione full-wave», file mm-FeedLab_x.pdf", once
assert i18n.tr(once) == once
assert geometry.feed_name("septum_om6aa") == "Septum OM6AA"
print("ok")
""")
    assert "ok" in out


APP = """
from pathlib import Path
from streamlit.testing.v1 import AppTest
import feedlab
from feedlab_core import app_palace, openems_local as core, palace_local
BAND, FEED = %r
core.save_settings(palace_where="remote", openems_where="remote")      # left by a test build with the servers
sent = []
app_palace._find = lambda: {"ok": True, "where": "native", "version": "0.20.0", "root": "/x", "message": ""}
palace_local.create_job = lambda label, mesh, f0, **k: sent.append((label, f0, k["kind"])) or (_ for _ in ()).throw(RuntimeError("stop"))

def ok(at):
    assert not at.exception, [(e.value, e.stack_trace) for e in at.exception]

at = AppTest.from_file("feedlab_main.py", default_timeout=300); at.run(); ok(at)
tabs = [t.label for t in at.tabs]
assert any("full-wave" in t for t in tabs) and not any("Server" in t for t in tabs), tabs
b = next(s for s in at.selectbox if s.label == "Banda")
b.select(next(o for o in b.options if o.startswith(BAND))).run()
at.selectbox(key="material_sel").select("Ottone CuZn39Pb3").run()
next(s for s in at.selectbox if s.label == "Tipo di feed").select(FEED).run()
if "dish" not in at.session_state or at.session_state["dish"] is None:
    from feedlab_x import wizard
    at.session_state["dish"] = wizard.dish_from_prime(600, 0.6); at.run()
ok(at)
assert at.button(key="oems_go").label == "▶️ Avvia in background"
at.radio(key="fw_solver").set_value("palace").run(); ok(at)
shown = " ".join(x.value for kind in ("caption", "markdown", "info") for x in getattr(at, kind))
assert %r in shown
at.button(key="pal_run").click().run(); ok(at)
assert len(sent) == 1 and sent[0][2] == FEED, sent
for word in ("mm-FeedLab", "🗄️", "PC Linux in rete", "server online", "«Server»"):
    assert word not in shown, word
print("ok")
"""


@pytest.mark.parametrize("band,feed,says", [("1296", "kb2sa", "alimentato dalla sua sonda N"),
                                            ("10368", "w2imu", "alimentato dalla sua guida circolare")])
def test_the_tab_offers_palace_on_this_pc(tmp_path, band, feed, says):
    pytest.importorskip("streamlit")
    assert "ok" in _run(tmp_path, APP % ((band, feed), says))
