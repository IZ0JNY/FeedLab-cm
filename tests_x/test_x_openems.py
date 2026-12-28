"""openEMS integration: script generation, background jobs and deep analysis, with a fake openEMS
(tests/fake_openems) so that the whole chain runs without the real FDTD solver."""
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest

from feedlab_x import deep_analysis, geometry, openems_local, openems_sim

ROOT = Path(__file__).resolve().parent.parent
FAKE = Path(__file__).resolve().parent / "fake_openems"


@pytest.fixture
def fake_env(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(FAKE), str(ROOT)]))
    monkeypatch.setenv("FEEDLAB_CONFIG", str(tmp_path / "cfg"))
    monkeypatch.setenv("FEEDLAB_HOME", str(tmp_path / "home"))
    monkeypatch.delenv("OPENEMS_INSTALL_PATH", raising=False)
    return tmp_path


def _run_script(script, env_extra=None):
    env = os.environ.copy()
    env.update(env_extra or {})
    r = subprocess.run([sys.executable, "-u", str(script)], cwd=script.parent, capture_output=True, text=True, env=env,
                       timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    return r


@pytest.mark.parametrize("kind", ["pickett_potter", "w2imu", "ve4ma", "chaparral", "conical", "open_circular"])
def test_script_generates_and_compiles(tmp_path, kind):
    geo = geometry.build(kind, 47.088, fD=0.7)
    p = openems_sim.make_deep_script(geo, tmp_path, openems_sim.DeepConfig(cells_per_lambda=15))
    src = p.read_text()
    compile(src, str(p), "exec")
    cfg = json.loads((tmp_path / "feed.json").read_text())
    assert cfg["geometry"]["kind"] == kind and len(cfg["geometry"]["polys"]) >= 1
    assert cfg["config"]["ff_freqs"][1] == pytest.approx(47.088)


def test_rect_horn_refused(tmp_path):
    g = geometry.build_rect(10.368, 0.6, "WR-90")
    with pytest.raises(ValueError):
        openems_sim.make_deep_script(g, tmp_path)


def test_full_chain_with_fake_openems(fake_env):
    geo = geometry.build("pickett_potter", 47.088, fD=0.7)
    out = fake_env / "run"
    p = openems_sim.make_deep_script(geo, out, openems_sim.DeepConfig(cells_per_lambda=15, sphere_step=5))
    _run_script(p, {"FAKE_PC_MM": "2.5"})
    st = json.loads((out / "status.json").read_text())
    assert st["stage"] == "done"
    # v1 API still works
    old = openems_sim.load_results(out / "results.json")
    assert len(old["s11"]) == 201 and old["pattern"].theta_deg[-1] == 180
    r = deep_analysis.load(out)
    assert len(r.ff) == 3 and r.sphere is not None
    dish = deep_analysis.DishSpec("offset", 600, 0.7)
    a = deep_analysis.analyze(r, dish)
    # injected phase centre recovered (amplitude-only pattern + 2.5 mm shift)
    assert a["f0_detail"]["phase_center"]["d_mm"] == pytest.approx(2.5, abs=0.15)
    # BOR1 directivity == full-sphere directivity for a BOR1 field
    f0 = [x for x in a["per_freq"] if abs(x["f_ghz"] - 47.088) < 1e-6][0]
    assert a["sphere"]["D_dbi"] == pytest.approx(f0["D_bor_dbi"], abs=0.1)
    assert a["sphere"]["bor_dev_db"] < 0.05
    assert a["sphere"]["rad_eff"] == pytest.approx(0.98, abs=0.05)
    assert -40 < a["s11"]["s11_f0_db"] < -25
    assert 0.5 < a["f0_detail"]["eta_total"] < 0.9
    # exports
    html = deep_analysis.html_report(r, a, dish, fake_env / "rep.html")
    assert "deep analysis" in html.read_text()
    assert len(deep_analysis.export_csv(r, fake_env / "csv")) == 4
    assert len(deep_analysis.export_dat(r, fake_env / "dat")) == 6


def test_background_queue_and_progress(fake_env):
    geo = geometry.build("w2imu", 10.368, fD=0.6)
    jobs = [openems_local.create_job(geo, openems_sim.DeepConfig(cells_per_lambda=c, sphere=False), label=f"c{c}",
                                     study="conv") for c in (15, 20)]
    os.environ["FAKE_RUN_SECONDS"] = "1.5"
    try:
        openems_local.start_batch(jobs, sys.executable)
        seen_running = False
        t0 = time.time()
        while time.time() - t0 < 60:
            states = [openems_local.job_state(j) for j in jobs]
            if any(s["state"] == "running" and s["progress"] > 0 for s in states):
                seen_running = True
            if all(s["state"] == "done" for s in states):
                break
            time.sleep(0.2)
    finally:
        os.environ.pop("FAKE_RUN_SECONDS", None)
    assert all(s["state"] == "done" for s in states), [s["log_tail"][-500:] for s in states]
    assert seen_running
    assert len(openems_local.list_jobs()) == 2
    rows = deep_analysis.compare([(s["label"], deep_analysis.load(s["dir"])) for s in states],
                                 deep_analysis.DishSpec("prime", 900, 0.6, block_diam_mm=60))
    conv = deep_analysis.convergence(rows)
    assert conv["ok"] is True and len(conv["rows"]) == 2


def test_detection_and_bindings_check(fake_env, tmp_path):
    root = tmp_path / "oems" / "openEMS"
    (root / "python").mkdir(parents=True)
    (root / openems_local.EXE).write_text("")
    (root / "python" / "openEMS-0.37.0-cp313-cp313-win_amd64.whl").write_text("")
    (root / "python" / "CSXCAD-0.7.0-cp313-cp313-win_amd64.whl").write_text("")
    inst = openems_local.find_install(tmp_path / "oems")
    assert inst.found and inst.root == str(root) and inst.wheel_tags() == ["cp313"]
    assert len(openems_local.matching_wheels(inst, "cp313")) == 2
    c = openems_local.check_bindings(sys.executable, inst)
    assert c["ok"], c          # fake bindings on PYTHONPATH


def test_mesh_estimate_scales():
    geo = geometry.build("pickett_potter", 24.048, fD=0.7)
    a = openems_sim.mesh_estimate(geo, openems_sim.DeepConfig(cells_per_lambda=15, air_cells_per_lambda=0))
    b = openems_sim.mesh_estimate(geo, openems_sim.DeepConfig(cells_per_lambda=30, air_cells_per_lambda=0))
    assert 3.5 < b["cells"] / a["cells"] < 10 and b["time_min"] > a["time_min"]
    # graded air mesh and the half model cut the cells of a 100 c/λ run
    u = openems_sim.mesh_estimate(geo, openems_sim.DeepConfig(cells_per_lambda=100, air_cells_per_lambda=0))
    g = openems_sim.mesh_estimate(geo, openems_sim.DeepConfig(cells_per_lambda=100))
    h = openems_sim.mesh_estimate(geo, openems_sim.DeepConfig(cells_per_lambda=100, symmetry=2))
    assert g["cells"] < u["cells"] and abs(h["cells"] * 2 - g["cells"]) < 0.01 * g["cells"]


def test_deep_script_symmetry_and_grading(tmp_path):
    geo = geometry.build("w2imu_oe2igl", 10.368, fD=0.6)
    for sym in (1, 2, 4):
        s = openems_sim.make_deep_script(geo, tmp_path / str(sym), openems_sim.DeepConfig(symmetry=sym, grading=1.3),
                                         name="sim.py").read_text()
        compile(s, "sim.py", "exec")


def test_pick_windows_asset():
    rel = {"assets": [{"name": "openEMS_v0.37.0_src.zip"}, {"name": "openEMS_v0.37.0_win64_msvc.zip"},
                      {"name": "checksums.txt"}]}
    assert openems_local.pick_windows_asset(rel)["name"] == "openEMS_v0.37.0_win64_msvc.zip"


def test_extract_finds_root(tmp_path):
    import zipfile
    z = tmp_path / "o.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("openEMS/" + openems_local.EXE, "")
        zf.writestr("openEMS/python/openEMS-0.37.0-cp313-cp313-win_amd64.whl", "")
    root = openems_local.extract(z, tmp_path / "dest")
    assert root == (tmp_path / "dest" / "openEMS")


def test_guided_install_from_zip(fake_env, tmp_path):
    import zipfile
    z = tmp_path / "openEMS_win64.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("openEMS/" + openems_local.EXE, "")
        zf.writestr("openEMS/README.txt", "openEMS v0.37.0 Windows build")
    st = openems_local.guided_install(tmp_path / "target", zip_path=z, python=sys.executable,
                                      status_path=tmp_path / "st.json", run_test=True)
    assert st["state"] == "done", st
    assert openems_local.load_settings()["openems_root"].endswith("openEMS")
    s = openems_local.read_status(tmp_path / "st.json")
    assert s["steps_done"] == openems_local.INSTALL_STEPS


def test_far_field_not_rounded_to_zero():
    """openEMS far fields are ~1e-11 V/m: the script must keep significant digits (0.4.10 stored zeros)."""
    import numpy as np
    src = openems_sim._TEMPLATE
    ns = {}
    exec(src[src.index("def _l(a):"):src.index("def main(")], ns)
    v = ns["_l"](np.array([[1.234e-11, -5e-13], [0.0, 2e-12]]))
    assert v[0][0] == pytest.approx(1.234e-11) and v[1][1] == pytest.approx(2e-12)
    assert "--post" in src and "post_only" in src


def test_input_guide_wall_resolved_at_low_frequency(tmp_path):
    """Regression (0.4.25): the input guide that runs into the back PML had a fixed 0.5 mm wall; at 10 GHz the
    cells are ≈1.3 mm, the wall fell between mesh lines and the guide was open (S11 ≈ −2.6 dB). The wall must be
    at least two cells thick and have its own mesh lines."""
    from feedlab_x import geometry, openems_sim
    script = openems_sim.make_deep_script(geometry.build("iz0jny", 10.3682, fD=0.7), tmp_path).read_text(encoding="utf-8")
    assert "w_in = max(1.0, 2.0 * res)" in script
    assert "R_IN + w_in" in script and "R_IN + 0.5" not in script


def test_newer_openems_release(tmp_path, monkeypatch):
    from feedlab_core import openems_local as core      # the settings are the core's
    monkeypatch.setattr(core, "config_dir", lambda: tmp_path)
    assert openems_local.version_tuple("0.37.0_msvc") == (0, 37, 0, 0)
    assert openems_local.version_tuple("v0.0.36-93") < openems_local.version_tuple("v0.37.0")
    rel = {"tag": "v0.38.0", "url": "u", "page": "p", "published": "2027-01-01"}
    assert openems_local.newer_release("0.37.0_msvc", fetch=lambda: rel)["tag"] == "v0.38.0"
    assert openems_local.newer_release("0.38.0", fetch=lambda: rel) is None

    def offline():
        raise OSError("offline")
    monkeypatch.setattr(core, "config_dir", lambda: tmp_path / "x")
    assert openems_local.newer_release("0.37.0", fetch=offline) is None


def test_suggested_cells_per_band():
    s = openems_sim.suggested_cells
    assert (s(10.368), s(24.048), s(47.088), s(76.032), s(134.928)) == (150, 100, 100, 100, 100)   # never under 100 cells/λ (Ivan)
    assert all(s(f) in openems_sim.CELL_PRESETS for f in (5.76, 10.368, 24.048, 47.088, 76.032, 122.25))


def test_convergence_defaults_are_presets():
    """Mesh convergence: the default cells/λ must be among the selector's options (10 GHz suggested 150 and the
    default 75 raised StreamlitAPIException in 0.4.30)."""
    for f in (1.296, 2.32, 3.4, 5.76, 10.368, 24.048, 47.088, 76.032, 122.25, 134.928):
        cl = openems_sim.convergence_cells(f)
        assert set(cl) <= set(openems_sim.CELL_PRESETS), (f, cl)
        assert len(cl) == 3 and openems_sim.suggested_cells(f) in cl, (f, cl)


def test_bindings_report_circular_port(fake_env, tmp_path, monkeypatch):
    c = openems_local.check_bindings(sys.executable)
    assert c["ok"] and c["circ_port"] is True, c
    old = tmp_path / "old_oems"
    (old / "openEMS").mkdir(parents=True)
    (old / "CSXCAD").mkdir()
    (old / "openEMS" / "__init__.py").write_text("__version__ = '0.0.36'\nclass openEMS:\n    pass\n")
    (old / "CSXCAD" / "__init__.py").write_text("__version__ = '0.6.3'\n")
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(old), str(FAKE), str(ROOT)]))
    c = openems_local.check_bindings(sys.executable)
    assert c["ok"] and c["openems"] == "0.0.36" and c["circ_port"] is False, c


def test_job_with_recent_output_is_not_interrupted(fake_env):
    """The PID check can miss detached processes: a job that keeps writing its log is still running."""
    geo = geometry.build("w2imu", 10.368, fD=0.6)
    jd = openems_local.create_job(geo, openems_sim.DeepConfig(cells_per_lambda=15, sphere=False), label="live")
    (jd / "runner.json").write_text(json.dumps({"state": "running", "pid": 999999999, "runner_pid": 999999998,
                                                "start": time.time() - 60}))
    (jd / "run.log").write_text("Timestep: 100\n")
    assert openems_local.job_state(jd)["state"] == "running"
    old = time.time() - 2 * openems_local.ACTIVE_WINDOW_S
    for f in ("run.log", "runner.json", "status.json"):
        if (jd / f).exists():
            os.utime(jd / f, (old, old))
    assert openems_local.job_state(jd)["state"] == "interrotto"


def test_preview_reports_script_errors(tmp_path):
    bad = tmp_path / "sim_bad.py"
    bad.write_text("import sys\nprint('building', flush=True)\n"
                   "raise AttributeError(\"'openEMS' object has no attribute 'AddCircWaveGuidePort'\")\n")
    r = openems_local.preview_geometry(bad, sys.executable)
    assert not r["ok"] and r["rc"] != 0
    assert "AddCircWaveGuidePort" in r["error"] and "building" in r["log"]
    good = tmp_path / "sim_ok.py"
    good.write_text("print('opening AppCSXCAD')\n")
    assert openems_local.preview_geometry(good, sys.executable)["ok"]


def test_time_estimate_calibration(fake_env):
    """The duration estimate follows this PC: median of real / estimated time of the completed runs."""
    assert openems_local.time_calibration() == (1.0, 0)
    geo = geometry.build("w2imu", 10.368, fD=0.6)
    for k, real in ((0.3, 30.0), (0.5, 50.0), (0.4, 40.0)):
        jd = openems_local.create_job(geo, openems_sim.DeepConfig(cells_per_lambda=15, sphere=False), label=f"k{k}")
        meta = json.loads((jd / "job.json").read_text())
        assert meta["est_time_s"] > 0
        meta["est_time_s"] = real / k
        (jd / "job.json").write_text(json.dumps(meta))
        (jd / "results.json").write_text("{}")
        (jd / "status.json").write_text(json.dumps({"stage": "done", "total_s": real}))
    k, n = openems_local.time_calibration()
    assert n == 3 and k == pytest.approx(0.4)


def _inst_with(tmp_path, tags, plat="win_amd64"):
    root = tmp_path / "oems_py" / "openEMS"
    (root / "python").mkdir(parents=True)
    (root / openems_local.EXE).write_text("")
    for t in tags:
        (root / "python" / f"openEMS-0.0.37-{t}-{t}-{plat}.whl").write_text("")
    return openems_local.find_install(tmp_path / "oems_py")


@pytest.mark.parametrize("tag,status", [("cp312", "ok"), ("cp310", "too_old"), ("cp314", "too_new"),
                                        ("cp312x", "unknown"), ("", "unknown"), ("cp39", "feedlab_old")])
def test_python_support_range(tmp_path, tag, status):
    inst = _inst_with(tmp_path, ["cp311", "cp313", "cp312"])
    sup = openems_local.python_support(tag, inst)
    assert sup["status"] == status, sup
    assert sup["ok"] == (status == "ok")
    assert sup["available"] == ["3.11", "3.12", "3.13"]
    if status in ("too_old", "too_new"):
        assert sup["need"] == "3.13"


def test_python_support_gap_32bit_and_no_wheels(tmp_path):
    inst = _inst_with(tmp_path, ["cp311", "cp313"])
    assert openems_local.python_support("cp312", inst)["status"] == "missing"
    assert openems_local.python_support({"tag": "cp313", "bits": 32}, inst)["status"] == "bits32"
    assert openems_local.python_support({"tag": "cp313", "bits": 64}, inst)["ok"]
    linux = openems_local.OpenEMSInstall(root="/opt/openEMS", exe="/opt/openEMS/bin/openEMS")
    sup = openems_local.python_support("cp312", linux)
    assert sup["status"] == "no_wheels" and sup["ok"]


def test_py_info_and_support_of_this_python(tmp_path):
    info = openems_local.py_info(sys.executable)
    assert info["tag"] == "cp%d%d" % sys.version_info[:2] and info["bits"] in (32, 64)
    assert openems_local.py_info(str(tmp_path / "nope")) == {}
    inst = _inst_with(tmp_path, [info["tag"]], plat="linux_x86_64")
    assert openems_local.python_support(info, inst)["status"] in ("ok", "bits32")


@pytest.mark.parametrize("lang", ["it", "en"])
def test_support_messages(tmp_path, lang):
    from feedlab_x import i18n
    inst = _inst_with(tmp_path, ["cp311", "cp312", "cp313"])
    i18n.set_lang(lang)
    try:
        for st_ in openems_local.SUPPORT_TEXTS:
            sup = {"status": st_, "python": "3.14", "need": "3.13", "available": ["3.11", "3.12", "3.13"]}
            m = openems_local.support_message(sup, "v0.0.37")
            assert m and "{" not in m
            if lang == "en":
                assert m != openems_local.SUPPORT_TEXTS[st_]
                assert not any(w in m for w in (" troppo ", " wheel di ", " da python", "Installa "))
        m = openems_local.support_message(openems_local.python_support("cp314", inst), "v0.0.37")
        assert "3.14" in m and "3.13" in m and "openEMS v0.0.37" in m
        assert ("too new" if lang == "en" else "troppo recente") in m
    finally:
        i18n.set_lang("it")


def test_install_bindings_refuses_wrong_python(tmp_path, monkeypatch):
    inst = _inst_with(tmp_path, ["cp311"])
    monkeypatch.setattr(openems_local, "py_info", lambda p: {"tag": "cp314", "version": "3.14.0", "bits": 64})
    log = []
    assert openems_local.install_bindings(sys.executable, inst, log.append) is False
    assert "troppo recente" in log[0] and "3.11" in log[0]
