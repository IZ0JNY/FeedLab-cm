"""The sidebar shows the ham band by name (5760 MHz -> "6 cm") and the exact λ with two decimals ("5,20 cm"),
never the λ rounded to the unit ("5 cm", Ivan 2026-12-10); a free frequency shows only its λ."""
from pathlib import Path

import pytest

from test_app_smoke import _errors, isolated  # noqa: F401  (fixture)


def _lam(at):
    return [(m.label, m.value) for m in at.sidebar.metric if m.label in ("Banda", "λ esatta")]


@pytest.mark.parametrize("band, name, lam", [("1296", "23 cm", "23,13 cm"), ("2320", "13 cm", "12,92 cm"),
                                             ("2304", "13 cm", "13,01 cm"), ("3400", "9 cm", "8,82 cm"),
                                             ("5760", "6 cm", "5,20 cm"), ("10368", "3 cm", "2,89 cm")])
def test_sidebar_lambda_band_name(isolated, band, name, lam):  # noqa: F811
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "feedlab_main.py"), default_timeout=900)
    at.run()
    b = next(s for s in at.selectbox if s.label == "Banda")
    b.select(next(o for o in b.options if o.startswith(band))).run()
    assert not at.exception, _errors(at)
    assert _lam(at) == [("Banda", name), ("λ esatta", lam)]


def test_sidebar_lambda_free_frequency(isolated):  # noqa: F811
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "feedlab_main.py"), default_timeout=900)
    at.run()
    b = next(s for s in at.selectbox if s.label == "Banda")
    b.select("Altra frequenza…").run()
    next(n for n in at.number_input if n.key == "f_other_mhz").set_value(8400.0).run()
    assert not at.exception, _errors(at)
    assert _lam(at) == [("λ esatta", "3,57 cm")]
