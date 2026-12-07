"""«Progettato da» (name and callsign, FeedLab-core author) in drawings, DXF and project files, and the examples of
«📘 Apri esempio» (esempi/ of the public repository)."""
import json
from pathlib import Path

import pytest

import feedlab  # noqa: F401  (FeedLab-core on the path)
from feedlab_core import author, examples

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "esempi"


@pytest.fixture
def mario(tmp_path, monkeypatch):
    monkeypatch.setenv("FEEDLAB_CONFIG", str(tmp_path))
    author.save("Mario Rossi", "iz0abc")
    return "Mario Rossi IZ0ABC"


def _pdf_text(data: bytes) -> str:
    import io

    from pypdf import PdfReader
    return "".join(p.extract_text() for p in PdfReader(io.BytesIO(data)).pages)


def test_feed_drawing_title_block(mario, tmp_path):
    from feedlab import drawing, geometry
    geo = geometry.build("w2imu", 2.32, fD=0.45)
    drawing.drawing_pdf(geo, tmp_path / "d.pdf")
    t = _pdf_text((tmp_path / "d.pdf").read_bytes())
    assert "Progettato da" in t and mario in t


def test_feed_drawing_english(mario, tmp_path):
    from feedlab import drawing, geometry, i18n
    i18n.set_lang("en")
    try:
        drawing.drawing_pdf(geometry.build("ve4ma", 1.296, fD=0.4), tmp_path / "d.pdf")
    finally:
        i18n.set_lang("it")
    t = _pdf_text((tmp_path / "d.pdf").read_bytes())
    assert "Designed by" in t and mario in t


def test_x_band_drawing(mario, tmp_path):
    from feedlab_x import drawing, geometry
    drawing.drawing_pdf(geometry.build("ve4ma", 10.368, fD=0.4), tmp_path / "x.pdf")
    assert mario in _pdf_text((tmp_path / "x.pdf").read_bytes())


def test_septum_and_blanks_dxf(mario):
    from feedlab import costing, geometry, septum, septum_cad
    feed = septum.design("ok1dfc", 1.296)
    for fn in (septum_cad.septum_dxf, septum_cad.back_plate_dxf, septum_cad.development_dxf):
        assert "Progettato da: Mario Rossi IZ0ABC" in fn(feed)
    assert mario in _pdf_text(septum_cad.drawing_pdf(feed))
    assert b"Progettato da: Mario Rossi IZ0ABC" in costing.blanks_dxf(geometry.build("w2imu", 2.32, fD=0.45))


def test_mesh_dish_dxf_and_pdf(mario):
    from feedlab import dish_build
    d = dish_build.RibDish()
    for fn in (dish_build.rib_dxf, dish_build.gore_dxf, dish_build.hub_dxf, dish_build.cutting_dxf):
        assert "Progettato da: Mario Rossi IZ0ABC" in fn(d), fn.__name__
    assert mario in _pdf_text(dish_build.drawing_pdf(d))


def test_nothing_when_not_set(tmp_path, monkeypatch):
    monkeypatch.setenv("FEEDLAB_CONFIG", str(tmp_path))
    from feedlab import costing, geometry
    assert b"Progettato da" not in costing.blanks_dxf(geometry.build("w2imu", 2.32, fD=0.45))


def test_project_file_carries_designer(mario):
    p = json.loads((EX / "23cm_1296MHz_kb2sa_3m_fD0.40.feedlab.json").read_text(encoding="utf-8"))
    from feedlab import geometry, project, wizard
    S = {"f_ghz": 1.296, "dish": wizard.dish_from_prime(3000, 0.4), "feed_kind": "kb2sa",
         "material": "Alluminio 6082/6061 T6", "overrides": {}}
    out = project.build(S, geometry.build("kb2sa", 1.296, fD=0.4), 0.4, with_sweep=False)
    assert out["designer"] == {"name": "Mario Rossi", "callsign": "IZ0ABC"}
    assert author.project_designer(p) == "Ivan IZ0JNY"


def test_examples_one_per_band():
    idx = json.loads((EX / "index.json").read_text(encoding="utf-8"))["examples"]
    assert sorted(e["f_mhz"] for e in idx) == [1296, 2320, 3400, 5760, 10368]
    for e in idx:
        p = json.loads((EX / e["file"]).read_text(encoding="utf-8"))
        assert p["format"] == "FeedLab project"
        assert abs(p["inputs"]["f_ghz"] * 1000 - e["f_mhz"]) < 1e-6
        assert p["designer"] == {"name": "Ivan", "callsign": "IZ0JNY"} and e["callsign"] == "IZ0JNY"
        assert e["title"]["it"] and e["title"]["en"] and e["description"]["it"] and e["description"]["en"]


def test_examples_from_raw_github(monkeypatch):
    """The app reads the same files from raw.githubusercontent.com (fetch replaced by the local folder)."""
    import feedlab_core.product as product
    monkeypatch.setattr(product, "REPO", "IZ0JNY/FeedLab-cm")
    pre = "https://raw.githubusercontent.com/IZ0JNY/FeedLab-cm/main/esempi/"

    def fetch(url, timeout):
        assert url.startswith(pre)
        return (EX / url[len(pre):]).read_bytes()
    ex = examples.list_examples(fetch=fetch)
    assert [e["band"] for e in ex] == ["23 cm", "13 cm", "9 cm", "6 cm", "3 cm"]
    from feedlab import project
    for e in ex:
        assert project.load(examples.download(e, fetch=fetch))["designer"]["callsign"] == "IZ0JNY"


def test_handover_to_the_3cm_interface():
    from feedlab import author_examples as ax
    from feedlab.waveguide import X_BAND_LABEL
    S, opened = {}, []
    data = (EX / "3cm_10368MHz_ve4ma_1.2m_fD0.40.feedlab.json").read_bytes()
    ax.opener(S, opened.append, json.loads, x_interface=False)({}, data)
    assert opened == [] and S["band_sel"] == X_BAND_LABEL and S[ax.PENDING] == data
    ax.apply_pending(S, opened.append, json.loads)
    assert len(opened) == 1 and ax.PENDING not in S
    S2 = {}
    ax.opener(S2, opened.append, json.loads, x_interface=False)({}, (EX / "6cm_5760MHz_w2imu_1.8m_fD0.55.feedlab.json").read_bytes())
    assert len(opened) == 2 and ax.PENDING not in S2


def test_texts_in_both_languages():
    for mod in (author, examples):
        for k, v in mod.TEXTS.items():
            assert v["it"] and v["en"], (mod.__name__, k)
