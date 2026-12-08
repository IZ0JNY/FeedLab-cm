# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab — design and analysis of dish feeds for the L, S, C and X bands (23/13/9/6/3 cm, free frequency 1.2-10.5 GHz).

Knowledge base: W1GHZ Online Microwave Antenna Book (Paul W1GHZ), OE2IGL design guides (Gerald OE2IGL),
Kildal, Milligan, Baars. See docs/KNOWLEDGE_BASE.md.
"""
from . import waveguide, reflector, patterns, efficiency, horns, cassegrain, noise  # noqa: F401

__version__ = "0.8"

# name shown to the user, and the folder name of settings / documents (cm-FeedLab must live next to FeedLab on the
# same PC: different folders, AppId and shortcuts)
APP_NAME = "cm-FeedLab"
APP_DIR = "cm-FeedLab"
# test editions (Ivan, 2026-12-08: «cm-FeedLab Pro», the version with Palace to try before publishing): the build
# writes feedlab/EDITION; settings and documents stay those of cm-FeedLab
_EDF = __import__("pathlib").Path(__file__).with_name("EDITION")
EDITION = _EDF.read_text(encoding="utf-8").strip() if _EDF.exists() else ""
if EDITION:
    APP_NAME = f"cm-FeedLab {EDITION}"
REPO = "IZ0JNY/FeedLab-cm"

# FeedLab-core, the code shared with mm-FeedLab (package `feedlab_core`): git submodule core/ in the source
# checkout, next to this package in the installed program. cm-FeedLab takes from it the parts that must be the
# same in both programs: new-version notice (also of mm-FeedLab), glossary of the simulation page, openEMS
# explanation and logo. The rest of the engine is still cm-FeedLab's own (feedlab/, feedlab_x/).
import sys as _sys  # noqa: E402
from pathlib import Path as _Path  # noqa: E402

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
