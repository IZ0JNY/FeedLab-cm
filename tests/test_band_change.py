"""Quick band changes (23 → 6 → 13 cm): the feed, its coaxial input and the sidebar notice follow the band shown, never
an earlier one (FeedLab: "frequency below the cutoff" after two quick band changes, Ivan 2026-12-03)."""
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
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "feedlab_main.py"), default_timeout=900)
    at.run()
    _start(at, band="1296", feed="ve4ma")
    at.session_state["wall"] = 2.5                    # a user edit at 23 cm: the band notice must appear
    at.run()
    # the project's frequency is locked (Ivan 5/12/2026): quick changes are refused, the notice names the last one
    _band(at, "5760")
    _band(at, "2320")
    msgs = _texts(at)
    assert not any("cutoff" in m for m in msgs), msgs
    assert at.session_state["f_ghz"] == pytest.approx(1.296) and at.session_state["feed_kind"] == "ve4ma"
    lock = [w.value for w in at.warning if "bloccata" in w.value]
    assert lock and "2320" in lock[0] and "5760" not in lock[0], lock
    next(b for b in at.button if b.label.startswith("🧭 Ricomincia")).click().run()
    assert not at.exception
    assert at.session_state["f_ghz"] == pytest.approx(2.32) and at.session_state["feed_kind"] is None
    assert not any("bloccata" in w.value for w in at.warning)
    assert not any("cutoff" in m for m in _texts(at))


def test_cutoff_message_names_guide():
    with pytest.raises(plate.CutoffError) as e:
        plate.design_plate(24.048, "WR-42", 2.5)
    t = e.value.text()
    assert "Ø2.50 mm (0.098\")" in t and "70.27 GHz" in t and "7.31 mm" in t
    assert e.value.text(imperial=True).count('0.098" (2.50 mm)') == 1
    with pytest.raises(plate.CutoffError) as e:
        plate.design_plate(10.368, "WR-42", 20.0)
    assert "WR-42" in str(e.value) and "14.05 GHz" in str(e.value)
