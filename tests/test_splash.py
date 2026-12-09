# SPDX-License-Identifier: GPL-3.0-or-later
"""Start-up window: the page is built, translated, and keeps «avvio in corso…» (desktop.py replaces it on error)."""
import feedlab  # noqa: F401  (registers the program's texts)
from feedlab import splash
from feedlab import i18n


def test_splash_page_it_en():
    for lang in ("it", "en"):
        h = splash.html("cm-FeedLab", lambda s, l=lang: i18n.tr(s, l))
        assert h.startswith("<!DOCTYPE html>") and "data:image/webp;base64," in h
        assert i18n.tr("avvio in corso…", lang) in h
        assert "<b>cm</b>-FeedLab" in h and "T-SOLVER" in h
    assert "Centimetre-wave feeds · 1.3–10 GHz" in splash.html("cm-FeedLab", lambda s: i18n.tr(s, "en"))
