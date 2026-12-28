# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab, 3 cm (10368 MHz): FeedLab 1.1.0 as it is (Ivan, 2026-12-05: «appena seleziono 10 GHz viene fuori
FeedLab 1.1.0»). Copy of cm-FeedLab's feedlab package at v1.1.0 (d443ca7), imports renamed to feedlab_x; the
program-level modules (folders, log, updates, openEMS install, Credits) are cm-FeedLab's.

cm-FeedLab — design and analysis of microwave dish feeds, 10-134 GHz.

Knowledge base: W1GHZ Online Microwave Antenna Book (Paul W1GHZ), OE2IGL design guides (Gerald OE2IGL),
Kildal, Milligan, Baars. See docs/KNOWLEDGE_BASE.md.
"""
from . import waveguide, reflector, patterns, efficiency, horns, cassegrain, noise  # noqa: F401

from feedlab import APP_DIR, APP_NAME, EDITION, __version__  # noqa: E402,F401  cm-FeedLab's version and folders
FEEDLAB_BASE = "1.1.0"                                # FeedLab release this copy comes from
