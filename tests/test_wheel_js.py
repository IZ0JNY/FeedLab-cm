# SPDX-License-Identifier: GPL-3.0-or-later
"""The page scripts (wheel over 3D views, axial section highlight) must live in the page, not in a component's
iframe: Streamlit replaces the iframe when the sidebar changes and a listener left there stops working
(Ivan, 2026-12-07: the wheel zoomed the 3D dish in «Costruisci la parabola» instead of scrolling the page)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_page_scripts_live_in_the_page():
    for app in ("feedlab/app.py", "feedlab_x/app.py"):
        src = (ROOT / app).read_text(encoding="utf-8")
        assert "_page_js(zoom_js.FLAG, zoom_js.JS)" in src, app
        assert '_page_js("__flAxial2"' in src, app
        assert "__flWheelInit" not in src and "__flAxialInit" not in src, app


def test_zoom_script():
    """Ctrl + wheel zooms 2D charts too, the plain wheel scrolls, a collapsed 2D range is put back (Ivan 9/12)."""
    from feedlab import zoom_js
    js = zoom_js.JS
    assert "e.ctrlKey || e.metaKey" in js and "zoom2d(gd, e)" in js and "stopImmediatePropagation" in js
    assert "s0 * 1e-3" in js and "plotly_relayout" in js
