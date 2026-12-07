# cm-FeedLab — modifiche per la prossima release (dopo la 0.6)

Elenco delle modifiche già unite in `main` dopo la release **v0.6** (6/12/2026) e non ancora pubblicate.
Si pubblicano alzando la versione in `pyproject.toml` e `feedlab/__init__.py` (vedi «Come si pubblica» in fondo).
Ogni voce dice cosa cambia, perché e come è stata provata.

| # | Modifica | Stato |
|---|---|---|
| 1 | Scheda «🌀 Feed septum» tolta a 6 cm | ✅ in `main`, da pubblicare |
| 2 | Avviso nella scheda septum a 6 cm (PR 23) | ✅ in `main`, sostituito dalla voce 1 |
| 3 | Manuali IT/EN: tutorial 4, simulazione feed + parabola con openEMS o CST (§18.4) | ✅ in `main`, da pubblicare |
| 4 | Nome e nominativo al primo avvio, «Progettato da» in PDF, DXF e progetti | ✅ in `main` (PR 26), da pubblicare |
| 5 | «📘 Apri esempio»: un feed per banda dal repository pubblico (`esempi/`) | ✅ in `main` (PR 26), da pubblicare |
| 6 | Misure della parabola: valori fuori limite spiegati, diametro fino a 15 m | ✅ in `main`, da pubblicare |
| 7 | Credits come mm-FeedLab: tabella delle bande IEEE, titolo, pulsante donazioni tradotto | ✅ in `main`, da pubblicare |
| 8 | Campi numerici presi senza Enter; limiti spiegati anche negli altri campi | ✅ in `main`, da pubblicare |
| 9 | Rotella sui grafici 3D: scorre la pagina anche dopo aver cambiato banda (23–6 cm) | ✅ in `main`, da pubblicare |
| 10 | Parabola a rete: anelli pressori davanti alla rete e fino a che frequenza va la rete | ✅ in `main`, da pubblicare |

---

## 1. Scheda «🌀 Feed septum» tolta a 6 cm

**Cosa cambia.** Con la banda 6 cm (5760 MHz) nella barra laterale, la scheda **🌀 Feed septum** non compare più
nell'elenco delle schede: non si vede il pulsante, non c'è nessun avviso e non si genera nessun file. A 23, 13 e 9 cm
la scheda resta com'è. A 3 cm (10 GHz) cm-FeedLab usa già l'interfaccia di FeedLab, che non ha la scheda septum.
Senza banda scelta la scheda resta visibile e la sua tendina «Frequenza» offre solo 23, 13 e 9 cm.

**Perché.** Nella v0.6 il septum era già tolto dalla lista dei feed e dalla procedura guidata a 6 cm, ma la
scheda restava raggiungibile: aprendola a 6 cm cm-FeedLab progettava comunque un septum OM6AA a 5760 MHz e dava tutti
i suoi file (setto DXF, sviluppo guida DXF, disegno PDF, pacchetto STEP/STL, script openEMS a 2 porte, macro CST).
Erano file di un feed che a 6 cm non è proposto. Ivan (6/12/2026): il septum c'è solo a 23, 13 e 9 cm, «TOGLILA».

**Come è fatto.** In `feedlab/app.py` la scheda resta nell'elenco (così il suo numero, `SEPTUM_TAB`, usato dai
pulsanti «🌀 Vai a Feed septum», non cambia), ma a 6 cm il suo pulsante è nascosto con una regola CSS e il suo
contenuto non viene disegnato. Il limite è `septum.available()` (fino a 3,6 GHz), lo stesso della lista dei feed.
In `feedlab/app_septum.py` la tendina delle bande senza progetto non ha più i 6 cm.

**Come è provata.** Test `tests/test_septum.py::test_septum_tab_only_on_23_13_9_cm`. Nel browser (server locale),
a 23, 13, 9, 6 e 3 cm: elenco delle schede visibili (septum presente solo a 23, 13 e 9 cm), clic su ogni scheda,
nessun errore e nessuna pagina bianca.

---

## 2. Avviso nella scheda septum a 6 cm (PR 23) — sostituito

**Cosa era.** Prima correzione dello stesso difetto (PR 23): a 6 cm la scheda septum mostrava solo l'avviso «Il
feed septum c'è solo a 23, 13 e 9 cm» al posto del progetto e dei file.

**Perché è cambiata.** Ivan non vuole la scheda a 6 cm, nemmeno con l'avviso: la voce 1 la toglie del tutto. Il
testo dell'avviso è stato tolto anche dal catalogo IT/EN. Resta solo la tendina delle bande senza i 6 cm.

---

## 3. Manuali IT/EN: tutorial 4, simulazione feed + parabola (§18.4)

**Cosa cambia.** Nuovo capitolo **18.4 Tutorial 4: progettare il feed ed esportare la simulazione feed + parabola
(openEMS o CST)** nel manuale italiano e in quello inglese (18.4 *Design the feed and export the feed + dish
simulation*). Venti passi con le schermate: feed KB2SA a 1296 MHz su parabola da 190 cm f/D 0,35, sottoscheda
⑥ (banda, celle, posizione del feed −65 mm, due sonde, elevazione di lavoro 30°), stima di celle/RAM/durata,
download dello script openEMS e della macro CST, contenuto degli zip, comandi (`--preview`, `--port 2`,
`--antc --elev N`), passi in CST (Run Macro, Time Domain Solver, Farfield > Combine, export ASCII, `antc_feedlab.py`),
rilettura in ④ Risultati (results.json o campo lontano CST, G/T da 0° a 90°, CSV) e confronto con l'esempio
`examples/kb2sa_1900`. Il passo 13 del tutorial 1 e il capitolo 19 rimandano al nuovo tutorial.

**Perché.** Ivan (6/12/2026): «c'è un tutorial su come si progetta un feed e si esportano simulazioni con parabola
nel manuale?». C'erano solo la descrizione della scheda (§12.6) e una riga nel tutorial 1.

**Come è provato.** Gli zip sono stati scaricati dall'app (Playwright, 23 cm, KB2SA): `kb2sa_1p296GHz_openems_el30.zip`
(sim_kb2sa.py, feed.json, LEGGIMI) e `kb2sa_1p296GHz_cst_el30.zip` (.bas, antc_feedlab.py, feed.json, LEGGIMI); gli
script Python compilano; `antc_feedlab.py` sul campo lontano di `examples/kb2sa_1900` dà a 30° T antenna 20,5 K,
Tsys 47,3 K, G/T 8,90 dB/K, i numeri scritti nel tutorial. PDF rigenerati e controllati pagina per pagina.

---

## 4. Nome e nominativo al primo avvio («Progettato da»)

**Cosa cambia.** Al primo avvio si apre la finestra **👤 Nome e nominativo**, che spiega a cosa servono: nome e
nominativo compaiono nel cartiglio di ogni disegno PDF (riga «Progettato da»; in basso a destra nelle tavole di setto
e parabola a rete), in ogni DXF (riga «Progettato da: …», solo ASCII) e nel campo `designer` dei file di progetto.
Aprendo un progetto la barra laterale scrive «Progetto di …». Si cambiano con il pulsante **👤 Nome e nominativo**
della barra laterale. Testi IT/EN. Salvati in `author.json` nella cartella delle impostazioni.

**Perché.** Ivan (6/12/2026): chi riceve un disegno o un progetto condiviso deve sapere chi l'ha fatto.

**Come è fatto.** Codice comune in FeedLab-core (`feedlab_core/author.py`, stesso comportamento in mm-FeedLab);
in cm-FeedLab: cartigli di `feedlab/drawing.py` e `feedlab_x/drawing.py`, DXF di setto, parabola a rete e lamiere,
`project.build`. Le cache dei PDF di setto e parabola a rete hanno il nome nella chiave (un nome nuovo si vede subito).

**Come è provata.** `tests/test_author_examples.py`, `core/tests/test_author.py`; nel browser: finestra al primo
avvio, salvataggio, PDF del feed, report completo, disegni della parabola a rete, setto DXF/PDF, DXF costola, mozzo,
taglio rete, file di progetto scaricati e controllati (nome presente, DXF letti con ezdxf).

---

## 5. «📘 Apri esempio» dal repository pubblico

**Cosa cambia.** Pulsante **📘 Apri esempio** in alto nella barra laterale: elenco scaricato da
`esempi/index.json` (raw.githubusercontent), un feed per banda (1296, 2320, 3400, 5760, 10368 MHz, autore Ivan
IZ0JNY), con efficienza, guadagno e G/T; «📂 Apri» lo apre. Gli esempi non sono nell'installer: si aggiornano
cambiando la cartella `esempi/` (rigenerabile con `python tools/build_examples.py`). Senza rete: messaggio con
l'indirizzo della cartella e «🔄 Riprova». L'esempio a 3 cm aperto dall'interfaccia 23-6 cm (e viceversa) passa
da solo all'altra interfaccia.

**Come è provata.** `tests/test_author_examples.py` (indice, file, URL raw, passaggio tra interfacce); nel browser
tutti e cinque gli esempi aperti, nessun errore.

---

## 6. Misure della parabola: valori fuori limite spiegati, diametro fino a 15 m

**Cosa cambia.** Nella procedura guidata, se in una misura della parabola (diametro, f/D, focale, profondità, maglia
della rete, precisione RMS…) si scrive un valore fuori dai limiti, cm-FeedLab mette il limite più vicino nel campo e
sotto scrive un avviso giallo: per esempio «5000 cm è più del massimo ammesso (1500 cm): ho messo 1500 cm. Valori
ammessi: da 10 a 1500 cm». Il «?» di ogni campo dice sempre i valori ammessi. Il diametro a primo fuoco arriva ora a
**1500 cm (15 m)** invece di 2000 cm (Ivan, 7/12/2026: «fino a 15m»).

**Perché.** Ivan (7/12/2026) ha scritto 5000 nel diametro e premuto Invio: il campo diventava rosso con un'icona e il
valore veniva buttato via senza nessuna spiegazione (Streamlit rifiuta i valori oltre `max_value` e lo dice solo in un
suggerimento sull'icona).

**Come è fatto.** In `feedlab/app.py` la funzione `_dn` non passa più i limiti a Streamlit: li controlla una funzione
`on_change`, che mette il limite nel campo e lascia il messaggio. Nella scheda «Costruisci la parabola» i valori
proposti per mozzo e nodo dei puntoni restano nei loro limiti anche con parabole oltre 18 m (prima davano un errore
rosso nella pagina).

**Come è provata.** Nel browser (server locale, interfaccia inglese, 23 cm): 5000 cm → 1500 cm con avviso (barra
laterale «D 1500 cm», «Trova il feed migliore» funziona, nessun errore nelle altre schede);
1 cm → 10 cm con avviso. Test `test_i18n`, `test_language_consistency`, `test_dish_build`, `test_app_smoke` passati.
Anteprime in `/mnt/project-files/diametro-anteprime/`.

---

## 7. Credits come mm-FeedLab: tabella delle bande IEEE, titolo, pulsante donazioni tradotto

**Cosa cambia.** La scheda **ℹ️ Credits** (e la finestra Credits della barra laterale) ha ora la stessa forma di
quella di mm-FeedLab 0.5:
- titolo «cm-FeedLab — Laboratorio di Progettazione di feed/illuminatori a microonde» (in inglese «Microwave
  Feed/Illuminator Design Lab»), al posto di «feed per parabole a 23, 13, 9, 6 e 3 cm»;
- nuova tabella **«Bande di lavoro (IEEE Std 521-2019)»** con Banda, Frequenza, Banda IEEE e Intervallo IEEE:
  23 cm 1,296 GHz **L** (1–2 GHz), 13 cm 2,320 / 2,304 GHz **S** (2–4 GHz), 9 cm 3,400 GHz **S** (2–4 GHz),
  6 cm 5,760 GHz **C** (4–8 GHz), 3 cm 10,368 GHz **X** (8–12 GHz), con la nota sotto come in mm-FeedLab;
- in inglese il pulsante donazioni diceva «Donate with PayPal (Platino, any amount)»: ora «(Platinum, any amount)»
  come in mm-FeedLab (cm-FeedLab ha la lingua in `feedlab.i18n`, il riquadro del core la leggeva da `feedlab_core.i18n`);
- Luis CT1DMK: «feedback e prove di FeedLab (0.4.32)» come in mm-FeedLab (la 0.4.32 era del FeedLab originale).

**Perché.** Ivan (7/12/2026) ha mandato i Credits di mm-FeedLab 0.5: «potremmo farlo anche con le bande di cm-FeedLab».

**Come è fatto.** `feedlab/credits.py`: `IEEE_BANDS` e `ieee_bands_md()` come in mm-FeedLab; testi inglesi in
`feedlab/i18n_catalog.py`; `feedlab/donate.py` passa la lingua al riquadro del core. Il core non cambia.

**Come è stato provato.** Scheda Credits aperta nel browser (Playwright) in inglese, prima e dopo, accanto a quella
di mm-FeedLab 0.5; `test_i18n` passato. Anteprime in `/mnt/project-files/credits-anteprime/`.

---

## 8. Campi numerici presi senza Enter; limiti spiegati anche negli altri campi

**Cosa cambia.** In tutti i campi numerici dell'app (tutte le bande, 3 cm compreso) il valore scritto viene preso da
solo circa un secondo dopo l'ultimo tasto, senza premere Enter e senza uscire dal campo; la scritta «Press Enter to
apply» non compare più. Nei campi numerici che non hanno già l'avviso della voce 6, un valore fuori dai limiti non
viene più scartato in silenzio (campo rosso e valore vecchio): viene preso al limite più vicino e sotto il campo una
riga rossa dice minimo, massimo e valore usato.

**Perché.** Ivan (7/12/2026): «puoi fare che lo prende senza che devo mettere enter?».

**Come è fatto.** Codice comune in FeedLab-core, `feedlab_core/numinput.py` (vale anche per mm-FeedLab, che usa il
proxy del core): il proxy `i18n.wrap` passa ogni `number_input` a `numinput.call` (limiti controllati in Python,
non da Streamlit) e a ogni `set_page_config` mette lo script che applica il valore dopo la pausa
(`numinput.install`). In cm-FeedLab `feedlab/i18n.py` e `feedlab_x/i18n.py` chiamano le stesse funzioni.

**Come è provata.** `core/tests/test_numinput.py` e tutti i test dell'app (1204 passati). Nel browser (server
locale): diametro 450 scritto senza Enter → dopo un secondo la barra laterale dice D 450 cm.

---

## 9. Rotella sui grafici 3D: scorre la pagina (23–6 cm)

**Cosa cambia.** Su tutti i grafici 3D dell'interfaccia 23–6 cm (Procedura guidata, Lobo 3D, Modello 3D, Feed
septum, Costruisci la parabola, openEMS) la rotella scorre la pagina, **Ctrl + rotella** (⌘ + rotella su Mac) fa lo
zoom, trascinando si ruota. Così era già scritto nelle didascalie, ma funzionava solo fino al primo cambio nella
barra laterale.

**Perché.** Ivan (7/12/2026), scheda «🕸️ Costruisci la parabola»: scorrendo la pagina la rotella finiva sul 3D della
parabola e lo ingrandiva invece di scorrere. Causa: lo script che intercetta la rotella viveva nell'iframe di un
componente Streamlit; scelta la banda, Streamlit ricrea quell'iframe, lo script muore e il segnale «già installato»
resta sulla pagina, così non si reinstalla più. A 3 cm (`feedlab_x/app.py`, codice di FeedLab) era già corretto
dal 4/12 con `_page_js`, che copia lo script nella pagina stessa: la stessa funzione ora è anche in `feedlab/app.py`
(rotella e evidenziazione delle quote della sezione assiale, che aveva lo stesso difetto).

**Come è provata.** Nel browser (server locale, Playwright, 1296 MHz scelti dalla barra laterale): in Procedura
guidata, Feed septum e Costruisci la parabola, rotella sopra ogni grafico 3D → la pagina scorre e la vista non
cambia; Ctrl + rotella → la vista si ingrandisce. I grafici 2D (profilo, perdita, spicchi, taglio) scorrevano già e
continuano a scorrere. Prima della correzione, stessa prova: sopra il 3D la pagina restava ferma e la vista si
ingrandiva.

---

## 10. Parabola a rete: anelli pressori e fino a che frequenza va la rete

**Cosa cambia.** Nella scheda **🕸️ Costruisci la parabola**, sezione Rete:
- **Anelli pressori davanti alla rete** («consigliati», 0–4) e **Ø tondino** (0 = proposto). Sono cerchi di tondo
  pieno di alluminio piegati al cerchio della parabola, posati davanti alla rete e fissati a ogni costola (cavallotto a U
  o vite con rondella). Tra le costole spingono la rete sul cerchio della parabola e tolgono la parte piatta degli
  spicchi. cm-FeedLab calcola dove metterli (l'errore rms più piccolo col feed nel fuoco della rete) e quanti
  consigliarne (i meno che dimezzano l'errore: di solito 2 o 3). Il tondino si sceglie da Ø 6 a 12 mm in base al varco.
  Tabella con Ø, raggio, distanza lungo la costola da segnare, quota sotto il piano del bordo, tondino da tagliare e
  fissaggi. Nel riquadro dei risultati: errore rms e picco prima e dopo. Anelli in 3D (blu), nello schema quotato,
  nei disegni PDF (vista frontale, sezione, tabella) e nel nuovo dettaglio **E) Anello pressore tra due costole**.
  Nella distinta e nella spesa ci sono i tondini, le barre, i cavallotti e i manicotti.
- **Fino a che frequenza va questa rete**: con maglia e filo, la frequenza fino a cui è buona (passa ≤ 1 %, 20 dB,
  formula di Otoshi come KB2SA) e usabile (≤ 3 %). Per 23, 13, 9, 6 e 3 cm la tabella dà l'attenuazione, la potenza
  che passa, la perdita di forma (Ruze) e la maglia massima per quel filo. 3 cm: sempre «no».

**Perché.** Ivan (7/12/2026), con la foto della sua 3 m: gli spicchi tesi dritti lasciano una zona piatta tra le
costole. A 23 cm sta nelle tolleranze, ma pesa sulle bande più alte e sulla rotondità. «Si inseriscono degli anelli
davanti, noi li chiamiamo anelli pressori… 2 o 3 anelli in funzione del diametro». Poi: «diamo anche l'info fino a
che frequenza usare una rete a seconda della mesh… in generale fino a 6 cm, i 3 cm no».

**Come è fatto.** `feedlab/dish_build.py`:
- `press_factor` è il modello: la rete è una membrana tesa, fissa sulle costole e sugli anelli. Lo sviluppo di Fourier
  in ogni cella dà quanto resta dell'errore della rete piatta: zero sull'anello, poi risale in circa un varco.
  `mesh_error` lo usa.
- `press_rings` trova le posizioni, `suggest_press_n` il numero.
- `press_rod`, `press_table` e `mesh_bands` danno il tondino, la tabella degli anelli e la tabella per banda.
- La UI è in `feedlab/app_dishbuild.py`. I testi inglesi sono in `feedlab/i18n_catalog.py`.

**Come è provato.**
- Test `test_pressing_rings` e `test_mesh_frequency_limit`. Passano anche `test_dish_build`, `test_i18n` e
  `test_language_consistency`.
- Nel browser (server locale, IT ed EN): la scheda gira senza errori, con tabelle, 3D, schema e dettaglio E.
- Le anteprime PRIMA/DOPO sono in `/mnt/project-files/anelli-pressori/`.

---

## Da controllare prima della prossima release

La prova completa della v0.6 (AppImage scaricata, 23/13/9/6/3 cm, 120 file scaricati e aperti) ha lasciato fuori
alcune cose che vanno provate a mano o con una simulazione vera:

- **Portabile Windows**: avvio di `cm-FeedLab.bat` su un PC Windows (dal container si controllano solo checksum e
  contenuto dello zip; l'installer lo avvia la build su GitHub).
- **Download che compaiono dopo una simulazione openEMS finita**: report HTML, «CSV + .dat W1GHZ», G/T in funzione
  dell'elevazione (.csv), campo lontano per CST (.txt).
- **🧪 Misure vs simulazione**: «Tabella del confronto (CSV)» dopo aver caricato delle misure.
- **⑦ Modello STEP (CST)**: «File openEMS (una cartella per porta)» dopo aver caricato uno STEP.
- **Interfaccia in inglese** (FEEDLAB_LANG=en): stesso giro delle schede e dei download.

## Come si pubblica

1. Alzare la versione in `pyproject.toml` e `feedlab/__init__.py` (per esempio 0.6.1), con l'ok di Ivan.
2. Scrivere le novità in `windows/RELEASE_NOTES.md` (IT e EN), prendendole da questo elenco.
3. Unire in `main`: `windows.yml` costruisce installer, portabile e AppImage e pubblica la release.
4. Scaricare e provare gli asset e i download dell'app; poi svuotare questo elenco.
