# SPDX-License-Identifier: GPL-3.0-or-later
"""7/16 DIN connector (10/12/2026): offered on 23, 13 and 9 cm with the 4-hole flange of the makers' drawings."""
import pytest

from feedlab import probe, septum


def test_716_offered_only_below_6cm():
    for f in (1.296, 2.32, 3.4):
        assert "7/16" in probe.connectors_for(f)
    for f in (5.76, 10.368):
        assert "7/16" not in probe.connectors_for(f)
    assert probe.default_connector(1.296) == "N"          # the default does not change


def test_716_flange_measures():
    fl = probe.flange_of("7/16")
    assert (fl.flange, fl.spacing, fl.fix_hole, fl.screw) == (32.0, 24.7, 3.6, "M3")
    c = probe.CONNECTORS["7/16"]
    assert (c.pin_diam, c.ptfe_diam) == (7.0, 16.0)       # IEC 61169-4: 7 mm / 16 mm


@pytest.mark.parametrize("kind", ["ok1dfc", "n2uo", "om6aa"])
def test_716_on_septum(kind):
    fd = septum.design(kind, 1.296, connector="7/16")
    assert fd.connector == "7/16"


def test_716_holes_on_feed():
    lau = probe.design(1.296, 165.0, "7/16", wall=2.5)
    h = probe.holes(lau)[0]
    assert h["centre_diam"] == 16.0 and h["flange_side"] == 32.0 and h["screw"] == "M3"
