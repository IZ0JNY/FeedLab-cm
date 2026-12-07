# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab entry point for the desktop program (feedlab.desktop) and for `streamlit run feedlab_main.py` on your PC.

cm-FeedLab is distributed as a Windows program only: it is not meant to be hosted as a web app, and it refuses to
start on Streamlit Community Cloud.
"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT).startswith("/mount/src/"):            # Streamlit Community Cloud checkout
    import streamlit as st
    st.error("cm-FeedLab non è disponibile come app web: scarica il programma per Windows da "
             "https://github.com/IZ0JNY/FeedLab-cm/releases")
    st.stop()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from feedlab import diagnostics as _diag  # noqa: E402

_diag.setup()                                       # errors go to <config>/FeedLab/logs/feedlab.log
# cm-FeedLab: 23, 13, 9 and 6 cm run FeedLab LSC's interface (feedlab/app.py); 3 cm runs FeedLab 1.1.0 as it is
# (feedlab_x/app.py: WR-90/WR-75, λ/4 plate, mounting, CNC options, costs). Both sidebars have the same band list
# and key, so choosing a band there switches interface; the design of the other one is not kept (a band change
# always redesigns the feed). Program-level state (language, update and beta notices) stays.
import streamlit as st  # noqa: E402

from feedlab.waveguide import X_BAND_LABEL  # noqa: E402

_S = st.session_state
_app = "feedlab_x" if _S.get("band_sel") == X_BAND_LABEL else "feedlab"
if _S.get("_lscx_app") not in (None, _app):
    from feedlab.author_examples import KEEP_KEYS as _AX_KEEP
    _KEEP = {"band_sel", "lang", "update_info", "_feedlab_update_notice", "beta_seen", "beta_info", "_goto_wizard",
             "_goto_wizard_n", *_AX_KEEP}
    for _k in [k for k in list(_S.keys()) if k not in _KEEP and not str(k).startswith(("beta", "upd"))]:
        del _S[_k]
_S["_lscx_app"] = _app
try:
    runpy.run_path(str(ROOT / _app / "app.py"), run_name="__main__")
except Exception:                                   # Streamlit shows it; the log keeps the traceback
    _diag.log_exc("error in the app", level=40)
    raise
