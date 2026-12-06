"""Hover labels and threads of the holes in the plate / feed 3D views (Ivan, 2026-12-03)."""
import numpy as np
import pytest

from feedlab_x import cad, geometry, holes3d, i18n, plate
from test_x_assembly3d import _build, _no_mount  # noqa: F401  (fixture)


@pytest.mark.parametrize("scheme", ["feed_side", "guide_side", "plate_screwed"])
def test_labels_and_threads(scheme):
    plv, g = _build("w2imu", 24.048, "WR-42", scheme)
    for part, (v, f) in (("plate", plate.mesh(plv)), ("feed", cad.mesh(g))):
        h = holes3d.annotate(part, plv, g, "metric")(v, f)
        assert h["hole"].any() or h["threads"], part     # some faces carry a label
        assert not (h["plain"] & h["hole"]).any()
        labels = {t for t in h["text"] if t}
        assert labels and all(" mm" in t and '"' not in t for t in labels)     # metric screws: mm only
        for tv, tf, col, tt in h["threads"]:
            assert len(tv) and len(tf) and "passo" in tt and col.startswith("#")
    st_threads = [t for t in __import__("feedlab_x.assembly3d", fromlist=["x"]).stack(plv, g)["threads"]
                  if t.part in ("plate", "feed")]
    n = sum(len(holes3d.annotate(p, plv, g, "metric")(*m)["threads"])
            for p, m in (("plate", plate.mesh(plv)), ("feed", cad.mesh(g))))
    assert n == len(st_threads)


def test_inch_and_english():
    assert holes3d.length(4.1, "imperial") == '4.1 mm (0.161")'
    assert holes3d.length(3.2, "metric") == "3.2 mm"
    assert holes3d.pitch("M3") == "0.5 mm"
    i18n.set_lang("en")
    try:
        p = holes3d.pitch("4-40 UNC", i18n.tr)
        assert p.startswith("40 threads per inch")
        plv, g = _build("w2imu", 24.048, "WR-42", "plate_screwed")
        v, f = plate.mesh(plv)
        txt = {t for t in holes3d.annotate("plate", plv, g, "imperial", i18n.tr)(v, f)["text"] if t}
        for t in txt:
            assert ' mm (' in t and '")' in t             # UNC screws: mm, inch in brackets
            for w in ("Foro", "passante", "profondità", "lamatura", "filett", "vite "):
                assert w not in t, t
    finally:
        i18n.set_lang("it")
    _ = geometry, np


def test_unc_drill_name(monkeypatch):
    from feedlab_x import flanges
    monkeypatch.setattr(flanges, "clear_drill_in", lambda d, wg=None: ("#43", 0.089, 2.26), raising=False)
    assert holes3d.drill(2.26, "imperial", "WR-90") == '2.26 mm (#43, 0.089")'
    assert holes3d.drill(2.5, "metric", "WR-90") == "2.5 mm"
