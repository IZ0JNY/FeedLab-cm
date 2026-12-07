# cm-FeedLab — modifiche per la prossima release (dopo la 0.7)

Elenco delle modifiche già unite in `main` dopo la release **v0.7** (7/12/2026) e non ancora pubblicate.
Si pubblicano alzando la versione in `pyproject.toml` e `feedlab/__init__.py` (vedi «Come si pubblica» in fondo).
Ogni voce dice cosa cambia, perché e come è stata provata. Le voci della 0.7 sono nelle note di release
(`windows/RELEASE_NOTES.md`).

| # | Modifica | Stato |
|---|---|---|
| 1 | Cambio lingua da inglese a italiano: niente più «KeyError» nelle schede | ✅ in `main`, da pubblicare |
| 2 | Manuali IT/EN: le novità della 0.7 descritte nei capitoli | ✅ in `main` (PR 37), da pubblicare |

---

## 1. Cambio lingua da inglese a italiano: niente più «KeyError»

**Cosa cambia.** Passando da English a Italiano nella barra laterale (per esempio con la portabile, che parte in
inglese su un PC non italiano), le scelte già fatte nelle tendine e nei pulsanti di scelta restano quelle, e non
compare più l'errore rosso «KeyError: 'one row at 60 % of the radius'» sotto «Usa questo feed».

**Perché.** Trovato nella prova della v0.7 (7/12/2026). Streamlit (dalla 1.50) tiene nel browser il valore di una
tendina come testo mostrato: dopo il cambio di lingua quel testo è inglese, non è più tra le opzioni italiane e
Streamlit lo restituisce così com'è; la scheda «🕸️ Costruisci la parabola» lo cercava nell'elenco dei puntoni e si
fermava con l'errore. Lo stesso poteva succedere con ogni altra tendina.

**Come è fatto.** `i18n.pin_choice_state` (in `feedlab/i18n.py` e `feedlab_x/i18n.py`), chiamata da `_set_lang`
delle due interfacce: al cambio di lingua riscrive nella sessione i valori di testo, così Streamlit usa l'opzione
salvata e non il testo vecchio del browser. Da portare anche in FeedLab-core per mm-FeedLab.

**Come è provata.** Nel browser (server locale avviato in inglese, Playwright): Italiano, 1296 MHz, «Trova il feed
migliore», «Usa questo feed». Prima: KeyError; dopo: nessun errore. `test_i18n` e `test_language_consistency` passati.

---

## 2. Manuali IT/EN: le novità della 0.7 descritte nei capitoli

**Cosa cambia.** Nei manuali della 0.7 le novità erano solo nella tabella delle versioni. Ora: §4 campi numerici
presi senza Invio e valori fuori limite col loro avviso, rotella e Ctrl + rotella sui grafici 3D; §5.2 diametro da
10 a 1500 cm; §16.3 anelli pressori (tendina, Ø tondino, tabella, disegni, distinta) e «Fino a che frequenza va questa
rete»; §17 tabella delle bande IEEE Std 521-2019. Didascalia del 3D della parabola: «Ctrl + rotella per lo zoom».

**Perché.** Ivan (7/12/2026): «i manuali sono già aggiornati?».

**Come è provato.** PDF IT/EN rifatti, pagine nuove controllate (68 e 78 del manuale italiano); `test_i18n`,
`test_language_consistency` passati.

---

## 3. Procedura guidata: tutti i feed proposti sempre

**Cosa cambia.** «Trova il feed migliore» propone sempre tutti i feed (W2IMU, VE4MA, Chaparral, KB2SA) a ogni banda,
qualunque sia l'f/D. Prima ci sono quelli adatti alla parabola; poi quelli fuori campo, con l'avviso «fuori campo:
fatto per f/D …» (e per i choke «η non stimata fuori campo: verifica con openEMS»). A 23, 13 e 9 cm i septum
compaiono sia in lineare sia in circolare (prima solo in circolare), con l'avviso se l'f/D è fuori campo.

**Perché.** Ivan (7/12/2026): «proponili sempre e poi ognuno sceglie il suo», «in mm-FeedLab li proponiamo tutti».

**Come è provato.** Nel browser: 1296 MHz, parabola 480 cm, f/D 0,50, lineare e circolare (anteprime PRIMA/DOPO);
test nuovo `test_wizard_offers_every_feed_whatever_the_fD`, `test_app_smoke`, `test_lsc`, `test_band_change` passati.

---

## 4. Feed septum N2UO (guida tonda e tromba dual-mode, f/D 0,55)

**Cosa cambia.** Quarto feed septum a 23, 13 e 9 cm: setto a 5 gradini in guida tonda Ø 0,8λ e tromba dual-mode
Ø 1,32λ di Marc Franco N2UO (quote a 1296 MHz: guida Ø 184 × 569, tromba Ø 304,8, sonde a 61,7 dal fondo), scalato con
λ, setto 1 mm. Scheda 🌀 Feed septum completa: 3D, setto DXF, sviluppo della guida e (nuovo) della tromba in DXF,
disegno PDF, STEP/STL, script openEMS e macro CST con la tromba; nella procedura guidata e nella lista dei feed;
Credits e manuali IT/EN.

**Perché.** Ivan (7/12/2026): «metti anche questo feed» (PDF «N2UO opt.pdf» dal sito OK1DFC), per parabole a f/D 0,5–0,6.

**Come è provato.** openEMS 30 celle/λ: S11 −17,4 dB, isolamento 32,8 dB, AR 0,6 dB, η 76 % a f/D 0,5 e 75 % a 0,55;
100 celle/λ su fdtd.yml (riferimento nell'app). Test `test_n2uo_dimensions_of_the_pdf`, `test_septum`.

---

## 5. 🖨️ Anello porta LNB: anello adattatore stampato in 3D

**Cosa cambia.** Nuova scheda «🖨️ Anello porta LNB» (23–3 cm, feed a collo tondo): anello apribile che si chiude
attorno al collo del feed per fissarlo nel porta LNB della parabola. Si impostano diametro esterno (40 mm di default,
collare LNB standard) e altezza; il diametro interno è il collo del feed, calcolato lontano dal connettore. Due metà
chiuse da 2 viti a brugola + dadi (M3/M2.5/M2 secondo la parete; viti nella plastica se la parete è sottile). STEP
con le due metà chiuse, STL con le metà distese sul piatto (niente supporti). 3D dell'anello sul collo (chiuso e
aperto, con viti e dadi) e spiegazione del materiale: PETG consigliato, ABS e PLA confrontati. Codice comune in
FeedLab-core (`lnb_ring.py`, core PR 28); anche in mm-FeedLab solo a 10 e 24 GHz.

**Perché.** Ivan (7/12/2026): «aggiungiamo un tab che permette di esportare in .stp ed .stl un anello adattatore…».

**Come è provato.** Nel browser a 1296, 5760 e 10368 MHz: scheda, 3D chiuso/aperto, STEP (2 solidi) e STL (2 metà
sul piatto) scaricati e aperti. Test `core/tests/test_lnb_ring.py`.

---

## Da controllare prima della prossima release

La prova della v0.6 e della v0.7 (AppImage scaricata, 23/13/9/6/3 cm, 120 file scaricati e aperti) ha lasciato fuori
alcune cose che vanno provate a mano o con una simulazione vera:

- **Portabile Windows**: avvio di `cm-FeedLab.bat` su un PC Windows (dal container si controllano solo checksum e
  contenuto dello zip; l'installer lo avvia la build su GitHub).
- **Download che compaiono dopo una simulazione openEMS finita**: report HTML, «CSV + .dat W1GHZ», G/T in funzione
  dell'elevazione (.csv), campo lontano per CST (.txt).
- **🧪 Misure vs simulazione**: «Tabella del confronto (CSV)» dopo aver caricato delle misure.
- **⑦ Modello STEP (CST)**: «File openEMS (una cartella per porta)» dopo aver caricato uno STEP.
- **Interfaccia in inglese** (FEEDLAB_LANG=en): stesso giro delle schede e dei download.

## Come si pubblica

1. Alzare la versione in `pyproject.toml` e `feedlab/__init__.py`, con l'ok di Ivan.
2. Scrivere le novità in `windows/RELEASE_NOTES.md` (IT e EN), prendendole da questo elenco.
3. Unire in `main`: `windows.yml` costruisce installer, portabile e AppImage e pubblica la release.
4. Scaricare e provare gli asset e i download dell'app; poi svuotare questo elenco.
