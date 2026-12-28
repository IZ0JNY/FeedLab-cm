# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab — design and analysis of dish feeds for the L, S, C and X bands (23/13/9/6/3 cm, free frequency 1.2-10.5 GHz).

Knowledge base: W1GHZ Online Microwave Antenna Book (Paul W1GHZ), OE2IGL design guides (Gerald OE2IGL),
Kildal, Milligan, Baars. See docs/KNOWLEDGE_BASE.md.
"""
from . import waveguide, reflector, patterns, efficiency, horns, cassegrain, noise  # noqa: F401

__version__ = "1.0"

# name shown to the user, and the folder name of settings / documents (cm-FeedLab must live next to FeedLab on the
# same PC: different folders, AppId and shortcuts)
# «cm-FeedLab PRO» (windows/build.ps1 -Edition PRO writes feedlab/EDITION, "PRO <version>"): also Palace (FEM in
# frequency) and the simulations on Linux servers, both from FeedLab-core, with its own folders next to cm-FeedLab.
# FEEDLAB_EDITION=PRO does the same from the source checkout (tests).
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402
from pathlib import Path as _Path  # noqa: E402

_EDF = _Path(__file__).with_name("EDITION")
_EDL = (_EDF.read_text(encoding="utf-8") if _EDF.exists() else _os.environ.get("FEEDLAB_EDITION", "")).split()
EDITION = _EDL[0] if _EDL else ""
if len(_EDL) > 1:
    __version__ = _EDL[1]
NAME = "cm-FeedLab"
APP_NAME = f"{NAME} {EDITION}" if EDITION else NAME
APP_DIR = APP_NAME
REPO = "IZ0JNY/FeedLab-cm"

# FeedLab-core, the code shared with mm-FeedLab (package `feedlab_core`): git submodule core/ in the source
# checkout, next to this package in the installed program. cm-FeedLab takes from it the parts that must be the
# same in both programs: new-version notice (also of mm-FeedLab), glossary of the simulation page, openEMS
# explanation and logo. The rest of the engine is still cm-FeedLab's own (feedlab/, feedlab_x/).
try:                                          # installed program: feedlab_core next to feedlab
    import feedlab_core as _core
except ImportError:                           # source checkout: the core/ submodule
    _sub = _Path(__file__).resolve().parent.parent / "core"
    if not (_sub / "feedlab_core" / "__init__.py").exists():
        raise ImportError("FeedLab-core missing: run  git submodule update --init  in the cm-FeedLab folder")
    _sys.path.append(str(_sub))
    import feedlab_core as _core

_core.product.configure(name=APP_NAME, version=__version__, dirname=APP_DIR, repo=REPO,
                        f_min_ghz=1.2, f_max_ghz=10.5,
                        manuals={"it": "cm-FeedLab_Manuale_IT.pdf", "en": "FeedLab_User_Manual_EN.pdf"})
if EDITION:
    from . import pro as _pro  # noqa: E402
    _pro.configure()
