"""cm-FeedLab PRO (Palace and the simulations on servers): only with the edition set, cm-FeedLab stays as it is."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _run(tmp_path, code: str, edition: str = "PRO", lang: str = "it") -> str:
    """Python code in a new process (the edition is read once, when feedlab is imported)."""
    env = {**os.environ, "FEEDLAB_EDITION": edition, "FEEDLAB_LANG": lang, "FEEDLAB_NO_UPDATE_CHECK": "1",
           "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8", "FEEDLAB_CONFIG": str(tmp_path / "cfg"),
           "FEEDLAB_HOME": str(tmp_path / "home"), "FEEDLAB_DOWNLOADS": str(tmp_path / "dl")}
    env.pop("OPENEMS_INSTALL_PATH", None)
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=600,
                       encoding="utf-8")
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-6000:]
    return r.stdout


def test_free_edition_has_no_pro_code(tmp_path):
    out = _run(tmp_path, """
import sys, feedlab
from feedlab import app_openems, app_septum, desktop, i18n, openems_local
from feedlab_core import openems_local as core, product
assert feedlab.APP_NAME == feedlab.APP_DIR == "cm-FeedLab" and not product.EDITION and not product.RENAME
assert "feedlab.pro" not in sys.modules
assert openems_local.start_batch is not core.start_batch
assert desktop.APP["app_id"] == "IZ0JNY.FeedLabCm" and desktop.APP["name"] == "cm-FeedLab"
assert i18n.tr("cm-FeedLab") == "cm-FeedLab"
print("ok")
""", edition="")
    assert "ok" in out


def test_pro_has_its_own_name_and_folders(tmp_path):
    out = _run(tmp_path, """
import os
os.environ.pop("FEEDLAB_CONFIG"); os.environ.pop("FEEDLAB_HOME")
os.environ["HOME"] = os.environ["USERPROFILE"] = os.environ["APPDATA"] = os.environ["XDG_CONFIG_HOME"] = r"%s"
import feedlab, feedlab_x
from feedlab import desktop, i18n, openems_local, outdir
from feedlab_x import openems_local as ox
from feedlab_core import geometry, openems_local as core
assert feedlab.APP_NAME == feedlab_x.APP_NAME == "cm-FeedLab PRO"
for m in (openems_local, ox):
    assert m.config_dir().name == "cm-FeedLab PRO" and m.work_dir() == core.work_dir()
    assert m.start_batch is core.start_batch and m.create_job is not core.create_job
assert outdir.documents_dir().name == "cm-FeedLab PRO"
assert desktop.APP["app_id"] == "IZ0JNY.FeedLabCmPRO" and desktop.APP["title"].startswith("cm-FeedLab PRO")
once = i18n.tr("Apri cm-FeedLab, scheda «Full-wave openEMS», file cm-FeedLab_x.pdf")
assert once == "Apri cm-FeedLab PRO, scheda «Simulazione full-wave», file cm-FeedLab_x.pdf", once
assert i18n.tr(once) == once
assert geometry.feed_name("septum_om6aa") == "Septum OM6AA"
print("ok")
""" % tmp_path)
    assert "ok" in out


APP = """
import json, sys
from streamlit.testing.v1 import AppTest
import feedlab
from feedlab_core import openems_local as core, openems_remote, servers
BAND, FEED = %r
STATE = servers.parse_probe("@@OS Debian GNU/Linux 13 (trixie)\\n@@ID debian\\n@@VER 13\\n@@CORES 16\\n@@MEM 65000000 63000000\\n"
                            "@@DISK 15000000 13000000\\n@@CPU 7\\n@@OPENEMS 0.0.36\\n@@SUDO yes\\n")
servers.latest = lambda *a, **k: dict(STATE)          # a server that answers, without a network
servers.add("192.0.2.10", "ivan", label="casa")
openems_remote.set_where("remote")
sent = []
openems_remote.start = lambda jobs, **k: sent.extend(jobs) or "q1"

def ok(at):
    assert not at.exception, [(e.value, e.stack_trace) for e in at.exception]

at = AppTest.from_file("feedlab_main.py", default_timeout=300); at.run(); ok(at)
tabs = [t.label for t in at.tabs]
assert any("Server" in t for t in tabs) and any("full-wave" in t for t in tabs), tabs
b = next(s for s in at.selectbox if s.label == "Banda")
b.select(next(o for o in b.options if o.startswith(BAND))).run()
at.selectbox(key="material_sel").select("Ottone CuZn39Pb3").run()
next(s for s in at.selectbox if s.label == "Tipo di feed").select(FEED).run()
if "dish" not in at.session_state or at.session_state["dish"] is None:
    from feedlab_x import wizard
    at.session_state["dish"] = wizard.dish_from_prime(600, 0.6); at.run()
ok(at)
go = at.button(key="oems_go")
assert not go.disabled and "PC" not in go.label, go.label
go.click().run(); ok(at)
assert len(sent) == 1 and json.loads((sent[0] / "job.json").read_text())["kind"] == FEED
at.radio(key="oems_where_pick").set_value("pc").run(); at.run(); ok(at)      # the choice stays, whatever else is on the page
assert openems_remote.where() == "pc" and "PC" in at.button(key="oems_go").label
at.radio(key="fw_solver").set_value("palace").run(); ok(at)
text = " ".join(c.value for c in at.caption)
assert %r in text
print("ok")
"""


@pytest.mark.parametrize("band,feed,says", [("1296", "kb2sa", "alimentato dalla sua sonda N"),
                                            ("10368", "w2imu", "alimentato dalla sua guida circolare")])
def test_pro_runs_openems_on_a_server_and_offers_palace(tmp_path, band, feed, says):
    pytest.importorskip("streamlit")
    pytest.importorskip("paramiko")
    assert "ok" in _run(tmp_path, APP % ((band, feed), says))
