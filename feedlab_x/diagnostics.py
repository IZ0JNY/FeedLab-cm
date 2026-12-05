# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""FeedLab LSCX, 3 cm: the program-level module of FeedLab LSCX (same folders, log, updates, openEMS install,
Credits), not FeedLab's."""
import sys as _sys

from feedlab import diagnostics as _m

_sys.modules[__name__] = _m
