"""Quick band changes (23 → 6 → 13 cm): the program starts again from the guided procedure, and the feed then chosen
follows the band shown, never an earlier one (FeedLab: "frequency below the cutoff" after two quick band changes,
Ivan 2026-12-03)."""
from pathlib import Path

import pytest

from test_app_smoke import _errors, _start, isolated  # noqa: F401  (fixture)

from feedlab import plate


def _band(at, band):
    b = next(s for s in at.selectbox if s.label == "Banda")
    b.select(next(o for o in b.options if o.startswith(band))).run()
    assert not at.exception, _errors(at)


def _texts(at):
    return [e.value for e in at.error] + [w.value for w in at.warning]


def test_quick_band_changes(isolated):  # noqa: F811
    """A band change starts again from the guided procedure (Ivan, 2026-12-05): the feed and the candidates of the
    old band are dropped, the sidebar says so until a feed is chosen; the feed then chosen follows the band shown."""
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "feedlab_main.py"), default_timeout=900)
    at.run()
    _start(at, band="1296", feed="ve4ma")
    at.session_state["wall"] = 2.5                    # a user edit at 23 cm
    at.session_state["cands"] = ["old"]               # candidates found for 23 cm
    at.run()
    assert "wizard_restart" not in at.session_state   # choosing the first band is not a change
    _band(at, "5760")
    tok = at.session_state["wizard_restart"]
    _band(at, "2320")
    assert at.session_state["feed_kind"] is None and at.session_state["cands"] is None
    assert at.session_state["wizard_restart"] != tok  # every change sends the page back to the guided procedure
    w = [w.value for w in at.warning if "Banda cambiata" in w.value]
    assert len(w) == 1 and "a 2.32 GHz" in w[0] and "Procedura guidata" in w[0], w
    next(s for s in at.selectbox if s.label == "Tipo di feed").select("ve4ma").run()
    assert not at.exception, _errors(at)
    msgs = _texts(at)
    assert not any("cutoff" in m for m in msgs), msgs
    assert not any("Banda cambiata" in w.value for w in at.warning)   # a feed is chosen: no notice
    assert at.session_state["feed_kind"] == "ve4ma"


def test_switch_to_3cm_restarts_wizard(isolated):  # noqa: F811
    """23 cm → 3 cm changes interface (FeedLab 1.1.0 for the 3 cm): it also starts from its guided procedure."""
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    from feedlab.waveguide import X_BAND_LABEL
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "feedlab_main.py"), default_timeout=900)
    at.run()
    _start(at, band="1296", feed="ve4ma")
    next(s for s in at.selectbox if s.label == "Banda").select(X_BAND_LABEL).run()
    assert not at.exception, _errors(at)
    assert at.session_state["wizard_restart"] and not at.session_state["feed_kind"]
    w = [w.value for w in at.warning if "Banda cambiata" in w.value]
    assert len(w) == 1 and "da 1.296 a 10.368 GHz" in w[0] and "Procedura guidata" in w[0], w


def test_cutoff_message_names_guide():
    with pytest.raises(plate.CutoffError) as e:
        plate.design_plate(24.048, "WR-42", 2.5)
    t = e.value.text()
    assert "Ø2.50 mm (0.098\")" in t and "70.27 GHz" in t and "7.31 mm" in t
    assert e.value.text(imperial=True).count('0.098" (2.50 mm)') == 1
    with pytest.raises(plate.CutoffError) as e:
        plate.design_plate(10.368, "WR-42", 20.0)
    assert "WR-42" in str(e.value) and "14.05 GHz" in str(e.value)
