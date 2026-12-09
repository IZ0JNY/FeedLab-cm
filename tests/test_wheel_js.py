# SPDX-License-Identifier: GPL-3.0-or-later
"""The page scripts (wheel over 3D views, axial section highlight) must live in the page, not in a component's
iframe: Streamlit replaces the iframe when the sidebar changes and a listener left there stops working
(Ivan, 2026-12-07: the wheel zoomed the 3D dish in «Costruisci la parabola» instead of scrolling the page)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_page_scripts_live_in_the_page():
    for app in ("feedlab/app.py", "feedlab_x/app.py"):
        src = (ROOT / app).read_text(encoding="utf-8")
        # 23–6 cm: core view3d zoom buttons (wheel scrolls the page); 3 cm: Ctrl + wheel script
        assert ('_page_js("__flWheel2"' in src) or ("_view3d.zoom_html()" in src), app
        assert '_page_js("__flAxial2"' in src, app
        assert "__flWheelInit" not in src and "__flAxialInit" not in src, app
