"""cm-FeedLab: tab «⑧ Palace (FEM in frequenza)» of the openEMS page.

Frequency-domain full-wave analysis with Palace (tetrahedral FEM, like the CST F-Solver): installation (WSL2 on
Windows, native on Linux), a new analysis of the project's feed or of a STEP model, and the background run in the same
queue as openEMS (the jobs show up in ③ Simulazioni, the results in ④ Risultati).
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as _st

from feedlab import i18n, openems_local, palace_local, palace_sim

st = i18n.wrap(_st)

QUALITY = {  # mesh: wavelengths divided by ... (air, metal of the feed, dish)
    "Prova veloce": (5.0, 12.0, 6.0),
    "Buona": (6.0, 20.0, 8.0),
    "Fine (verifica di convergenza)": (6.0, 30.0, 10.0),
}


@_st.cache_data(show_spinner=False, ttl=30)
def _find() -> dict:
    return palace_local.find()


@_st.cache_data(show_spinner=False, ttl=60)
def _checks() -> list:
    return palace_local.checks()


def _install_file(path=None):
    with st.spinner(i18n.tr("Scarico e preparo Palace (qualche minuto)...")):
        try:
            r = palace_local.install(path, log=lambda m: None)
            _find.clear()
            _checks.clear()
            if r.get("ok"):
                st.success(r["message"])
            else:
                st.error(r["message"])
        except Exception as e:                     # noqa: BLE001
            st.error(i18n.tr("Installazione non riuscita: {e}").format(e=e))


def _install(S):
    """Guided installation. Windows: checks of the PC, WSL enabled by cm-FeedLab (administrator + restart, the app
    reopens by itself), then cm-FeedLab's own Linux with Palace imported in WSL. Linux: one archive."""
    f = _find()
    if f["ok"]:
        st.success(f["message"])
        return True
    if palace_local.IS_WIN:
        if palace_local.pending() == "after_wsl":
            st.info(i18n.tr("Bentornato: dopo il riavvio si continua da qui. Se WSL risulta attivo, premi «Installa "
                            "Palace»."))
        st.markdown(i18n.tr("**Installazione guidata.** Palace gira su Linux: cm-FeedLab usa il Linux di Windows "
                            "(WSL) con una sua piccola distribuzione già pronta, senza utenti da creare. I passi:"))
        rows = _checks()
        for c in rows:
            icon = "✅" if c["ok"] else ("⚪" if c["ok"] is None else "❌")
            st.markdown(f"{icon} **{i18n.tr(c['name'])}** — {c['detail']}")
            if c["ok"] is False:
                st.caption("➜ " + i18n.tr(c["fix"]))
        if st.button("🔄 Ricontrolla", key="pal_recheck"):
            _checks.clear()
            _find.clear()
            st.rerun()
        wsl_ok = any(c["name"].startswith("WSL") and c["ok"] for c in rows)
        vt_bad = any(c["name"].startswith("Virtualizzazione") and c["ok"] is False for c in rows)
        if vt_bad:
            st.warning(i18n.tr("Prima attiva la virtualizzazione nel BIOS/UEFI (istruzioni sopra), poi ricontrolla."))
        if not wsl_ok:
            if st.button("🐧 Attiva WSL (chiede conferma a Windows, poi riavvia il PC)", key="pal_wsl",
                         disabled=vt_bad):
                ok = palace_local.start_wsl_install()
                st.toast(i18n.tr("Conferma la finestra di Windows, aspetta la fine e riavvia: cm-FeedLab si riapre da "
                                 "solo e continua.") if ok else
                         i18n.tr("Non sono riuscito ad avviare l'installazione di WSL."))
            return False
    if st.button("⬇️ Installa Palace", key="pal_install"):
        _install_file()
    pat = "cm-feedlab-wsl-…tar.gz" if palace_local.IS_WIN else "palace-…-linux-x86_64.tar.gz"
    up = st.file_uploader(i18n.tr("oppure l'archivio già scaricato ({p})").format(p=pat), type=["gz"], key="pal_tar")
    if up is not None and st.button("Installa da questo archivio", key="pal_install_tar"):
        p = Path(tempfile.gettempdir()) / up.name
        p.write_bytes(up.getvalue())
        _install_file(p)
    return False


def render(S, geo):
    st.subheader("Palace: analisi in frequenza a tetraedri (come il F-Solver di CST)")
    st.caption("Metodo agli elementi finiti in frequenza, maglia di tetraedri che segue la forma vera del feed. "
               "Palace (awslabs, open source) gira su Linux; su Windows dentro WSL2. Una frequenza per volta, oppure "
               "una banda con lo sweep veloce adattivo. I risultati si aprono in ④ Risultati come quelli di openEMS.")
    ready = _install(S)
    st.divider()
    src = st.radio("Cosa simulare", ["Il feed del progetto", "Un modello STEP (feed + parabola)"], horizontal=True,
                   key="pal_src")
    c = st.columns(3)
    q = c[0].selectbox("Maglia", list(QUALITY), index=1, key="pal_q",
                       help="«Buona» per i risultati; «Fine» per controllare che non cambino più")
    band_on = c[1].checkbox("Banda (sweep veloce)", value=False, key="pal_band",
                            help="S11/S21 su tutta la banda con poche soluzioni vere; il diagramma resta a f0")
    exc = c[2].selectbox("Porta alimentata", [1, 2], key="pal_exc")
    da, dm, dd = QUALITY[q]
    step = None
    if src == "Il feed del progetto":
        if geo is None or getattr(geo, "coax", None) is None:
            st.warning("Per ora Palace simula i feed con ingresso coassiale (sonda SMA o N).")
            return
        f0 = float(geo.f_ghz)
        st.caption(i18n.tr("Feed {k} a {f:.1f} MHz.").format(k=geo.kind, f=f0 * 1000))
    else:
        step = st.file_uploader("File STEP (solidi PEC / Air come da CST, millimetri)", type=["stp", "step"],
                                key="pal_step")
        c2 = st.columns(2)
        f0 = c2[0].number_input("Frequenza (MHz)", 1200.0, 10500.0, 1296.1, 0.1, key="pal_f") / 1000.0
        feed_only = c2[1].checkbox("Solo il feed (senza parabola)", key="pal_feedonly")
    band = None
    if band_on:
        c3 = st.columns(3)
        lo = c3[0].number_input("Da (MHz)", 1000.0, 11000.0, round(950 * f0, 1), key="pal_lo") / 1000.0
        hi = c3[1].number_input("A (MHz)", 1000.0, 11000.0, round(1050 * f0, 1), key="pal_hi") / 1000.0
        n = c3[2].number_input("Punti", 5, 401, 41, key="pal_n")
        band = (lo, hi, int(n))
    if not st.button("▶️ Prepara la maglia e avvia in background", disabled=not ready or (src != "Il feed del progetto"
                                                                                       and step is None),
                     key="pal_run"):
        if not ready:
            st.caption("Installa prima Palace (sopra).")
        return
    try:
        with st.spinner(i18n.tr("Maglia di tetraedri (Gmsh)...")):
            if step is None:
                jd = palace_local.create_job(geo.kind, lambda d: palace_sim.mesh_from_geometry(
                    geo, d, div_air=da, div_metal=dm), f0, band=band, kind=geo.kind, excite=int(exc))
            else:
                p = Path(tempfile.gettempdir()) / step.name
                p.write_bytes(step.getvalue())
                jd = palace_local.create_job(Path(step.name).stem, lambda d: palace_sim.mesh_from_step(
                    p, d, f0, div_air=da, div_feed=dm, div_dish=dd, feed_only=feed_only), f0, band=band,
                    kind="step", excite=int(exc))
        import json
        m = json.loads((jd / "job.json").read_text())["mesh"]
        palace_local.start([jd])
        st.success(i18n.tr("Avviata: {n} tetraedri, circa {u:.1f} milioni di incognite, memoria stimata {r} GB. "
                           "L'avanzamento è in ③ Simulazioni.").format(n=m["n_tets"], u=m["unknowns_est"] / 1e6,
                                                                       r=m["ram_gb_est"]))
    except Exception as e:                         # noqa: BLE001
        st.error(i18n.tr("Non si può avviare: {e}").format(e=e))


__all__ = ["render", "openems_local"]
