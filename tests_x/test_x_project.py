"""Project file (.json) and project outputs (PDF, CSV, ZIP)."""
import io
import json
import zipfile

import pytest

from feedlab_x import dishes, geometry, project, report, wizard


@pytest.fixture
def proj_state(tmp_path, monkeypatch):
    monkeypatch.setenv("FEEDLAB_CONFIG", str(tmp_path / "cfg"))
    monkeypatch.setenv("FEEDLAB_HOME", str(tmp_path / "home"))
    dish = wizard.dish_from_catalog(next(d for d in dishes.CATALOG if "243" in d.model))
    S = {"f_ghz": 24.048, "dish": dish, "feed_kind": "iz0jny", "material": "Ottone CuZn39Pb3", "overrides": {},
         "wr_wg": "WR-42", "plate_rf": ("V", 9.48, 0.0, True), "fd_design": None}
    geo = geometry.build("iz0jny", 24.048, fD=dish.fD)
    return S, geo, project.build(S, geo, dish.fD)


def test_project_has_inputs_and_results(proj_state):
    S, geo, p = proj_state
    assert p["format"] == project.FORMAT and p["inputs"]["feed_kind"] == "iz0jny"
    r = p["results"]
    assert 50 < r["gain_dbi"] < 60 and 0.5 < r["eta"] < 0.9 and r["edge_taper_db"] > 8
    assert len(p["s11_sweep"]["f_ghz"]) == 21 and p["plate"]["wg"] == "WR-42"
    js = project.to_json(p)
    assert project.load(js)["results"]["gain_dbi"] == r["gain_dbi"]
    with pytest.raises(ValueError):
        project.load(json.dumps({"format": "altro"}))


def test_project_apply_restores_the_design(proj_state):
    S, geo, p = proj_state
    T = {}
    project.apply(T, project.load(project.to_json(p)))
    assert T["dish"].D_mm == S["dish"].D_mm and T["feed_kind"] == "iz0jny" and T["material"] == S["material"]
    assert T["overrides"] == {"iz0jny": {}}


@pytest.mark.parametrize("kind", ["conical", "rect_horn", "diagonal_horn"])
def test_project_with_retired_horn_is_refused_clearly(proj_state, kind):
    """A project saved with a horn no longer in the feed list: clear message, open design left untouched."""
    from feedlab_x import i18n
    S, geo, p = proj_state
    old = json.loads(project.to_json(p))
    old["inputs"]["feed_kind"] = kind
    T = {"feed_kind": "iz0jny", "f_ghz": 24.048}
    with pytest.raises(project.RetiredFeedError) as e:
        project.apply(T, project.load(json.dumps(old)))
    assert T == {"feed_kind": "iz0jny", "f_ghz": 24.048}
    assert "non è più nella lista" in e.value.message("it")
    en = e.value.message("en")
    assert "no longer in the cm-FeedLab feed list" in en and i18n.tr(geometry.RETIRED_FEED_TYPES[kind], "en") in en


def test_all_outputs_are_valid_pdfs(proj_state, tmp_path):
    from pypdf import PdfReader
    S, geo, p = proj_state
    docs = {"sims": report.sims_pdf(p), "dish": report.dish_pdf(p), "data": report.data_pdf(p),
            "openems": report.openems_pdf(p), "assembly": report.assembly_pdf(p, S),
            "feed": report.feed_pdf(p, geo, tmp_path), "plate": report.plate_pdf(S, p, tmp_path),
            "full": report.full_pdf(p, S, geo, tmp_path)}
    pages = {k: len(PdfReader(io.BytesIO(v)).pages) for k, v in docs.items()}
    assert all(n >= 1 for n in pages.values())
    assert pages["full"] >= pages["sims"] + pages["dish"] + pages["plate"] + pages["data"]
    csv = report.data_csv(p)
    assert "D_aperture" in csv and "gain_dbi" in csv
    stp, stl = report.plate_step(S, p, tmp_path), report.plate_stl(S, p, tmp_path)
    assert stp.startswith(b"ISO-10303-21") and len(stl) > 1000
    z = zipfile.ZipFile(io.BytesIO(report.zip_all({"a.pdf": docs["sims"], "b.json": project.to_json(p)})))
    assert sorted(z.namelist()) == ["a.pdf", "b.json"]


def test_autosave_keeps_the_open_design(proj_state):
    S, geo, p = proj_state
    project.save_auto(p)
    assert project.load_auto()["inputs"]["feed_kind"] == "iz0jny"


def test_project_apply_starts_from_a_clean_session(proj_state):
    """Opening a project after another one: nothing of the previous design survives (inputs missing or empty in
    the new file, dimension fields, mounting/plate/laboratory widgets, cached drawings)."""
    S, geo, p = proj_state
    T = {"wall": 1.5, "base_t": 5.0, "outer_fillet": 2.0, "fd_design": 0.33, "mount_cfg": {"wg": "WR-90", "pins": False},
         "mount_ui": {"scheme": "feed_side", "system": "imperial"}, "lab_scenario": {"elev_deg": 5.0},
         "overrides": {"skobelev": {"Dap": 40.0}}, "in_iz0jny_Lp": 3.0, "wall_in": 1.5, "base_t_in": 5.0,
         "adv_bdia_feed_side_WR-90_imperial": 3.2, "lab_iz0jny_Dap": 21.0, "plate_w_pol": "Orizzontale",
         "dish_maker": "Channel Master", "dish_model_Channel Master": "x", "pdf": b"old", "lang": "it"}
    project.apply(T, project.load(project.to_json(p)))
    assert T["wall"] is None and "base_t" not in T and "outer_fillet" not in T and "fd_design" not in T
    assert "mount_cfg" not in T and "mount_ui" not in T and "lab_scenario" not in T
    assert T["overrides"] == {"iz0jny": {}} and T["plate_rf"] == ("V", 9.48, 0.0, True)
    assert T["plate_w_pol"] == "Verticale" and T["plate_w_dcirc"] == 9.48
    for k in ("in_iz0jny_Lp", "wall_in", "base_t_in", "adv_bdia_feed_side_WR-90_imperial", "lab_iz0jny_Dap",
              "dish_maker", "dish_model_Channel Master", "pdf"):
        assert k not in T, k
    assert T["lang"] == "it"                                   # app settings are kept


def test_project_apply_puts_mounting_back_in_its_widgets(proj_state):
    S, geo, p = proj_state
    p = project.load(project.to_json(p))
    p["inputs"]["mount_ui"] = {"scheme": "feed_side", "system": "metric", "hole_dia": 2.7, "cbore": True, "pins": False,
                               "plate_t": 3.0}
    p["inputs"]["lab_scenario"] = {"elev_deg": 12.0, "nf_db": 0.6, "line_loss_db": 0.2, "rms_mm": 0.3, "zenith_db": 0.2}
    T = {}
    project.apply(T, p)
    k_ = "feed_side_WR-42_metric"
    assert T["mount_sys"] == "metric" and T[f"adv_bdia_{k_}"] == 2.7 and T[f"adv_cb_{k_}"] is True
    assert T[f"adv_pins_{k_}"] is False and T["adv_pt_WR-42"] == 3.0
    assert T["lab_sc_elev"] == 12 and T["lab_sc_nf"] == 0.6
