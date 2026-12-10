# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""The project's frequency is locked (Ivan, 2026-12-05): once the feed is chosen, a band or frequency change in the
sidebar is refused, the project keeps its frequency and the sidebar says to start again from 🧭 Procedura guidata.
Without a project the new frequency is taken and the page goes to the procedure.

Used by both interfaces of cm-FeedLab (feedlab/app.py for 23-6 cm, feedlab_x/app.py for 3 cm): same band
selectbox key ("band_sel"), so the lock holds across the switch between them.
"""
from __future__ import annotations

import streamlit as st

OTHER_F = "Altra frequenza…"
# keys that survive the switch between the two interfaces (feedlab_main.py)
KEEP_KEYS = ("_goto_wizard", "_goto_wizard_n", "_goto_tab")


def _S():
    return st.session_state


def label(band, mhz) -> str:
    return f"{mhz:.1f} MHz" if band == OTHER_F and mhz is not None else str(band)


def goto_wizard():
    """Shows 🧭 Procedura guidata in the browser at the next run (wizard_js)."""
    S = _S()
    S["_goto_wizard"] = S.get("_goto_wizard_n", 0) + 1


def goto_tab(index: int):
    """Shows the main tab number `index` in the browser at the next run (wizard_js): the septum feed picked in the
    feed list opens its own tab (Ivan, 6/12/2026)."""
    S = _S()
    S["_goto_wizard"] = S.get("_goto_wizard_n", 0) + 1
    S["_goto_tab"] = int(index)


def chosen() -> bool:
    """A feed is chosen: a normal one (feed_kind) or a septum (sep_choice)."""
    S = _S()
    return bool(S.get("feed_kind") or S.get("sep_choice"))


def changed():
    """on_change of the band selectbox and of the free-frequency field."""
    S = _S()
    lock = S.get("f_lock")
    if lock and chosen():
        band, mhz = S.get("band_sel"), S.get("f_other_mhz")
        if band != lock["band"] or (band == OTHER_F and mhz != lock["mhz"]):
            S["_freq_refused"] = {"band": band, "mhz": mhz}
            S["band_sel"] = lock["band"]
            if lock["mhz"] is not None:
                S["f_other_mhz"] = lock["mhz"]
            return
    S.pop("_freq_refused", None)
    goto_wizard()


def restart():
    """«Ricomincia dalla procedura guidata»: the project is dropped (feed type), the frequency asked for is taken
    and the page goes to 🧭 Procedura guidata."""
    S = _S()
    req = S.pop("_freq_refused", None) or {}
    S["feed_kind"] = None
    S.pop("sep_choice", None)
    S.pop("sep_choice_applied", None)
    S["cands"] = None
    S.pop("f_lock", None)
    S.pop("proj_loaded", None)
    S["band_sel"] = req.get("band")
    if req.get("mhz") is not None:
        S["f_other_mhz"] = req["mhz"]
    goto_wizard()


def drop_feed():
    """«Ricomincia dalla procedura guidata» with the same frequency: the chosen feed (normal or septum) is dropped
    and the page goes to 🧭 Procedura guidata."""
    S = _S()
    S["feed_kind"] = None
    S.pop("sep_choice", None)
    S.pop("sep_choice_applied", None)
    S["cands"] = None
    S.pop("f_lock", None)
    S.pop("proj_loaded", None)
    goto_wizard()


def keep():
    _S().pop("_freq_refused", None)


def sidebar(band, T, busy: bool = False) -> None:
    """In the sidebar, right after the frequency: the refusal notice and its two buttons, then the lock of the
    frequency now in use (only while a feed is chosen). T is the interface's translate-and-format function.
    busy: openEMS is at work (core openems_stop): «Ricomincia» waits until it ends or is stopped."""
    S = _S()
    rq = S.get("_freq_refused")
    if rq:
        st.warning(T("La frequenza del progetto è bloccata: resta {f}. Per passare a {n} riparti dalla Procedura "
                     "guidata (il feed scelto si perde).", f=label(band, S.get("f_other_mhz")),
                     n=label(rq.get("band") or "—", rq.get("mhz"))))
        st.button(T("🧭 Ricomincia dalla procedura guidata"), on_click=restart, width="stretch", disabled=busy)
        st.button(T("Tieni questa frequenza"), on_click=keep, width="stretch")
    if chosen() and band is not None:
        S["f_lock"] = {"band": band, "mhz": S.get("f_other_mhz") if band == OTHER_F else None}
    else:
        S.pop("f_lock", None)


def wizard_js() -> None:
    """Selects the first main tab (🧭 Procedura guidata) in the browser after a frequency change. Streamlit keeps the
    selected tab in the page only, so a tiny script clicks it; the counter makes each request a new component."""
    S = _S()
    n = S.pop("_goto_wizard", None)
    if not n:
        return
    S["_goto_wizard_n"] = n
    idx = int(S.pop("_goto_tab", 0) or 0)
    import streamlit.components.v1 as components
    components.html(r"""<script>
/* %d */
(function () {
  const D = window.parent.document;
  const go = (k) => {
    const t = D.querySelectorAll('[data-testid="stMain"] [role="tab"]')[%d];
    if (t) { if (t.getAttribute('aria-selected') !== 'true') t.click(); }
    else if (k < 40) setTimeout(() => go(k + 1), 100);
  };
  go(0);
})();
</script>""" % (n, idx), height=0)
