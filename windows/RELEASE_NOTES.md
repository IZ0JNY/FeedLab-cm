## cm-FeedLab 1.0 per Windows e Linux / for Windows and Linux

**Installazione / Installation:** Windows: `cm-FeedLab-Setup-1.0.exe` (senza diritti di amministratore / no admin rights) oppure / or `cm-FeedLab-1.0-portable.zip` (cartella / folder `cm-FeedLab`, avvio / start `cm-FeedLab.bat`). Linux: `cm-FeedLab-1.0-x86_64.AppImage` (`chmod +x`, poi doppio clic / then double-click).

### 🇮🇹 Novità
- **Zoom nelle viste 3D**: pulsanti 🔍+ / 🔍− nella barra di ogni grafico 3D; la rotella continua a scorrere la pagina.
- **Crediti**: Rainer DF5MO per il collaudo dell'export CST/FEKO e della piastrina λ/4, Zdenek OK1DFC per il feedback sulle meccaniche dei feed (stessa lista di mm-FeedLab).
- **Icona sul desktop di Windows**: il collegamento ora mostra l'icona nuova in alluminio (prima Windows teneva quella vecchia in cache).
- **Grafici più leggibili**: anello porta LNB 3D inquadrato per intero, spicchi della rete in orizzontale, disegno del septum più grande.
- **Barra laterale**: sotto la banda compare il suo nome (es. «6 cm» a 5760 MHz) e la **λ esatta** con due decimali (5,20 cm); prima c'era la λ arrotondata («5 cm»).
- **Inglese**: i pulsanti dell'avviso di frequenza bloccata ora sono tradotti.

### 🇬🇧 What's new
- **Zoom in the 3D views**: 🔍+ / 🔍− buttons in the bar of every 3D chart; the mouse wheel still scrolls the page.
- **Credits**: Rainer DF5MO for testing the CST/FEKO export and the λ/4 plate, Zdenek OK1DFC for feedback on the feed mechanics (same list as mm-FeedLab).
- **Windows desktop icon**: the shortcut now shows the new aluminium icon (Windows used to keep the old one in its cache).
- **Clearer charts**: LNB holder ring 3D framed in full, mesh gores drawn horizontally, larger septum drawing.
- **Sidebar**: under the band you now see its name (e.g. «6 cm» at 5760 MHz) and the **exact λ** with two decimals (5.20 cm); before, the rounded λ («5 cm») was shown.
- **English**: the buttons of the locked-frequency notice are now translated.

---

## cm-FeedLab 0.9 beta per Windows e Linux / for Windows and Linux

**Versione di prova per i beta tester / Test version for beta testers.** Segnalate i problemi con il pulsante «Segnala un problema» / Please report problems with the «Report a problem» button.

**Installazione / Installation:** Windows: `cm-FeedLab-Setup-0.9.exe` (senza diritti di amministratore / no admin rights) oppure / or `cm-FeedLab-0.9-portable.zip` (cartella / folder `cm-FeedLab`, avvio / start `cm-FeedLab.bat`). Linux: `cm-FeedLab-0.9-x86_64.AppImage` (`chmod +x`, poi doppio clic / then double-click).

![cm-FeedLab: feed 23 e 13 cm](https://raw.githubusercontent.com/IZ0JNY/FeedLab-cm/main/docs/img/readme/feed_23_13cm.jpg)

![cm-FeedLab: feed 10 GHz](https://raw.githubusercontent.com/IZ0JNY/FeedLab-cm/main/docs/img/readme/feed_10GHz.jpg)

### 🇮🇹 Novità
- **Finestra di avvio nuova** col Chaparral 9 cm in alluminio, come mm-FeedLab (rame); anche l'**icona** ora è in alluminio.
- **openEMS al lavoro**: mentre una simulazione gira la banda resta bloccata (menu Banda, «Altra frequenza» e «Ricomincia dalla procedura guidata» disabilitati) e sotto il menu c'è **⏹️ Ferma**; Ferma chiede conferma, anche in cima a ② Nuova analisi e in ③ Simulazioni. A fine simulazione si sblocca da solo. Vale anche a 3 cm.
- **openEMS si collega da solo**: al primo uso cm-FeedLab rimette i binding Python di openEMS senza dover premere il pulsante.
- **Campi numerici cifra per cifra**: un numero si scrive una cifra alla volta senza che il campo torni indietro o salti al minimo (segnalato da Rainer DF5MO).
- **Procedura guidata con l'esempio aperto**: dopo «📘 Apri esempio» la procedura usa la parabola del progetto e lo dice («📂 Parabola in uso: … (dal progetto aperto)»), invece di chiedere di nuovo «Seleziona parabola».
- **Septum N2UO**: la scheda 🌀 Feed septum mostra i risultati openEMS a 100 celle/λ (S11 −18,6 dB, isolamento 35,3 dB, AR 0,28 dB).
- **Manuali IT/EN nuovi** (103 pagine): copertina col Chaparral della finestra di avvio, capitoli su finestra di avvio, Ferma openEMS e banda bloccata, campi cifra per cifra, septum N2UO e anello porta LNB.

Dalla 0.8 / From 0.8:
- **🖨️ Anello porta LNB**: nuova scheda per stampare in 3D un anello apribile (due metà con viti) che fissa il feed a collo tondo nel porta LNB della parabola. Si sceglie diametro esterno e altezza, il diametro interno è il collo del feed; STEP e STL, 3D dell'anello sul collo e consiglio del materiale (PETG). Se il collo libero è più corto dell'anello, la scheda dice di quanti mm allungare il collo del feed.
- **La procedura guidata propone sempre tutti i feed** (W2IMU, VE4MA, Chaparral, KB2SA) a ogni banda e con ogni f/D: prima quelli adatti alla tua parabola, poi gli altri con l'avviso «fuori campo: fatto per f/D …»; poi scegli tu. I septum (23, 13 e 9 cm) sono proposti sia in lineare sia in circolare.
- **Nuovo feed septum N2UO** (Marc Franco N2UO): guida tonda, setto a 5 gradini e tromba dual-mode, per parabole con f/D intorno a 0,55. Progetto, 3D, DXF di setto, guida e sviluppo della tromba, disegno PDF, STEP/STL, script openEMS e macro CST.
- **Cambio di lingua corretto**: passando da English a Italiano (per esempio con la portabile su un PC non italiano) non compare più l'errore «KeyError» dopo «Usa questo feed».
- **Manuali IT/EN**: descritti nei capitoli gli anelli pressori, la frequenza massima della rete, i campi numerici senza Invio, il diametro fino a 15 m, la rotella sui 3D e la tabella delle bande IEEE; capitoli nuovi per il septum N2UO.

Dalla 0.7 / From 0.7:
- **Anelli pressori per la parabola a rete** (🕸️ Costruisci la parabola): cerchi di tondino davanti alla rete, fissati a ogni costola, che spingono la rete sul profilo giusto e tolgono la parte piatta tra le costole. cm-FeedLab dice quanti metterne (di solito 2 o 3), dove (distanza lungo la costola da segnare), che tondino usare, e quanto scende l'errore della rete; anelli nel 3D, nello schema, nei disegni PDF (nuovo dettaglio E) e nella distinta.
- **Fino a che frequenza va la tua rete**: con maglia e filo, la frequenza fino a cui la rete è buona (passa ≤ 1 %) e usabile (≤ 3 %), e per ogni banda attenuazione, potenza che passa, perdita di forma e maglia massima. In genere la rete va fino ai 6 cm; ai 3 cm no.
- **Nome e nominativo**: al primo avvio cm-FeedLab li chiede e li scrive come «Progettato da» in ogni disegno PDF, nei DXF e nei file di progetto; si cambiano col pulsante 👤 della barra laterale.
- **📘 Apri esempio**: un feed pronto per ogni banda (23, 13, 9, 6 e 3 cm), scaricato dal repository e aperto con un clic.
- **Manuali IT/EN, tutorial 4 (§18.4)**: come si progetta il feed e si esporta la simulazione feed + parabola per openEMS o CST, passo passo, fino al G/T in funzione dell'elevazione.
- **Diametro della parabola fino a 15 m**; se una misura è fuori dai limiti, cm-FeedLab mette il limite più vicino e lo spiega con un avviso, invece di scartare il valore in silenzio.
- **Campi numerici senza Enter**: il valore scritto viene preso da solo un secondo dopo l'ultimo tasto.
- **Rotella sui grafici 3D**: scorre la pagina anche dopo un cambio di banda; Ctrl + rotella (⌘ su Mac) per lo zoom.
- **Feed septum solo a 23, 13 e 9 cm**: a 6 cm la scheda 🌀 Feed septum non compare più.
- **Credits come mm-FeedLab**: tabella delle bande di lavoro secondo IEEE Std 521-2019 (L, S, C, X).

Dalla 0.6 / From 0.6:
- **📖 Glossario** in 📈 Simulazione & S11, lo stesso di mm-FeedLab (dB, λ, modi, S11, lobo, taper, spillover, centro di fase, G/T, openEMS…) con le figure, più i termini del **feed septum** (setto, RHCP/LHCP, isolamento, rapporto assiale, sonda, choke, sella) e della **parabola a rete** (costole, mozzo, anelli e puntoni, spicchi e sormonto, errore della rete, dima, freccia, fuoco della rete). È anche il capitolo 21 dei manuali.
- **💙 Sostieni cm-FeedLab** nei Credits: il riquadro donazioni PayPal è quello comune a mm-FeedLab (FeedLab-core), con i livelli Alluminio 5 € … Oro 100 € e Platino offerta libera.
- **Taglio della rete ottimizzato**: si sceglie tra varie opzioni (Opzione 1, 2…) con il disegno della striscia, i m² e lo scarto. Le larghezze dei rotoli sono quelle dei centri del fai-da-te (Italia, Europa, USA), più una larghezza libera. Con i mezzi spicchi testa-coda e a specchio lo scarto scende, per esempio, dal 64 % al 17 % su un rotolo da 1 m.
- **Fissaggio della rete a scelta**: piattina di spinta avvitata (consigliata, misure proposte), viti con rondella larga, autoforanti con testa a rondella o filo inox. Niente fascette, perché col sole si rompono. **Distinta materiali** scaricabile in CSV e PDF, con pesi, barre e viteria. Sezione e materiale delle costole a scelta, stima del vento con avviso (FEM o calcolo strutturale per telaio, palo e plinto).
- **Manuale nuovo in italiano e in inglese** (`cm-FeedLab_Manuale_IT.pdf`, `cm-FeedLab_User_Manual_EN.pdf`), con tutorial passo passo: feed da 23 cm con N, septum OK1DFC e parabola a rete da 3 m.
- **🕸️ Costruisci la parabola** (scheda nuova): parabola a rete a primo fuoco su costole radiali, con 3D ruotabile e schema quotato. Profilo delle costole Y = X²/(4F), errore della rete tesa tra le costole e numero di costole consigliato per la banda, mezze costole, anelli, mozzo, puntoni del telaio, gambe del feed, cordino perimetrale e distinta. **Disegno quotato per tracciare la dima a grandezza reale** (anche per parabole di 5 m), **piano di taglio della rete** (spicchi sul rotolo, metri di rete e scarto), DXF di costola, spicchio, mozzo e piano di taglio, PDF, CSV; dima 1:1 su fogli A4 fino a 150 cm. Esempio della parabola pieghevole di IK3GHY (DUBUS 2/2026).
- **Feed septum nella lista dei feed** (23, 13 e 9 cm): OK1DFC, W1GHZ e OM6AA sono nel «Tipo di feed» e nella procedura guidata (polarizzazione circolare). Scegliendone uno si apre la scheda **🌀 Feed septum** e le schede dei feed a simmetria circolare restano bloccate; la frequenza resta bloccata per il progetto.
- **Simulazione & S11 e Lobo 3D** mostrano per il septum i risultati openEMS a 100 celle/λ (S11, isolamento, rapporto assiale, diagrammi RHCP/LHCP, efficienza della parabola): la simulazione rapida non modella il septum.
- **Scheda septum**: spiegazione di come lavora FeedLab sui feed non circolari e **tempo stimato della simulazione openEMS** in base a processore e RAM del PC; **3D completo del feed** (sezione a quarto, setto, connettori, viti e dadi, vista esplosa).
- **Connettori per tutti i feed**: variante della flangia, fori filettati o passanti con dado, appoggio sul tubo tondo dell'OM6AA con **adattatore a sella** (STEP/STL) o zona spianata. Il connettore compare anche nel **Modello 3D** dei feed normali.
- **Viteria**: modello delle viti (norma, misura, lunghezza, dadi) accanto al 3D e nel disegno PDF.
- **Lobo 3D** con uno zoom iniziale meno ravvicinato.
- Credits: bibliografia di *Septum Polarizers and Feeds* (W1GHZ).

Dalla 0.5 / From 0.5:
- **⑦ Modello STEP (CST)** (scheda Full-wave openEMS): carichi lo STEP di feed e parabola fatto in CST e openEMS lo simula così com'è, una simulazione per ogni porta coassiale, con banda e criterio di fine regolabili, avanzamento nella scheda e risultati aperti in ④ quando tutte le porte hanno finito. Esempio: l'antenna KB2SA da 1,9 m di Bill KB2SA.
- Zip portable con la cartella **cm-FeedLab** e l'avvio **cm-FeedLab.bat**; manuale `cm-FeedLab_Manuale_IT.pdf`.
- `SHA256SUMS.txt` di nuovo completo: installer, portable e AppImage.

Dalla 0.4 / From 0.4:
- **Nuovo nome: cm-FeedLab** (prima FeedLab LSC), con installer, cartelle e icona propri: si installa accanto a FeedLab LSC e a mm-FeedLab senza toccarli.
- **Banda dei 3 cm (10368 MHz)**: scegliendola il programma **diventa mm-FeedLab 1.1.0**, con le sue schede e i suoi 10 feed, solo per i 10 GHz. Il feed esce in guida **WR-90 o WR-75** (niente N né SMA), con piastrina λ/4, montaggio (viti M4 per WR-90, M3 per WR-75), file per la CNC, stima dei costi e officine CNC. Tornando a 23–6 cm riparte l'interfaccia di sempre.
- **Frequenza del progetto bloccata**: scelto il feed, un cambio di banda nella barra laterale viene rifiutato con un avviso; «🧭 Ricomincia dalla procedura guidata» passa alla nuova frequenza e riparte dalla procedura. Senza feed scelto, cambiando banda si va alla Procedura guidata.
- La scheda **Ingresso coassiale** ha come icona un connettore SMA.

Dalla 0.3.1 / From 0.3.1:
- **OM6AA migliorato**: sonda ottimizzata con openEMS, adattamento in banda da −11,8 a −18,4 dB (±2,5 %). **OK1DFC**: sonda a 41,8 mm dal fondo, lunga 42,5 mm (−21 dB in banda).
- **Esempio OK1DFC + parabola 1,9 m** (f/D 0,35) per Bill KB2SA in `examples/septum_ok1dfc_1900`: macro CST, campo lontano per ANTC, S11/S21 e G/T vs elevazione. Guadagno 25,7 dBi, isolamento 15,6 dB con la parabola (29,5 dB feed da solo).
- **🌀 Feed septum** (nuova scheda): OK1DFC a guida quadrata, septum con choke tondo W1GHZ e OM6AA a guida tonda, a 23, 13, 9 e 6 cm. Due connettori N o SMA, uno per RHCP e uno per LHCP, senza ibrido.
- **Disegni per costruirlo**: setto quotato (DXF), sviluppo della lamiera della guida con le righe del setto (DXF), piastra di fondo con i fori dei connettori, PDF A3 e modello 3D STEP/STL.
- **Simulazione openEMS a 2 porte pronta**: uno zip con gli script per le due sonde (anche con la parabola davanti), oppure il calcolo nell'app; risultati con S11, isolamento, rapporto assiale, diagrammi RHCP/LHCP ed efficienza della parabola. Macro CST con feed e parabola.
- **Misure verificate con openEMS a 100 celle/λ**: OK1DFC isolamento 29,5 dB, S11 −24 dB, η 73% a f/D 0,35–0,40; W1GHZ η 76%. Sonda OK1DFC e gradini OM6AA ottimizzati con openEMS.
- **Polarizzazione circolare**: corretto il senso RHCP/LHCP nei risultati openEMS (convenzione IEEE).
- **Connettore: carica il datasheet** (scheda Ingresso coassiale, flangia «Altra»): da un PDF o da un'immagine del disegno cm-FeedLab ricava lato flangia, interasse e Ø dei fori, foro del PTFE, Ø del pin e vite, senza internet (testo del PDF, OCR per disegni scansionati e foto). I valori si confermano con un clic e restano modificabili.
- **Disegno quotato N e SMA** con le lettere A–F dei campi: si vede subito quali misure servono, in scala con le quote inserite.
- **3D del connettore montato sul feed**: tubo sezionato, flangia, viti, PTFE, pin e sonda, piastra di fondo; vista esplosa.
- **Viti giuste e appoggio sul tubo**: la vite deve passare nei fori della flangia, preforo della vite, fori filettati o passanti con dado; la flangia piana sul tubo tondo con **adattatore a sella** (STEP/STL) o **zona spianata** (controllo della parete restante).
- **Feed + parabola nello stesso modello openEMS** (scheda Full-wave openEMS): parabola a primo fuoco con i supporti, posizione del feed regolabile e vista 3D del modello. Con due sonde si fanno due simulazioni e si ottiene la polarizzazione circolare. Metodo di Bill KB2SA, che ringraziamo.
- **G/T in funzione dell'elevazione** dal diagramma completo di feed e parabola, col metodo ANTC (codice Matlab di Martin Macaš e Rastislav Galuščák, 2009), anche da un campo lontano CST (formato vecchio e nuovo).
- **Export CST con feed e parabola**: macro .bas per CST vecchi e nuovi, sonde coassiali con porte discrete da 50 Ω.
- **Frequenza libera da 1200 a 9500 MHz**, in MHz (es. 8400 MHz); λ mostrata in cm.
- **Feed per parabole a 23, 13, 9 e 6 cm** (1,2–9,5 GHz, anche una frequenza libera): W2IMU dual-mode, VE4MA / Super-VE4MA, Chaparral 3 anelli e KB2SA a un choke profondo.
- **Parabola descritta da te**: primo fuoco o offset, piena o a rete (perdita della rete con la formula di Otoshi), precisione della superficie, ostacolo centrale; f/D anche da punti di profondità misurati sulla parabola. Valori tipici della banda quando manca un dato.
- **Feed in lamiera**, chiuso sul fondo da una piastra: spessori standard e niente lavorazioni al tornio obbligatorie.
- **🔌 Ingresso coassiale N o SMA**: posizione e lunghezza della sonda (una, o due a 90° per doppia lineare o circolare), fori del connettore nel modello 3D, nello STEP/STL e nel disegno PDF; flange N da 25,4 mm e da 17,5 mm, oppure le quote del tuo connettore.
- **G/T completo**: supporti del feed, isolamento tra le due sonde e perdita tra sonda e preamplificatore; la scheda dice quanto G/T costa ogni 0,1 dB di cavo.
- **openEMS** (opzionale) alimentato dalla sonda coassiale con porta da 50 Ω; verificato a 100 celle/λ (W2IMU a 5,76 GHz: stessa efficienza della porta in guida, 76,6% contro 76,4%). Posizione del feed migliore in ricezione e in trasmissione; sweep di arretramento, profondità e larghezza del choke.
- **Misure vs simulazione**: S11, diagramma di radiazione, Sole e cielo freddo (flusso RSTN 1415, 2695 e 4995 MHz) e guida alla taratura di feed e choke.

### 🇬🇧 What's new
- **New start window** with the 9 cm Chaparral in aluminium, like mm-FeedLab (copper); the **icon** is now aluminium too.
- **openEMS at work**: while a simulation runs the band stays locked (Band menu, «Other frequency» and «Start again from the guided procedure» disabled) and **⏹️ Stop** is under the menu; Stop asks for confirmation, also at the top of ② New analysis and in ③ Simulations. When the simulation ends everything unlocks by itself. Also on 3 cm.
- **openEMS connects by itself**: on first use cm-FeedLab restores the openEMS Python bindings without pressing the button.
- **Number fields digit by digit**: a number can be typed one digit at a time without the field jumping back or to its minimum (reported by Rainer DF5MO).
- **Guided procedure with an open example**: after «📘 Open example» the procedure uses the project's dish and says so («📂 Dish in use: … (from the open project)») instead of asking «Select dish» again.
- **N2UO septum**: the 🌀 Septum feed tab shows the openEMS results at 100 cells/λ (S11 −18.6 dB, isolation 35.3 dB, AR 0.28 dB).
- **New IT/EN manuals** (103 pages): cover with the start-window Chaparral, chapters on the start window, openEMS Stop and band lock, digit-by-digit fields, N2UO septum and LNB holder ring.

From 0.8:
- **🖨️ LNB holder ring**: new tab to 3D-print an opening ring (two halves with screws) that clamps a round-neck feed in the dish's LNB holder. You choose outer diameter and height, the inner diameter is the feed neck; STEP and STL, 3D of the ring on the neck and material advice (PETG). If the free neck is shorter than the ring, the tab tells by how many mm to lengthen the feed neck.
- **The guided procedure always offers every feed** (W2IMU, VE4MA, Chaparral, KB2SA) on every band and with any f/D: first those that suit your dish, then the others with the warning «out of range: made for f/D …»; then you choose. The septum feeds (23, 13 and 9 cm) are offered in both linear and circular polarisation.
- **New N2UO septum feed** (Marc Franco N2UO): round guide, 5-step septum and dual-mode horn, for dishes with f/D around 0.55. Design, 3D, DXF of septum, guide and horn development, PDF drawing, STEP/STL, openEMS scripts and CST macro.
- **Language change fixed**: switching from English to Italiano (for example with the portable version on a non-Italian PC) no longer shows a «KeyError» after «Use this feed».
- **IT/EN manuals**: the chapters now describe the pressing rings, the highest frequency of the mesh, number fields without Enter, the diameter up to 15 m, the mouse wheel on 3D charts and the IEEE band table; new sections for the N2UO septum.

From 0.7:
- **Pressing rings for the mesh dish** (🕸️ Build the dish): rod hoops in front of the mesh, fixed to every rib, that push the mesh onto the right profile and remove the flat part between the ribs. cm-FeedLab tells you how many to fit (usually 2 or 3), where (the distance to mark along the rib), which rod to use, and how much the mesh error drops; the rings are in the 3D view, the sketch, the PDF drawings (new detail E) and the bill of materials.
- **Up to what frequency your mesh works**: from mesh size and wire, the frequency up to which the mesh is good (≤ 1 % leaks through) and usable (≤ 3 %), and for each band the attenuation, the power that leaks, the shape loss and the largest mesh. As a rule mesh is fine up to 6 cm, not on 3 cm.
- **Name and callsign**: at the first start cm-FeedLab asks for them and writes them as «Designed by» on every PDF drawing, in the DXF files and in the project files; change them with the 👤 button in the sidebar.
- **📘 Open example**: a ready feed for each band (23, 13, 9, 6 and 3 cm), downloaded from the repository and opened with one click.
- **IT/EN manuals, tutorial 4 (§18.4)**: how to design the feed and export the feed + dish simulation for openEMS or CST, step by step, up to G/T against elevation.
- **Dish diameter up to 15 m**; when a measurement is out of range, cm-FeedLab puts the nearest limit and explains it with a warning, instead of silently discarding the value.
- **Number fields without Enter**: the value you type is taken by itself one second after the last key.
- **Mouse wheel on 3D charts**: it scrolls the page even after a band change; Ctrl + wheel (⌘ on a Mac) to zoom.
- **Septum feeds only on 23, 13 and 9 cm**: on 6 cm the 🌀 Septum feed tab no longer appears.
- **Credits like mm-FeedLab**: table of the working bands according to IEEE Std 521-2019 (L, S, C, X).

From 0.6:
- **📖 Glossary** in 📈 Simulation & S11, the same as mm-FeedLab's (dB, λ, modes, S11, pattern, taper, spillover, phase centre, G/T, openEMS…) with its figures, plus the terms of the **septum feed** (septum, RHCP/LHCP, isolation, axial ratio, probe, choke, saddle) and of the **mesh dish** (ribs, hub, rings and struts, gores and overlap, mesh error, template, deflection, mesh focus). It is also chapter 21 of the manuals.
- **💙 Support cm-FeedLab** in the Credits: the PayPal donation box is the one shared with mm-FeedLab (FeedLab-core), with the levels Aluminium €5 … Gold €100 and Platinum any amount.
- **Optimised mesh cutting**: choose among several options (Option 1, 2…) with a drawing of the strip, the m² and the waste. The roll widths are those of the DIY stores (Italy, Europe, USA), plus a width of your own. With half gores laid head to tail and mirrored the waste drops, for example, from 64 % to 17 % on a 1 m roll.
- **Choice of mesh fixing**: screwed pressure strip (recommended, with suggested size), screws with a wide washer, self-drilling screws with a washer head, or stainless wire. No cable ties, because the sun breaks them. **Bill of materials** downloadable as CSV and PDF, with weights, bars and hardware. Rib section and material to choose, wind estimate with a warning (FEM or structural calculation for the frame, mast and plinth).
- **New manual in Italian and English** (`cm-FeedLab_Manuale_IT.pdf`, `cm-FeedLab_User_Manual_EN.pdf`), with step-by-step tutorials: 23 cm feed with N connector, OK1DFC septum and 3 m mesh dish.
- **🕸️ Build the dish** (new tab): prime focus mesh reflector on radial ribs, with a rotatable 3D view and a dimensioned sketch. Rib profile Y = X²/(4F), error of the mesh stretched between the ribs and suggested number of ribs for the band, half ribs, rings, hub, frame struts, feed legs, perimeter cord and bill of materials. **Dimensioned drawing to draw the template full size** (also for 5 m reflectors), **mesh cutting plan** (gores on the roll, metres of mesh and waste), DXF of rib, gore, hub and cutting plan, PDF, CSV; 1:1 template on A4 sheets up to 150 cm. Example of IK3GHY's foldable reflector (DUBUS 2/2026).
- **Septum feeds in the feed list** (23, 13 and 9 cm): OK1DFC, W1GHZ and OM6AA are in «Feed type» and in the guided procedure (circular polarisation). Choosing one opens the **🌀 Septum feed** tab and the tabs of the rotationally symmetric feeds stay locked; the frequency stays locked for the project.
- **Simulation & S11 and 3D pattern** show the septum's openEMS results at 100 cells/λ (S11, isolation, axial ratio, RHCP/LHCP patterns, dish efficiency): the fast simulation does not model the septum.
- **Septum tab**: how FeedLab handles non-circular feeds and the **estimated openEMS run time** from this PC's processor and RAM; **complete 3D of the feed** (quarter cut, septum, connectors, screws and nuts, exploded view).
- **Connectors for every feed**: flange variant, tapped or through holes with nuts, seat on the round OM6AA tube with a **saddle adapter** (STEP/STL) or a flat spot. The connector is also shown in the **3D model** of the normal feeds.
- **Screws**: the screw model (standard, size, length, nuts) next to the 3D and in the PDF drawing.
- **3D pattern** starts less zoomed in.
- Credits: bibliography of *Septum Polarizers and Feeds* (W1GHZ).

From 0.5:
- **⑦ STEP model (CST)** (Full-wave openEMS tab): load the feed + dish STEP made in CST and openEMS simulates it as it is, one run per coaxial port, with adjustable band and end criterion, progress shown in the tab and results opened in ④ when every port is done. Example: the 1.9 m KB2SA antenna of Bill KB2SA.
- Portable zip with the **cm-FeedLab** folder and **cm-FeedLab.bat** to start it; manual `cm-FeedLab_Manuale_IT.pdf`.
- `SHA256SUMS.txt` complete again: installer, portable and AppImage.

From 0.4:
- **New name: cm-FeedLab** (formerly FeedLab LSC), with its own installer, folders and icon: it installs next to FeedLab LSC and mm-FeedLab without touching them.
- **3 cm band (10368 MHz)**: choosing it turns the program into **mm-FeedLab 1.1.0**, with its tabs and its 10 feeds, for 10 GHz only. The feed output is a **WR-90 or WR-75** waveguide (no N or SMA), with the λ/4 plate, mounting (M4 screws for WR-90, M3 for WR-75), CNC files, cost estimate and CNC workshops. Going back to 23–6 cm brings back the usual interface.
- **Project frequency locked**: once the feed is chosen, a band change in the sidebar is refused with a warning; «🧭 Start again from the guided procedure» moves to the new frequency and starts the procedure again. With no feed chosen, a band change goes to the Guided procedure.
- The **Coaxial input** tab now has an SMA connector as its icon.

From 0.3.1:
- **Better OM6AA**: probe optimised with openEMS, in-band match from −11.8 to −18.4 dB (±2.5 %). **OK1DFC**: probe 41.8 mm from the back, 42.5 mm long (−21 dB in band).
- **OK1DFC + 1.9 m dish example** (f/D 0.35) for Bill KB2SA in `examples/septum_ok1dfc_1900`: CST macro, far field for ANTC, S11/S21 and G/T against elevation. Gain 25.7 dBi, isolation 15.6 dB with the dish (29.5 dB for the feed alone).
- **🌀 Septum feed** (new tab): OK1DFC square guide, W1GHZ septum with round choke and OM6AA round guide, for 23, 13, 9 and 6 cm. Two N or SMA connectors, one for RHCP and one for LHCP, no hybrid.
- **Drawings to build it**: dimensioned septum (DXF), flat pattern of the guide sheet with the septum lines (DXF), back plate with the connector holes, A3 PDF and STEP/STL 3D model.
- **Ready 2-port openEMS simulation**: a zip with the scripts for both probes (also with the dish in front), or the run inside the app; results with S11, isolation, axial ratio, RHCP/LHCP patterns and dish efficiency. CST macro with feed and dish.
- **Dimensions checked with openEMS at 100 cells/λ**: OK1DFC isolation 29.5 dB, S11 −24 dB, η 73% at f/D 0.35–0.40; W1GHZ η 76%. OK1DFC probe and OM6AA steps optimised with openEMS.
- **Circular polarisation**: RHCP/LHCP sense fixed in the openEMS results (IEEE convention).
- **Connector: load the datasheet** (Coaxial input tab, «Other» flange): from a PDF or a picture of the drawing cm-FeedLab reads flange side, hole spacing and Ø, PTFE hole, pin Ø and screw, without internet (PDF text, OCR for scanned drawings and photos). The values are confirmed with one click and stay editable.
- **Dimensioned sketch for N and SMA** with the letters A–F of the fields: you see at once which measures are needed, to scale with the values entered.
- **3D of the connector mounted on the feed**: tube cut open, flange, screws, PTFE, pin and probe, back plate; exploded view.
- **Right screws and seat on the tube**: the screw must pass the flange holes, tap drill of the screw, threaded or through holes with nuts; the flat flange on the round tube with a **saddle adapter** (STEP/STL) or a **flattened area** (wall left checked).
- **Feed + dish in one openEMS model** (Full-wave openEMS tab): prime-focus dish with struts, adjustable feed position and a 3D view of the model. With two probes, two runs give circular polarisation. Method by Bill KB2SA, with our thanks.
- **G/T against elevation** from the whole feed + dish pattern, with the ANTC method (Matlab code by Martin Macaš and Rastislav Galuščák, 2009), also from a CST far field (old and new layout).
- **CST export with feed and dish**: .bas macro for old and new CST, coaxial probes with 50 Ω discrete ports.
- **Free frequency from 1200 to 9500 MHz**, in MHz (e.g. 8400 MHz); λ shown in cm.
- **Feeds for 23, 13, 9 and 6 cm dishes** (1.2–9.5 GHz, also a free frequency): W2IMU dual-mode, VE4MA / Super-VE4MA, 3-ring Chaparral and KB2SA with one deep choke.
- **Your own dish**: prime focus or offset, solid or mesh (mesh loss from Otoshi's formula), surface accuracy, central obstruction; f/D also from depths measured on the dish. Typical values of the band where a figure is missing.
- **Sheet-metal feeds**, closed at the back by a plate: standard thicknesses and no lathe work required.
- **🔌 N or SMA coaxial input**: probe position and length (one probe, or two at 90° for dual linear or circular), connector holes in the 3D model, in the STEP/STL and in the PDF drawing; 25.4 mm and 17.5 mm N flanges, or the dimensions of your own connector.
- **Complete G/T**: feed struts, isolation between the two probes and loss between probe and preamplifier; the tab shows how much G/T every 0.1 dB of cable costs.
- **openEMS** (optional) fed by the coaxial probe with a 50 Ω port; checked at 100 cells/λ (W2IMU at 5.76 GHz: same efficiency as the waveguide port, 76.6% against 76.4%). Best feed position for receive and for transmit; sweep of choke setback, depth and width.
- **Measurements vs simulation**: S11, radiation pattern, sun and cold sky (RSTN flux at 1415, 2695 and 4995 MHz) and a guide to tuning feed and choke.

Requisiti / Requirements: Windows 10/11 64-bit; Linux x86_64 (glibc 2.31+).
