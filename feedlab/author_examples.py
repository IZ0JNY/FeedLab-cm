# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab side of two FeedLab-core features shared with mm-FeedLab:

* name and callsign of the user («Progettato da», feedlab_core.author): first-start window, sidebar button;
* «📘 Apri esempio» (feedlab_core.examples): example projects downloaded from the public repository (esempi/).

cm-FeedLab has two interfaces (feedlab/app.py for 23-6 cm, feedlab_x/app.py for 3 cm, chosen by the band in
feedlab_main.py): an example of the other interface is handed over in session state ("_pending_project", kept by
feedlab_main.py across the switch) and opened by that interface at its next run, before its widgets are drawn.
"""
from __future__ import annotations

from feedlab_core import author, examples  # noqa: F401  (re-exported for the apps)

PENDING = "_pending_project"
KEEP_KEYS = (PENDING, "_pending_msg", "_author_asked", "_ex_opened")


def is_x(f_ghz: float) -> bool:
    """3 cm (10 GHz): the feedlab_x interface (FeedLab 1.1.0)."""
    from feedlab.waveguide import BAND_LABELS, X_BAND_LABEL
    return abs(float(f_ghz) - BAND_LABELS[X_BAND_LABEL]) < 0.2


def band_label(f_ghz: float):
    """(band selectbox label, free frequency in MHz or None) for a frequency."""
    from feedlab.waveguide import BAND_LABELS, OTHER_FREQ
    lab = next((k for k, v in BAND_LABELS.items() if abs(v - float(f_ghz)) < 1e-6), None)
    return (lab, None) if lab else (OTHER_FREQ, round(float(f_ghz) * 1000.0, 3))


def opener(S, apply_project, load, x_interface: bool):
    """on_open callback for feedlab_core.examples.sidebar: opens the example here, or hands it to the other
    interface (it switches at the next run)."""
    def _open(e, data: bytes):
        p = load(data)
        f = float(p["inputs"]["f_ghz"])
        if is_x(f) == x_interface:
            apply_project(p)
            return
        S[PENDING] = data
        lab, mhz = band_label(f)
        S["band_sel"] = lab
        if mhz is not None:
            S["f_other_mhz"] = mhz
        for k in ("feed_kind", "f_lock", "_freq_refused"):         # the frequency lock does not hold the example back
            S.pop(k, None)
    return _open


def apply_pending(S, apply_project, load) -> None:
    """Top of each interface, before its widgets: open the example handed over by the other interface."""
    data = S.pop(PENDING, None)
    if data is None:
        return
    try:
        apply_project(load(data))
    except Exception as e:  # noqa: BLE001  shown in the sidebar
        S["_pending_msg"] = str(e)
        S.pop("_ex_opened", None)


def sidebar(st, S, lang: str, on_open) -> None:
    """The two sidebar entries, side by side with the other settings."""
    examples.sidebar(st, lang, on_open)
    msg = S.pop("_pending_msg", None)
    if msg:
        st.error(msg)
