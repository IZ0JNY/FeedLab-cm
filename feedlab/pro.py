# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab PRO: Palace (FEM in frequency) and the simulations on Linux servers, as in FeedLab PRO.

Everything is FeedLab-core's (app_palace, app_servers, app_jobs, openems_remote, servers): here only the wiring, the
same for the two interfaces of cm-FeedLab (feedlab: 23-6 cm, coaxial probes; feedlab_x: 3 cm, waveguide). Used only when
feedlab.EDITION is set; cm-FeedLab never imports this module.
"""
from __future__ import annotations

import sys

from feedlab_core import product

FEED_NAMES = {
    "kb2sa": "KB2SA, un choke profondo", "septum_om6aa": "Septum OM6AA", "septum_ok1dfc": "Septum OK1DFC",
    "septum_w1ghz": "Septum W1GHZ", "septum_n2uo": "Septum N2UO", "step": "Modello STEP", "step_import": "Modello STEP",
}
TEXTS = [("KB2SA, un choke profondo", "KB2SA, one deep choke"), ("Septum OM6AA", "OM6AA septum"),
         ("Septum OK1DFC", "OK1DFC septum"), ("Septum W1GHZ", "W1GHZ septum"), ("Septum N2UO", "N2UO septum"),
         ("Modello STEP", "STEP model"), ("(una simulazione per porta)", "(one run per port)"), ("(2 porte)", "(2 ports)"),
         ("Nessun feed aperto.", "No feed open."),
         ("Per calcolare su un PC Linux o un server collegalo nella scheda «🗄️ Server».",
          "To compute on a Linux PC or a server, connect it in the «🗄️ Server» tab."),
         ("Avviate {n} simulazioni. Seguile in **Simulazioni**.", "Started {n} simulations. Follow them in **Simulations**.")]
# the tab is «🖥️ Simulazione full-wave» (openEMS and Palace), and so say the texts that point to it (IT and EN)
_TAB = tuple((old, new) for q in (("🖥️ ", ""), ("**", "**"), ("«", "»"), ("", "")) for old, new in (
    (f"scheda {q[0]}Full-wave openEMS{q[1]}", f"scheda {q[0]}Simulazione full-wave{q[1]}"),
    (f"{q[0]}Full-wave openEMS{q[1]} tab", f"{q[0]}Full-wave simulation{q[1]} tab"),
    (f"tab {q[0]}Full-wave openEMS{q[1]}", f"tab {q[0]}Full-wave simulation{q[1]}")))


def configure() -> None:
    from feedlab import APP_NAME, EDITION, NAME
    names = ((APP_NAME, NAME), (NAME, APP_NAME), (f"FeedLab {EDITION}", APP_NAME))    # the first keeps it idempotent
    product.configure(edition=EDITION, feed_names=FEED_NAMES, texts=TEXTS, rename=names + _TAB)


# ------------------------------------------------------------------ jobs: queue, states and servers of the core
CORE_JOBS = ("config_dir", "load_settings", "save_settings", "work_dir", "start_batch", "read_json", "recently_active",
             "job_state", "list_jobs", "stop_job", "delete_job", "time_calibration", "open_folder")


def use_core_jobs(module: dict) -> None:
    """openems_local of an interface: its jobs are run and read by the core (openEMS on this PC or on the servers)."""
    from feedlab_core import openems_local as core
    for name in CORE_JOBS:
        module[name] = getattr(core, name)


def on_server() -> bool:
    """openEMS runs on the servers and at least one has it."""
    from feedlab_core import app_openems_remote
    return app_openems_remote.ready()


def python(py: dict | None) -> str:
    """The Python of the background queue: the one with openEMS, or cm-FeedLab's own to follow the servers."""
    from feedlab_core import openems_local as core
    return py["python"] if py else (core.own_python() or sys.executable)


def where(py: dict | None, key: str = "oems_where_pick") -> tuple[bool, str]:
    """«Dove» (this PC or a server). Returns (openEMS can start there, «sul PC» / «su Server 1» / ...)."""
    from feedlab_core import app_servers, i18n, servers
    w, srv = app_servers.where_line("openems", key=key)
    if w != "remote":
        return bool(py), i18n.tr("sul PC")
    named = srv and servers.chosen("openems")
    return on_server(), (i18n.tr("su {s}").format(s=servers.name(srv).split(" · ")[0]) if named else
                         i18n.tr("sul primo server libero"))


def start(ao_st, jobs: list, py: dict | None, inst) -> str:
    """Start the jobs where the user chose; the sentence to show."""
    from feedlab_core import i18n, openems_local as core, openems_remote
    remote = openems_remote.where() == "remote"
    with ao_st.spinner(i18n.tr("Mando le simulazioni al server...") if remote else "…"):
        core.start_batch(jobs, python(py), inst)
    return i18n.tr("Avviate {n} simulazioni sul server: puoi anche spegnere il PC. Seguile in **Simulazioni**.").format(
        n=len(jobs)) if remote else i18n.tr("Avviate {n} simulazioni. Seguile in **Simulazioni**.").format(n=len(jobs))


# ------------------------------------------------------------------ the tab «🖥️ Simulazione full-wave»
def render(ao, S, geo, polar_fig, feed_dish=None, step_section=None) -> None:
    """ao: the app_openems of the interface. geo None: no feed open (or a septum), there are the STEP models, the
    simulations and their results."""
    import streamlit as _st
    from feedlab_core import app_palace, i18n, openems_why
    st = i18n.wrap(_st)
    app_palace.render_header("Simulazione full-wave")
    openems_why.render(st)
    dish = S.get("dish") or ao.wizard.dish_from_prime(600, 0.6)
    osim = ao.openems_sim
    coax = getattr(osim, "coax_payload", lambda g: {})(geo) if geo is not None else {}
    solver = app_palace.choose_solver(S, geo, coax=coax or None,
                                      estimate=lambda g: osim.mesh_estimate(g, osim.DeepConfig()))
    if solver == "palace":
        payload = osim.geometry_payload(geo) if hasattr(geo, "polygons") else None
        app_palace.render_new(S, geo, coax=coax or None, payload=payload, step=step_section is not None)
        with st.expander(i18n.tr("🛠️ Installazione Palace"), expanded=not app_palace._find().get("ok")):
            app_palace.render_install(S)
    else:
        if geo is not None:
            ao._new_section(S, geo, dish)
        elif step_section is None:
            st.info(i18n.tr("Nessun feed aperto."))
        ready = bool(ao._env_state(S).get("py")) or on_server()
        with st.expander(i18n.tr("🛠️ Installazione openEMS"), expanded=not ready):
            from feedlab_core import app_servers, openems_remote
            if openems_remote.where() == "remote":       # «Dove» is above, with the start button
                app_servers.summary(S, "openems")
            else:
                st.caption(i18n.tr("Per calcolare su un PC Linux o un server collegalo nella scheda «🗄️ Server»."))
                ao._install_section(S)
        if geo is not None:
            with st.expander(i18n.tr("⑤ Space mapping")):
                ao._spacemap_section(S, geo, dish)
        if feed_dish is not None:
            with st.expander(ao.i18n.tr("⑥ Simulazione feed + parabola")):
                feed_dish()
        if step_section is not None:
            with st.expander(ao.i18n.tr("⑦ Modello STEP (CST)"), expanded=geo is None):
                step_section(S)
    _common(ao, S, geo, dish, polar_fig)


def _common(ao, S, geo, dish, polar_fig) -> None:
    import streamlit as _st
    from feedlab_core import app_jobs, i18n
    st = i18n.wrap(_st)
    st.divider()
    st.subheader(i18n.tr("Simulazioni e risultati · openEMS e Palace"))
    if S.pop("_open_results", False):              # «📊 Risultati» / «📊 Confronta» in ③
        S["fw_common_tab"] = i18n.tr("④ Risultati")
    t = st.tabs(["④ Risultati", "③ Simulazioni"], on_change="rerun", key="fw_common_tab")
    with t[1]:
        app_jobs.render(S)
    if t[0].open:                                  # computed only while it is open
        with t[0]:
            ao._results_section(S, geo if geo is not None else _feed_of_results(ao, S), dish, polar_fig)
    else:
        for k in [k for k in S.keys() if k in ("oems_sel", "oems_fsel") or str(k).startswith("da_")]:
            S[k] = S[k]


def _feed_of_results(ao, S):
    """④ without a feed open: the feed of the simulation chosen (blockage and losses), else any of its band."""
    jobs = {j["dir"]: j for j in ao.openems_local.list_jobs()}
    sel = S.get("oems_view") or next(iter(S.get("oems_sel") or []), None)
    j = jobs.get(sel) or next(iter(jobs.values()), {})
    f = float(j.get("f_ghz") or S.get("f_ghz") or (1.296 if ao.__name__.startswith("feedlab.") else 10.368))
    for kind in (j.get("kind"), "w2imu"):
        try:
            return ao.geometry.build(kind, f, fD=0.5)
        except Exception:                          # noqa: BLE001 - a septum or a STEP: the plain feed of that band
            continue
    return None


# ------------------------------------------------------------------ ④: names, solver colours, comparison
def result_names(done: list) -> dict:
    """The runs of ④ by the name they have in ③, with where and when."""
    import time
    from feedlab_core import i18n, openems_local as core
    return {j["dir"]: " · ".join((core.run_name(j), (j.get("server") or "Server").split(" · ")[0]
                                  if j.get("where") == "remote" else i18n.tr("PC"),
                                  time.strftime("%d/%m %H:%M", time.localtime(j["created"])))) for j in done}


def take_many(S, opts: dict) -> list:
    """The runs ticked in ③ («📊 Confronta le spuntate»), once."""
    from pathlib import Path
    many = {str(Path(k).resolve()) for k in S.pop("oems_view_many", None) or []}
    return [k for k in opts if str(Path(k).resolve()) in many]


def solver_name(r) -> str:
    return "Palace" if (r.config or {}).get("solver") == "palace" else "openEMS"


def whole_antenna(r) -> bool:
    from feedlab_core import app_palace
    return app_palace.is_whole_antenna(r)


def short_names(results: list) -> list:
    """Legends of a comparison: what the names share (feed, dish) is left out; the solver always stays."""
    parts = [lab.split(" · ") for lab, _ in results]
    common = set(parts[0]).intersection(*parts[1:]) if parts else set()
    out, seen = [], {}
    for p, (_, r) in zip(parts, results):
        name = " · ".join(x for x in p if x not in common) or solver_name(r)
        if solver_name(r) not in name:
            name = f"{solver_name(r)} · {name}"
        seen[name] = seen.get(name, 0) + 1
        out.append((name if seen[name] == 1 else f"{name} ({seen[name]})", r))
    return out


def server_tab(S) -> None:
    from feedlab_core import app_servers
    app_servers.render(S)
