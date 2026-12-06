"""Diagnostics: log file of the errors and the text of the «🩺 Info diagnostica» button."""
import logging
import threading
from urllib.parse import unquote_plus

from feedlab import __version__, credits, diagnostics, i18n


def _fresh(tmp_path, monkeypatch):
    monkeypatch.setenv("FEEDLAB_LOG_DIR", str(tmp_path))
    for h in list(diagnostics.log.handlers):
        diagnostics.log.removeHandler(h)
    monkeypatch.setattr(diagnostics, "_ready", False)


def test_log_file_and_report(tmp_path, monkeypatch):
    _fresh(tmp_path, monkeypatch)
    assert diagnostics.setup() == tmp_path / "feedlab.log"
    assert diagnostics.setup() == tmp_path / "feedlab.log"             # idempotent: one handler only
    assert len(diagnostics.log.handlers) == 1
    try:
        raise ValueError("boom 123")
    except ValueError:
        diagnostics.log_exc("opening a project file")
    for h in diagnostics.log.handlers:
        h.flush()
    text = (tmp_path / "feedlab.log").read_text(encoding="utf-8")
    assert "opening a project file" in text and "ValueError: boom 123" in text
    rep = diagnostics.report({"feed": "w2imu", "f_GHz": 10.368, "material": None})
    assert f"cm-FeedLab {__version__}" in rep
    assert "Python:" in rep and "streamlit" in rep and "openEMS" in rep
    assert "feed=w2imu" in rep and "material" not in rep.split("Design:")[1].splitlines()[0]
    assert "ValueError: boom 123" in rep


def test_thread_errors_are_logged(tmp_path, monkeypatch):
    _fresh(tmp_path, monkeypatch)
    monkeypatch.setattr(threading, "excepthook", lambda a: None)
    diagnostics.setup()
    t = threading.Thread(target=lambda: 1 / 0, name="worker-x")
    t.start()
    t.join()
    for h in diagnostics.log.handlers:
        h.flush()
    text = (tmp_path / "feedlab.log").read_text(encoding="utf-8")
    assert "worker-x" in text and "ZeroDivisionError" in text


def test_report_without_log(tmp_path, monkeypatch):
    monkeypatch.setenv("FEEDLAB_LOG_DIR", str(tmp_path / "none"))
    assert "log empty" in diagnostics.report()


def test_issue_mentions_diagnostics():
    i18n.set_lang("it")                      # other tests may leave the interface in English
    assert "Info diagnostica" in unquote_plus(credits.issue_url("w2imu", 10.368))
    i18n.set_lang("en")
    try:
        assert "Diagnostic info" in unquote_plus(credits.issue_url("w2imu", 10.368))
        assert i18n.tr("🩺 Info diagnostica") == "🩺 Diagnostic info"
    finally:
        i18n.set_lang("it")


def teardown_module():
    for h in list(diagnostics.log.handlers):
        diagnostics.log.removeHandler(h)
    diagnostics._ready = False
    logging.shutdown()
