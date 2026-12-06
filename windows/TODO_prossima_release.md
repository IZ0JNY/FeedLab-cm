# cm-FeedLab — modifiche per la prossima release (dopo la 0.6)

Elenco delle modifiche già unite in `main` dopo la release **v0.6** (6/12/2026) e non ancora pubblicate.
Si pubblicano alzando la versione in `pyproject.toml` e `feedlab/__init__.py` (vedi «Come si pubblica» in fondo).
Ogni voce dice cosa cambia, perché e come è stata provata.

| # | Modifica | Stato |
|---|---|---|
| 1 | Scheda «🌀 Feed septum» tolta a 6 cm | ✅ in `main`, da pubblicare |
| 2 | Avviso nella scheda septum a 6 cm (PR 23) | ✅ in `main`, sostituito dalla voce 1 |
| 3 | Manuali IT/EN: tutorial 4, simulazione feed + parabola con openEMS o CST (§18.4) | ✅ in `main`, da pubblicare |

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
