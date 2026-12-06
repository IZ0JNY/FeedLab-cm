# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""Diagnostics: a log file of cm-FeedLab's errors and a text with everything a bug report needs.

`setup()` writes the errors to ``<config>/FeedLab/logs/feedlab.log`` (APPDATA on Windows, ~/.config on Linux;
rotated at 1 MB, three old copies kept). Uncaught errors of the app, of background threads and the errors that
cm-FeedLab catches on purpose (`log_exc`) all go there, so an error that the interface only shows as a short
message, or not at all, can still be found.

`report()` is the text of the «🩺 Info diagnostica» button: cm-FeedLab version, system, Python and packages,
openEMS, the current design and the last lines of the log. Nothing is sent anywhere: the user copies it into
a GitHub issue or an e-mail.
"""
from __future__ import annotations

import logging
import logging.handlers
import os
import platform
import sys
import threading
from pathlib import Path

LOGGER_NAME = "feedlab"
LOG_FILE = "feedlab.log"
MAX_BYTES = 1_000_000
BACKUPS = 3
PACKAGES = ("numpy", "scipy", "matplotlib", "plotly", "streamlit", "cadquery", "pypdf", "webview", "h5py")

log = logging.getLogger(LOGGER_NAME)
_lock = threading.Lock()
_ready = False


def log_dir() -> Path:
    """Folder of the log files (FEEDLAB_LOG_DIR overrides it)."""
    env = os.environ.get("FEEDLAB_LOG_DIR")
    if env:
        p = Path(env)
    else:
        from .openems_local import config_dir
        p = config_dir() / "logs"
    p.mkdir(parents=True, exist_ok=True)
    return p


def log_path() -> Path:
    return log_dir() / LOG_FILE


def setup() -> Path | None:
    """Start logging to the file (once per process; later calls do nothing). Never raises."""
    global _ready
    with _lock:
        if _ready:
            return log_path()
        try:
            path = log_path()
            h = logging.handlers.RotatingFileHandler(path, maxBytes=MAX_BYTES, backupCount=BACKUPS, encoding="utf-8")
            h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(threadName)s] %(message)s",
                                             "%Y-%m-%d %H:%M:%S"))
            log.addHandler(h)
            log.setLevel(logging.INFO)
            log.propagate = False
            _install_hooks()
            _ready = True
            from . import __version__
            log.info("cm-FeedLab %s started · %s · Python %s", __version__, _system(), platform.python_version())
            return path
        except Exception:
            return None


def _install_hooks() -> None:
    prev_sys, prev_thr = sys.excepthook, threading.excepthook

    def sys_hook(t, v, tb):
        log.error("uncaught error", exc_info=(t, v, tb))
        prev_sys(t, v, tb)

    def thr_hook(a):
        log.error("uncaught error in thread %s", getattr(a.thread, "name", "?"),
                  exc_info=(a.exc_type, a.exc_value, a.exc_traceback))
        prev_thr(a)

    sys.excepthook, threading.excepthook = sys_hook, thr_hook


def log_exc(where: str, level: int = logging.WARNING) -> None:
    """Write the exception being handled to the log, with its traceback. Call it inside an ``except`` block."""
    try:
        log.log(level, "%s", where, exc_info=True)
    except Exception:
        pass


def _system() -> str:
    s = f"{platform.system()} {platform.release()} ({platform.machine()})"
    if platform.system() == "Windows":
        s += f" {platform.version()}"
    elif os.environ.get("APPIMAGE"):
        s += " AppImage"
    return s


def _pkg_versions() -> list[str]:
    from importlib import metadata
    out = []
    for name in PACKAGES:
        dist = {"webview": "pywebview"}.get(name, name)
        try:
            out.append(f"{dist} {metadata.version(dist)}")
        except Exception:
            out.append(f"{dist} -")
    return out


def _openems() -> list[str]:
    try:
        from . import openems_local as ol
        inst = ol.find_install()
        if not inst.found:
            return ["openEMS: non installato / not installed"]
        lines = [f"openEMS: {inst.version or '?'} · {inst.root}"]
        try:
            lines.append(f"cartella simulazioni / simulations folder: {ol.work_dir()}")
            for j in ol.list_jobs()[:3]:                 # the last simulations: state and error, if any
                lines.append(f"  sim {j['name']}: {j['state']} {j.get('stage') or ''} {j.get('error') or ''}".rstrip())
                if j["state"] in ("error", "interrotto"):
                    lines += ["    " + x for x in (j.get("log_tail") or "").splitlines()[-8:]]
        except Exception:
            pass
        return lines
    except Exception as e:
        return [f"openEMS: ? ({e})"]


def tail(n: int = 60) -> list[str]:
    """Last n lines of the log ([] if there is no log yet)."""
    try:
        with open(log_path(), encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()[-n:]
    except Exception:
        return []


def report(design: dict | None = None, lines: int = 60) -> str:
    """Plain-text diagnostic summary (English keys, so anyone reading an issue understands it)."""
    from . import __version__
    try:
        from .beta import status as _beta_status
        beta = " BETA TEST" if _beta_status().get("beta") else ""
    except Exception:
        beta = ""
    try:
        from .i18n import get_lang
        lang = get_lang()
    except Exception:
        lang = "?"
    mode = os.environ.get("FEEDLAB_DESKTOP") or ("AppImage" if os.environ.get("APPIMAGE") else "source")
    out = [f"cm-FeedLab {__version__}{beta}",
           f"System: {_system()}",
           f"Python: {platform.python_version()} ({sys.executable})",
           f"Mode: {mode} · language: {lang}",
           "Packages: " + ", ".join(_pkg_versions())]
    out += _openems()
    if design:
        out.append("Design: " + ", ".join(f"{k}={v}" for k, v in design.items() if v not in (None, "", {}, [])))
    try:
        out.append(f"Log: {log_path()}")
    except Exception:
        pass
    t = tail(lines)
    out.append(f"--- last {len(t)} log lines ---" if t else "--- log empty ---")
    out += t
    return "\n".join(out)
