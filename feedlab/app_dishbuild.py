# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""Tab «Costruisci la parabola» of cm-FeedLab: a prime focus mesh dish on radial ribs (see feedlab.dish_build).

Ivan (6/12/2026): «vedi se possiamo mettere un tab per costruirsi da soli in rete una parabola, calcolo e disegno delle
costole che sostengono la rete disposte come raggi di sole nel telaio dietro». The dish is the one of the project
(sidebar / guided procedure) when it is a prime focus dish; otherwise the user types D and f/D here.
"""
from __future__ import annotations

import json
from dataclasses import asdict, replace

import plotly.graph_objects as go
import streamlit as _st

from feedlab import dish_build as db
from feedlab import i18n

st = i18n.wrap(_st)

BANDS = {"23 cm (1296 MHz)": 1.296, "13 cm (2320 MHz)": 2.320, "9 cm (3400 MHz)": 3.400,
         "6 cm (5760 MHz)": 5.760, "3 cm (10368 MHz)": 10.368}

SOURCES = ("Fonti: profilo Y = X²/(4F) come il foglio di calcolo *Dish calculator* (480 cm, f/D 0,5); K2RIW, *A "
           "12-Foot Stressed Parabolic Dish* (ARRL Handbook): 18 raggi serrati tra due piastre, dima con punti ogni 6 "
           "pollici; OK1DFC, *Construction of 8 m offset dish for EME operation*: 18 costole principali + 36 "
           "ausiliarie curvate su dima; IK3GHY, *A Portable Foldable 2.5 m Dish* (DUBUS 2/2026): 24 costole in tubo "
           "quadro 10 × 10 × 1 mm curvate su una dima di legno con viti ogni 10 cm, cordino perimetrale non elastico che "
           "fissa diametro e profondità; IK1HGI, parabola a rete da 120 cm: 12 costole curvate su dima con punti ogni "
           "10 cm; J. Ruze, perdita per errore di superficie. L'errore della rete tra le costole lo calcola cm-FeedLab "
           "dalla geometria.")


_STRUTS = {"una fila a 60 % del raggio": (0.6,), "due file (45 % e 85 %)": (0.45, 0.85), "nessun puntone": ()}


def _rd(js: str) -> db.RibDish:
    d = json.loads(js)
    d["strut_fracs"] = tuple(d["strut_fracs"])
    d["press_r"] = tuple(d.get("press_r", ()))
    return db.RibDish(**d)


def _by() -> str:
    """«Progettato da» (feedlab_core.author): part of the cache key of the drawings, so a new name is drawn at once."""
    from feedlab_core import author
    return author.designed_by()


@st.cache_data(show_spinner=False, max_entries=20)
def _pdf(js: str, by: str = "") -> bytes:
    return db.drawing_pdf(_rd(js), title=i18n.tr(f"Parabola a rete Ø {_rd(js).D_mm / 10:.0f} cm, f/D "
                                                  f"{_rd(js).fD:.2f} — cm-FeedLab"))


@st.cache_data(show_spinner=False, max_entries=20)
def _details_png(js: str) -> bytes:
    import io
    fig = db.details_figure(_rd(js))
    from matplotlib.text import Text
    if i18n.get_lang() != "it":
        for t in fig.findobj(Text):
            if t.get_text():
                t.set_text(i18n.tr(t.get_text()))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)
    return buf.getvalue()


@st.cache_data(show_spinner=False, max_entries=20)
def _a4(js: str, by: str = "") -> bytes:
    return db.template_pdf_a4(_rd(js))


@st.cache_data(show_spinner=False, max_entries=20)
def _zip(js: str, by: str = "") -> bytes:
    return db.package_zip(_rd(js))


@st.cache_data(show_spinner=False, max_entries=60)
def _suggest(js: str, half: bool) -> int:
    return db.suggest_ribs(replace(_rd(js), half_ribs=half))


@st.cache_data(show_spinner=False, max_entries=60)
def _press(js: str, n: int | None):
    """(rings, radii): the suggested number when n is None, and where they go."""
    d = _rd(js)
    n = db.suggest_press_n(d) if n is None else n
    return n, db.press_rings(d, n)


@st.cache_data(show_spinner=False, max_entries=60)
def _curve(js: str):
    return db.loss_vs_ribs(_rd(js))


def _dish_inputs(S):
    dish = S.get("dish")
    prime = dish is not None and getattr(dish, "kind", "") == "prime"
    c = st.columns([1.3, 1, 1, 1.2])
    if prime:
        src = c[0].radio("Parabola", ["quella del progetto", "altre misure"], key="db_src", horizontal=True,
                         help="«quella del progetto»: D e f/D della parabola scelta nella procedura guidata o nella "
                              "barra laterale")
    else:
        src = "altre misure"
        c[0].caption("La parabola del progetto non c'è o è offset: qui si costruisce una parabola a primo fuoco, "
                     "scrivi diametro e f/D.")
    if src == "quella del progetto":
        D_cm, fD = dish.D_mm / 10, dish.fD
        c[1].metric("Diametro", f"{D_cm:.1f} cm")
        c[2].metric("f/D", f"{fD:.3f}")
    else:
        D_cm = c[1].number_input("Diametro (cm)", 60.0, 1200.0, 480.0, 10.0, key="db_D")
        fD = c[2].number_input("f/D", 0.25, 1.0, 0.5, 0.01, key="db_fD", format="%.3f")
    f_side = S.get("f_ghz")
    if f_side:
        f = float(f_side)
        c[3].metric("Frequenza", f"{f * 1000:.0f} MHz", help="quella del progetto (bloccata dalla procedura guidata)")
    else:
        b = c[3].selectbox("Frequenza", list(BANDS), key="db_band")
        f = BANDS[b]
    return float(D_cm) * 10, float(fD), f


IK3GHY = {"db_src": "altre misure", "db_D": 250.0, "db_fD": 0.45, "db_auto": False, "db_n": 24, "db_half": False,
          "db_kind": "tubo o profilato curvato", "db_mat": "alluminio", "db_secauto": False, "db_sec": "tubo quadro",
          "db_b": 10.0, "db_t": 1.0, "db_hub_2500": 25.0, "db_clamp": 60.0, "db_mast": 40.0, "db_rings": 0,
          "db_struts": "nessun puntone", "db_mg": 1.5, "db_md": 0.25, "db_mm": "alluminio",
          "db_stock": "zanzariera in alluminio o fibra (Europa)", "db_press": 0}


@st.cache_data(show_spinner=False, max_entries=64)
def _cut_options(js: str, stock: str):
    return db.cut_options(_rd(js), stock)


@st.cache_data(show_spinner=False, max_entries=256)
def _strip_png(js: str, wmax: float):
    return db.strip_png(_rd(js), wmax)


@st.cache_data(show_spinner=False, max_entries=20)
def _bom_pdf(js: str, by: str = ""):
    return db.bom_pdf(_rd(js))


def _ik3ghy(S):
    """IK3GHY's foldable 2.5 m dish (DUBUS 2/2026): f/D 0.45, 24 ribs of 10 × 10 × 1 mm square aluminium tube,
    stainless hub with a 250 mm disk sliding on the 40 mm pole, ribs locked by a 350 mm disk, perimeter cord."""
    for k, v in IK3GHY.items():
        S[k] = v


def render(S):
    st.header("Costruisci la parabola a rete")
    st.caption("Parabola a primo fuoco fatta da sé: costole radiali come raggi di sole serrate su un mozzo, rete "
               "legata sulle costole, anelli, puntoni dietro fino a un nodo sull'asse, gambe del feed. Profilo delle "
               "costole Y = X²/(4F), come nel foglio di calcolo: qui ci sono anche il disegno quotato per tracciare la "
               "dima, l'errore della rete tra le costole e quante costole servono, gli spicchi di rete, il mozzo e la "
               "distinta.")
    st.caption(SOURCES)
    st.button("📋 Esempio IK3GHY: parabola pieghevole 2,5 m, f/D 0,45, 24 costole", key="db_ex_ik3ghy",
              on_click=_ik3ghy, args=(S,), help="DUBUS 2/2026: costole in tubo quadro di alluminio 10 × 10 × 1 mm, mozzo "
                                                 "inox con disco da 250 mm sul palo da 40 mm, rete zanzariera, 10,2 kg")
    D, fD, f = _dish_inputs(S)
    base = db.RibDish(D_mm=D, F_mm=fD * D, f_ghz=f)

    st.subheader("Costole")
    c = st.columns(4)
    half = c[1].checkbox("Mezze costole", key="db_half",
                         help="una costola corta tra due intere, dall'anello verso il bordo: dimezza il varco della "
                              "rete dove è più largo con meno materiale (OK1DFC 8 m: 18 + 36)")
    rhf = c[1].slider("Le mezze costole partono a (% del raggio)", 30, 80, 50, 5, key="db_rhalf", disabled=not half)
    base = replace(base, half_ribs=half, r_half_frac=rhf / 100)
    js0 = json.dumps(asdict(base))
    sug = _suggest(js0, half)
    auto = c[0].checkbox("Numero automatico", True, key="db_auto",
                         help=f"il numero più piccolo (multiplo di 4) con perdita della rete tra le costole ≤ 0,1 dB "
                              f"a {f * 1000:.0f} MHz, col feed nel fuoco della rete")
    n = sug if auto else int(c[0].number_input("Costole intere", 6, 144, sug, 2, key="db_n"))
    if auto:
        c[0].metric("Costole intere", f"{n}")
    corr = c[2].checkbox("Correggi la focale delle costole", key="db_corr",
                         help="la rete tesa dritta tra le costole fa una parabola un po' più corta: curvando le "
                              "costole con una focale un po' più lunga, la rete fa proprio la F voluta")
    kind = c[3].radio("Costola", ["tubo o profilato curvato", "piastra sagomata"], key="db_kind",
                      help="tubo/profilato: si curva sulla dima; piastra (alluminio, compensato): si taglia col "
                           "contorno del DXF")
    c = st.columns(4)
    if kind == "piastra sagomata":
        hh = c[0].number_input("Altezza al mozzo (mm)", 20.0, 400.0, 120.0, 5.0, key="db_hh")
        hr = c[1].number_input("Altezza al bordo (mm)", 10.0, 300.0, 40.0, 5.0, key="db_hr")
        rib = dict(rib_kind="plate", rib_h_hub_mm=hh, rib_h_rim_mm=hr)
    else:
        rib = dict(rib_kind="tube")
    step = c[3].selectbox("Passo della tabella", ["10 cm", "5 cm", "1 cm"], key="db_step")
    c = st.columns(4)
    mat = c[0].selectbox("Materiale", list(db.MATERIALS), key="db_mat")
    sec = c[1].selectbox("Sezione delle costole", list(db.SECTIONS), key="db_sec",
                         help="b = larghezza (o Ø), h = altezza dal lato della rete al dorso, t = spessore")
    autos = c[2].checkbox("Misure proposte", True, key="db_secauto",
                          help="il tubo quadro più piccolo la cui punta, col peso suo e della rete, si piega meno di "
                               "λ/50 (al massimo 3 mm) con la parabola rivolta all'orizzonte")
    rib.update(material=mat)
    sub = st.columns(4)
    if autos:
        a, t = db.suggest_section(replace(base, material=mat, n_ribs=n, half_ribs=half, r_half_frac=rhf / 100,
                                          strut_fracs=_STRUTS[S.get("db_struts", list(_STRUTS)[0])]))
        rib.update(sec_kind="tubo quadro", sec_b_mm=a, sec_h_mm=a, sec_t_mm=t)
        sub[0].metric("Sezione proposta", f"□ {a:g}×{a:g}×{t:g} mm")
    else:
        round_ = sec in ("tubo tondo", "tondo pieno")
        b = sub[0].number_input("Ø (mm)" if round_ else "b larghezza (mm)", 3.0, 200.0, 20.0, 1.0, key="db_b")
        h = b if sec in ("tubo quadro", "tubo tondo", "tondo pieno") else \
            sub[1].number_input("h altezza (mm)", 3.0, 300.0, 30.0, 1.0, key="db_h")
        t = 0.0 if sec in ("tondo pieno", "piatto pieno") else \
            sub[2].number_input("t spessore (mm)", 0.5, 20.0, 2.0, 0.5, key="db_t")
        rib.update(sec_kind=sec, sec_b_mm=b, sec_h_mm=h, sec_t_mm=t)

    st.subheader("Mozzo, anelli e telaio posteriore")
    c = st.columns(4)
    hub = c[0].number_input("Ø piastre del mozzo (cm)", 10.0, 150.0, min(150.0, max(20.0, round(D / 10 / 12, 0))), 1.0, key=f"db_hub_{D:.0f}")
    clamp = c[0].number_input("Costola dentro il mozzo (mm)", 30.0, 500.0, 120.0, 10.0, key="db_clamp")
    mast = c[1].number_input("Foro per il palo (mm)", 0.0, 300.0, 60.0, 1.0, key="db_mast")
    bolt = c[1].number_input("Fori dei bulloni (mm)", 3.0, 20.0, 6.5, 0.5, key="db_bolt")
    rings = c[2].number_input("Anelli intermedi", 0, 6, 1, 1, key="db_rings",
                              help="oltre a quello del bordo (e a quello da cui partono le mezze costole)")
    legs = c[2].radio("Gambe del feed", [3, 4], index=1, key="db_legs", horizontal=True)
    rows = c[3].selectbox("Puntoni posteriori", list(_STRUTS), key="db_struts")
    fr = _STRUTS[rows]
    node = c[3].number_input("Nodo dei puntoni dietro il vertice (cm)", 0.0, 500.0, min(500.0, round(0.25 * D / 10 / 2 * 1.0, 0)),
                             5.0, key=f"db_node_{D:.0f}")
    over = c[1].number_input("Sormonto della rete per lato (cm)", 0.0, 20.0, 3.0, 0.5, key="db_over")
    st.subheader("Rete")
    dish = S.get("dish")
    g0 = float(getattr(dish, "mesh_mm", None) or 6.0) if getattr(dish, "surface", "") == "mesh" else 6.0
    d0 = float(getattr(dish, "wire_mm", None) or 0.6) if getattr(dish, "surface", "") == "mesh" else 0.6
    c = st.columns(4)
    mg = c[0].number_input("Maglia, passo (mm)", 0.5, 50.0, g0, 0.5, key="db_mg",
                           help="da centro a centro del filo (rete quadrata o quadrata equivalente)")
    md = c[1].number_input("Filo Ø (mm)", 0.1, 5.0, d0, 0.05, key="db_md")
    mm_ = c[2].selectbox("Materiale della rete", list(db.MATERIALS), index=1, key="db_mm")
    stock = c[3].selectbox("Rete in commercio", list(db.MESH_STOCK), key="db_stock",
                           help="larghezze dei rotoli (o fogli) che si trovano nei negozi: "
                                + "; ".join(f"{k}: {', '.join(str(w) for w in v['w'])} cm"
                                            for k, v in db.MESH_STOCK.items())
                                + ". Le opzioni del piano di taglio le provano tutte.")
    roll = c[3].number_input("Altra larghezza del rotolo (cm)", 30.0, 400.0, 140.0, 5.0, key="db_roll",
                             help="una larghezza tua, provata insieme a quelle in commercio")
    split = "auto"
    c2 = st.columns(4)
    pr_opts = ["consigliati", 0, 1, 2, 3, 4]
    pr = c2[0].selectbox("Anelli pressori davanti alla rete", pr_opts, key="db_press",
                         format_func=lambda v: v if isinstance(v, str) else str(v),
                         help="cerchi di tondino piegati alla parabola, davanti alla rete e fissati a ogni costola: "
                              "spingono la rete tra le costole sul cerchio della parabola e le tolgono la parte piatta. "
                              "«consigliati»: i meno anelli che dimezzano l'errore della rete (di solito 2 o 3)")
    rod = c2[1].number_input("Ø tondino degli anelli (mm)", 0.0, 30.0, 0.0, 1.0, key="db_prod",
                             help="0 = proposto: tondo pieno di alluminio da 6 a 12 mm secondo il varco tra le costole")
    fix = c[0].selectbox("Fissaggio della rete sulle costole", list(db.MESH_FIX), format_func=lambda k: db.MESH_FIX[k],
                         key="db_fix", help="niente fascette di plastica: col sole si rompono")

    d = replace(base, n_ribs=n, correct_ribs=corr, hub_mm=hub * 10, clamp_mm=clamp, mast_mm=mast, bolt_mm=bolt,
                rings_inner=int(rings), feed_legs=int(legs), strut_fracs=fr, strut_back_mm=node * 10,
                gore_overlap_mm=over * 10, roll_w_mm=roll * 10, gore_split=split, mesh_g_mm=mg,
                mesh_d_mm=md, mesh_mat=mm_, mesh_fix=fix, step_mm={"10 cm": 100.0, "5 cm": 50.0, "1 cm": 10.0}[step], **rib)
    if d.r_in >= d.R * 0.5:
        st.error("Il mozzo è troppo grande per questa parabola.")
        return
    d0 = d
    n_pr, pr_r = _press(json.dumps(asdict(d)), None if isinstance(pr, str) else int(pr))
    d = replace(d, press_r=pr_r, press_rod_mm=rod)
    if isinstance(pr, str):
        c2[0].caption(f"consigliati: {n_pr}")
    opts = _cut_options(json.dumps(asdict(d)), stock)
    ids = [f"{o['w_cm']}|{o['split']}" for o in opts]
    if S.get("db_cutopt") not in ids:
        S["db_cutopt"] = ids[0]
    w_, sp_ = S["db_cutopt"].split("|")
    d = replace(d, roll_w_mm=float(w_) * 10, gore_split=sp_)
    s = db.summary(d)

    st.subheader("Risultati")
    m = st.columns(5)
    m[0].metric("Profondità al centro", f"{d.depth / 10:.2f} cm")
    m[1].metric("Angolo di bordo dal fuoco", f"±{d.rim_angle_deg:.1f}°")
    m[2].metric("Sviluppo di una costola", f"{s['rib_full'] / 10:.1f} cm")
    m[3].metric("Superficie della rete", f"{s['area_m2']:.2f} m²")
    m[4].metric("Varco massimo della rete", f"{s['gap_max_mm'] / 10:.1f} cm")
    msg = (f"Rete tesa dritta tra le costole a {f * 1000:.0f} MHz: errore di percorso rms {s['rms_path_mm']:.1f} mm "
           f"(picco {s['peak_path_mm']:.1f} mm), perdita {s['loss_db']:.2f} dB col feed a F = {d.F_mm / 10:.1f} cm. ")
    if corr:
        msg += (f"Costole curvate con F = {d.F_rib / 10:.2f} cm: la rete fa la parabola di focale "
                f"{s['F_mesh'] / 10:.2f} cm, perdita {s['loss_fit_db']:.2f} dB.")
    else:
        msg += (f"La rete fa una parabola di focale {s['F_mesh'] / 10:.2f} cm: col centro di fase del feed lì "
                f"({abs(s['focus_shift_mm']) / 10:.1f} cm più vicino alla parabola) la perdita scende a "
                f"{s['loss_fit_db']:.2f} dB.")
    if d.press_r:
        msg += f" Anelli pressori: {len(d.press_r)}."
    (st.success if -s["loss_fit_db"] <= 0.1 else st.warning if -s["loss_fit_db"] <= 0.5 else st.error)(msg)
    if d.press_r:
        s0 = db.summary(replace(d0, correct_ribs=corr))
        st.info(f"Anelli pressori: {len(d.press_r)}. Errore rms della rete {s0['rms_path_fit_mm']:.1f} → "
                f"{s['rms_path_fit_mm']:.1f} mm, picco {s0['peak_path_fit_mm']:.1f} → {s['peak_path_fit_mm']:.1f} mm, "
                f"col feed nel fuoco della rete.")
    if not auto and n < sug:
        st.info(f"Per stare entro 0,1 dB a questa frequenza servono almeno {sug} costole intere.")
    lg = db.feed_legs(d)
    if not lg["on_ribs"]:
        st.warning(f"{d.n_ribs} costole non si dividono per {lg['n']} gambe: scegli un numero di costole multiplo di "
                   f"{lg['n']}, così le gambe partono da una costola.")

    st.markdown("**Anelli pressori**")
    if d.press_r:
        st.caption(f"Tondo pieno di alluminio Ø {db.press_rod(d):g} mm, piegato a cerchio (calandra o a mano su "
                   f"una dima) e chiuso con un manicotto; si posa davanti alla rete e si lega a ogni costola con "
                   f"un cavallotto a U o una vite con rondella: tra le costole spinge la rete sul cerchio della "
                   f"parabola. Posizioni calcolate per l'errore più piccolo: dove l'anello tocca, la rete è giusta, e "
                   f"l'effetto arriva a circa un varco per parte.")
        st.dataframe([{"anello": i, "Ø (cm)": round(t["D"] / 10, 1), "r (cm)": round(t["r"] / 10, 1),
                       "lungo la costola (cm)": round(t["s"] / 10, 1),
                       "sotto il piano del bordo (cm)": round(t["below_rim"] / 10, 2),
                       "tondino da tagliare (cm)": round(t["cut"] / 10, 1),
                       "fissaggi": t["ribs"]} for i, t in enumerate(db.press_table(d), 1)],
                     hide_index=True, width="stretch")
    else:
        st.caption("Nessun anello pressore: la rete resta dritta da costola a costola.")
    mb = db.mesh_bands(d)
    st.markdown("**Fino a che frequenza va questa rete**")
    st.caption(f"Rete con maglia {d.mesh_g_mm:g} mm e filo {d.mesh_d_mm:g} mm: buona fino a {mb['f_good']:.0f} MHz "
               f"(passa ≤ 1 % della potenza), usabile fino a {mb['f_ok']:.0f} MHz (≤ 3 %). In generale una "
               f"parabola a rete su costole va fino a 6 cm; a 3 cm no (serve una parabola piena).")
    st.dataframe([{"banda": q["band"], "attraverso la rete (dB)": round(q["T_db"], 1),
                   "potenza che passa (%)": round(q["leak_pct"], 2), "perdita della forma (dB)": round(q["ruze_db"], 2),
                   "maglia massima (mm)": "—" if q["g_max_mm"] is None else f"{q['g_max_mm']:.1f}",
                   "": {"sì": "✅ sì", "al limite": "⚠️ al limite", "no": "❌ no"}[q["verdict"]]}
                  for q in mb["rows"]], hide_index=True, width="stretch")
    st.caption("«Maglia massima»: l'apertura più grande che, con questo filo, lascia passare al più l'1 % "
               "(Otoshi, come KB2SA). «Perdita della forma»: Ruze sull'errore della rete tra le costole"
               + (", con gli anelli pressori." if d.press_r else "."))

    st.markdown("**Parabola in 3D** (trascina per ruotarla, 🔍+ / 🔍− per lo zoom)")
    st.plotly_chart(db.fig_3d(d), width="stretch", key="db_3d")
    st.markdown("**Schema quotato**")
    st.plotly_chart(db.fig_2d(d), width="stretch", key="db_2d")
    c = st.columns([1.15, 1])
    with c[0]:
        cur = _curve(json.dumps(asdict(replace(d, correct_ribs=False))))
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[q["n"] for q in cur], y=[q["loss_db"] for q in cur], mode="lines+markers",
                                 name="feed a F"))
        fig.add_trace(go.Scatter(x=[q["n"] for q in cur], y=[q["loss_fit_db"] for q in cur], mode="lines+markers",
                                 name="feed nel fuoco della rete"))
        fig.add_hline(y=-0.1, line_dash="dot", line_color="gray")
        fig.add_vline(x=d.n_ribs, line_dash="dash", line_color="#c0392b")
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=30, b=10), legend=dict(x=0.35, y=0.05),
                          title=dict(text=f"Perdita della rete tra le costole a {f * 1000:.0f} MHz", font=dict(size=13)),
                          xaxis_title="costole intere" + (" (+ altrettante mezze)" if half else ""),
                          yaxis_title="dB")
        fig.update_layout(height=430)
        st.plotly_chart(fig, width="stretch", key="db_loss")
    with c[1]:
        st.markdown("**Distinta materiali**")
        st.dataframe([{"Pezzo": a, "Quantità": b, "Dimensioni": cc} for a, b, cc in db.bill_of_materials(d)],
                     hide_index=True, width="stretch", height=430)

    st.subheader("Profilo delle costole")
    st.caption(f"Y = X² / (4 · {d.F_rib / 10:.2f} cm). «Lungo la costola» è la distanza da segnare sul tubo dritto, "
               f"dal capo dentro il mozzo (r = {d.r_in / 10:.1f} cm), prima di curvarlo: ogni segno deve finire alla "
               f"sua profondità sulla dima.")
    st.dataframe([{"r (cm)": round(q["r"] / 10, 1), "Y profondità (cm)": round(q["z"] / 10, 2),
                   "sotto il piano del bordo (cm)": round(q["below_rim"] / 10, 2),
                   "lungo la costola (cm)": "" if q["s"] is None else f"{q['s'] / 10:.1f}",
                   "pendenza (°)": round(q["slope"], 1)} for q in db.profile_table(d)],
                 hide_index=True, width="stretch", height=320)
    st.subheader("Dima da tracciare a grandezza reale")
    tt = db.template_table(d)
    L_b, H_b = tt["board"]
    st.caption(f"Su un pannello di almeno {L_b / 10:.0f} × {H_b / 10:.0f} cm con un bordo dritto, che sta "
               f"{tt['edge'] / 10:g} cm sotto il vertice: a ogni stazione X, misurata sempre dall'asse lungo il bordo, "
               f"si segnano con la squadra l'altezza R (linea della rete) e D (dorso della costola, dove si taglia la "
               f"dima); un chiodino su ogni punto e un listello flessibile danno la curva. Il disegno quotato con le "
               f"istruzioni è nella seconda pagina dei disegni PDF.")
    st.dataframe([{"X (cm)": f"{q['x'] / 10:g}", "rete R (cm)": f"{q['front'] / 10:.2f}",
                   ("dima D (cm)" if d.rib_kind == "tube" else "dorso piastra (cm)"):
                       "—" if q["back"] is None else f"{q['back'] / 10:.2f}",
                   "lungo la costola (cm)": "" if q["s"] is None else f"{q['s'] / 10:.1f}"} for q in tt["rows"]],
                 hide_index=True, width="stretch", height=300)
    c = st.columns(2)
    with c[0]:
        st.markdown("**Anelli e puntoni**")
        st.dataframe([{"": "anello", "r (cm)": round(g["r"] / 10, 1), "profondità (cm)": round(g["z"] / 10, 2),
                       "lungo la costola (cm)": round(g["s"] / 10, 1),
                       "lunghezza (cm)": f"{g['circ'] / 10:.1f} (oppure {g['ribs']} × {g['chord'] / 10:.1f})"}
                      for g in db.ring_table(d)] +
                     [{"": "puntone", "r (cm)": round(t["r"] / 10, 1), "profondità (cm)": round(t["z"] / 10, 2),
                       "lungo la costola (cm)": round(t["s"] / 10, 1),
                       "lunghezza (cm)": f"{t['L'] / 10:.1f} × {t['n']}, {t['ang_axis']:.1f}° dall'asse"}
                      for t in db.strut_table(d)] +
                     [{"": "gamba del feed", "r (cm)": round(d.R / 10, 1), "profondità (cm)": round(d.depth / 10, 2),
                       "lungo la costola (cm)": round(s["rib_full"] / 10, 1),
                       "lunghezza (cm)": f"{lg['L'] / 10:.1f} × {lg['n']}"}],
                     hide_index=True, width="stretch")
    with c[1]:
        g = db.gore(d)
        st.markdown("**Spicchio di rete**")
        st.caption(f"{d.n_ribs} spicchi uguali, da costola intera a costola intera: lunghi {g['len'] / 10:.1f} cm, "
                   f"larghi {g['w_in'] / 10:.1f} cm al mozzo e {g['w_rim'] / 10:.1f} cm al bordo, più "
                   f"{d.gore_overlap_mm / 10:g} cm per lato che si appoggiano sulla costola. La rete va tesa bene e "
                   f"bloccata sulle costole ({db.fix_note(d)}): il calcolo dell'errore la considera dritta da costola "
                   f"a costola.")
        gf = go.Figure()
        # lying down (length along x): standing up, a long narrow gore was a thin sliver in a wide frame (9/12)
        gf.add_trace(go.Scatter(y=list(g["half"] + d.gore_overlap_mm) + list(-(g["half"] + d.gore_overlap_mm))[::-1],
                                x=list(g["y"]) + list(g["y"])[::-1], fill="toself", mode="lines",
                                line=dict(color="#7f8c8d"), fillcolor="rgba(149,165,166,0.3)", hoverinfo="skip"))
        gf.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10), showlegend=False,
                         yaxis=dict(scaleanchor="x", title="mm", constrain="domain"), xaxis=dict(title="mm", constrain="domain"))
        st.plotly_chart(gf, width="stretch", key="db_gore")

    st.subheader("Dettagli costruttivi")
    st.caption("Mozzo a raggiera: le costole si serrano tra due piastre con due bulloni ciascuna (K2RIW, IK3GHY); "
               "anelli sotto le costole con una squadretta; rete sovrapposta sopra la costola e bloccata come scelto "
               "in «Fissaggio della rete» (le fascette col sole si rompono); puntoni con i capi schiacciati e un "
               "bullone.")
    st.image(_details_png(json.dumps(asdict(d))), width="stretch")

    st.subheader("Spesa, pesi e vento")
    sl = db.shopping_list(d)
    mech = db.rib_mechanics(d)
    m = st.columns(5)
    m[0].metric("Peso della parabola", f"{sl['total_kg']:.1f} kg", help="costole, anelli, puntoni, gambe, mozzo, rete e "
                                                                        "viteria; senza feed e senza palo")
    m[1].metric("Peso della rete", f"{sl['mesh_kg']:.1f} kg")
    m[2].metric("Rete netta / da comprare", f"{sl['mesh_net_m2']:.1f} / {sl['mesh_buy_m2']:.1f} m²")
    m[3].metric("Barre (6 m)", f"{sl['bars']}", help=f"{sl['metres']:.1f} m di {db.section_name(d)}")
    m[4].metric("Freccia della punta di una costola", f"{mech['tip_mm']:.1f} mm",
                help=f"peso proprio + rete, parabola rivolta all'orizzonte; ammessa {mech['tol_mm']:.1f} mm (λ/50, "
                     f"al massimo 3 mm). Stima, senza vento.")
    if not mech["ok"]:
        st.warning(f"La punta delle costole si piega {mech['tip_mm']:.1f} mm, più di {mech['tol_mm']:.1f} mm: usa una "
                   f"sezione più robusta o aggiungi una fila di puntoni.")
    st.dataframe([{"Voce": a, "Quantità": b, "Note": c_, "kg": round(k, 2)} for a, b, c_, k in sl["rows"]],
                 hide_index=True, width="stretch")
    st.markdown("**Vento (stima)**")
    phi = db.mesh_solidity(d)
    st.dataframe([{"vento (km/h)": w["v"], "pressione (Pa)": round(w["q"]),
                   "forza sulla parabola a rete (N)": round(w["F_mesh_N"]), "(kgf)": round(w["kgf"]),
                   "parabola piena, per confronto (N)": round(w["F_solid_N"])} for w in db.wind_load(d)],
                 hide_index=True, width="stretch")
    st.caption(f"Rete con il {100 * phi:.0f} % di superficie piena (maglia {d.mesh_g_mm:g} mm, filo {d.mesh_d_mm:g} mm), "
               f"più costole e puntoni. Parabola di fronte al vento, coefficiente 1,4 per la parabola piena.")
    st.error(db.DISCLAIMER)

    st.subheader("Piano di taglio della rete")
    st.markdown("**Scegli come tagliare la rete**: ogni opzione è una disposizione diversa degli spicchi sulla "
                "striscia di rotolo (in verde), dalla più conveniente.")
    shown = opts
    for r0 in range(0, len(shown), 4):
        cols = st.columns(4)
        for j, o in enumerate(shown[r0:r0 + 4]):
            k = r0 + j
            with cols[j]:
                st.markdown(f"**Opzione {k + 1}**" + (" ⭐" if k == 0 else ""))
                st.image(_strip_png(json.dumps(asdict(replace(d, roll_w_mm=o["w_cm"] * 10.0, gore_split=o["split"]))),
                                    max(x["w_cm"] for x in shown)), width="stretch")
                st.caption(("foglio" if "fogli" in stock and not o.get("typed") else "rotolo")
                           + f" {o['w_cm']} cm" + (" (la tua larghezza)" if o.get("typed") else "") + ", spicchi "
                           f"{'interi' if o['split'] == 'interi' else 'in due metà (cucite)'}: "
                           f"{o['m2']:.1f} m² ({o['roll_m']:.1f} m), scarto {100 * o['waste']:.0f} %")
    st.radio("Opzione scelta", ids, key="db_cutopt", horizontal=True,
             format_func=lambda v: f"Opzione {ids.index(v) + 1}")
    cp = db.cutting_plan(d)
    m = st.columns(4)
    m[0].metric("Spicchi da tagliare", f"{cp['pieces']}" + (" mezzi" if cp["halves"] else ""))
    m[1].metric("Spicchi per striscia", f"{cp['per_strip']}")
    m[2].metric("Rete da comprare", f"{cp['roll_len'] / 1000:.1f} m × {cp['roll_w'] / 10:g} cm")
    ref = db._cutting_plan(replace(d, gore_split="interi"), 20.0, False)
    m[3].metric("Scarto", f"{100 * cp['waste']:.0f} %",
                delta=(f"{100 * (cp['waste'] - ref['waste']):.0f} % rispetto agli spicchi interi"
                       if cp["halves"] and ref["fits"] and ref["waste"] > cp["waste"] + 0.005 else None),
                delta_color="inverse")
    st.plotly_chart(db.fig_cutting(d), width="stretch", key="db_cut")
    st.markdown("**Come si taglia**\n\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(db.cutting_steps(d), 1)))

    st.subheader("File per costruirla")
    js = json.dumps(asdict(d))
    name = f"parabola_rete_{d.D_mm / 10:.0f}cm_fD{d.fD:.2f}_{d.n_ribs}costole".replace(".", "")
    c = st.columns(4)
    c[0].download_button("📏 Costola / dima DXF (1:1)", db.rib_dxf(d), file_name=f"{name}_costola.dxf",
                         mime="application/dxf", key="db_dl_rib")
    c[1].download_button("🕸️ Spicchio di rete DXF (1:1)", db.gore_dxf(d), file_name=f"{name}_spicchio.dxf",
                         mime="application/dxf", key="db_dl_gore")
    c[2].download_button("⚙️ Piastra del mozzo DXF", db.hub_dxf(d), file_name=f"{name}_mozzo.dxf",
                         mime="application/dxf", key="db_dl_hub")
    c[3].download_button("✂️ Piano di taglio della rete DXF", db.cutting_dxf(d), file_name=f"{name}_taglio_rete.dxf",
                         mime="application/dxf", key="db_dl_cut")
    c = st.columns(4)
    c[0].download_button("📊 Profilo ogni cm (CSV)", db.profile_csv(d), file_name=f"{name}_profilo.csv",
                         mime="text/csv", key="db_dl_csv")
    c[1].download_button("🧾 Distinta materiali (CSV)", db.bom_csv(d), file_name=f"{name}_distinta.csv",
                         mime="text/csv", key="db_dl_bomcsv")
    c[2].download_button("🧾 Distinta materiali (PDF)", _bom_pdf(js, _by()), file_name=f"{name}_distinta.pdf",
                         mime="application/pdf", key="db_dl_bompdf")
    if st.button("📄 Prepara disegni PDF e pacchetto", key="db_pdf_go",
                 help="con la dima 1:1 su fogli A4 per le parabole fino a 150 cm"):
        with st.spinner("Preparo i PDF…"):
            S["db_files"] = (js + _by(), _pdf(js, _by()), _a4(js, _by()) if d.D_mm <= db.A4_MAX_D else None, _zip(js, _by()))
    files = S.get("db_files")
    c = st.columns(4)
    if files and files[0] == js + _by():
        c[0].download_button("📄 Disegni PDF", files[1], file_name=f"{name}_disegni.pdf", mime="application/pdf",
                             key="db_dl_pdf")
        if files[2] is not None:
            c[1].download_button("🖨️ Dima 1:1 su fogli A4 (PDF)", files[2], file_name=f"{name}_dima_A4.pdf",
                                 mime="application/pdf", key="db_dl_a4",
                                 help="stampare al 100 % (senza adattare alla pagina), controllare la barra da 100 mm "
                                      "e unire i fogli con le crocette")
        c[2].download_button("📦 Tutto in uno zip", files[3], file_name=f"{name}.zip", mime="application/zip",
                             key="db_dl_zip")
    elif files:
        c[1].caption("Hai cambiato i dati: prepara di nuovo i PDF.")
