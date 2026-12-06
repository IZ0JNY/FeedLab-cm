# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""cm-FeedLab's own glossary groups, shown after the common ones of FeedLab-core (`feedlab_core.glossary`):
the septum feed and the home-built mesh dish on ribs, which only exist at 23–3 cm.

    from feedlab_core import glossary
    from feedlab import glossary_cm
    glossary.render(st, extra=glossary_cm.GROUPS)

Same shape as `glossary.GROUPS`; both languages written out in full.
"""
from __future__ import annotations

GROUPS = [
    ("septum",
     {"it": "Feed septum", "en": "Septum feed"},
     {"it": "La polarizzazione circolare senza ibrido (scheda 🌀 Feed septum).",
      "en": "Circular polarization without a hybrid (🌀 Septum feed tab)."},
     [
         ({"it": "Septum (setto a gradini)", "en": "Septum (stepped septum)"},
          {"it": "Una **lamiera tagliata a gradini** che divide la guida in due metà, ognuna con la sua sonda e il "
                 "suo connettore. I gradini trasformano l'onda lineare di ciascuna metà in un'onda a "
                 "**polarizzazione circolare** all'uscita della guida: così il feed dà RHCP su una porta e LHCP "
                 "sull'altra senza un ibrido esterno. Le misure dei gradini (lunghezza × altezza) si leggono dal "
                 "fondo verso la bocca e scalano con λ.",
           "en": "A **sheet cut in steps** that splits the waveguide into two halves, each with its own probe and "
                 "connector. The steps turn the linear wave of each half into a **circularly polarized** wave at the "
                 "guide output: the feed gives RHCP on one port and LHCP on the other without an external hybrid. "
                 "The step dimensions (length × height) are read from the back wall towards the mouth and scale "
                 "with λ."}, None),
         ({"it": "Polarizzazione circolare, RHCP e LHCP", "en": "Circular polarization, RHCP and LHCP"},
          {"it": "Il campo elettrico **ruota** mentre l'onda avanza, invece di oscillare su una linea. **RHCP** "
                 "(destra) e **LHCP** (sinistra) dicono il senso di rotazione, secondo la convenzione IEEE guardando "
                 "nella direzione in cui l'onda si allontana. In EME si trasmette in un senso e l'eco torna nel "
                 "senso opposto, perché la Luna inverte la rotazione: per questo il septum ha due porte.",
           "en": "The electric field **rotates** as the wave travels, instead of oscillating along a line. **RHCP** "
                 "(right-hand) and **LHCP** (left-hand) give the sense of rotation, following the IEEE convention "
                 "looking in the direction the wave moves away. In EME one sense is transmitted and the echo comes "
                 "back in the opposite sense, because the Moon reverses the rotation: that is why the septum has "
                 "two ports."}, None),
         ({"it": "Isolamento tra le porte (S21)", "en": "Port isolation (S21)"},
          {"it": "Quanta potenza passa da una porta all'altra: **isolamento = −S21 in dB**. Con 25 dB di "
                 "isolamento arriva sulla porta di ricezione un trecentesimo della potenza trasmessa. Più è alto, "
                 "meglio è protetto il preamplificatore e più pulite sono le due polarizzazioni.",
           "en": "How much power goes from one port to the other: **isolation = −S21 in dB**. With 25 dB of "
                 "isolation the receive port gets one three-hundredth of the transmitted power. The higher it is, "
                 "the better the preamplifier is protected and the cleaner the two polarizations are."}, None),
         ({"it": "Rapporto assiale (AR)", "en": "Axial ratio (AR)"},
          {"it": "Dice quanto la polarizzazione circolare è **davvero circolare**: è il rapporto tra l'asse maggiore "
                 "e quello minore dell'ellisse descritta dal campo, in dB. **0 dB** = cerchio perfetto; 1–2 dB è "
                 "un buon feed; più cresce, più potenza finisce nella polarizzazione opposta.",
           "en": "It says how **truly circular** the circular polarization is: the ratio between the major and the "
                 "minor axis of the ellipse traced by the field, in dB. **0 dB** = perfect circle; 1–2 dB is a good "
                 "feed; the higher it gets, the more power ends up in the opposite polarization."}, None),
         ({"it": "Sonda", "en": "Probe"},
          {"it": "Il tratto di **conduttore centrale del connettore** (N o SMA) che entra nella guida e la eccita. "
                 "Contano la **lunghezza** della sonda e la **distanza dal fondo** (circa λg/4): si rifila la sonda "
                 "per avere il minimo S11.",
           "en": "The piece of the **connector's centre conductor** (N or SMA) that enters the waveguide and "
                 "excites it. What matters is the probe **length** and its **distance from the back wall** (about "
                 "λg/4): the probe is trimmed for minimum S11."}, None),
         ({"it": "Choke", "en": "Choke"},
          {"it": "Un **anello a tazza** intorno alla bocca del feed, profondo circa λ/4. Allarga il lobo nel piano "
                 "giusto e lo rende più uguale nei due piani, così il feed si adatta a parabole meno profonde "
                 "(f/D più alto) e lo spillover cala.",
           "en": "A **cup-shaped ring** around the feed mouth, about λ/4 deep. It shapes the pattern, making it "
                 "more equal in the two planes, so the feed suits shallower dishes (higher f/D) and the "
                 "spillover drops."}, None),
         ({"it": "Adattatore a sella", "en": "Saddle adapter"},
          {"it": "Un piccolo pezzo di alluminio, piano da un lato e curvo come il tubo dall'altro, che fa "
                 "appoggiare la **flangia quadra del connettore** sulla guida tonda (OM6AA). In alternativa si "
                 "spiana il tubo nel punto del connettore.",
           "en": "A small aluminium part, flat on one side and curved like the tube on the other, that lets the "
                 "**square connector flange** sit on the round waveguide (OM6AA). Alternatively the tube is "
                 "milled flat where the connector goes."}, None),
     ]),
    ("meshdish",
     {"it": "Parabola a rete", "en": "Mesh dish"},
     {"it": "Costruirsi la parabola su costole (scheda 🕸️ Costruisci la parabola).",
      "en": "Building the dish on ribs (🕸️ Build the dish tab)."},
     [
         ({"it": "Costole e mezze costole", "en": "Ribs and half ribs"},
          {"it": "Le **costole** sono i tubi o profilati curvati a parabola, disposti a raggiera come i raggi del "
                 "sole e serrati sul mozzo: danno la forma alla rete. Il profilo è **Y = X² / (4F)**. Le **mezze "
                 "costole** partono da un anello e arrivano al bordo, tra due costole intere: dimezzano il varco "
                 "della rete dove è più largo, con meno materiale.",
           "en": "The **ribs** are tubes or sections bent to the parabola, arranged like the rays of the sun and "
                 "clamped on the hub: they give the mesh its shape. The profile is **Y = X² / (4F)**. The **half "
                 "ribs** go from a ring to the rim, between two full ribs: they halve the mesh gap where it is "
                 "widest, with less material."}, None),
         ({"it": "Mozzo a raggiera", "en": "Radial hub"},
          {"it": "Il centro della parabola: **due piastre** che stringono il capo di ogni costola con due bulloni. "
                 "Al centro c'è il foro per il palo.",
           "en": "The centre of the dish: **two plates** that clamp the end of every rib with two bolts. The "
                 "centre has the hole for the mast."}, None),
         ({"it": "Anelli e puntoni", "en": "Rings and struts"},
          {"it": "Gli **anelli** collegano le costole (quello del bordo e quelli intermedi) e le tengono alla "
                 "distanza giusta. I **puntoni** vanno dalle costole a un nodo sull'asse dietro il vertice: "
                 "irrigidiscono la parabola e riducono la freccia delle costole.",
           "en": "The **rings** join the ribs (the rim ring and the intermediate ones) and keep them at the right "
                 "spacing. The **struts** go from the ribs to a node on the axis behind the vertex: they stiffen "
                 "the dish and reduce the rib deflection."}, None),
         ({"it": "Spicchio di rete e sormonto", "en": "Mesh gore and overlap"},
          {"it": "Lo **spicchio** è il pezzo di rete che va da una costola alla successiva, stretto al mozzo e "
                 "largo al bordo. Il **sormonto** è quanto lo spicchio sborda sulla costola per bloccarlo e "
                 "sovrapporlo al vicino. Si possono tagliare spicchi interi o **in due metà** cucite, disposte "
                 "testa-coda nel rotolo per sprecare meno rete.",
           "en": "The **gore** is the piece of mesh that goes from one rib to the next, narrow at the hub and wide "
                 "at the rim. The **overlap** is how far the gore extends over the rib to fix it and lap it over "
                 "its neighbour. Gores can be cut whole or **in two halves** sewn together, laid head to tail on "
                 "the roll to waste less mesh."}, None),
         ({"it": "Errore della rete tra le costole", "en": "Mesh error between the ribs"},
          {"it": "Tra due costole la rete tesa resta **dritta**, non curva: la superficie si scosta dalla "
                 "parabola e fa una parabola di focale un po' più corta. L'errore rms entra nella formula di "
                 "**Ruze** come perdita di guadagno; più costole (o mezze costole) lo riducono. cm-FeedLab sceglie "
                 "il numero di costole perché la perdita resti **≤ 0,1 dB**.",
           "en": "Between two ribs the tensioned mesh stays **straight**, not curved: the surface departs from the "
                 "parabola and forms a parabola of slightly shorter focal length. The rms error goes into the "
                 "**Ruze** formula as a gain loss; more ribs (or half ribs) reduce it. cm-FeedLab picks the number "
                 "of ribs so that the loss stays **≤ 0.1 dB**."}, None),
         ({"it": "Dima", "en": "Template (jig)"},
          {"it": "La sagoma a grandezza reale su cui si **curvano le costole**. Si traccia su un pannello partendo "
                 "da un **bordo dritto**: a ogni stazione X (ogni 10 cm dall'asse) si segnano le altezze **R** "
                 "(linea della rete) e **D** (dorso della costola), si appoggia un listello flessibile sui chiodini "
                 "e si taglia lungo D.",
           "en": "The full-size shape on which the **ribs are bent**. It is drawn on a board starting from a "
                 "**straight edge**: at every station X (every 10 cm from the axis) the heights **R** (mesh line) "
                 "and **D** (back of the rib) are marked, a flexible batten is laid on small nails and the board "
                 "is cut along D."}, None),
         ({"it": "Freccia della costola", "en": "Rib deflection"},
          {"it": "Quanto la punta di una costola **si piega** sotto il peso suo e della rete, con la parabola "
                 "rivolta all'orizzonte. cm-FeedLab la confronta con **λ/50** (al massimo 3 mm): oltre, serve una "
                 "sezione più robusta o una fila di puntoni in più.",
           "en": "How much the tip of a rib **bends** under its own weight and the mesh, with the dish pointing at "
                 "the horizon. cm-FeedLab compares it with **λ/50** (3 mm at most): beyond that, a stiffer section "
                 "or another row of struts is needed."}, None),
         ({"it": "Fuoco della rete", "en": "Mesh focus"},
          {"it": "Il fuoco della parabola fatta davvero dalla rete tesa, un po' **più vicino** al vertice di F. Il "
                 "centro di fase del feed va messo lì: cm-FeedLab dà la distanza nei risultati.",
           "en": "The focus of the parabola actually formed by the tensioned mesh, slightly **closer** to the "
                 "vertex than F. The feed phase centre goes there: cm-FeedLab gives the distance in the results."},
          None),
     ]),
]
