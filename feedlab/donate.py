# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""«Sostieni cm-FeedLab»: the PayPal donation box is the ONE of FeedLab-core (`feedlab_core.donate`, same box as
mm-FeedLab). Only the program's name is filled in here; fixes go into the core, never copied by hand.

The Credits call `donate.render_box(st, key)`; tools/release_notes_donate.py loads the core file by path.
"""
from __future__ import annotations

from feedlab_core import donate as _core
from feedlab_core.donate import (BOX_CSS, BUTTON_EN, BUTTON_IT, FREE_LEVEL_EN, FREE_LEVEL_IT, METAL,  # noqa: F401
                                 PAYPAL_ME, TIERS, TIERS_EN, TIERS_IT, account, button_label, feed_svg, levels,
                                 tier_label, url)

NAME = "cm-FeedLab"
TEXT_IT, TEXT_EN = _core.text("it", NAME), _core.text("en", NAME)
TITLE_IT, TITLE_EN = _core.title("it", NAME), _core.title("en", NAME)


def buttons_html(lang: str = "it", acc: str | None = None, free: bool = True) -> str:
    return _core.buttons_html(lang, acc, free, name=NAME)


def render_box(st, key: str = "donate_box", lang: str | None = None) -> bool:
    if lang is None:     # cm-FeedLab keeps the language in feedlab.i18n, not in feedlab_core.i18n
        from . import i18n
        lang = i18n.get_lang()
    return _core.render_box(st, key, lang=lang, name=NAME)
