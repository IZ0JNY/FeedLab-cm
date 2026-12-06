"""cm-FeedLab's glossary groups (septum, mesh dish) added after the common ones of FeedLab-core."""
import re

from feedlab import glossary_cm
from feedlab_core import glossary

ITALIAN = re.compile(r"\b(il|della|delle|che|sono|questo|questa|perché|più|guida|potenza|anche|non è|rete|costola)\b", re.I)


def _texts():
    for _, title, intro, items in glossary_cm.GROUPS:
        yield title
        yield intro
        for term, body, fig in items:
            assert fig is None
            yield term
            yield body


def test_both_languages_and_clean_english():
    for t in _texts():
        assert set(t) == {"it", "en"} and t["it"].strip() and t["en"].strip()
        assert not ITALIAN.search(t["en"]), t["en"][:120]
        assert not re.search(r"\d,\d", t["en"]), t["en"][:120]


def test_septum_and_mesh_dish_terms():
    it = " ".join(glossary.terms("it", extra=glossary_cm.GROUPS)).lower()
    for word in ("septum", "rhcp", "isolamento", "rapporto assiale", "sonda", "choke", "sella",
                 "costole", "mozzo", "anelli", "puntoni", "spicchio", "sormonto", "dima", "freccia", "fuoco della rete"):
        assert word in it, word
    md = glossary.markdown("en", extra=glossary_cm.GROUPS)
    assert "### Septum feed" in md and "### Mesh dish" in md and "**Template (jig)**" in md


def test_app_passes_the_groups():
    from pathlib import Path
    src = (Path(__file__).resolve().parent.parent / "feedlab" / "app.py").read_text(encoding="utf-8")
    assert src.count("extra=_glossary_cm.GROUPS") == 2
