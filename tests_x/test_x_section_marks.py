"""Every editable dimension of the axisymmetric feeds has its place on the axial section (hover highlight)."""
import pytest

from feedlab_x import geometry, section_marks

KINDS = ["open_circular", "w2imu", "w2imu_oe2igl", "large_w2imu", "skobelev", "pickett_potter", "conical",
         "ve4ma", "chaparral", "axial_corrugated", "iz0jny"]
SKIP = {"rings", "flange_diam", "flange_thickness", "outer_fillet_R", "las", "outer_diam", "length",
        "opening_deg", "eta_guide_pct", "z_head", "delta"}


@pytest.mark.parametrize("kind", KINDS)
def test_marks_cover_the_dimensions(kind):
    g = geometry.build(kind, 10.368, fD=0.7)
    m = section_marks.marks(g)
    want = [k for k, v in g.params.items() if isinstance(v, (int, float)) and k not in SKIP]
    if kind != "axial_corrugated":
        want += ["length"] if "length" in g.params and kind in ("open_circular", "ve4ma", "chaparral") else []
    assert [k for k in want if k not in m] == []
    for segs in m.values():
        for seg in segs:
            assert len(seg) == 4 and all(abs(x) < 1e4 for x in seg)


@pytest.mark.parametrize("kind", KINDS)
def test_base_thickness_mark(kind):
    """«Spessore base del feed»: an axial line through the base, as long as the base is thick (Ivan, 2026-12-04)."""
    g = geometry.build(kind, 24.048, fD=0.7)
    (z0, r0, z1, r1), = section_marks.marks(g)["base_t"]
    assert abs(z1 - z0 - g.params["flange_thickness"]) < 1e-6 and r0 == r1 > g.profile[0][1]


def test_base_auto_from_2_5_mm():
    geometry.MOUNT.clear()
    geometry.MOUNT.update({"wg": "WR-42", "system": "metric", "pol": "V"})
    try:
        assert geometry.build("w2imu_oe2igl", 24.048, fD=0.7).params["flange_thickness"] >= 2.5
        geometry.MOUNT.update({"wg": None})
        assert abs(geometry.build("w2imu_oe2igl", 76.032, fD=0.7).params["flange_thickness"] - 2.5) < 1e-9
    finally:
        geometry.MOUNT.clear()
        geometry.MOUNT.update({"wg": None})
