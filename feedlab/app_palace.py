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


def _install(S):
    f = _find()
    if f["ok"]:
        st.success(f["message"])
        return True
    st.info(f["message"])
    if palace_local.IS_WIN and not f.get("wsl", {}).get("distro"):
        st.markdown(i18n.tr("Palace gira su Linux: su Windows usa **WSL2**, il Linux di Windows 10/11. Si attiva una "
                            "volta sola: premi il pulsante, conferma la richiesta di Windows (amministratore), "
                            "aspetta la fine e **riavvia il PC**. Poi torna qui e installa Palace."))
        if st.button("🐧 Attiva WSL2", key="pal_wsl"):
            ok = palace_local.start_wsl_install()
            st.toast(i18n.tr("Richiesta inviata: conferma la finestra di Windows, poi riavvia il PC.") if ok
                     else i18n.tr("Non sono riuscito ad avviare l'installazione di WSL2."))
        return False
    c = st.columns(2)
    if c[0].button("⬇️ Installa Palace (circa 100 MB)", key="pal_install"):
        with st.spinner(i18n.tr("Scarico e installo Palace...")):
            try:
                r = palace_local.install(log=lambda m: None)
                _find.clear()
                st.success(r["message"])
            except Exception as e:                 # noqa: BLE001
                st.error(i18n.tr("Installazione non riuscita: {e}").format(e=e))
    up = c[1].file_uploader("oppure l'archivio già scaricato (palace-…-linux-x86_64.tar.gz)", type=["gz"],
                            key="pal_tar")
    if up is not None and c[1].button("Installa da questo archivio", key="pal_install_tar"):
        p = Path(tempfile.gettempdir()) / up.name
        p.write_bytes(up.getvalue())
        try:
            r = palace_local.install(p, log=lambda m: None)
            _find.clear()
            st.success(r["message"])
        except Exception as e:                     # noqa: BLE001
            st.error(i18n.tr("Installazione non riuscita: {e}").format(e=e))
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
