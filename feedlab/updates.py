# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""New-version notice: it is FeedLab-core's `feedlab_core.updates`, shared with mm-FeedLab.

It checks this program's repository (product.REPO) and also tells when mm-FeedLab has a new release
(Ivan 2026-12-06). `feedlab.updates` is kept as a name for the old imports.
"""
import sys as _sys

from feedlab_core import updates as _updates

_sys.modules[__name__] = _updates
