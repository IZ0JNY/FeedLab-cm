# cm-FeedLab — Manuale d'uso

**Progettazione di feed per parabole a 23, 13, 9, 6 e 3 cm (1,2–10,4 GHz)**
Versione {VERSION} · Software progettato da Ivan De Cesaris, IZ0JNY

## 1. Benvenuto in cm-FeedLab

cm-FeedLab progetta il **feed** (l'illuminatore che sta nel fuoco della parabola) per le bande radioamatoriali basse delle microonde, dove si fa quasi tutto l'EME: **23 cm, 13 cm, 9 cm e 6 cm**, più una **frequenza libera da 1200 a 9500 MHz**, e dalla 0.4 i **3 cm (10368 MHz)**, dove il programma diventa **mm-FeedLab 1.1.0** (vedi 1.5). Fino alla 0.3.1 si chiamava **FeedLab LSC**. È il fratello per le bande basse di **mm-FeedLab** (che copre 10–134 GHz): stesso metodo, ma feed, parabole, costruzione e simulazioni pensati per queste lunghezze d'onda, dove la parabola è grande, spesso a rete, e il feed è fatto di tubo e lamiera con un connettore N o SMA.

Dalla **0.6** cm-FeedLab progetta anche i **feed septum** a polarizzazione circolare (OK1DFC, OM6AA, W1GHZ e, dalla 0.8, N2UO: due connettori, uno per RHCP e uno per LHCP) e ti aiuta a **costruire da te la parabola a rete** su costole radiali, con la dima da tracciare, il mozzo, la rete tagliata a spicchi e la distinta.

Il programma mette insieme le regole di progetto pubblicate (W1GHZ, VE4MA, WD5AGO, KB2SA, OE2IGL), un simulatore rapido che risponde in pochi secondi e, quando serve, **openEMS**, un simulatore full-wave gratuito che cm-FeedLab installa e pilota da solo. Per chi usa **CST Studio Suite** prepara anche la macro con feed e parabola.

### 1.1 Cosa fa cm-FeedLab

- **Descrivi la tua parabola**, anche autocostruita: primo fuoco oppure offset, diametro in **cm**, f/D, focale, profondità o **punti misurati** sulla superficie, superficie **piena o a rete** (quattro tipi di rete), precisione RMS, ostacolo centrale. Se non conosci un valore, cm-FeedLab parte da un valore medio tipico per la banda.
- **Sceglie il feed** più adatto tra W2IMU dual-mode, VE4MA / Super-VE4MA, Chaparral, KB2SA e i feed septum, secondo la tua parabola, l'obiettivo (guadagno in TX, G/T in RX ed EME) e i mezzi (tornio o solo lamiera).
- **Progetta il feed** per l'illuminazione scelta e calcola tutte le quote; ogni quota resta modificabile.
- **Prepara l'ingresso coassiale**: connettore **N o SMA**, una o due sonde, posizione e lunghezza della sonda, fori del connettore, viti, appoggio della flangia sul tubo, 3D del connettore montato. Il feed esce **sempre su connettore coassiale**, mai in guida d'onda.
- **Simula in pochi secondi** i feed lisci (W2IMU): S11, modi, lobi, efficienza, G/T, con **Laboratorio**, sensibilità, ottimizzazione e tolleranze di lavorazione.
- Produce il **disegno PDF quotato**, lo **STEP** e l'**STL**, con i fori del connettore già fatti.
- **Feed e parabola nello stesso modello full-wave** (metodo di Bill KB2SA) per openEMS e CST, all'**elevazione di lavoro**, con **temperatura d'antenna e G/T da 0° a 90°** calcolati col codice **ANTC** (Martin Macaš, Rastislav Galuščák).
- **Stima il prezzo** del feed (Asia, Europa, USA, fai da te), prepara il pacchetto **STEP + DXF delle lamiere + distinta** e ti dà l'elenco delle **officine online** che lo accettano.
- **Confronta le misure** (S11, diagramma, Sole e cielo freddo, lobo da CST/HFSS/GRASP) con la simulazione e guida la **messa a punto del feed col Sole**.
- **Feed septum** (OK1DFC quadrato, OM6AA tondo, W1GHZ con choke) a 23, 13 e 9 cm: misure già verificate con openEMS, setto da tagliare in DXF, disegno PDF, STEP e STL, 3D del feed completo con connettori e viteria, script openEMS a due porte col tempo stimato per il tuo PC (§15).
- **Costruisci la parabola**: parabola a rete a primo fuoco su costole radiali, con profilo, dima quotata da tracciare, numero di costole, mozzo a raggiera, anelli, puntoni, piano di taglio della rete, pesi, una stima del vento e i file DXF e PDF (§16).
- **Anello porta LNB**: anello adattatore apribile stampato in 3D che fissa il feed a collo tondo nel porta LNB della parabola, con STEP, STL e il materiale consigliato (§17).

### 1.2 Cosa cm-FeedLab non fa

- **Non sostituisce le misure**: i risultati sono stime di progetto. Sulle parabole reali l'efficienza è di solito 12–15 punti sotto il valore calcolato (W1GHZ, WD5AGO); le **differenze** tra due varianti invece sono affidabili.
- **Non fa feed in guida d'onda**: a 23–6 cm il feed si alimenta con una sonda coassiale. Non ci sono piastrine o flange WR.
- **Non ha un catalogo di parabole**: la parabola la descrivi tu. Non tratta le parabole **Cassegrain**.
- Il **simulatore rapido non calcola i choke** (VE4MA, Chaparral, KB2SA): per questi feed fanno fede openEMS o CST.
- **Non calcola al volo i feed septum**: non sono a simmetria di rotazione, quindi il simulatore rapido non li tratta. Le misure proposte sono già verificate con openEMS; se le cambi, cm-FeedLab ti prepara lo script openEMS.
- **Non fa il calcolo strutturale** della parabola autocostruita: il vento è solo una stima, telaio, palo e plinto li verifica un esperto di strutture.

> **Regola pratica.** Usa il simulatore rapido per **scegliere e mettere a punto**, openEMS o CST per **confermare** con feed e parabola insieme, e il rumore del Sole e del cielo freddo per **verificare** il feed costruito. cm-FeedLab ti accompagna in tutti e tre i passi.

### 1.3 Il flusso di lavoro in dieci passi

| # | Dove | Cosa fai |
|---|---|---|
| 1 | Barra laterale | scegli banda (o frequenza libera) e materiale |
| 2 | 🧭 Procedura guidata | descrivi la parabola, scegli obiettivo, mezzi e illuminazione; cm-FeedLab ordina i feed adatti |
| 3 | 📐 Progetto feed | controlli e ritocchi le quote, la parete e la piastra di fondo |
| 4 | 🎛️ Laboratorio · 📈 Simulazione & S11 | provi varianti e guardi S11, lobi, efficienza, G/T (feed lisci) |
| 5 | 🌐 Lobo 3D · 🧊 Modello 3D | guardi il lobo e il pezzo in 3D |
| 6 | Ingresso coassiale | scegli connettore, sonde e fori; supporti del feed e cavo verso l'LNA |
| 7 | 📄 Disegno & STEP | scarichi PDF, STEP e STL |
| 8 | 🖥️ Full-wave openEMS | (facoltativo) simuli feed e parabola insieme, all'elevazione di lavoro |
| 9 | 📦 Output di progetto | generi i documenti, stimi il prezzo, prepari il pacchetto per l'officina, salvi il progetto |
| 10 | 🧪 Misure vs simulazione | a feed costruito confronti le misure e lo regoli col Sole |

Con un **feed septum** i passi 3–7 si fanno tutti nella scheda **🌀 Feed septum** (§15). Se la parabola la costruisci tu, la scheda **🕸️ Costruisci la parabola** (§16) si può usare in qualsiasi momento, anche prima di scegliere il feed. Per cominciare, segui uno dei **tutorial passo passo** del capitolo 18.

### 1.4 Le versioni di cm-FeedLab

| Versione | Novità principali |
|---|---|
| **0.1.0** (4/12/2026) | prima beta: bande 23, 13, 9, 6 cm; parabole custom (primo fuoco e offset, piena o a rete); feed W2IMU, VE4MA, Chaparral, KB2SA; ingresso coassiale N/SMA al posto della guida WR; openEMS con porta coassiale da 50 Ω verificato a 100 celle/λ; idee dalla stazione 1,9 m di KB2SA (rete con la formula di Otoshi, supporti, isolamento delle sonde, parabola da punti misurati, taratura col Sole) |
| **0.2.0** | **frequenza libera 1200–9500 MHz**; **feed + parabola nello stesso modello** openEMS e CST (metodo di Bill KB2SA); **T antenna e G/T in funzione dell'elevazione** col codice ANTC; esempio completo KB2SA 1,9 m |
| **0.2.1** (5/12/2026) | connettore **«Altra»** con lettura del datasheet (PDF o immagine) e disegno quotato N/SMA, 3D del connettore montato con vista esplosa; appoggio della flangia (a mano, adattatore a sella, zona spianata); **quattro tipi di rete** con un piccolo 3D quotato; **stima del prezzo** e **officine online** con pacchetto STEP + DXF + CSV; misure delle parabole **in cm**; **elevazione di lavoro unica**, 3D di parabola e feed inclinato e script openEMS/CST generati per quell'elevazione; bibliografia per 23–6 cm |
| **0.3.0 / 0.3.1** | prima scheda **🌀 Feed septum** (OK1DFC, W1GHZ, OM6AA) con due connettori per RHCP e LHCP, disegni del setto, simulazione openEMS a 2 porte; esempio OK1DFC + parabola 1,9 m per Bill KB2SA |
| **0.4** (5/12/2026) | nuovo nome **cm-FeedLab**, installer e cartelle nuove; banda dei **3 cm (10368 MHz)** dove il programma è **mm-FeedLab 1.1.0 intero** (guida WR-90 o WR-75, piastrina λ/4, montaggio, CNC, costi, niente N né SMA); **frequenza del progetto bloccata** dopo la scelta del feed; icona SMA per la scheda Ingresso coassiale |
| **0.5** (6/12/2026) | scheda **⑦ Modello STEP (CST)** nel Full-wave openEMS: lo STEP di feed e parabola fatto in CST simulato così com'è (esempio: KB2SA 1,9 m di Bill KB2SA); zip portable con cartella **cm-FeedLab** e **cm-FeedLab.bat** |
| **0.6** (6/12/2026) | **feed septum** nella lista dei feed e nella procedura guidata a 23, 13 e 9 cm, con la sua scheda **🌀 Feed septum** (le schede dei feed normali restano bloccate), 3D del feed completo con connettori, viti e dadi, adattatore a sella per l'OM6AA, risultati openEMS di riferimento e tempo stimato della simulazione; **connettore SMA o N** e **viteria** per tutti i feed; nuova scheda **🕸️ Costruisci la parabola** (parabola a rete su costole) |
| **0.7** (7/12/2026) | **anelli pressori** e frequenza massima della rete nella parabola a rete; **nome e nominativo** («Progettato da») in disegni, DXF e progetti; **📘 Apri esempio**; tutorial 4 (§19.4) feed + parabola con openEMS o CST; diametro fino a 15 m con avviso sui valori fuori limite; campi numerici senza Enter; rotella sui 3D; septum solo a 23, 13 e 9 cm; Credits con le bande IEEE |
| **0.8** (8/12/2026) | nuova scheda **🖨️ Anello porta LNB** (anello apribile stampato in 3D per fissare il feed nel porta LNB); la procedura guidata propone **sempre tutti i feed**, prima gli adatti e poi gli altri con l'avviso; nuovo **feed septum N2UO**; cambio di lingua inglese → italiano senza errori; manuali completati con le novità della 0.7 |
| **0.9** (9/12/2026) | **finestra di avvio** col Chaparral 9 cm in alluminio e icona in alluminio; mentre openEMS lavora **banda bloccata** e **⏹️ Ferma** con conferma; binding openEMS collegati da soli; **campi numerici cifra per cifra**; la procedura guidata usa la parabola dell'esempio aperto; septum N2UO con i risultati openEMS a 100 celle/λ; **manuale nuovo** IT/EN |
| **1.0** (9/12/2026) | **zoom nelle viste 3D** coi pulsanti **🔍+ / 🔍−** nella barra del grafico (la rotella scorre la pagina); **Crediti**: Rainer DF5MO e Zdenek OK1DFC, stessi collaboratori di mm-FeedLab |

### 1.5 I 3 cm: mm-FeedLab 1.1.0 dentro cm-FeedLab

Scegliendo **10368 MHz (3 cm)** nella barra laterale il programma **diventa mm-FeedLab 1.1.0**, con le sue schede e i suoi feed, ma solo per i 10 GHz (niente bande da 24 GHz in su). A 10 GHz i feed si fanno al tornio e alla **CNC** e si avvitano a una guida d'onda, quindi:

- il feed esce in guida **WR-90 o WR-75**, mai con un connettore N o SMA;
- ci sono le schede **🔩 Montaggio** (viti M4 per WR-90, M3 per WR-75, fori e lamature) e **🔲 Piastrina WR** (piastrina λ/4 di adattamento, PDF e STEP);
- **📦 Output di progetto** dà i file di produzione, la stima del prezzo CNC e le officine CNC online;
- Credits, cartelle, aggiornamenti e segnalazioni sono quelli di cm-FeedLab.

Tornando a 23, 13, 9 o 6 cm riparte l'interfaccia di cm-FeedLab per 23–6 cm, con l'ingresso coassiale N/SMA e il feed septum.

![A 10368 MHz il programma diventa mm-FeedLab 1.1.0: guida WR-90/WR-75, piastrina, montaggio, CNC]({IMG}/s60_x3cm.jpg)

### 1.6 La frequenza del progetto è bloccata

Finché non hai scelto il feed puoi cambiare banda liberamente, e il programma ti porta alla **🧭 Procedura guidata**. Dopo la scelta del feed la frequenza **resta quella del progetto**: se la cambi nella barra laterale l'app rifiuta, tiene la frequenza del progetto e mostra un avviso con due pulsanti, **🧭 Ricomincia dalla procedura guidata** (passa alla nuova frequenza, il feed scelto si perde) e **Tieni questa frequenza**. Lo stesso vale per il feed septum.

![Feed scelto a 1296 MHz, banda cambiata in 2320 MHz: l'avviso nella barra laterale]({IMG}/s62_freqlock.jpg)

## 2. Un po' di teoria, per le bande da 23 a 6 cm

Questo capitolo spiega in poche pagine cosa deve fare un feed e come si leggono i numeri che cm-FeedLab mostra: f/D, taper al bordo, spillover, efficienza, centro di fase, cross-polarizzazione, S11, temperatura d'antenna e G/T. Le curve sono calcolate con gli stessi modelli dell'app.

### 2.1 Cosa deve fare un feed

Il feed sta nel fuoco della parabola e trasforma l'onda che arriva dal connettore in un'onda sferica che illumina il riflettore (in ricezione fa il contrario). Un buon feed:

- **illumina tutta la parabola** e manda poca energia oltre il bordo (spillover);
- ha **un solo centro di fase**, da mettere nel fuoco;
- ha **lobi uguali nei piani E e H**, così l'illuminazione è simmetrica e la cross-polarizzazione bassa (importante con la polarizzazione circolare dell'EME a 23 cm);
- è **adattato** (S11 basso, almeno −20 dB) e ha **poche perdite**;
- **ingombra poco** davanti alla parabola (blocking);
- per l'EME **guarda poco il terreno caldo**: ogni kelvin di rumore conta.

Non esiste il feed migliore in assoluto: esiste il feed giusto per una parabola, una banda e un obiettivo.

### 2.2 f/D e angolo di apertura

Il rapporto **f/D** (distanza focale diviso diametro) fissa l'angolo sotto cui il feed vede il bordo della parabola. Il semi-angolo è **θ₀ = 2 · arctan( 1 / (4 · f/D) )**.

![A sinistra tre parabole con f/D 0.3, 0.45 e 0.7 e il loro angolo di apertura; a destra il semi-angolo θ₀ e l'attenuazione di spazio al bordo in funzione di f/D]({IMG}/t01_geometry.jpg)

| f/D | θ₀ | Attenuazione di spazio al bordo | Uso tipico a 23–6 cm |
|---|---|---|---|
| 0.30 | 79.6° | 4.6 dB | parabole profonde: Chaparral |
| 0.35 | 71.1° | 3.6 dB | EME 23 cm (KB2SA 1,9 m): KB2SA, VE4MA, septum |
| 0.40 | 64.0° | 2.9 dB | primo fuoco classica EME: VE4MA, KB2SA |
| 0.45 | 58.1° | 2.3 dB | primo fuoco poco profonda |
| 0.50 | 53.1° | 1.9 dB | |
| 0.60 | 45.2° | 1.4 dB | W2IMU, offset (f/D equivalente) |
| 0.70 | 39.3° | 1.0 dB | W2IMU, offset |

Il bordo è più lontano dal fuoco del vertice: il segnale ci arriva più debole anche con un feed isotropo (**attenuazione di spazio**, 40·log₁₀(1/cos(θ₀/2)) dB). Il **taper al bordo** che cm-FeedLab mostra è la somma di questa e del livello del lobo del feed a θ₀. Una parabola **offset** è un pezzo di una parabola più grande: il feed la vede sotto un angolo più piccolo e cm-FeedLab usa l'**f/D equivalente** di quel pezzo.

### 2.3 Efficienza: spillover contro illuminazione

L'efficienza d'apertura η dice quanta parte della superficie della parabola lavora davvero. cm-FeedLab la scompone in fattori che si moltiplicano:

| Fattore | Cosa misura | Come migliorarlo |
|---|---|---|
| **Spillover** | frazione della potenza del feed che la parabola intercetta | lobo più stretto o parabola più profonda |
| **Illuminazione** (taper) | quanto è uniforme l'illuminazione sull'apertura | lobo più largo |
| **Fase** | quanto l'onda riflessa è in fase sull'apertura | centro di fase nel fuoco |
| **Polarizzazione** | parte della potenza nella polarizzazione voluta | lobi E e H uguali |
| **Blocking** | ombra del feed e dei supporti (primo fuoco) | feed piccolo, supporti sottili o in vetroresina |
| **Rete** | potenza che passa attraverso le maglie (Otoshi) | maglia più fitta rispetto a λ |
| **Ruze** | errori della superficie (RMS) | superficie più precisa |

Spillover e illuminazione tirano in direzioni opposte: il prodotto ha un massimo piatto intorno a **10–11 dB di taper al bordo**.

![Spillover, illuminazione e loro prodotto in funzione del taper al bordo per un feed ideale cos^q su f/D 0.40. In giallo la zona 10–12 dB (guadagno massimo), in grigio 12–16 dB (G/T, EME)]({IMG}/t02_efficiency.jpg)

Per **ricevere** (EME, Sole) si sceglie un taper un po' più forte, **12–16 dB**: si perde qualche decimo di dB di guadagno ma il feed vede meno terreno caldo, la temperatura d'antenna scende e il **G/T** sale. È quello che fa l'obiettivo «G/T» della Procedura guidata.

### 2.4 Centro di fase e posizione del feed

Il **centro di fase** è il punto da cui l'onda del feed sembra partire e va messo nel fuoco. Con i feed a choke cade spesso **dentro** il feed: nel KB2SA a 23 cm il fuoco è circa 65 mm dietro l'apertura. cm-FeedLab lo calcola (Simulazione & S11, openEMS) e nella scheda ⑥ di openEMS puoi spostare la **posizione del feed** rispetto al fuoco. Sul feed costruito la posizione si rifinisce col Sole (§14.3).

### 2.5 Piani E e H, modi, choke

In una guida circolare aperta il modo **TE11** dà un lobo più stretto nel piano E che nel piano H. Ci sono due modi classici di renderli uguali a queste bande:

1. **Dual-mode (W2IMU)**: uno scalino e un cono generano il modo **TM11**, e un cilindro di fasatura lo porta in fase con il TE11 all'apertura. Banda stretta, ma per l'EME basta.
2. **Anelli choke** (VE4MA, Chaparral, KB2SA): scanalature coassiali intorno all'apertura fermano le correnti sul bordo esterno, allargano il piano E e riducono la radiazione all'indietro. Sono adatti alle parabole profonde (f/D 0.3–0.45).

![Guida circolare aperta di 1.3 λ: piano E molto più stretto del piano H. Con circa il 20 % di modo TM11 in fase (dual-mode) il piano E diventa quasi uguale al piano H]({IMG}/t03_patterns.jpg)

### 2.6 La sonda coassiale

A 23–6 cm il feed si alimenta con una **sonda**: il pin di un connettore N o SMA (prolungato con un tondino) che entra nella guida d'ingresso. Il fondo della guida è chiuso da una piastra (**backshort**). Regole classiche (W1GHZ, VE4MA, W2IMU):

- la sonda sta a **λg/4 dal fondo** (λg = lunghezza d'onda nella guida): il corto del fondo diventa un circuito aperto sulla sonda e tutta la potenza va verso la tromba;
- la **seconda sonda**, ruotata di 90°, sta a **3λg/4**; con un ibrido 90° le due sonde danno la **polarizzazione circolare** (RHCP in TX, LHCP in RX per l'EME a 23 cm);
- dopo l'ultima sonda serve almeno **λg/2 di guida liscia**;
- la **lunghezza della sonda** (≈ 0,23 λ) si rifinisce a piccoli passi per il minimo S11; una sonda più grossa dà più banda.

### 2.7 Rumore, G/T ed elevazione

- **S11**: −20 dB vuol dire 1 % riflesso, 0,04 dB di perdita.
- **Perdite davanti all'LNA**: ogni decimo di dB tra la sonda e il preamplificatore aggiunge circa 7 K. Con antenne silenziose come le parabole EME a 23 cm questo costa circa **0,3 dB di G/T per ogni 0,1 dB** di cavo, relè o adattatore (KB2SA ha misurato fino a 1 dB di sensibilità). L'LNA va montato direttamente sul connettore del feed.
- **Temperatura d'antenna**: è la media del cielo e del terreno visti dal lobo dell'**antenna intera** (parabola + feed). Dipende dall'**elevazione**: puntando basso il lobo principale e i lobi laterali vedono il terreno caldo (circa 290 K). Con il primo fuoco, alzando la parabola il feed guarda verso il terreno e lo spillover dietro il bordo vede sempre più terreno: per questo il G/T a volte cala un poco verso lo zenit.
- **G/T** = guadagno − 10·log₁₀(Tsys), con Tsys = antenna + perdite + preamplificatore. Per l'EME conta più del guadagno.

### 2.8 Parabole a rete

A 23 e 13 cm molte parabole sono **a rete**. Una parte della potenza passa attraverso le maglie (perdita di guadagno) e da dietro entra il rumore del terreno. cm-FeedLab usa la formula di **Otoshi** per la rete quadrata saldata e per la lamiera forata; per la rete esagonale e la stirata usa una rete quadrata equivalente per eccesso (la perdita vera è uguale o minore). Come regola, a 23 cm una rete da 12,7 mm (1/2") con filo da 1 mm lascia passare circa il 3 % della potenza (0,12 dB).

### 2.9 I feed di cm-FeedLab

| Feed | Principio | f/D tipico | Costruzione | Simulazione |
|---|---|---|---|---|
| **W2IMU dual-mode** (Dick Turrin W2IMU) | guida tonda, cono, cilindro di fasatura | 0.55–0.7, offset | tubo + cono di lamiera | rapida + openEMS |
| **VE4MA / Super-VE4MA** (Barry VE4MA, da Kumar; Super misurato da WD5AGO) | guida tonda con un anello choke | 0.35–0.45 | tubo + choke di lamiera | openEMS / CST |
| **Chaparral** (Wohlleben; versione TVRO con W6HD) | guida tonda con 3 anelli bassi | 0.25–0.4 | tornio o lamiera | openEMS / CST |
| **KB2SA, un choke profondo** (Bill KB2SA, 2024) | choke Ø ≈ 2 λ, profondo ≈ λ/2, ottimizzato per il G/T | 0.33–0.40 | tubo + choke di lamiera | openEMS / CST |
| **Septum** OK1DFC, OM6AA, W1GHZ, N2UO (23, 13, 9 cm) | setto a gradini: due porte, RHCP e LHCP | 0.33–0.43 (OM6AA con choke fino a 0.50; N2UO 0.50–0.60) | lamiera + setto tagliato da una lamiera | openEMS (risultati di riferimento inclusi) |

Note dei progettisti, riportate anche in 📐 Progetto feed:

- **VE4MA**: circa 79 % calcolato, 65 % misurato (record per il primo fuoco). Spostando l'anello in avanti il feed va bene per un f/D maggiore, indietro per un f/D minore. Il fondo del choke deve fare contatto in almeno 6 punti o essere spesso λ/4.
- **Chaparral**: 78 % calcolato a f/D 0.35 (63–64 % misurato).
- **KB2SA**: l'arretramento del choke si regola per la f/D (KB2SA 30 mm, KA1GT 15 mm su f/D 0.33) col Sole e il cielo freddo, a passi di 5 mm; il fuoco cade dentro il feed.
- **W2IMU**: centro di fase circa all'apertura; banda stretta per la fasatura dei modi.

## 3. Installazione, avvio e aggiornamenti

### 3.1 Windows

1. Apri la pagina **Releases** del repository GitHub **IZ0JNY/FeedLab-cm** e scarica l'ultima versione.
2. Scegli uno dei due pacchetti:
   - **Installer** `cm-FeedLab-Setup-{VERSION}.exe`: non servono diritti di amministratore; cm-FeedLab compare nel menu Start, nella sua finestra o nel browser. La lingua si sceglie durante l'installazione.
   - **Portable** `cm-FeedLab-{VERSION}-portable.zip`: estrai la cartella dove vuoi e fai doppio clic su `cm-FeedLab.bat` (oppure `cm-FeedLab (browser).bat`). Non installa nulla.
3. Facoltativo: controlla il file scaricato con `SHA256SUMS.txt`, pubblicato con la release.

**Avviso SmartScreen.** Finché l'installer non è firmato, Windows può dire «Windows ha protetto il PC»: premi **Ulteriori informazioni → Esegui comunque**.

**Aggiornare.** Installa la versione nuova sopra quella vecchia: impostazioni, progetti e simulazioni openEMS restano. La cartella **output** con i tuoi progetti non viene toccata.

### 3.2 Linux (AppImage)

```
chmod +x cm-FeedLab-{VERSION}-x86_64.AppImage
./cm-FeedLab-{VERSION}-x86_64.AppImage
```

Python e tutte le librerie sono già dentro. La finestra usa GTK/WebKit2; se mancano, cm-FeedLab si apre nel browser.

### 3.3 Dai sorgenti

```
pip install -e .
feedlab-gui
```

Serve Python 3.10 o più recente. In alternativa `streamlit run feedlab_main.py` apre l'interfaccia nel browser.

### 3.4 Nuove versioni

A ogni avvio cm-FeedLab chiede a GitHub l'ultima release; se c'è una versione nuova si apre una finestra con le novità e il pulsante per scaricarla. In qualunque momento puoi premere **🔄 Controlla aggiornamenti** nella barra laterale: controlla cm-FeedLab e anche l'altro programma della famiglia, mm-FeedLab. Non viene inviato nessun dato personale.

### 3.5 Dove cm-FeedLab tiene i dati

| Cosa | Dove |
|---|---|
| Impostazioni, progetto corrente salvato in automatico, log | `%APPDATA%\cm-FeedLab` su Windows, `~/.config/cm-FeedLab` su Linux |
| Simulazioni openEMS | *Documenti\cm-FeedLab\openEMS* |
| openEMS installato dalla procedura guidata | `%LOCALAPPDATA%\Programs\openEMS` (proposta, modificabile) |
| File generati in 📦 Output di progetto | cartella `output\<nome file>` dentro la cartella del programma (su Linux accanto all'AppImage); se non è scrivibile, *Documenti\cm-FeedLab\output* |
| Nome e nominativo («Progettato da», §3.6) | `author.json` nella cartella delle impostazioni |

### 3.6 Nome e nominativo al primo avvio

Al primo avvio cm-FeedLab apre la finestra **👤 Nome e nominativo**: scrivi il tuo nome e il tuo nominativo di radioamatore. Compaiono nel cartiglio di ogni disegno PDF (riga **Progettato da**, oppure in basso a destra nelle tavole del setto e della parabola a rete) e in ogni DXF (una riga di testo «Progettato da: …» sotto il disegno), e vengono salvati nei file di progetto: chi riceve un tuo disegno o un progetto condiviso sa chi l'ha fatto. Aprendo un progetto fatto da altri, la barra laterale scrive «Progetto di …».

Con **Più tardi** i disegni escono senza nome e la finestra si riapre all'avvio successivo. I dati restano sul computer e non vengono inviati da nessuna parte; si cambiano quando vuoi con il pulsante **👤 Nome e nominativo** della barra laterale (§4.4).

### 3.7 Progetti di esempio

Il pulsante **📘 Apri esempio**, in alto nella barra laterale, apre un feed di esempio per ogni banda (1296, 2320, 3400, 5760 e 10368 MHz), con la sua parabola, efficienza, guadagno e G/T. Gli esempi non sono nell'installer: cm-FeedLab li scarica in quel momento dalla cartella `esempi` del repository GitHub, così si aggiornano senza installare una versione nuova. Serve la connessione a Internet; senza, cm-FeedLab lo dice e dà l'indirizzo della cartella. Ogni esempio porta il nominativo del suo autore. L'esempio sostituisce il progetto aperto; quello a 10368 MHz passa da solo all'interfaccia dei 3 cm (§1.5).

### 3.8 La finestra di avvio

Mentre il programma si prepara (qualche secondo, di più al primo avvio dopo l'installazione) compare la **finestra di avvio**: il feed **Chaparral a 9 cm (3,4 GHz) in alluminio**, lo stesso della copertina di questo manuale, il nome **cm-FeedLab** con «cm» in azzurro, il sottotitolo *Illuminatori per bande centimetriche · 1.3–10 GHz* e il solutore full-wave, **openEMS** (FDTD). È la stessa finestra di mm-FeedLab, che mostra un feed in rame. Quando l'interfaccia è pronta la finestra lascia il posto al programma; se il server non parte, al posto di «avvio in corso…» compare il messaggio d'errore con la cartella del log (§4.5).

## 4. Lo schermo e la barra laterale

![cm-FeedLab all'avvio: barra laterale a sinistra, schede in alto, nessuna banda scelta]({IMG}/s01_start.jpg)

### 4.1 Le schede

La finestra ha la **barra laterale** a sinistra e le **schede** in alto, da usare da sinistra a destra:

| Scheda | Cosa ci fai | Capitolo |
|---|---|---|
| 🧭 **Procedura guidata** | parabola, obiettivo, mezzi, illuminazione, classifica dei feed | §5 |
| 📐 **Progetto feed** | quote, parete, piastra di fondo, sezione | §6 |
| 🎛️ **Laboratorio** | varianti, Δ S/N, G/T, sensibilità, ottimizzazione, tolleranze | §7 |
| 📈 **Simulazione & S11** | S11, modi, lobo, efficienza, HPBW, G/T | §8 |
| 🌐 **Lobo 3D** · 🧊 **Modello 3D** | lobo del feed e solido del feed | §9 |
| **Ingresso coassiale** | connettore, sonde, fori, supporti, cavo verso l'LNA | §10 |
| 📄 **Disegno & STEP** | PDF, STEP, STL | §11 |
| 🖥️ **Full-wave openEMS** | installazione, analisi, risultati, feed + parabola | §12 |
| 📦 **Output di progetto** | documenti, prezzo, officine, progetti | §13 |
| 🧪 **Misure vs simulazione** | S11, diagramma, Sole e cielo freddo, lobo esterno | §14 |
| 🌀 **Feed septum** | feed septum OK1DFC, OM6AA, W1GHZ, N2UO: misure, connettori, setto da tagliare, 3D, openEMS | §15 |
| 🕸️ **Costruisci la parabola** | parabola a rete su costole: dima, mozzo, rete, pesi, vento, DXF e PDF | §16 |
| 🖨️ **Anello porta LNB** | anello adattatore stampato in 3D per fissare il feed nel porta LNB: STEP, STL, materiale | §17 |
| ℹ️ **Credits** | autore, licenza, contributori, fonti | §18 |

**All'avvio non c'è nessuna banda scelta**: finché non scegli frequenza, parabola e feed, le schede dicono cosa manca e dove sceglierlo. Così nessun risultato nasce da un valore che non hai deciso tu. Il **materiale** parte invece da alluminio 6082/6061 T6, il più usato per questi feed.

**Campi numerici.** Il valore che scrivi viene preso da solo circa un secondo dopo l'ultimo tasto: non serve premere Invio né uscire dal campo. Puoi scrivere un numero **una cifra alla volta**, anche lentamente: il campo non torna indietro mentre scrivi (per «450» vedi 4, poi 45, poi 450) e il valore è controllato solo alla fine. Se scrivi un valore fuori dai limiti, cm-FeedLab mette nel campo il limite più vicino e sotto scrive un avviso con il minimo, il massimo e il valore usato (per esempio «5000 cm è più del massimo ammesso (1500 cm): ho messo 1500 cm»). Il **?** di ogni campo dice sempre i valori ammessi.

**Grafici 3D.** In tutte le viste 3D la **rotella** scorre la pagina, **🔍+ / 🔍−** nella barra del grafico ingrandiscono e rimpiccioliscono, **trascinando** si ruota e **🏠** torna alla vista intera.

### 4.2 La barra laterale, campo per campo

![Barra laterale con banda 1296 MHz, parabola, feed e materiale]({IMG}/s08_sidebar.jpg)

| Campo | Cos'è | Note |
|---|---|---|
| **📡 cm-FeedLab {VERSION}** | nome e versione | citala quando segnali un problema |
| **📘 Apri esempio** | un feed di esempio per ogni banda, scaricato dal repository GitHub | §3.7 |
| **Banda** | frequenza di lavoro | **1296 MHz (23 cm)**, **2320 MHz (13 cm)**, **2304 MHz (13 cm, USA)**, **3400 MHz (9 cm)**, **5760 MHz (6 cm)**, **10368 MHz (3 cm**, mm-FeedLab 1.1.0, §1.5), oppure **Altra frequenza…**. Scelto il feed, la frequenza resta bloccata (§1.6). **Mentre openEMS lavora** il menu è grigio anche prima: vedi §12.3 |
| **Frequenza (MHz)** | compare con «Altra frequenza…» | **1200–9500 MHz**, per esempio 8400 MHz |
| **λ** | lunghezza d'onda nello spazio libero, in cm | tutti i valori «in λ» si riferiscono a questa |
| **Parabola / Feed** | riepilogo della parabola (tipo, D in cm, f/D, angolo di apertura) e del feed scelto | compaiono dopo la scelta |
| **ℹ️ Informazioni sui materiali** | tabella di confronto dei materiali | §4.3 |
| **Materiale del feed** | il metallo del feed | fissa conducibilità σ e rugosità, quindi perdite e rumore; sotto: σ, profondità di penetrazione δ alla tua frequenza e una nota pratica |
| **Lingua / Language** | Italiano o English | cambia interfaccia, PDF e messaggi |

![Frequenza libera: «Altra frequenza…» e il campo in MHz (qui 8400 MHz)]({IMG}/s02_free_freq.jpg)

### 4.3 Informazioni sui materiali

![Informazioni sui materiali: confronto con voti a pallini]({IMG}/s03_materials.jpg)

La finestra mostra per ogni materiale conducibilità, rugosità, densità e **perdite rispetto al rame**, poi i voti a pallini (rosso = scarso … verde = ottimo) per lavorabilità, prezzo, reperibilità, resistenza agli agenti atmosferici e trattamenti, con pro e contro. A 23–6 cm le perdite ohmiche sono piccolissime (millesimi di dB): conta di più che il feed sia **facile da costruire** e **resista all'aperto**. L'alluminio è leggero ed economico; rame e ottone si saldano a stagno facilmente.

### 4.4 Pulsanti di servizio

| Pulsante | Cosa fa |
|---|---|
| **ℹ️ Credits** | autore, versione e fonti (come la scheda Credits) |
| **👤 Nome e nominativo** | il tuo nome e nominativo, scritti alla voce «Progettato da» di disegni, DXF e file di progetto (§3.6); sotto, il valore attuale |
| **🔄 Controlla aggiornamenti** | chiede a GitHub se c'è una versione nuova |
| **📖 Manuale** | apre questo manuale in PDF |
| **🐞 Segnala un problema** | apre la pagina GitHub delle segnalazioni con versione, feed e banda già compilati |
| **🩺 Info diagnostica** | testo pronto da copiare per una segnalazione (§4.5) |
| **openEMS (opzionale)** | «✅ pronto» se openEMS funziona, altrimenti rimanda alla scheda Full-wave openEMS |

### 4.5 Info diagnostica e log

![La finestra «🩺 Info diagnostica»]({IMG}/s09_diagnostics.jpg)

**🩺 Info diagnostica** apre un testo da copiare con: versione di cm-FeedLab, sistema operativo, Python e pacchetti; stato di openEMS e ultime simulazioni; progetto corrente (feed, frequenza, materiale, f/D e diametro); le ultime righe del log. Nella finestra: **💾 Salva come file**, **📂 Apri la cartella dei log**, **🐞 Segnala un problema**. cm-FeedLab non invia nulla da solo: sei tu a copiare il testo. Il log completo è in `logs/feedlab.log` nella cartella di configurazione.

## 5. 🧭 Procedura guidata

Qui descrivi la parabola e cosa vuoi ottenere; cm-FeedLab ti propone i feed adatti. La pagina ha tre colonne: **parabola** a sinistra, **obiettivo e illuminazione** al centro, **riepilogo della parabola** a destra. Sotto ci sono i grafici dell'illuminazione e la classifica dei feed.

![Procedura guidata: parabola primo fuoco da 190 cm, f/D 0,35, a rete, polarizzazione circolare, obiettivo G/T]({IMG}/s04_wizard.jpg)

### 5.1 Tipo di parabola

**Primo fuoco** oppure **Offset**. Su 23, 13 e 9 cm quasi tutte le parabole EME sono a primo fuoco; le offset si usano soprattutto a 6 cm. Non ci sono parabole a catalogo: le misure le scrivi tu, **in cm**.

### 5.2 Parabola a primo fuoco

| Campo | Cos'è |
|---|---|
| **Diametro (cm)** | diametro del bordo della parabola, da 10 a 1500 cm (15 m) |
| **Conosco** | cosa sai della parabola: **f/D**, **Focale**, **Profondità al centro** oppure **Punti misurati** |
| **f/D** | rapporto focale/diametro, da 0,2 a 2 |
| **Focale (cm)** | distanza dal vertice al fuoco: cm-FeedLab calcola f/D = focale / diametro |
| **Profondità (cm)** | profondità al centro, misurata con un'asta dritta appoggiata sul bordo: f = D² / (16 · profondità) |
| **Punti misurati** | tabella di punti (distanza dal centro, profondità) presi sulla superficie vera |

**Punti misurati.** Appoggia un'asta dritta sul bordo, attraverso il centro, e misura la profondità della superficie a varie distanze dal centro (almeno 3 punti a distanze diverse, meglio 6–10 su più diametri). cm-FeedLab trova la parabola che passa meglio per i punti (minimi quadrati) e scrive **focale**, **f/D**, **profondità al centro** e lo **scarto dei punti**, che è una stima per eccesso della precisione della superficie. È il metodo di KB2SA: spesso la parabola vera ha un f/D diverso da quello dichiarato.

### 5.3 Parabola offset

| Dati disponibili | Campi |
|---|---|
| **Diametro + f/D (come nei datasheet)** | **Diametro / larghezza (cm)** e **f/D offset** (focale divisa per la larghezza, la convenzione dei costruttori; 0,6 se non lo sai) |
| **Misure del riflettore (assi + profondità)** | **Asse lungo**, **Asse corto** e **Profondità massima** in cm, misurati sul riflettore |
| **Diametro + focale** | **Diametro proiettato**, **Focale del paraboloide madre**, **Distanza asse → bordo inferiore** |
| **Diametro + angolo di illuminazione** | **Diametro proiettato** e **Angolo di illuminazione richiesto** (gradi totali) |

cm-FeedLab calcola l'**f/D equivalente vista dal feed**, che è quello che conta per il progetto del feed.

![Parabola offset a 6 cm: i quattro modi di descriverla]({IMG}/s59_offset.jpg)

### 5.4 Superficie: piena o a rete

Con **A rete** scegli il **Tipo di rete** e ne scrivi le misure; un piccolo 3D di poche maglie mostra le lettere dei campi, così sai cosa misurare.

| Tipo di rete | Campi | Calcolo |
|---|---|---|
| **Rete quadrata saldata** | **A** passo della maglia da centro filo a centro filo (la misura nominale: 1/2" = 12,7 mm, 1/4" = 6,35 mm), **d** Ø filo | formula di Otoshi; foro libero A − d |
| **Rete esagonale (a torsione)** | **A** larghezza dell'esagono tra i lati, **d** Ø filo | Otoshi su una rete quadrata equivalente, per eccesso |
| **Rete stirata (romboidale)** | **A** diagonale lunga, **B** diagonale corta del rombo, **d** larghezza della lamella | Otoshi su una rete quadrata equivalente, per eccesso |
| **Lamiera forata (fori tondi)** | **A** passo dei fori, **B** Ø foro, **t** spessore della lamiera | formula di Otoshi per la lamiera forata (IEEE MTT 1972); ogni foro è una piccola guida sotto il taglio, che attenua circa 32 dB per ogni diametro di spessore |

Sotto il disegno cm-FeedLab scrive la perdita e, per la lamiera forata, l'attenuazione attraverso la lamiera; sotto 20 dB avvisa che i fori sono troppo grandi per la banda.

![Rete quadrata saldata: passo A e filo d]({IMG}/s05_mesh.jpg)

### 5.5 Precisione, ostacolo centrale e valori di partenza

- **Precisione superficie RMS (mm)**: scarto quadratico medio della superficie dal paraboloide ideale; dà la **perdita di Ruze**.
- **Ø ostacolo centrale (mm)**: feed, supporto o altro davanti alla parabola. **Vuoto** = l'ingombro del feed calcolato da cm-FeedLab.

Se non scrivi nulla, cm-FeedLab parte da valori medi tipici per la banda:

| Banda | Ø primo fuoco | Ø offset | f/D | Rete (passo / filo) | RMS |
|---|---|---|---|---|---|
| 23 cm | 300 cm | 150 cm | 0,40 | 12,7 / 1,0 mm | 3,0 mm |
| 13 cm | 240 cm | 120 cm | 0,40 | 6,35 / 0,8 mm | 2,0 mm |
| 9 cm | 240 cm | 120 cm | 0,40 | 6,35 / 0,8 mm | 1,5 mm |
| 6 cm e oltre | 180 cm | 120 cm | 0,40 | 3,2 / 0,5 mm | 1,0 mm |

I valori della parabola sono separati per banda: cambiando banda ritrovi la parabola che avevi scritto per quella banda.

### 5.6 Obiettivo, mezzi e illuminazione

| Campo | Scelte | Effetto |
|---|---|---|
| **Polarizzazione** | Lineare · Circolare | con la circolare cm-FeedLab tiene conto delle due sonde e della cross-polarizzazione, e propone anche i feed septum (23, 13, 9 cm) |
| **Obiettivo** | **Massimo guadagno (TX/terrestre)** · **Massimo G/T (RX, EME, sole)** · **Massime prestazioni RX (minimo rumore)** | il G/T bilancia guadagno e rumore; le prestazioni RX scelgono un'illuminazione più morbida e feed con lobi laterali e posteriori più bassi |
| **Mezzi di costruzione** | **Tornio / CNC** · **Solo lamiera e saldatura** | con solo lamiera cm-FeedLab preferisce feed fatti di tubi e lamiere |
| **Stima con simulazione rapida** | sì / no | la classifica usa il mode matching (circa 20 s) dove possibile |
| **Illuminazione della parabola** | **Automatica (consigliata)** · **Taper al bordo scelto da me** | automatica: il feed è progettato per l'obiettivo; altrimenti scegli tu il taper |
| **Taper al bordo (dB)** | 6–25 dB | 10–12 dB massimo guadagno; 12–16 dB più G/T (EME, RX); sotto 10 dB più spillover |

### 5.7 Il riquadro «Parabola» e l'illuminazione

A destra cm-FeedLab riassume la parabola: **f/D** (equivalente se offset), **angolo di apertura**, **diametro in λ** con l'**HPBW** stimato, **guadagno al 60 %**, **perdita di Ruze** e **perdita della rete** con la percentuale di potenza che passa.

Il riquadro **☀️ Illuminazione della parabola** mostra a sinistra l'illuminazione lungo il diametro (in dB, con le soglie −3 e −10 dB) e a destra la parabola illuminata in 3D (chiaro = più segnale, cerchi verde e rosso a −3 e −10 dB). Sotto: spillover, illuminazione, efficienza totale del modello cos^q e la f/D per cui il feed viene progettato.

![Illuminazione della parabola: taper al bordo, spillover ed efficienza]({IMG}/s06_illumination.jpg)

### 5.8 Trova il feed migliore

Premi **🔎 Trova il feed migliore**. La tabella propone **sempre tutti i feed**, a ogni banda e con qualunque f/D, e ognuno sceglie il suo: prima quelli adatti alla parabola, poi quelli **fuori campo**, con l'avviso «fuori campo: fatto per f/D …» nella colonna **Attenzione** (per i feed con choke fuori campo l'η non è stimata: verificala con openEMS). Le colonne:

| Colonna | Significato |
|---|---|
| **η stimata %** | efficienza calcolata = illuminazione × spillover × fase × cross-pol × blocking (modello d'apertura o design guide). Sulle parabole reali aspettati 12–15 punti in meno |
| **f/D ottimo del feed** | per i feed lisci, la f/D per cui il feed rende di più |
| **Ingombro Ø mm** | diametro esterno del feed, che fa ombra sulla parabola |
| **Perché** | il motivo, con i dati pubblicati (per esempio «Super-VE4MA: 79 % calc., 65 % misurato») |

Scegli il feed in **Feed da progettare** e premi **➡️ Usa questo feed**: la barra laterale mostra subito il feed scelto e le altre schede lavorano su quello. A 23, 13 e 9 cm la classifica comprende anche i **feed septum** (§15), sia in polarizzazione circolare sia in lineare (con l'avviso che sono feed a polarizzazione circolare).

![Classifica dei feed per la parabola da 190 cm, f/D 0,35, a 23 cm, polarizzazione circolare: i tre septum, poi VE4MA, KB2SA, Chaparral]({IMG}/s07_ranking.jpg)

Su parabole profonde (f/D 0,33–0,45) vincono i feed con choke; da f/D 0,5 in su in testa c'è il W2IMU (e, in circolare, il septum N2UO), gli altri seguono come fuori campo:

![Classifica per una parabola piena da 120 cm, f/D 0,6, a 2320 MHz: W2IMU dual-mode]({IMG}/s45_ranking_w2imu.jpg)

## 6. 📐 Progetto feed

![Progetto feed: quote del KB2SA a 1296 MHz e sezione assiale]({IMG}/s10_design.jpg)

### 6.1 Tipo di feed e quote

- **Tipo di feed**: puoi cambiare feed anche qui, senza passare dalla classifica. A 23, 13 e 9 cm l'elenco finisce con i tre feed 🌀 septum: sceglierne uno apre la scheda 🌀 Feed septum (§15).
- **Spessore parete (mm)**: 2,5 mm di default su tutte le bande (tubi e lamiere comuni). Cambia l'esterno, non l'interno.
- **Spessore piastra di fondo (mm)**: il backshort; «automatico» lo sceglie cm-FeedLab.
- **Quote (modificabili)**: tutte le quote interne in mm, con il loro nome tecnico. Per i feed con choke: **diametro della tromba** (horn_diam), **larghezza**, **profondità** e **arretramento dell'anello** (ring_width, ring_depth, ring_setback), **spessore della parete dell'anello** (ring_wall), **lunghezza** (length). Per il W2IMU: **Ø ingresso A**, **Ø apertura B**, **semiangolo del cono**, **lunghezza di fase C**.
- **Applica modifiche** usa le quote scritte; **Ripristina progetto** torna al progetto calcolato.

### 6.2 Sezione e note

A destra la **sezione assiale** (con la parete indicata), la **sezione laterale** e la **vista dalla bocca**. Passando il mouse su una quota la parte si colora sul disegno; passando sul disegno compare il nome della quota. Sotto:

- per quale f/D è progettato il feed e il taper al bordo sulla tua parabola;
- **lunghezza totale** e **Ø ingombro**, in mm e in λ, e la **tolleranza consigliata** (±0,1 mm a 23 cm);
- le **note del progettista** (§2.9);
- **Dati della regola di progetto**: i valori di partenza della regola pubblicata.

Connettore, sonde e fori non si scelgono qui ma nella scheda Ingresso coassiale.

![Progetto feed del W2IMU a 2320 MHz: ingresso A, apertura B, cono e cilindro di fasatura]({IMG}/s46_design_w2imu.jpg)

## 7. 🎛️ Laboratorio

Il Laboratorio fa provare varianti del feed e mostra subito se il rapporto segnale/rumore migliora o peggiora. Usa il simulatore rapido (mode matching), che calcola i feed **lisci** come il **W2IMU**. Per VE4MA, Chaparral e KB2SA il Laboratorio lo dice e rimanda a 📐 Progetto feed e a openEMS, dove lo **sweep di un parametro** prova da solo più valori di arretramento, profondità e larghezza del choke e del Ø della tromba.

Gli esempi di questo capitolo sono un **W2IMU a 2320 MHz** su una parabola piena da 120 cm, f/D 0,6.

![Laboratorio: taper al bordo, scenario d'uso e quote del W2IMU]({IMG}/s47_lab.jpg)

### 7.1 Taper e scenario d'uso

- **Taper al bordo (dB)**: lo stesso della Procedura guidata, sincronizzato.
- **Scenario d'uso (parabola, ricevitore, cielo)**: **Obiettivo** (TX massimo guadagno, RX massimo G/T, EME guadagno + G/T), **Elevazione (°)** (la stessa elevazione di lavoro del 3D di openEMS), **NF LNA (dB)**, **Perdita linea (dB)** tra feed e LNA, **RMS superficie (mm)**, **Att. zenitale (dB)** dell'atmosfera.

### 7.2 Quote del feed e risultato

Ogni quota ha un cursore con il valore in mm, in λ e la variazione percentuale dal progetto. Il W2IMU ha **Ø apertura B**, **lunghezza di fase C**, **semiangolo flare** e **Ø ingresso A**; sotto cm-FeedLab scrive la lunghezza del cono e la lunghezza totale.

**Risultato rispetto al progetto di partenza**:

| Valore | Esempio W2IMU 2320 MHz |
|---|---|
| **Δ S/N** | +0,00 dB (variante uguale al progetto) |
| **Efficienza** | 57,3 % (con blocking e supporti) |
| **Guadagno** | 26,88 dBi |
| **G/T** | 6,29 dB/K |
| **T antenna** | 33,4 K |
| **S11** | −29,8 dB |
| **Taper al bordo** | 12,4 dB |

Sotto: perdita ohmica del feed (0,005 dB in alluminio), scomposizione di **Tsys** (antenna, perdite, preamplificatore), effetto dei **supporti del feed** (impostati in Ingresso coassiale), scomposizione dell'efficienza e posizione del centro di fase. A destra il **lobo** della variante (pieno) sopra quello del progetto (tratteggio) e l'**efficienza vs f/D**.

![Risultato rispetto al progetto, lobo variante/progetto ed efficienza vs f/D]({IMG}/s48_lab_result.jpg)

### 7.3 Consigli

**💡 Consigli** commenta il risultato: taper nella zona buona, f/D ottimo del feed rispetto alla parabola, quanto G/T costa la linea feed→LNA, dove mettere il centro di fase. **✅ Applica queste quote al progetto** porta le quote del Laboratorio in 📐 Progetto feed, così disegno, STEP e openEMS le usano.

![Consigli del Laboratorio]({IMG}/s49_lab_advice.jpg)

### 7.4 Sensibilità

**Calcola sensibilità (≈ 7 punti per quota)** fa variare una quota alla volta e disegna come cambiano G/T e S11: si vede subito quali quote sono critiche e in che direzione conviene muoverle.

![Sensibilità: G/T e S11 al variare di ogni quota]({IMG}/s50_lab_sens.jpg)

### 7.5 Ottimizzazione automatica

Scegli le **Quote da ottimizzare**, le **Valutazioni massime** e l'**S11 massimo accettato**, poi **Ottimizza per** l'obiettivo dello scenario. cm-FeedLab cerca le quote migliori con il simulatore rapido e mostra il risultato prima di applicarlo.

![Ottimizzazione automatica]({IMG}/s51_lab_opt.jpg)

### 7.6 Tolleranze di lavorazione e resa

Ogni quota lavorata varia dentro la sua tolleranza: cm-FeedLab stima con un **Monte Carlo** come si distribuiscono efficienza, guadagno, G/T e S11 dei pezzi prodotti.

| Campo | Significato |
|---|---|
| **Tolleranza di lavorazione ± (mm)** | tolleranza generale (consigliata ±0,1 mm a 13 cm) |
| **Distribuzione delle quote** | uniforme nell'intervallo (prudente) o normale |
| **Perdita ammessa (dB)** | quanta perdita di G/T accetti |
| **S11 massimo (dB)** | limite per la resa |

**🎲 Analizza tolleranze** dà la **resa** (pezzi buoni), la perdita media di G/T, l'efficienza (5–95 %), l'S11 peggiore, l'istogramma e la tabella delle **quote critiche** con la tolleranza consigliata per ognuna. L'**ottimizzazione robusta** cerca le quote che danno il miglior risultato medio meno k·σ dentro le tolleranze, invece del picco nominale.

![Tolleranze di lavorazione e resa: a 13 cm con ±0,1 mm la resa è del 100 %]({IMG}/s52_lab_tol.jpg)

## 8. 📈 Simulazione & S11

Simulazione rapida del feed (mode matching), per i feed lisci. Per i feed con anelli o choke la scheda lo dice e mostra l'efficienza attesa dalle simulazioni W1GHZ/WD5AGO e i dati del progetto; i risultati veri vengono da openEMS (§12). Con un feed septum la scheda mostra i risultati openEMS di riferimento del septum (§15.5).

![Simulazione rapida: comandi e S11 del W2IMU a 2320 MHz]({IMG}/s54_sim.jpg)

In testa alla scheda: un breve riquadro che ricorda di verificare il progetto finale con openEMS e il **📖 Glossario: cosa vogliono dire i termini di questa pagina** (S11, modi, taper, spillover, centro di fase, HPBW e gli altri), con le figure accanto alle voci, e in fondo i termini del **feed septum** e della **parabola a rete** (costole, spicchi, dima…). Lo stesso glossario è il capitolo 21 di questo manuale.

### 8.1 Comandi

**Banda di analisi ± %**, **Punti in frequenza**, **Modi (precisione)**: più modi = più preciso e più lento.

### 8.2 S11 e modi

Il grafico mostra l'**S11** sulla banda con la frequenza di progetto. Sotto: S11 alla frequenza (nell'esempio −29,1 dB), il bilancio di potenza (deve essere 1,000) e il **contenuto modale all'apertura** (W2IMU: TM11 0,263 rispetto al TE11, fase −19°). L'S11 rapido non comprende la sonda: quello vero, visto dal connettore, lo dà openEMS.

### 8.3 Lobo ed efficienza

![Lobo del feed nei piani E e H, polare e cartesiano, con il bordo della parabola]({IMG}/s55_sim_pattern.jpg)

Il **lobo** nei piani E (φ = 0°) e H (φ = 90°), polare e cartesiano, con il bordo della parabola e l'angolo a −10 dB. Poi l'**efficienza della parabola vs f/D** scomposta (totale, spillover, illuminazione, fase, cross-pol) con la tua parabola segnata, e i valori:

| Valore | Esempio W2IMU 2320 MHz, 120 cm f/D 0,6 |
|---|---|
| **η sulla tua parabola** | 67,5 % |
| **Taper al bordo** | 12,4 dB |
| **f/D ottimo del feed** | 0,65 |
| **Centro di fase** | +6,46 mm (davanti all'apertura) |
| **HPBW della parabola** | 7,1° (E 7,16° / H 7,05°) |
| **Primo lobo laterale** | −20,3 dB |
| **Guadagno teorico** | 27,6 dBi (reale ≈ 26,7 dBi, 13 punti in meno) |

Il riquadro **G/T (prime focus, modello W1GHZ 2014)** calcola il G/T con NF del ricevitore e attenuazione zenitale.

![Efficienza vs f/D e valori del feed sulla parabola]({IMG}/s56_sim_eff.jpg)

## 9. 🌐 Lobo 3D e 🧊 Modello 3D

**🌐 Lobo 3D** mostra il lobo del feed in 3D (dopo la simulazione rapida), con la **Dinamica (dB)** regolabile.

![Lobo 3D del W2IMU a 2320 MHz]({IMG}/s57_lobe3d.jpg)

**🧊 Modello 3D** mostra il solido del feed nel materiale scelto, con la casella **Sezione a quarto (vedi l'interno)**. Il modello è lo stesso dello STEP e dell'STL, con i fori del connettore. In tutte le viste 3D: **rotella** scorre la pagina, **🔍+ / 🔍−** nella barra del grafico ingrandiscono e rimpiccioliscono, **trascina** ruota, **🏠** torna al pezzo intero.

![Modello 3D del KB2SA a 1296 MHz, sezione a quarto]({IMG}/s12_model3d.jpg)

![Modello 3D del W2IMU a 2320 MHz]({IMG}/s58_model3d_w2imu.jpg)

## 10. Ingresso coassiale

Il feed si alimenta con una **sonda coassiale**: un connettore **N o SMA** avvitato sulla parete della guida d'ingresso, con il pin (o un tondino saldato al pin) che entra nella guida. Il fondo della guida è chiuso da una piastra piana (backshort). cm-FeedLab calcola dove fare i fori e li mette nel modello 3D, nello STEP/STL e nel disegno PDF. Per il connettore cm-FeedLab si limita ai fori e al montaggio: non progetta piastrine o adattatori.

![Ingresso coassiale: connettore, sonde, flangia, posizione della sonda e fori]({IMG}/s13_coax.jpg)

### 10.1 Connettore, sonde, flangia

| Campo | Scelte |
|---|---|
| **Connettore** | **N** (consigliato a 23 e 13 cm, potenza) · **SMA** (piccolo, a 9 e 6 cm o per RX) |
| **Sonde** | **1 sonda** (polarizzazione lineare) · **2 sonde a 90°** (doppia lineare, o circolare con ibrido 90°) |
| **Flangia del connettore** | **25,4 mm** (Telegärtner J01021A0202 / J01021C0103, Amphenol 172117) · **17,5 mm** (Coax-Connectors 25-371-2-B3, G-Wave N-KFD0901) · **Altra: inserisco le quote del mio connettore** |

Le flange N a 4 fori non sono tutte uguali: le due proposte sono quelle commerciali più comuni, con le quote prese dai disegni dei costruttori. Prima di forare controlla il datasheet del connettore che compri.

### 10.2 Posizione della sonda

La tabella dà, per il feed scelto (esempio: KB2SA a 1296 MHz):

| Dato | Esempio |
|---|---|
| Ø interno guida d'ingresso | 200,1 mm |
| λ in aria / λg nella guida | 231,3 / 314,5 mm |
| Sonda 1: dal fondo interno (backshort) | 78,6 mm (λg/4) |
| Sonda 1: dalla base esterna del feed | 81,6 mm, 0° |
| Lunghezza della sonda (dalla parete interna) | 53,2 mm (≈ 0,23 λ, da rifinire) |
| Ø della sonda | 4,0 mm |
| Guida d'ingresso minima (fondo → tromba) | 235,9 mm |
| Spessore piastra di fondo | 3,0 mm |

Con due sonde la seconda è a 3λg/4 dal fondo, ruotata di 90°. Se la guida è abbastanza larga da far propagare anche il modo TM01, cm-FeedLab lo dice in giallo: la sonda deve restare ben centrata.

### 10.3 Fori per il connettore

![Fori per il connettore N e passi di montaggio]({IMG}/s14_coax_holes.jpg)

**Fori di fissaggio sul feed**: **filettati nella parete** oppure **passanti con vite e dado** (i dadi stanno dentro la guida e a queste frequenze non disturbano). La tabella dà il **foro centrale** (passa il PTFE, Ø 7,0 mm per l'N), la **flangia** (25,4 × 25,4 mm), l'**interasse dei 4 fori** (18,25 mm), i **fori della flangia** (Ø 3,30 mm: passa la M3), il **preforo per filettare** (M3: Ø 2,50 mm), i **fori passanti** (Ø 3,4 mm), la **lunghezza delle viti** (M3 × 5), il **pin centrale** e la **frequenza massima** del connettore.

**Come si monta**, passo per passo:

1. Traccia sul tubo la quota della sonda (dalla base) e la generatrice del connettore; per due sonde la seconda è a 90° attorno al tubo.
2. Fora il centro al diametro del PTFE, poi appoggia il connettore e segna i 4 fori di fissaggio.
3. Fora e filetta i 4 fori (oppure passanti, con i dadi all'interno).
4. Salda al pin un tondino di ottone o rame del diametro indicato e taglialo un po' più lungo del valore calcolato: si accorcia a piccoli passi misurando S11.
5. Chiudi il fondo con la piastra (backshort): deve fare un buon contatto su tutto il giro.

Sotto ci sono i **connettori consigliati** con i link ai datasheet.

### 10.4 Il tuo connettore («Altra»)

Con **Altra: inserisco le quote del mio connettore** compaiono i campi del tuo connettore e un **disegno quotato** che spiega le lettere:

| Campo | Cos'è |
|---|---|
| **Carica il datasheet** | PDF o immagine del disegno meccanico: cm-FeedLab legge il testo (anche con OCR, senza internet) e propone i valori, **da controllare** |
| **A · Lato flangia** | lato della flangia quadrata |
| **B · Interasse fori** | distanza tra i centri dei fori |
| **C · Ø fori della flangia** | per scegliere la vite |
| **D · Ø foro centrale (PTFE)** | il foro da fare sul tubo |
| **E · Ø pin** | per scegliere il tondino della sonda |
| **F · Vite** | M2, M2.5, M3, M4… |
| **Ø preforo per filettare** | proposto dalla vite, modificabile |

![Connettore «Altra»: campi A–F e disegno quotato del connettore N]({IMG}/s19_coax_custom.jpg)

### 10.5 Appoggio della flangia sul tubo

La flangia è piana, il tubo è tondo: agli angoli resta una luce (nell'esempio 0,79 mm su un tubo Ø 205 mm). Tre modi:

| Scelta | Cosa fa cm-FeedLab |
|---|---|
| **a mano (lima o spessore)** | dice quanta luce resta; spiana una piccola sede, o metti sotto la flangia uno spessore sagomato o un po' di stagno, così il connettore non si storce stringendo le viti |
| **adattatore a sella** | disegna una piastrina piana sopra e curva sotto come il tubo, con i fori: STEP e STL da stampare o fresare |
| **zona spianata sul feed** | fa una piccola zona piana sul tubo (nel 3D e nel disegno) e avvisa se la parete diventa troppo sottile |

![Adattatore a sella: piastrina curva con i fori del connettore]({IMG}/s18_coax_saddle.jpg)

### 10.6 Il connettore montato (3D)

Il 3D mostra la guida d'ingresso sezionata, la piastra di fondo, la flangia, il corpo del connettore, il PTFE nel foro centrale, il pin, la sonda e le viti (con i dadi, se i fori sono passanti). **Vista esplosa** separa i pezzi. Si ruota col mouse. Sotto il 3D la riga **🔩 Viteria** dice quante viti servono, di che tipo e lunghezza (per esempio 4 viti ISO 4762 M3 × 5 mm, inox A2); la stessa riga è nel disegno PDF.

![Il connettore N montato sul feed, vista esplosa]({IMG}/s16_coax_3d.jpg)

### 10.7 Supporti del feed e isolamento delle sonde

I supporti del feed fanno ombra sulla parabola e riflettono un po' di rumore del terreno; con due sonde, il carico (o la linea TX) dell'altra porta entra in ricezione attenuato dall'isolamento. cm-FeedLab li mette nel G/T del Laboratorio, dell'analisi openEMS e del file di progetto.

| Campo | Esempio (190 cm a 23 cm) |
|---|---|
| **Supporti (n.)** | 4 |
| **Larghezza dei supporti (mm)** | 20 |
| **Materiale** | metallo o vetroresina |
| **Isolamento tra le sonde (dB)** | 25 (con 2 sonde) |
| → Ombra dei supporti sulla parabola | 2,68 % |
| → Guadagno perso per l'ombra | −0,24 dB |
| → Rumore del terreno riflesso dai supporti | +2,3 K |

Supporti in vetroresina fanno molta meno ombra e meno rumore (KB2SA: circa 3 K in meno su 1,9 m a 23 cm).

### 10.8 Cavo tra la sonda e il preamplificatore

La tabella mostra quanto rumore aggiunge e quanto G/T costa ogni perdita tra la sonda e l'LNA (0,05–0,5 dB). Nell'esempio **ogni 0,1 dB costa 0,29 dB di G/T**. Metti l'LNA direttamente sul connettore del feed, con il relè coassiale migliore che hai e niente adattatori o cavi in mezzo.

![Supporti del feed, isolamento delle sonde e cavo verso l'LNA]({IMG}/s17_coax_struts.jpg)

## 11. 📄 Disegno & STEP

![Disegno & STEP: materiale, titolo, tolleranza, nome file e pulsanti]({IMG}/s21_drawing.jpg)

| Campo / pulsante | Cosa fa |
|---|---|
| **Materiale** | testo del cartiglio (materiale e finitura interna) |
| **Titolo** | titolo del disegno |
| **Tolleranza generale di lavorazione ±** | consigliata per la frequenza (±0,1 mm a 23 cm) |
| **Nome file** | nome dei file generati |
| **📄 Genera PDF** | disegno quotato in A4 orizzontale: sezione assiale con le quote, tabella delle quote in mm e in λ, note del progetto e cartiglio; secondo foglio con i **fori del connettore** |
| **🧊 Genera STEP** | modello 3D per CAD/CAM, con i fori |
| **🖨️ Genera STL** | per la stampa 3D |
| **🧾 Parametri JSON** | tutte le quote in un file di testo |

![Il disegno PDF del KB2SA, primo foglio]({IMG}/s22_drawing_pdf1.jpg)

![Il disegno PDF, foglio dei fori del connettore]({IMG}/s22_drawing_pdf2.jpg)

## 12. 🖥️ Full-wave openEMS

cm-FeedLab funziona anche senza openEMS: le altre schede usano il simulatore rapido. In testa alla scheda il riquadro **🔬 openEMS è facoltativo, ma consigliato** spiega perché verificare il feed finale con un simulatore full-wave (lo stesso testo in cm-FeedLab e mm-FeedLab). **openEMS** (FDTD, gratuito) serve per un'analisi di riferimento e per i feed con choke. Una simulazione richiede da minuti a molte ore: la avvii tu e gira in background, anche se chiudi cm-FeedLab.

| Sottoscheda | Cosa fa |
|---|---|
| **① Installazione openEMS** | installazione guidata e controllo |
| **② Nuova analisi** | simulazione del feed: singola, convergenza della mesh, sweep di un parametro |
| **③ Simulazioni** | simulazioni in corso e terminate |
| **④ Risultati** | analisi dei risultati e G/T vs elevazione da un campo lontano CST |
| **⑤ Space mapping** | openEMS corregge il modello rapido (feed lisci) |
| **⑥ Simulazione feed + parabola** | script openEMS e macro CST di feed e parabola insieme, 3D all'elevazione di lavoro |
| **⑦ Modello STEP (CST)** | lo STEP di feed e parabola fatto in CST o in un CAD, simulato così com'è |

### 12.1 ① Installazione openEMS

![Installazione guidata di openEMS]({IMG}/s23_openems.jpg)

Su **Windows** la procedura guidata scarica l'ultima versione ufficiale da GitHub (circa 100 MB), la estrae in una cartella dell'utente (senza diritti di amministratore), imposta `OPENEMS_INSTALL_PATH`, installa i binding Python nel Python di cm-FeedLab e lancia una simulazione di prova. Sorgente: **Scarica da GitHub**, **Zip già scaricato** oppure **Già installato in una cartella**. **🔎 Mostra l'ultima versione disponibile** e **⬇️ Installa openEMS** fanno il resto. Su **Linux/macOS** installa openEMS dal gestore di pacchetti o compilalo, poi indica la cartella.

**Binding Python da soli.** Se openEMS è installato ma i suoi binding Python non sono collegati al Python di cm-FeedLab (per esempio dopo un aggiornamento di cm-FeedLab), la prima volta che apri la scheda cm-FeedLab li rimette da solo: compare per qualche secondo «Collego openEMS a cm-FeedLab (binding Python, una volta dopo ogni aggiornamento)…». Lo fa una volta per sessione; se non ci riesce restano l'avviso e il pulsante per installarli a mano.

### 12.2 ② Nuova analisi

![Nuova analisi: tipo, banda, mesh]({IMG}/s24_openems_new.jpg)

In testa il feed che verrà simulato (tipo, frequenza, Ø apertura, lunghezza). Se una simulazione è già in corso, sopra a tutto compare la riga **⏳ openEMS sta lavorando** (feed, avanzamento, tempo che resta) con **⏹️ Ferma la simulazione** (§12.3).

| Campo | Significato |
|---|---|
| **Tipo di analisi** | **Singola simulazione** · **Convergenza della mesh** (stessa geometria a più densità) · **Sweep di un parametro** (una quota fatta variare: per i choke arretramento, profondità, larghezza, Ø tromba) |
| **Banda ± %** | 2–25 %, predefinita 10 % |
| **Frequenze del lobo** | 1, 3, 5 o 7 |
| **Fine simulazione (energia −dB)** | 30–60 dB: più alto = più preciso e più lungo |
| **Thread CPU (0 = tutti)** | quanti core usare |
| **Celle per λ** | densità della mesh nel feed, mai sotto 100 (predefinita 150) |
| **Sfera completa a f0** | direttività vera e potenza irradiata |
| **Salva il campo E (ParaView)** | per vedere il campo con ParaView |
| **Aria attorno al feed (λ)** | predefinita 0,5 λ |
| **Etichetta** | entra nel nome della simulazione |
| **Celle per λ in aria** | fuori dal feed la mesh si allarga gradualmente (predefinita 20) |
| **Gradazione mesh** | rapporto massimo tra celle vicine (1,2–1,5) |
| **Simmetria** | **modello intero**: la sonda coassiale non è simmetrica |
| **Feed + parabola nello stesso modello** | vedi §12.6 |

La riga **Ingresso coassiale** riassume il modello: connettore, Ø e lunghezza della sonda, distanza dal fondo, **porta concentrata da 50 Ω** tra parete e sonda. L'**S11 è quello visto dal connettore**.

![Stima di celle, RAM e durata, avvio o solo script]({IMG}/s25_openems_new2.jpg)

La tabella stima **celle (M)**, **RAM** e **durata** (nell'esempio KB2SA a 23 cm, 150 celle/λ: 64 M celle, 5,9 GB, circa 11 ore su un PC desktop tipico; la stima si calibra da sola sulle simulazioni già fatte). **▶️ Avvia in background** lancia la simulazione; **📦 Solo script (per un altro PC)** scarica lo script da far girare altrove.

### 12.3 ③ Simulazioni

Elenco delle simulazioni con stato (in coda, in corso, completata, errore, ferma), avanzamento e ultime righe del log. Per ognuna: **⏹️ Ferma** (subito visibile sulla riga della simulazione in corso), e nel menu **⋯** **📂 Apri cartella**, **🗑️ Elimina**, **📊 Vedi i risultati**. **🔄 Aggiorna lo stato** rilegge tutto.

![③ Simulazioni con openEMS al lavoro: banda bloccata nella barra laterale e conferma prima di fermare]({IMG}/s96_oems_stop.jpg)

**Fermare una simulazione.** In cima a ② e ③, finché openEMS lavora, c'è la riga **⏳ openEMS sta lavorando** con feed, percentuale e tempo che resta, e il pulsante rosso **⏹️ Ferma la simulazione**. Ogni Ferma chiede conferma (**Fermare openEMS?** per il pulsante in cima, **Fermare questa simulazione?** per quello di una riga): i risultati della simulazione in corso vanno persi. **⏹️ Sì, ferma** la interrompe, **↩️ No, continua** la lascia andare. Una simulazione fermata resta nell'elenco con lo stato *ferma*: la puoi eliminare o rilanciare da ②.

**La banda è bloccata mentre openEMS lavora.** La simulazione usa la geometria e la frequenza del progetto aperto: cambiarle a metà renderebbe i risultati impossibili da leggere. Per questo, finché una simulazione è in corso, nella barra laterale il menu **Banda**, **Altra frequenza** e **🧭 Ricomincia dalla procedura guidata** sono grigi e sotto compare l'avviso **⏳ Simulazione in corso: attendi la fine o fermala**, con lo stesso **⏹️ Ferma la simulazione**. L'avviso si aggiorna da solo ogni pochi secondi: quando openEMS finisce, o quando lo fermi, la banda si sblocca senza fare nulla. Le altre schede si usano normalmente.

### 12.4 ④ Risultati

- **📥 Campo lontano CST dell'antenna intera: T antenna e G/T in funzione dell'elevazione.** Per chi simula parabola + feed in CST, come Bill KB2SA: esporta il campo lontano (Farfield > Export, ASCII, θ e φ a passi di 1°) e caricalo qui. Scegli **Frequenza (MHz)**, **NF LNA**, **Perdita linea** e **Cielo e terreno**: **ANTC (KB2SA)** (tabelle del codice ANTC) oppure **atmosfera cm-FeedLab**. cm-FeedLab fa il calcolo di ANTC e disegna **G/T e T antenna da 0° a 90°**. Va bene anche il campo lontano prodotto dagli script openEMS di cm-FeedLab, che usa lo stesso formato.
- **…oppure carica un results.json** prodotto da un altro PC o da uno script.
- Per le simulazioni completate: efficienza sulla parabola, direttività, guadagno, G/T, centro di fase, HPBW, primo lobo laterale, **S11** (e **S21**, l'isolamento tra le sonde, con due sonde), lobi co- e cross-polari, efficienza vs f/D, report scaricabile.

![④ Risultati: carico del campo lontano dell'antenna intera]({IMG}/s26_results_antc.jpg)

![G/T e T antenna da 0° a 90° per la parabola KB2SA da 1,9 m (campo lontano openEMS): T antenna 54,2 / 20,5 / 10,5 K a 10° / 30° / 90°]({IMG}/s27_results_antc2.jpg)

### 12.5 ⑤ Space mapping

Il **modello rapido** esplora, **openEMS** verifica pochi candidati e le differenze **correggono** il modello rapido, che viene ottimizzato di nuovo, finché il risultato full-wave smette di migliorare. Ogni iterazione è una simulazione in background. Disponibile per i feed lisci (W2IMU).

### 12.6 ⑥ Simulazione feed + parabola

È il **metodo di Bill KB2SA**: feed e parabola nello stesso modello full-wave, perché l'interazione tra feed e parabola cambia guadagno, isolamento, rapporto assiale e diagramma. La temperatura d'antenna e il G/T in funzione dell'elevazione si calcolano col codice **ANTC** di Martin Macaš e Rastislav Galuščák (2009).

![⑥ Script per simulatori full-wave con feed + parabola]({IMG}/s29_feeddish.jpg)

| Campo | Significato |
|---|---|
| **Banda ± %**, **Celle per λ**, **Frequenze del lobo** | come in ② |
| **Feed + parabola nello stesso modello** | acceso: la parabola entra nel modello |
| **Posizione del feed: fuoco dall'apertura (mm)** | dove cade il fuoco rispetto all'apertura del feed (negativo = dentro il feed; KB2SA: −65 mm) |
| **Supporti** | presi da Ingresso coassiale (es. 4 × Ø 20 mm, metallo) |
| **Tutte e due le sonde (2 simulazioni)** | con 2 sonde, una simulazione per porta: S11, S21 e polarizzazione circolare |

La parabola è modellata **piena e in metallo perfetto**: la rete non è nel modello, il passaggio di potenza attraverso le maglie (Otoshi) lo aggiunge dopo l'analisi. Il feed resta a piena risoluzione; nell'aria e sulla parabola vale «Celle per λ in aria».

**🧊 Modello 3D: parabola + feed, all'elevazione di lavoro.** Il modello che va in simulazione: feed col fondo e le sonde, parabola, supporti e fuoco (punto rosso), sul palo all'elevazione scelta, col terreno e l'orizzonte. In giallo il fascio principale; attorno al bordo lo **spillover**, in rosso dove guarda il terreno caldo (290 K) e in azzurro dove guarda il cielo freddo. Il cursore **Elevazione °** cambia l'**elevazione di lavoro** di tutto il progetto (è la stessa del Laboratorio e dei Risultati e si salva nel progetto). Accanto: **T antenna**, **Tsys**, **G/T** e **Guadagno** del modello rapido e la curva del G/T con il punto all'elevazione scelta.

![Parabola da 190 cm e feed KB2SA a 30° di elevazione: T antenna 36,8 K, Tsys 63,5 K, G/T 6,82 dB/K]({IMG}/s30_feeddish_3d.jpg)

![Lo stesso 3D a 74° di elevazione, con un'altra parabola: il fascio si alza, la parabola si inclina e il punto sulla curva del G/T segue il cursore]({IMG}/s32_feeddish_elev.jpg)

Sotto il 3D cm-FeedLab stima la simulazione (celle, RAM, durata: con la parabola sono molte ore e molti GB, si fa girare su un PC potente o di notte) e prepara:

- **⬇️ Script openEMS all'elevazione scelta (.zip)**: script Python con il modello, il calcolo del campo lontano dell'antenna intera, **T antenna e G/T a quell'elevazione col metodo ANTC** (campo lontano inclinato, cielo e terreno dalla tabella ANTC, NF 0,3 dB, perdita di linea 0,1 dB) e la **curva da 0° a 90°** (`gt_vs_elevation.csv`), più il campo lontano in formato CST da dare ad ANTC; opzioni `--elev N` e `--antc` per cambiare elevazione o rifare solo il calcolo.
- **⬇️ Macro CST all'elevazione scelta (.zip)**: macro VBA (.bas) che costruisce feed, sonde, supporti e parabola in CST Studio Suite (versioni vecchie e nuove), con le porte e i monitor del campo lontano, più lo script `antc_feedlab.py` per fare il calcolo ANTC sul campo lontano esportato da CST.

Ogni zip contiene le istruzioni (LEGGIMI).

![Stima della simulazione e i pulsanti degli script openEMS e CST]({IMG}/s31_feeddish_scripts.jpg)

**Esempio reale.** Feed KB2SA a due sonde N e parabola primo fuoco da 1,9 m, f/D 0,35, fuoco 65 mm dentro il feed, 4 supporti Ø 20 mm, simulati con openEMS a 100 celle/λ nel feed: guadagno 25,8 dBi, efficienza 57 %, S11 −14,5 dB, isolamento 17,8 dB, HPBW 8,7° (E) e 7,6° (H). Col campo lontano di questa simulazione il codice ANTC originale (Matlab) e cm-FeedLab danno lo stesso G/T entro 0,02 dB: 10,2 dB/K allo zenit, 9,2 dB/K a 30°, 6,8 dB/K a 10°. I file sono nella cartella `examples/kb2sa_1900` del repository.

### 12.7 ⑦ Modello STEP (CST)

Se hai già il modello 3D completo dell'antenna (fatto in CST o in un CAD), cm-FeedLab lo simula **così com'è**, senza ridisegnarlo. Carica il **File STEP** (AP203/AP214/AP242, in millimetri): feed, sonde con il loro coassiale, setto, choke, parabola primo fuoco e bordo. Ogni solido diventa **metallo perfetto** in openEMS senza cambiare forma; i solidi chiamati «Air» restano vuoti; ogni coassiale (pin dentro un tubo, a filo all'estremità esterna) diventa una **porta da 50 Ω**. Si fa una simulazione per porta, come in CST.

Campi: **Frequenza (MHz)**, **Celle per λ nel feed** (100 per i risultati, 30 per una prova), **Celle per λ in aria** (16; 24 per la verifica di convergenza), **Banda da / a (MHz)** (per confrontare con CST usa la stessa banda, Bill KB2SA: 1200–1400 MHz) e **Fine simulazione** (−35 dB per i risultati). Dopo la lettura (circa un minuto) cm-FeedLab dice diametro, f/D e posizione del fuoco della parabola trovata e quante porte ha visto, poi dà **📦 File openEMS (una cartella per porta)** e **▶️ Avvia qui in background**. A simulazioni finite, ④ Risultati si apre da solo su tutte le porte. Esempio nel repository: `examples/kb2sa_step_1900` (KB2SA 1,9 m di Bill KB2SA).

![⑦ Modello STEP (CST)]({IMG}/s61_step_cst.jpg)

## 13. 📦 Output di progetto

![Output di progetto: documenti da generare]({IMG}/s33_output.jpg)

### 13.1 I documenti

Scegli quali documenti generare (**✅ Seleziona tutto** per il pacchetto completo), premi **⚙️ Genera** e scarica i file uno per uno o tutti insieme in uno ZIP.

| Documento | Contenuto |
|---|---|
| **📄 Report completo di progetto (PDF)** | copertina con i risultati, simulazioni, parabola, disegno, openEMS, tabella dei dati |
| **📈 Simulazioni veloci del feed (PDF)** | guadagno, G/T, efficienze, taper, S11, centro di fase, lobo E/H |
| **🖥️ Simulazioni openEMS del feed (PDF)** | i risultati delle simulazioni completate di questo feed |
| **📡 Parabola: dati ed efficienza (PDF)** | dati della parabola, illuminazione e scomposizione dell'efficienza |
| **🧪 Script per simulatori: openEMS + macro CST** | come in ⑥ (§12.6) |
| **📐 Disegno del feed (PDF)** | il disegno quotato con i fori del connettore |
| **🧊 Modello 3D del feed (STEP + STL)** | come in Disegno & STEP |
| **📋 Tabella di tutte le quote e i dati (PDF + CSV)** | tutto in tabella |
| **💾 File di progetto (.json)** | il progetto, da riaprire in cm-FeedLab o da scambiare |

**Nome file** dà il nome a tutti i file. **💾 Salva anche nella cartella output** (attiva) li copia anche nella cartella mostrata sotto, con **📂 Apri la cartella**.

![Documenti generati, pronti da scaricare]({IMG}/s34_output_gen.jpg)

### 13.2 Quanto costa farlo? Stima del prezzo

cm-FeedLab stima il prezzo **dalle quote del feed**: tubo commerciale tagliato e sfacciato al tornio, lamiera tagliata al laser (fondo, anelli, cono sviluppato), lamiera calandrata dove il tubo commerciale non basta, giunzioni (TIG per l'alluminio, brasatura per rame e ottone) e fori del connettore. La tabella dà il prezzo pezzo per pezzo in **Asia**, **Europa** e **USA**, per **1 feed** e **10 feed** (a pezzo), il **totale** e la riga **Fai da te** (tubo e lamiere già tagliati, calandri e rivetti o stagni tu).

È solo una **stima** (circa ±40 %), IVA e spedizione escluse: il prezzo vero lo dà l'officina quando carichi il pacchetto. Calandratura e saldatura dei cilindri larghi e del cono: pochi siti le prezzano subito, spesso serve una richiesta o un'officina vicina. Al posto della saldatura vanno bene rivetti o viti, purché il contatto elettrico sia continuo lungo tutta la giunzione.

![Stima del prezzo del KB2SA a 23 cm: tubo, fondo, choke, giunzioni, totale e fai da te]({IMG}/s35_price.jpg)

### 13.3 Pacchetto per il preventivo e officine online

**📦 Prepara il pacchetto (STEP + DXF + CSV)** crea lo STEP del feed, il **DXF delle lamiere** da tagliare al laser (fondo, fondi dei choke, cono sviluppato, con numero del pezzo e spessore) e la **distinta dei pezzi** in CSV. cm-FeedLab non invia nessun file: sei tu a caricarlo sul sito di un'officina.

**🌍 Officine online** elenca i servizi che accettano questi file, divisi in **taglio laser e piegatura della lamiera**, **tornitura e fresatura CNC** e **stampa 3D**, per Asia, Europa (anche italiane) e USA, con il link.

![Officine online per lamiera, CNC e stampa 3D]({IMG}/s36_shops.jpg)

### 13.4 Aprire e confrontare progetti

- **📂 Apri un file di progetto**: carica un `.json` di cm-FeedLab e premi **📂 Apri progetto**; tutte le schede tornano come quando l'hai salvato (parabola, feed, quote, connettore, supporti, elevazione, misure).
- **📁 Apri dai miei feed**: i progetti salvati nella cartella output, i più recenti in cima.
- **🌐 Progetti dal repository pubblico**: progetti pronti (file di progetto, disegno PDF, STEP) nella cartella `projects` del repository GitHub.
- **📊 Confronta progetti**: carica due o più file di progetto (anche con f/D, frequenze o parabole diverse) e confrontali; cm-FeedLab usa i risultati salvati nei file, senza ricalcolare.

![Aprire un progetto, i miei feed, progetti pubblici e confronto]({IMG}/s37_projects.jpg)

## 14. 🧪 Misure vs simulazione

Carica le misure fatte sul feed e sulla stazione: cm-FeedLab le sovrappone alla simulazione dello stesso feed sulla stessa parabola. Le misure si salvano nel file di progetto. Ogni sottoscheda ha **📘 Come fare la misura**.

### 14.1 ① S11 / ROS

Carica la misura di S11 (**Touchstone .s1p/.s2p** o **CSV** frequenza, dB): cm-FeedLab la sovrappone alla simulazione e dice se l'accordo è buono, discreto o scarso. Accorcia la sonda a piccoli passi finché il minimo di S11 cade sulla frequenza di lavoro.

![① S11 / ROS]({IMG}/s38_measure.jpg)

### 14.2 ② Diagramma di radiazione

cm-FeedLab dice la **distanza minima sorgente-feed** (2D²/λ e comunque più di 10 λ: a 23 cm circa 2,3 m). Incolla la tabella misurata (angolo; livello E; livello H, in dB) o carica un file .csv/.txt. Opzioni: **Livelli in potenza lineare** (mW, µW) e **Correggi lo zero del rotore** (centra i punti a −3 dB).

![② Diagramma di radiazione]({IMG}/s39_measure_pattern.jpg)

### 14.3 ③ Sole e cielo freddo

Si regola la stazione per il **massimo rapporto Sole/cielo freddo**, non per il massimo del Sole: il massimo del Sole è il massimo guadagno (TX), il massimo rapporto è il massimo G/T (RX). I due punti non coincidono (KB2SA).

**🎯 Regolare feed e choke col Sole e il cielo freddo**:

1. Monta il feed con le quote di cm-FeedLab e la posizione del feed calcolata (con i feed a choke il fuoco cade spesso dentro il feed).
2. Scegli un cielo freddo lontano dalla Via Lattea, sopra 40° di elevazione, e il Sole sopra 40°.
3. Leggi il rumore sul cielo freddo, poi sul Sole: annota la differenza in dB.
4. Sposta il **feed** avanti e indietro a **passi di 10 mm** e ripeti: tieni la posizione con la differenza più alta.
5. Con un feed a choke, sposta l'**arretramento del choke a passi di 5 mm** e ripeti.
6. Rifai i punti 3–5 due o tre volte: le regolazioni si influenzano.

Il ricevitore: AGC, riduttore di rumore e noise blanker **spenti**, banda stretta, ricevitore **lineare** (abbassa il guadagno RF finché il Sole non lo satura). Il Sole varia di giorno in giorno: confronta le regolazioni a distanza di pochi minuti.

**Stazione al momento della misura**: elevazione del cielo freddo e del Sole, NF del preamplificatore, perdita tra feed e preamplificatore, temperatura del terreno, attenuazione zenitale, RMS della parabola. **Misure**: **Y terreno / cielo freddo** e **Y Sole / cielo freddo** in dB. **Flusso solare**: alla tua frequenza (SFU) oppure interpolato dai dati **RSTN 1415, 2695 e 4995 MHz**. Con il lobo simulato (openEMS) cm-FeedLab confronta il rapporto misurato con quello atteso.

![③ Sole e cielo freddo: la guida alla taratura]({IMG}/s40_measure_sun.jpg)

![Stazione, misure Y e flusso solare]({IMG}/s41_measure_sun2.jpg)

### 14.4 ④ Lobo da CST / HFSS / GRASP

Carica il lobo del feed esportato da un altro simulatore (**CST .txt**, **HFSS .csv/.ffd**, **GRASP .cut**): cm-FeedLab lo confronta con la propria simulazione e calcola l'efficienza sulla tua parabola con le stesse formule. **Feed polarizzato lungo y** scambia i piani E e H. Per il campo lontano dell'**antenna intera** (feed + parabola) usa invece ④ Risultati di openEMS (§12.4).

![④ Lobo da CST / HFSS / GRASP]({IMG}/s42_measure_cst.jpg)

## 15. 🌀 Feed septum

Il **feed septum** dà la **polarizzazione circolare senza ibrido**: un **setto a gradini** (una lamiera tagliata) divide la guida in due metà, ognuna con la sua sonda e il suo connettore **N o SMA**. Una porta riceve in **RHCP**, l'altra in **LHCP**: con la parabola, una per trasmettere e una per ricevere l'eco EME (che torna con il senso invertito). cm-FeedLab ne propone quattro, a **23, 13 e 9 cm** (a 6 e 3 cm non ci sono):

| Feed | Guida | f/D adatto | Note |
|---|---|---|---|
| **OK1DFC septum quadrato** | quadrata, lato 0,63 λ | 0,35–0,40 | misure del foglio di calcolo di OK1DFC (1296 MHz) scalate con λ; il più costruito in EME |
| **OM6AA septum circolare** | tonda, Ø 0,8 λ | 0,35–0,40 (con choke 0,38–0,50) | OM6AA non ha pubblicato i gradini: proporzioni OK1DFC portate in guida tonda e ottimizzate con openEMS; **choke** facoltativo per parabole meno profonde |
| **Septum quadrato con choke tondo, W1GHZ** | quadrata con choke | 0,33–0,43 | choke tondo a filo della bocca (W1GHZ) |
| **N2UO septum circolare dual-mode** | tonda, Ø 0,8 λ, poi cono fino alla tromba Ø 1,32 λ | 0,50–0,60 | misure di Marc Franco N2UO a 1296 MHz (guida Ø 184, setto a 5 gradini, tromba Ø 304,8) scalate con λ; ottimizzato per f/D 0,55; nel pacchetto anche lo sviluppo del cono e del tubo della bocca (DXF) |

### 15.1 Come si sceglie

Il septum compare **solo a 23, 13 e 9 cm** in due posti:

- nella **classifica della 🧭 Procedura guidata** (§5.8), con i feed normali: con polarizzazione **Circolare** spesso è in testa, perché non serve l'ibrido;
- nell'elenco **Tipo di feed** di **📐 Progetto feed**, in fondo, con l'icona 🌀.

![Classifica a 1296 MHz, parabola 190 cm f/D 0,35 a rete, polarizzazione circolare: i tre septum in testa]({IMG}/s63_ranking_septum.jpg)

Scelto un septum, cm-FeedLab apre la scheda **🌀 Feed septum**. Le schede dei feed a simmetria circolare (📐 Progetto feed, 🎛️ Laboratorio, 🧊 Modello 3D, Ingresso coassiale, 📄 Disegno & STEP) **restano bloccate** e mostrano due pulsanti: **🌀 Vai a Feed septum** e **🧭 Ricomincia dalla procedura guidata** (per tornare a un feed normale). **📈 Simulazione & S11** e **🌐 Lobo 3D** mostrano invece i risultati openEMS di riferimento del septum. La frequenza resta bloccata come per gli altri feed (§1.6).

![Con un septum scelto le schede dei feed normali restano bloccate]({IMG}/s72_septum_blocked.jpg)

### 15.2 I dati del feed

![La scheda 🌀 Feed septum: tipo, frequenza, connettore, lamiere, flangia, fori]({IMG}/s64_septum.jpg)

- **Feed septum**: OK1DFC, OM6AA, W1GHZ o N2UO (puoi cambiarlo qui; il progetto segue la scelta).
- **Frequenza**: quella della barra laterale, bloccata per il progetto.
- **Connettore**: **N** o **SMA** (proposto secondo la banda).
- **Lamiera del setto (mm)**: proposta secondo λ; **Parete della guida (mm)**: 2,5 mm di default, come per gli altri feed.
- **Choke OM6AA (f/D 0,5)**: solo per l'OM6AA, anello 0,61 λ × 0,47 λ, 0,15 λ dietro la bocca, per parabole meno profonde.
- **Flangia del connettore**: le flange quadre a 4 fori cambiano tra i costruttori (per esempio 25,4 mm con fori a 18,25 mm); controlla il datasheet del tuo connettore. Con **Altra** usi le misure scritte nella scheda Ingresso coassiale (§10.4).
- **Fori di fissaggio**: **filettati nella parete** oppure **passanti con dado** all'interno (meglio con pareti sottili, sotto 2,5 mm con M3).
- **Appoggio della flangia sul tubo** (solo OM6AA, guida tonda): **diretto**, **adattatore a sella** in alluminio (STEP e STL nel pacchetto) o **zona spianata**. Con la guida quadra la flangia appoggia sulla parete piana.
- **Sonde (taratura)**: lunghezza della sonda e distanza dal fondo, già ottimizzate con openEMS. Si rifila la sonda per il minimo S11.

Sotto i dati, un riquadro spiega **come lavora cm-FeedLab sul septum**: le simulazioni veloci valgono solo per i feed a simmetria di rotazione, quindi il septum non si calcola al volo; le misure proposte sono già verificate con openEMS a 100 celle/λ. Se cambi sonde, lamiera, parete o choke compare un avviso: i risultati di riferimento non valgono più e conviene simulare il tuo feed con openEMS (§15.6). Un riquadro verde o giallo dice se l'**f/D della parabola** è nel campo del feed.

![Il 3D semplice e la tabella: guida, setto, gradini, sonde, taglio della guida, viteria]({IMG}/s65_septum2.jpg)

La tabella accanto al 3D riassume frequenza, guida (lato interno o Ø, parete), lunghezza, lamiera del setto, sonde (Ø, lunghezza, distanza dal fondo), frequenza di taglio della guida, le misure di ogni gradino e la **Viteria** (per esempio 8 viti ISO 4762 M3 × 5 mm a brugola, inox A2).

![Il feed septum N2UO a 1296 MHz: guida tonda Ø 184 mm, setto a 5 gradini e tromba dual-mode, per f/D 0,50–0,60]({IMG}/s97_septum_n2uo.jpg)

### 15.3 Il feed completo in 3D

Il 3D mostra il feed **come si costruisce**: guida e piastra di fondo, setto, sonde saldate al centrale, i due connettori con flangia, corpo e PTFE, le viti (e i dadi), il choke e, per l'OM6AA, l'adattatore a sella. **Sezione a quarto** apre la guida per vedere il setto; **Vista esplosa dei connettori** stacca connettori e viti. Sotto: la riga **🔩 Viteria** e, per la guida tonda, le misure della sella (spessore al centro e ai bordi) o della zona spianata.

![Il feed completo OK1DFC con la sezione a quarto]({IMG}/s66_septum_3d.jpg)

![OM6AA in guida tonda con l'adattatore a sella (in blu) e la vista esplosa]({IMG}/s74_om6aa_3d.jpg)

### 15.4 Setto da tagliare e file

Il disegno del **setto da tagliare** è quotato gradino per gradino (lunghezza × altezza), dal fondo verso la bocca. I pulsanti:

- **✂️ Setto DXF (1:1)**: per il laser, il plasma o per stamparlo e tagliarlo a mano;
- **📐 Sviluppo guida DXF**: la lamiera della guida con i fori dei connettori e le pieghe (guida quadra) o la dima da avvolgere sul tubo (guida tonda);
- **📄 Disegno PDF**: A3 con il setto quotato, la sezione, la vista frontale, i fori dei connettori e lo sviluppo;
- **🧊 Prepara STEP, STL e tutto il pacchetto** → **⬇️ Pacchetto completo** (DXF, PDF, STEP, STL; per l'OM6AA anche la sella).

![Setto da tagliare e pulsanti dei file]({IMG}/s68_septum_cut.jpg)

### 15.5 Risultati di riferimento (openEMS)

Sono i risultati openEMS a **100 celle/λ** del feed come lo progetta cm-FeedLab (porta 1; la porta 2 dà l'altra polarizzazione con gli stessi numeri). Le misure scalano con λ, quindi valgono anche a 13 e 9 cm. Si leggono **S11 a f0**, **isolamento** tra le porte, **rapporto assiale**, **polarizzazione della porta 1** ed **efficienza sulla tua parabola**, poi i grafici di S11 e accoppiamento S21, del rapporto assiale in asse e il **diagramma di radiazione** in polarizzazione circolare (copolare e incrociata a φ 0°, 45°, 90°). Per l'OK1DFC: S11 −24 dB, isolamento 29,5 dB, rapporto assiale 2,1 dB, η 72 % su una parabola f/D 0,35.

![Risultati di riferimento OK1DFC a 1296 MHz]({IMG}/s69_septum_ref.jpg)

### 15.6 Simulazione openEMS

Se cambi delle misure, simula il tuo feed. Il modello è 3D completo (il septum non ha simmetria) con **due porte coassiali da 50 Ω**: in ogni run una porta è alimentata e l'altra è chiusa su 50 Ω; due run danno RHCP e LHCP, l'isolamento e il rapporto assiale. Regola di cm-FeedLab: **100 celle per λ nel feed**. Con **Feed + parabola in un solo modello** la simulazione dà anche il lobo dell'antenna intera (molte ore).

Il riquadro azzurro dà la **stima del tempo per questo PC**, calcolata dai core del processore e dalla RAM (per esempio con 4 thread e 16 GB: circa 2 h per porta, 4 h e mezza per le due porte). I pulsanti:

- **📦 File openEMS (2 porte)**: script per porta 1 e porta 2, `run_both.py` e istruzioni, da lanciare su qualsiasi PC con openEMS;
- **▶️ Avvia qui in background (2 porte)**: se openEMS è installato (§12.1); le simulazioni si seguono in 🖥️ Full-wave openEMS → ③ Simulazioni;
- **📦 Macro CST**: macro VBA per CST Studio Suite (versioni vecchie e nuove), stesso modello con due porte discrete da 50 Ω.

In **Risultati openEMS** carichi i `results.json` delle due porte (fatti qui, su un altro PC o col workflow di GitHub): cm-FeedLab mostra le stesse grandezze dei risultati di riferimento per il tuo feed. Le simulazioni avviate qui compaiono anche in 🖥️ Full-wave openEMS, con il G/T in funzione dell'elevazione e il campo lontano per CST quando c'è la parabola.

![Simulazione openEMS del septum: stima del tempo e file]({IMG}/s71_septum_oems.jpg)

> **Fonti.** OK1DFC, foglio di calcolo del septum (23 cm) e pagina del feed; R. Galuščák OM6AA e P. Hazdra, *Prime-focus circular waveguide feed with septum polarization transformer*; P. Wade W1GHZ, *Septum Polarizers and Feeds*; M. Franco N2UO, *Computer Optimized Dual Mode Circularly Polarized Feedhorn*; verifiche con feed e parabola nello stesso modello come chiesto da Bill KB2SA.

## 16. 🕸️ Costruisci la parabola

Questa scheda aiuta a **costruire da sé una parabola a rete a primo fuoco**: **costole** radiali come i raggi del sole serrate su un **mozzo**, **rete** fissata sulle costole, **anelli**, **puntoni** dietro fino a un nodo sull'asse e **gambe del feed**. Il profilo delle costole è **Y = X² / (4F)**, come nel foglio di calcolo classico; in più cm-FeedLab dà il **disegno quotato per tracciare la dima**, l'**errore della rete** tesa dritta tra le costole e **quante costole servono**, gli **spicchi di rete** e il loro **piano di taglio**, il **mozzo**, la **distinta**, i **pesi** e una **stima del vento**.

La scheda si usa anche **senza aver scelto il feed**. Nell'esempio di questo capitolo: parabola da **480 cm, f/D 0,5, a 1296 MHz**.

![La scheda 🕸️ Costruisci la parabola: parabola e costole]({IMG}/s75_db_top.jpg)

### 16.1 La parabola

- **Parabola**: **quella del progetto** (diametro e f/D della procedura guidata, se è a primo fuoco) oppure **altre misure**: scrivi **Diametro (cm)** e **f/D**. Con una parabola offset nel progetto si costruisce comunque una parabola a primo fuoco.
- **Frequenza**: quella del progetto (bloccata) o, senza progetto, una banda a scelta. Serve per l'errore della rete e per la freccia ammessa delle costole.

### 16.2 Costole

- **Numero automatico**: cm-FeedLab propone il numero più piccolo di costole intere (multiplo di 4) con **perdita della rete tra le costole ≤ 0,1 dB** alla tua frequenza, col feed nel fuoco della rete. Togliendo la spunta scrivi tu il numero (**Costole intere**): se è troppo basso un avviso dice quante ne servono.
- **Mezze costole**: una costola corta tra due intere, dall'anello verso il bordo, che dimezza il varco della rete dove è più largo, con meno materiale (OK1DFC 8 m: 18 + 36). **Le mezze costole partono a** una percentuale del raggio.
- **Correggi la focale delle costole**: la rete tesa dritta tra due costole fa una parabola un po' più corta; curvando le costole con una focale un po' più lunga la rete fa proprio la F voluta.
- **Costola**: **tubo o profilato curvato** (si curva sulla dima) oppure **piastra sagomata** (alluminio o compensato, tagliata col contorno del DXF; scrivi l'altezza al mozzo e al bordo).
- **Passo della tabella**: 10, 5 o 1 cm.
- **Materiale**: alluminio (di default), acciaio zincato o inox. **Sezione delle costole**: tubo quadro, rettangolare o tondo, tondo o piatto pieno, profilati a L, U o T (b larghezza, h altezza, t spessore). Con **Misure proposte** cm-FeedLab sceglie il tubo quadro più piccolo la cui punta, col peso suo e della rete, si piega meno di **λ/50 (al massimo 3 mm)** con la parabola rivolta all'orizzonte (nell'esempio □ 20 × 20 × 1,5 mm).

### 16.3 Mozzo, anelli, telaio e rete

![Mozzo, anelli, telaio posteriore e rete]({IMG}/s76_db_hub.jpg)

- **Ø piastre del mozzo (cm)** e **Costola dentro il mozzo (mm)**: il **mozzo a raggiera** stringe le costole tra due piastre, due bulloni per costola. **Foro per il palo** e **Fori dei bulloni**.
- **Anelli intermedi**: oltre a quello del bordo (e a quello da cui partono le mezze costole).
- **Gambe del feed**: 3 o 4. Il numero di costole deve essere un multiplo delle gambe, così ogni gamba parte da una costola (altrimenti un avviso).
- **Puntoni posteriori** (nessuno, una o due file) e **Nodo dei puntoni dietro il vertice (cm)**.
- **Sormonto della rete per lato (cm)**: quanto lo spicchio sborda sulla costola per legarlo.
- **Rete**: **passo della maglia** e **Ø del filo** (partono dalla rete della procedura guidata, se c'è) e **materiale**.
- **Rete in commercio**: il tipo di rete che compri, con le larghezze in cui si trova nei negozi: **rete elettrosaldata zincata** (Europa: 50, 60, 80, 90, 100, 120, 125, 150, 180, 200 cm), **rete esagonale a tripla torsione** (50, 80, 90, 100, 150 cm), **zanzariera in alluminio o fibra** (60, 80, 100, 120, 150, 160 cm), **hardware cloth o screen** USA (24, 36, 48, 60 pollici = 61, 91, 122, 152 cm), **lamiera stirata o forata in fogli** (100 × 200 e 125 × 250 cm). Il piano di taglio (§16.8) le prova tutte.
- **Altra larghezza del rotolo (cm)**: una larghezza tua (per esempio quella del tuo fornitore), provata insieme a quelle in commercio.
- **Fissaggio della rete sulle costole**, quattro scelte (niente fascette di plastica: col sole si rompono):

| Fissaggio | Come si fa | Passo |
|---|---|---|
| **Piattina di spinta avvitata** (consigliata) | una piattina di alluminio larga quanto la costola (almeno 15 mm; 3 mm di spessore da 25 mm o per parabole da 3 m in su) schiaccia la rete su tutta la costola | una vite ogni 15 cm |
| **Viti autofilettanti con rondella larga** | vite inox Ø 4,2 con rondella da 20 mm | ogni 10 cm |
| **Viti autoforanti con testa a rondella** | autoforante inox Ø 4,2, senza preforo | ogni 10 cm |
| **Legature in filo inox** | filo inox Ø 0,8 intorno alla costola | ogni 7,5 cm |

cm-FeedLab mette nella distinta piattine, viti o filo nella quantità giusta, e il fissaggio scelto compare nel dettaglio costruttivo C e nelle istruzioni.

![Rete, rete in commercio, altra larghezza e fissaggio della rete (parabola da 3 m, f/D 0,4)]({IMG}/s91_db_mesh_fix.jpg)

**Anelli pressori.** Gli spicchi di rete tesi dritti da costola a costola lasciano una zona piatta tra le costole: a 23 cm sta nelle tolleranze, ma pesa sulle bande più alte. Gli **anelli pressori** sono cerchi di tondo pieno di alluminio piegati al cerchio della parabola, posati **davanti** alla rete e fissati a ogni costola con un cavallotto a U o una vite con rondella: tra le costole spingono la rete sul profilo giusto.

- **Anelli pressori davanti alla rete**: «consigliati» oppure da 0 a 4. «Consigliati» sono i meno anelli che dimezzano l'errore della rete, di solito 2 o 3; il numero scelto è scritto sotto la tendina.
- **Ø tondino degli anelli (mm)**: 0 = proposto, da 6 a 12 mm secondo il varco tra le costole.

cm-FeedLab mette gli anelli dove l'errore rms è più piccolo, col feed nel fuoco della rete, e nei risultati scrive l'errore rms e il picco **prima e dopo** gli anelli. La tabella **Anelli pressori** dà per ogni anello il Ø, il raggio, la **distanza lungo la costola** da segnare, la quota sotto il piano del bordo, la lunghezza del tondino da tagliare e il numero di fissaggi. Gli anelli sono blu nel 3D, compaiono nello schema quotato, nei disegni PDF (vista frontale, sezione, tabella e dettaglio **E) Anello pressore tra due costole**) e nella distinta, con tondini, barre, cavallotti e manicotti.

**Fino a che frequenza va questa rete.** Con la maglia e il filo scelti cm-FeedLab dice fino a che frequenza la rete è **buona** (passa al più l'1 % della potenza) e **usabile** (al più il 3 %), con la formula di Otoshi come KB2SA. La tabella dà per 23, 13, 9, 6 e 3 cm l'attenuazione attraverso la rete, la potenza che passa, la perdita della forma (Ruze, con gli anelli se ci sono), la **maglia massima** per quel filo e il giudizio ✅ / ⚠️ / ❌. In generale una parabola a rete su costole va fino ai 6 cm; ai 3 cm no, serve una parabola piena.

### 16.4 Risultati, 3D e schema quotato

In alto: **profondità al centro**, **angolo di bordo dal fuoco**, **sviluppo di una costola**, **superficie della rete**, **varco massimo della rete**. Il riquadro colorato dà l'**errore della rete** tesa dritta tra le costole: errore di percorso rms e di picco e perdita col feed a F. La rete fa una parabola di focale un po' più corta: col centro di fase del feed lì (pochi cm più vicino alla parabola) la perdita scende ancora. Verde fino a 0,1 dB, giallo fino a 0,5 dB, rosso oltre.

![Risultati: 20 costole, errore della rete 6,2 mm rms, perdita 0,06 dB col feed nel fuoco della rete]({IMG}/s77_db_results.jpg)

Seguono la **parabola in 3D** (costole, anelli, puntoni, mozzo e palo, gambe del feed, fuoco) e lo **schema quotato** (vista frontale con le costole e sezione laterale con F, profondità, gambe e puntoni).

![Parabola in 3D]({IMG}/s78_db_3d.jpg)

![Schema quotato: vista frontale e sezione]({IMG}/s79_db_2d.jpg)

Il grafico **Perdita della rete tra le costole** mostra la perdita in funzione del numero di costole (feed a F e feed nel fuoco della rete; la linea tratteggiata rossa è la tua scelta), accanto alla **distinta materiali**.

![Perdita in funzione del numero di costole e distinta]({IMG}/s80_db_loss.jpg)

### 16.5 Profilo delle costole e dima

La tabella **Profilo delle costole** dà, per ogni r: profondità Y, quota sotto il piano del bordo, la distanza **lungo la costola** da segnare sul tubo dritto (dal capo dentro il mozzo) prima di curvarlo, e la pendenza. Ogni segno deve finire alla sua profondità sulla dima.

**Dima da tracciare a grandezza reale.** Una parabola da 5 m non sta su un foglio: la dima si traccia su un pannello (nell'esempio almeno 260 × 80 cm) con un **bordo dritto** di riferimento.

1. Segna sul bordo dritto l'asse e le **stazioni X** (ogni 10 cm), misurate sempre dall'asse lungo il bordo.
2. A ogni stazione, con la squadra, segna l'altezza **R** (linea della rete, il davanti della costola) e **D** (dorso della costola, dove si taglia la dima).
3. Pianta un chiodino su ogni punto e appoggia un **listello flessibile**: dà la curva. Taglia lungo D.
4. Curva ogni costola sulla dima, controllando i segni fatti lungo il tubo.

Il disegno quotato con queste istruzioni è la **seconda pagina dei disegni PDF**. Per parabole fino a **150 cm** c'è anche la **dima 1:1 su fogli A4** (stampare al 100 %, controllare la barra da 100 mm, unire i fogli con le crocette).

![Tabella della dima: X, R, D, lungo la costola]({IMG}/s82_db_template.jpg)

![La pagina della dima nei disegni PDF]({IMG}/s90_db_pdf_template.jpg)

### 16.6 Anelli, puntoni, spicchi e dettagli

**Anelli e puntoni**: raggio, profondità, posizione lungo la costola e lunghezza di ogni anello (anche come N pezzi dritti), di ogni puntone (con l'angolo dall'asse) e delle gambe del feed. **Spicchio di rete**: N spicchi uguali da costola a costola, con lunghezza, larghezza al mozzo e al bordo e il sormonto per lato. La rete va **tesa bene** e bloccata sulle costole col fissaggio scelto (§16.3): il calcolo dell'errore la considera dritta da costola a costola.

![Anelli, puntoni e spicchio di rete]({IMG}/s83_db_rings.jpg)

**Dettagli costruttivi** (misure in mm): A) il **mozzo a raggiera** visto dall'alto, con le costole tra due piastre e due bulloni ciascuna; A1) la sezione lungo due costole opposte, esplosa; B) l'**anello sotto le costole** con una squadretta e due bulloni; C) la **rete sopra la costola**, i due spicchi sovrapposti e bloccati col fissaggio scelto (piattina, viti o filo); D) il **puntone** con i capi schiacciati e un bullone.

![Dettagli costruttivi: mozzo a raggiera, anello, rete sulla costola, puntone]({IMG}/s84_db_details.jpg)

### 16.7 Spesa, pesi e vento

**Peso della parabola** (costole, anelli, puntoni, gambe, mozzo, rete e viteria; senza feed e palo), **peso della rete**, **rete netta e da comprare**, **barre da 6 m** e **freccia della punta di una costola** (peso proprio + rete, parabola all'orizzonte, confrontata con λ/50). Se la freccia è troppa, un avviso consiglia una sezione più robusta o una fila di puntoni in più. La tabella elenca ogni voce con quantità, note e kg (nell'esempio 57,8 kg in tutto, di cui 16,3 kg di rete).

![Spesa e pesi]({IMG}/s86_db_weights.jpg)

**Vento (stima)**: pressione e forza sulla parabola a rete a 50, 80, 100, 130 e 150 km/h, in N e kgf, con la parabola piena per confronto. La rete conta per la sua superficie piena (maglia e filo), più costole e puntoni; parabola di fronte al vento.

> ⚠️ **Il carico del vento è solo una STIMA.** Il carico vero si ricava dalle norme (EN 1991-1-4) o da una simulazione CFD, e il sostegno (telaio, costole, palo e plinto di fondazione) va verificato con un'analisi agli elementi finiti (FEM) o un calcolo strutturale fatto da un esperto di strutture. L'autore di cm-FeedLab non si prende alcuna responsabilità per danni a cose o persone.

![Vento (stima) con l'avviso]({IMG}/s87_db_wind.jpg)

### 16.8 Piano di taglio della rete: le opzioni

**Scegli come tagliare la rete.** cm-FeedLab prova tutte le larghezze della **rete in commercio** scelta, più la tua **altra larghezza**, ognuna in due modi:

- **spicchi interi**, affiancati e **alternati**: uno con la parte larga in alto e il successivo in basso, così la parte larga sta accanto a quella stretta;
- **spicchi in due metà (cucite)**: ogni spicchio si taglia in due lungo la mezzeria e le metà si dispongono **testa-coda e a specchio**, con i lati obliqui affiancati; poi si cuciono sovrapponendole di un sormonto. Spesso si spreca molta meno rete, e serve quando lo spicchio con i sormonti è più largo del rotolo.

Ogni combinazione è un'**Opzione** (1, 2, 3…), ordinate dalla più conveniente (meno m² da comprare; a pari rete prima gli spicchi interi): la ⭐ è l'Opzione 1. Per ognuna c'è il disegno di una striscia del rotolo con i pezzi in verde e sotto: **rotolo** (o **foglio**) e larghezza, spicchi interi o in due metà, **m² da comprare**, **metri di rotolo** e **scarto** in %. Con i fogli, una striscia più lunga del foglio non è proposta. Scegli l'opzione in **Opzione scelta**: tutto il resto (piano, DXF, distinta) segue.

![Le opzioni del piano di taglio: parabola da 3 m, f/D 0,4, rete elettrosaldata; Opzione 1 rotolo da 200 cm, spicchi interi, 12,6 m², scarto 28 %]({IMG}/s92_db_cut_options.jpg)

Per l'opzione scelta: **spicchi da tagliare**, **spicchi per striscia**, **rete da comprare** (metri × larghezza del rotolo) e **scarto** (con i mezzi spicchi, quanto si risparmia rispetto agli spicchi interi). Il disegno mostra lo spicchio con le misure (larghezza al mozzo e al bordo, sormonto per lato, lunghezza) e il rotolo con le strisce numerate e i tagli. Sotto, **Come si taglia**, passo per passo: stendi il rotolo e segna un taglio dritto ogni lunghezza di striscia; su ogni striscia disegna gli spicchi (o le metà) con le misure date; taglia lungo il contorno verde, che comprende già il sormonto; con le metà, cuci lungo la mezzeria. Il DXF 1:1 del piano di taglio e quello dello spicchio sono nel pacchetto.

![Spicchio quotato, rotolo con le strisce e «Come si taglia»]({IMG}/s94_db_cut_steps.jpg)

### 16.9 File e distinta materiali

**File per costruirla**: **📏 Costola / dima DXF (1:1)**, **🕸️ Spicchio di rete DXF (1:1)**, **⚙️ Piastra del mozzo DXF**, **✂️ Piano di taglio della rete DXF**, **📊 Profilo ogni cm (CSV)** e la **🧾 Distinta materiali** in **CSV** (separato da punto e virgola, per Excel o LibreOffice) e in **PDF** (A4 orizzontale): cosa comprare con i pesi (barre, rete, piattine, viti o filo, bulloni, cordino) e poi i pezzi da tagliare. Con **📄 Prepara disegni PDF e pacchetto** arrivano i **📄 Disegni PDF** (schema, dima quotata, mozzo, dettagli, piano di taglio, distinta), la **🖨️ Dima 1:1 su fogli A4** (fino a 150 cm) e **📦 Tutto in uno zip**.

![File per costruirla, con la distinta materiali in CSV e PDF]({IMG}/s95_db_files.jpg)

### 16.10 Passo passo

1. Scegli diametro, f/D e frequenza; lascia il **numero automatico** di costole e le **misure proposte** della sezione.
2. Guarda la perdita della rete: se vuoi meno costole, prova le **mezze costole**.
3. Scegli mozzo, anelli, gambe e puntoni; controlla la freccia delle costole e il peso.
4. Scegli l'opzione del piano di taglio, compra il materiale dalla distinta (barre da 6 m, rete da comprare, fissaggi) e taglia la rete.
5. Traccia la **dima** (pagina 2 del PDF) e curva le costole; prepara le piastre del mozzo dal DXF.
6. Monta le costole nel mozzo, poi anelli e puntoni; tendi gli spicchi di rete sulle costole e bloccali col fissaggio scelto.
7. Monta le gambe e il feed: il centro di fase del feed va nel **fuoco della rete** indicato nei risultati.
8. Fai verificare il sostegno (palo, plinto, telaio) a chi fa calcoli strutturali.

> **Fonti.** Profilo Y = X²/(4F) come il foglio di calcolo *Dish calculator*; K2RIW, *A 12-Foot Stressed Parabolic Dish* (ARRL Handbook); OK1DFC, *Construction of 8 m offset dish for EME operation*; IK3GHY, *A Portable Foldable 2.5 m Dish* (DUBUS 2/2026); IK1HGI, parabola a rete da 120 cm; J. Ruze, perdita per errore di superficie. L'errore della rete tra le costole lo calcola cm-FeedLab dalla geometria.

## 17. 🖨️ Anello porta LNB

Un **anello adattatore stampato in 3D** che si chiude attorno al collo del feed: così il feed si fissa nel **porta LNB** della parabola come un normale LNB. La scheda c'è a tutte le bande (23–3 cm) per i feed a **collo tondo**; i feed septum (guida quadrata) e le trombe rettangolari non hanno un collo tondo e la scheda lo dice.

### 17.1 Cosa imposti

- **Diametro esterno**: quello del collare del porta LNB, **40 mm** nelle parabole satellitari (Ku); misuralo col calibro se il tuo è diverso. Se il collo del feed è più grosso di 36 mm il valore proposto è collo + 20 mm.
- **Altezza**: quanto è lungo il collare lungo il feed (di solito 20–30 mm, proposto 25 mm).
- Il **diametro interno** non si imposta: è il **collo del feed**, cioè il cilindro esterno più sottile del corpo (la guida d'ingresso dietro alla tromba o al choke). La scheda mostra il suo Ø e il tratto libero più lungo, lontano dal connettore N/SMA.

![La scheda 🖨️ Anello porta LNB a 5760 MHz (W2IMU, esempio a 6 cm): collo del feed Ø 44,56 mm, anello da 65 mm, chiusura con 2 viti M3 × 20 mm e 2 dadi]({IMG}/s98_lnb_ring.jpg)

Se il diametro esterno non è più grande del collo, la scheda lo rifiuta: serve un porta LNB più grande. Se il **collo libero è più corto dell'anello**, la scheda dice di **allungare il collo del feed** di quanti millimetri servono (guida d'ingresso, scheda 📐 Progetto feed).

### 17.2 L'anello apribile

L'anello è diviso in **due metà** lungo un diametro, così si monta sul collo senza sfilare il feed. Tra le due metà resta una fessura di 0,6 mm: stringendo le viti l'anello serra il collo.

- Con la parete abbastanza spessa: **2 viti a brugola** (ISO 4762, M3, M2.5 o M2 secondo la parete) **+ 2 dadi** (ISO 4032), una per lato; la testa entra nella lamatura di una metà, il dado nella sede esagonale dell'altra. La scheda scrive misura e lunghezza delle viti.
- Con la parete sottile: le viti si avvitano **direttamente nella plastica** (foro pilota, niente dadi).
- Con la parete troppo sottile per le viti: due metà lisce, le tiene chiuse il morsetto del porta LNB.

Il **3D** mostra il feed con l'anello sul collo (al centro del tratto libero), con viti, dadi e connettori; **Mostra l'anello aperto** allontana le due metà. Nella parabola l'anello si fa scorrere sul collo finché il centro di fase del feed è nel fuoco.

![Mostra l'anello aperto: le due metà staccate, con viti e dadi, sul collo del feed]({IMG}/s99_lnb_open.jpg)

### 17.3 File e materiale

- **🧊 Genera STEP**: le due metà chiuse, come stanno sul collo (per il CAD).
- **🖨️ Genera STL**: le due metà **distese sul piatto**, distanziate, pronte per lo slicer: niente supporti, e gli strati girano attorno all'anello, così il tiro delle viti non li separa.

Il materiale consigliato è il **PETG**: regge il caldo della parabola al sole (75–80 °C), i raggi UV e l'acqua, è un po' elastico e si stampa facilmente. Il **PLA** si ammorbidisce già a 55–60 °C e sotto il carico delle viti si deforma: solo per prove. L'**ABS** regge il caldo ma al sole ingiallisce e si infragilisce, e si stampa male senza camera chiusa; l'**ASA** è ancora meglio del PETG all'esterno. Stampa in colore chiaro, 4 perimetri, 40–50 % di riempimento (100 % con parete sottile). L'anello sta dietro la bocca del feed, fuori dal campo: non cambia lobo né adattamento.

## 18. ℹ️ Credits

La scheda riporta versione, autore e contatti, il riquadro **💙 Sostieni cm-FeedLab** (livelli Alluminio 5 €, Ottone 10 €, Rame 20 €, Argento 50 €, Oro 100 €, Platino offerta libera, con **Dona con PayPal**), la **licenza** GNU GPL v3, i **contributori e beta tester** (tra cui **Bill KB2SA** per il modello feed + parabola, il G/T in funzione dell'elevazione, il codice ANTC e le tabelle) e le **fonti tecniche** per 23–6 cm: W1GHZ, VE4MA, WD5AGO, KB2SA, OK1DFC, OM6AA, KA1GT, Otoshi, Ruze, Kildal, Balanis, ANTC (Macaš, Galuščák), e per la parabola a rete autocostruita K2RIW, OK1DFC, IK3GHY, IK1HGI e W1GHZ.

![Credits: autore, donazioni, licenza]({IMG}/s43_credits.jpg)

Il titolo è «cm-FeedLab — Laboratorio di Progettazione di feed/illuminatori a microonde». La tabella **Bande di lavoro (IEEE Std 521-2019)** collega ogni banda radioamatoriale alla lettera IEEE:

| Banda | Frequenza | Banda IEEE | Intervallo IEEE |
|---|---|---|---|
| 23 cm | 1,296 GHz | L | 1–2 GHz |
| 13 cm | 2,320 / 2,304 GHz | S | 2–4 GHz |
| 9 cm | 3,400 GHz | S | 2–4 GHz |
| 6 cm | 5,760 GHz | C | 4–8 GHz |
| 3 cm | 10,368 GHz | X | 8–12 GHz |

![Fonti tecniche]({IMG}/s44_credits_sources.jpg)

## 19. Tutorial passo passo

Quattro percorsi completi: dall'avvio del programma ai file per costruire, e dal feed progettato alla simulazione full-wave dell'antenna intera. Ogni passo dice **dove** cliccare, **cosa** scrivere e **cosa controllare** prima di andare avanti.

### 19.1 Tutorial 1: feed KB2SA a 23 cm con connettore N, per l'EME

**Obiettivo**: feed per una parabola a rete da 190 cm, f/D 0,35, polarizzazione circolare con due sonde N e ibrido, massimo G/T.

1. **Avvia cm-FeedLab** (§3). All'avvio nessuna banda è scelta.
2. **Barra laterale → Banda**: **1296 MHz (23 cm)**. **Materiale del feed**: lascia alluminio 6082/6061 T6. Il programma salta alla 🧭 Procedura guidata.
3. **🧭 Procedura guidata, colonna Parabola**: **Primo fuoco**; **Diametro (cm)** 190; **Conosco** f/D; **f/D** 0,35. Se la parabola è autocostruita o usata, misura piuttosto i **punti** (§5.2): l'f/D vero spesso è diverso da quello dichiarato.
4. **Superficie**: **A rete** → **Rete quadrata saldata**, **A** 12,7 mm, **d** 1 mm. Controlla sotto il piccolo 3D: perdita della rete circa −0,12 dB. **Precisione RMS** 3 mm, **ostacolo centrale** vuoto.
5. **Colonna centrale**: **Polarizzazione** Circolare; **Obiettivo** Massimo G/T; **Mezzi** Solo lamiera e saldatura; **Illuminazione** Automatica.
6. **Controlla il riquadro Parabola** a destra: angolo di apertura 142°, diametro in λ, guadagno stimato. Nel riquadro ☀️ Illuminazione il taper deve stare nella zona 12–16 dB (G/T).
7. **🔎 Trova il feed migliore**. In testa ci sono i septum (senza ibrido), poi VE4MA, KB2SA, Chaparral. In **Feed da progettare** scegli **KB2SA, un choke profondo** → **➡️ Usa questo feed**. Da qui la frequenza è bloccata (§1.6).
8. **📐 Progetto feed**: leggi le quote (tromba Ø 200,1 mm, choke Ø 460 mm profondo 110 mm, arretramento 30 mm, lunghezza 472 mm) e le note del progettista. **Spessore parete** 2,5 mm; se il tuo tubo ha un'altra parete scrivila qui. Non cambiare le quote interne senza verificarle con openEMS.
9. **🎛️ Laboratorio** e **📈 Simulazione & S11**: con i choke il simulatore rapido non calcola; leggi l'efficienza attesa e passa avanti.
10. **🧊 Modello 3D**: guarda il pezzo con la **sezione a quarto**.
11. **Ingresso coassiale**: **Connettore** N; **Sonde** 2 sonde a 90°; **Flangia** 25,4 mm (o **Altra** con le quote del tuo connettore o il suo datasheet). Annota: sonda 1 a 78,6 mm dal fondo, lunga 53,2 mm, Ø 4 mm; seconda sonda a 3λg/4, ruotata di 90°. **Fori di fissaggio**: filettati M3 (o passanti con dado). **Appoggio della flangia**: guarda la luce agli angoli e scegli a mano, sella o zona spianata. Leggi la riga **🔩 Viteria**. **Supporti**: 4 × 20 mm (vetroresina se puoi), **isolamento** 25 dB. Nella tabella del cavo: metti l'LNA sul connettore.
12. **📄 Disegno & STEP**: **📄 Genera PDF** (due fogli: sezione quotata e fori del connettore), **🧊 Genera STEP**, **🖨️ Genera STL**.
13. **🖥️ Full-wave openEMS** (facoltativo): ① installa openEMS; ② **Singola simulazione**, 150 celle/λ, **▶️ Avvia in background** per l'S11 visto dal connettore; ⑥ **Feed + parabola**, posizione del feed −65 mm, tutte e due le sonde, elevazione di lavoro 30°: scarica gli script openEMS o la macro CST e falli girare su un PC potente. ④ Risultati → G/T da 0° a 90°. Il percorso completo, passo passo, è il tutorial 4 (§19.4).
14. **📦 Output di progetto**: **✅ Seleziona tutto** → **⚙️ Genera** → **⬇️ Scarica tutto**. Guarda la **stima del prezzo** e, se vuoi farlo fare, **📦 Prepara il pacchetto** e caricalo su un'officina della lista. Salva il **file di progetto**.
15. **Costruzione**: taglia il tubo, fora il centro del connettore al Ø del PTFE, segna e fila i 4 fori, salda il tondino al pin un po' più lungo, chiudi il fondo (§10.3).
16. **🧪 Misure vs simulazione**: ① carica l'S11 misurato e accorcia la sonda a piccoli passi; ③ col Sole e il cielo freddo sposta il feed a passi di 10 mm e l'arretramento del choke a passi di 5 mm, tenendo il massimo rapporto Sole/cielo freddo.

### 19.2 Tutorial 2: feed septum OK1DFC a 23 cm

**Obiettivo**: feed a polarizzazione circolare senza ibrido (porta 1 e porta 2 per le due polarizzazioni) per la stessa parabola da 190 cm, f/D 0,35.

1. **Barra laterale → Banda** 1296 MHz. Nella 🧭 Procedura guidata scrivi la parabola come nel tutorial 1, con **Polarizzazione Circolare** (il septum c'è solo a 23, 13 e 9 cm).
2. **🔎 Trova il feed migliore** → scegli **OK1DFC septum quadrato (0,63λ)** → **➡️ Usa questo feed**. Si apre la scheda **🌀 Feed septum**; le schede dei feed normali restano bloccate (in alternativa: 📐 Progetto feed → Tipo di feed → 🌀 OK1DFC).
3. **Controlla la f/D**: il riquadro verde dice che 0,35 è nel campo del feed (0,35–0,40). Se è giallo, valuta W1GHZ o l'OM6AA con choke.
4. **Connettore** N; **Lamiera del setto** quella proposta; **Parete** 2,5 mm. **Flangia** 25,4 mm (fori a 18,25 mm) o quella del tuo connettore. **Fori di fissaggio** filettati, o passanti con dado se la parete è sottile.
5. **Sonde (taratura)**: lascia i valori ottimizzati. Se li cambi, compare l'avviso che i risultati di riferimento non valgono più.
6. **Guarda il 3D completo** (sezione a quarto, poi vista esplosa) e la riga **🔩 Viteria** (8 viti M3 × 5 per i due connettori).
7. **Risultati di riferimento**: S11 −24 dB, isolamento 29,5 dB, rapporto assiale 2,1 dB, η 72 % sulla parabola. La porta 1 dà una polarizzazione, la porta 2 l'altra.
8. **File**: **✂️ Setto DXF (1:1)** per tagliare il setto; **📐 Sviluppo guida DXF** per la lamiera della guida, con i fori dei connettori e le pieghe; **📄 Disegno PDF**; **🧊 Prepara STEP, STL e tutto il pacchetto** → **⬇️ Pacchetto completo**.
9. **Se hai cambiato misure**: **📦 File openEMS (2 porte)** (o **▶️ Avvia qui**), guarda il tempo stimato per il tuo PC, poi carica i due `results.json` in **Risultati openEMS**.
10. **Costruzione**: piega la guida dallo sviluppo, salda o rivetta il setto in mezzo alla guida, monta i due connettori con le viti, chiudi il fondo; rifila le sonde per il minimo S11 su ogni porta e misura l'isolamento tra le porte.

### 19.3 Tutorial 3: parabola a rete da 3 m a 23 cm

**Obiettivo**: costruire una parabola a primo fuoco da 300 cm, f/D 0,40, per 1296 MHz, con rete quadrata 12,7 mm, filo 1 mm.

1. Apri **🕸️ Costruisci la parabola**. Se nel progetto c'è già una parabola a primo fuoco scegli **quella del progetto**, altrimenti **altre misure**: **Diametro** 300 cm, **f/D** 0,40. Frequenza 1296 MHz.
2. **Costole**: lascia **Numero automatico** (16 costole intere: perdita della rete tra le costole ≤ 0,1 dB col feed nel fuoco della rete). **Costola**: tubo curvato; **Materiale** alluminio; **Misure proposte** (tubo quadro □ 10 × 10 × 1 mm: la punta si piega circa 2,4 mm, sotto i 3 mm ammessi).
3. **Mozzo, anelli e telaio**: Ø piastre del mozzo proposto, costola dentro il mozzo 120 mm, foro per il palo secondo il tuo palo, bulloni M6 (foro 6,5 mm); 1 anello intermedio; **4 gambe del feed** (16 è multiplo di 4); una fila di puntoni.
4. **Rete**: passo 12,7 mm, filo 1 mm, acciaio zincato; **Rete in commercio** rete elettrosaldata zincata, e in **Altra larghezza** quella del tuo fornitore se è diversa; **Fissaggio** piattina di spinta avvitata.
5. **Leggi i risultati**: profondità al centro 46,9 cm, angolo di bordo ±64°, errore della rete 6,9 mm rms, perdita −0,15 dB col feed a F, −0,08 dB col centro di fase del feed 3 cm più vicino alla parabola (fuoco della rete). Se vuoi la F esatta, spunta **Correggi la focale delle costole**.
6. **Controlla 3D, schema quotato e distinta**: 16 costole lunghe circa 151 cm di sviluppo, anelli, puntoni, 4 gambe da circa 167 cm.
7. **Spesa e pesi**: parabola circa 20 kg (rete circa 9 kg), 15 barre da 6 m, circa 24 m² di rete da comprare. Leggi la **stima del vento** e l'avviso: palo e plinto li verifica un esperto di strutture.
8. **📄 Prepara disegni PDF e pacchetto** → **📄 Disegni PDF** e **📦 Tutto in uno zip**. Per 300 cm non c'è la dima su A4 (solo fino a 150 cm).
9. **Traccia la dima** dalla pagina 2 del PDF: pannello di almeno 170 × 60 cm con un bordo dritto, 4 cm sotto il vertice; stazioni ogni 10 cm dall'asse; a ogni stazione segna R e D con la squadra, chiodini, listello flessibile, taglia lungo D.
10. **Costole**: segna sul tubo dritto le distanze «lungo la costola», curva ogni costola sulla dima finché ogni segno cade sulla sua stazione.
11. **Mozzo**: taglia le due piastre dal **DXF del mozzo**, serra le costole tra le piastre con due bulloni ciascuna, controlla che le punte stiano tutte sullo stesso piano (diametro 300 cm).
12. **Anelli e puntoni**: monta l'anello intermedio (r ≈ 79 cm) e quello del bordo sotto le costole con le squadrette; i puntoni dal nodo dietro il vertice.
13. **Rete**: nel piano di taglio scegli l'opzione (la ⭐ spreca meno), taglia i 16 spicchi (o le 32 metà da cucire) col DXF, sovrapponili sulla costola ben tesi e blocca con la piattina, una vite ogni 15 cm. Scarica la **🧾 Distinta materiali** (CSV o PDF) per gli acquisti.
14. **Feed**: monta le 4 gambe e il feed con il centro di fase nel **fuoco della rete** indicato nei risultati; poi rifinisci col Sole (§14.3).

### 19.4 Tutorial 4: progettare il feed ed esportare la simulazione feed + parabola (openEMS o CST)

**Obiettivo**: partire dal feed KB2SA del tutorial 1 (parabola da 190 cm, f/D 0,35, due sonde N) e arrivare a **T antenna e G/T da 0° a 90° di elevazione** calcolati sul campo lontano dell'antenna intera, simulata in full-wave con **openEMS** (gratuito) oppure con **CST Studio Suite**. È il metodo di Bill KB2SA (§12.6). Lo stesso percorso vale per tutti i feed a simmetria di rotazione con ingresso coassiale; per i septum c'è lo script a 2 porte della scheda 🌀 (§15), per un modello fatto in un CAD c'è ⑦ Modello STEP (§12.7).

**Parte A: il feed e la parabola nel progetto**

1. **Barra laterale → Banda** 1296 MHz. Nella **🧭 Procedura guidata** scrivi la parabola: **Primo fuoco**, **Diametro (cm)** 190, **f/D** 0,35, superficie **A rete**, **Polarizzazione** Circolare (passi 2–6 del tutorial 1).
2. **🔎 Trova il feed migliore** → in **Feed da progettare** scegli **KB2SA** → **➡️ Usa questo feed**. Da qui la frequenza è bloccata (§1.6).
3. **Ingresso coassiale**: **Connettore** N, **Sonde** 2 sonde a 90°, **Supporti** 4 × 20 mm. Le sonde e i supporti scelti qui entrano nel modello della simulazione: sistemali prima di esportare.

**Parte B: preparare la simulazione feed + parabola**

4. Apri **🖥️ Full-wave openEMS** → sottoscheda **⑥ Simulazione feed + parabola**.

![Tutorial 4, passi 4–6: le impostazioni della simulazione feed + parabola]({IMG}/s29_feeddish.jpg)

5. **Banda ± %** 10 (da 1166 a 1426 MHz); **Celle per λ** quella proposta (150 nel feed; mai sotto 100 per i risultati); **Frequenze del lobo** 3.
6. **Feed + parabola nello stesso modello**: acceso. **Posizione del feed: fuoco dall'apertura (mm)**: −65 (il fuoco cade 65 mm dentro il feed, come nella stazione di Bill KB2SA; se non sai il valore, parti da quello proposto). **Tutte e due le sonde (2 simulazioni)**: acceso, così hai S11, S21 (isolamento) e la polarizzazione circolare.
7. **Guarda il 🧊 Modello 3D**: feed, sonde, supporti, parabola e fuoco (punto rosso). Col cursore **Elevazione °** metti l'**elevazione di lavoro**, per esempio 30°: è la stessa del Laboratorio e dei Risultati e vale per tutto il progetto. Accanto leggi T antenna, Tsys e G/T del modello rapido: sono il termine di paragone per la simulazione.

![Tutorial 4, passo 7: il 3D all'elevazione di lavoro e il G/T del modello rapido]({IMG}/s30_feeddish_3d.jpg)

8. **Leggi la stima** sotto il 3D: milioni di celle, RAM e durata su un PC desktop tipico (nell'esempio, a 150 celle/λ: 132,6 M celle, 11,8 GB, circa 28 ore). Con la parabola sono molte ore e molti GB: se il tuo PC non basta, scarica gli script e falli girare su un PC più potente o di notte.

![Tutorial 4, passi 8–9: la stima e i due pulsanti di esportazione]({IMG}/s31b_feeddish_buttons.jpg)

9. **Scarica i file**: **⬇️ Script openEMS a 30° (.zip)** (per openEMS) oppure **⬇️ Macro CST a 30° (.zip)** (per CST). Il nome del file dice feed, frequenza ed elevazione, per esempio `kb2sa_1p296GHz_openems_el30.zip` e `kb2sa_1p296GHz_cst_el30.zip`.

**Parte C1: con openEMS**

10. **Contenuto dello zip**: `sim_kb2sa.py` (lo script, con geometria e impostazioni dentro: non serve cm-FeedLab), `feed.json` (copia leggibile della geometria) e `LEGGIMI_README.txt` (istruzioni in italiano e inglese).
11. **Installa openEMS** con i binding Python (su Windows lo fa la procedura guidata di ① Installazione, §12.1). Prima di lanciare la simulazione lunga controlla il modello: `python -u sim_kb2sa.py --preview` lo apre in AppCSXCAD senza simulare.
12. **Lancia la simulazione**: `python -u sim_kb2sa.py`. Con due sonde copia lo script in un'altra cartella e lancia la seconda con `python -u sim_kb2sa.py --port 2`. Sullo stesso PC puoi anche usare **② Nuova analisi** con **Feed + parabola nello stesso modello** acceso e **▶️ Avvia in background**: la segui in **③ Simulazioni**.
13. **A fine simulazione** nella cartella trovi `results.json`, la curva `gt_vs_elevation.csv` (da 0° a 90°) e il campo lontano in formato CST; lo script stampa T antenna, Tsys e G/T a 30° col metodo ANTC (NF 0,3 dB, perdita di linea 0,1 dB). Per un'altra elevazione, in pochi secondi e senza rifare la simulazione: `python -u sim_kb2sa.py --antc --elev 20`.

```
python -u sim_kb2sa.py --preview        (solo il modello, in AppCSXCAD)
python -u sim_kb2sa.py                  (porta 1 -> results.json, gt_vs_elevation.csv)
python -u sim_kb2sa.py --port 2         (seconda sonda, in un'altra cartella)
python -u sim_kb2sa.py --antc --elev 20 (solo il calcolo ANTC a 20°)
```

**Parte C2: con CST Studio Suite**

14. **Contenuto dello zip**: la macro `kb2sa_1p296GHz.bas`, lo script `antc_feedlab.py`, `feed.json` e `LEGGIMI_README.txt`.
15. In CST: **File > New**, progetto vuoto **MW & RF & Optical**; poi **Home > Macros > Run Macro…** e scegli la macro `.bas`. Nella History List trovi unità (mm, GHz), banda, feed in PEC con fondo e sonde (una porta discreta da 50 Ω per sonda), supporti, parabola, contorni aperti, mesh e monitor del campo lontano.
16. **Controlla il modello** (per le perdite assegna il rame al feed) e avvia il **Time Domain Solver**. Con due sonde S21 è l'isolamento; per la circolare combina i campi lontani delle porte 1 e 2 con 90° di sfasamento (**Farfield > Combine**).
17. **Esporta il campo lontano**: **Farfields > Export > ASCII**, θ e φ a passi di 1°, meglio in **Gain** (così entrano le perdite e il disadattamento della porta). Poi `python antc_feedlab.py farfield.txt` dà T antenna, Tsys e G/T a 30° e scrive `gt_vs_elevation.csv`; con `--elev 20` un'altra elevazione.

**Parte D: rileggere i risultati in cm-FeedLab**

18. Apri **🖥️ Full-wave openEMS → ④ Risultati**. Per openEMS carica `results.json` in **…oppure carica un results.json (da un altro PC)** (le simulazioni lanciate qui compaiono da sole); per CST, o per il campo lontano scritto dallo script openEMS, apri **📥 Campo lontano CST dell'antenna intera** e carica il file `.txt`.

![Tutorial 4, passo 18: il campo lontano dell'antenna intera caricato in ④ Risultati, e sotto il caricamento di results.json]({IMG}/s28_results_antc3.jpg)

19. **Leggi i risultati**: guadagno, efficienza, S11 e S21, HPBW, e la curva **G/T e T antenna da 0° a 90°** col punto all'elevazione di lavoro. In **Parabola e ricevitore per l'analisi** cambi NF LNA, perdita di linea, rugosità ed elevazione; **Cielo e terreno** ANTC (KB2SA) o atmosfera cm-FeedLab; con due sonde **Polarizzazione circolare (ibrido)**.
20. **Scarica**: **G/T vs elevazione (.csv)** e **Campo lontano in formato CST (.txt, per ANTC)** → **Scarica il campo lontano (.txt)**, da confrontare col codice ANTC originale o con un altro simulatore.

**Controllo con l'esempio reale.** Con questi dati (openEMS, 100 celle/λ nel feed) il repository ha i risultati in `examples/kb2sa_1900`: guadagno 25,8 dBi, efficienza 57 %, S11 −14,5 dB, isolamento 17,8 dB; T antenna 54,2 / 20,5 / 10,5 K a 10° / 30° / 90°. Dato in pasto ad `antc_feedlab.py`, il campo lontano dell'esempio dà a 30° T antenna 20,5 K, Tsys 47,3 K e G/T 8,90 dB/K (NF 0,3 dB, perdita di linea 0,1 dB, rugosità 3 mm). Se i tuoi numeri sono molto diversi, controlla posizione del feed, sonde e supporti prima di cambiare le quote.

## 20. Altri esempi

I percorsi completi per un feed a 23 cm con N, un septum OK1DFC, una parabola a rete da 3 m e la simulazione feed + parabola con openEMS o CST sono i tutorial del capitolo 18. Qui alcuni casi in breve.

### 20.1 13 cm: parabola piena da 120 cm con W2IMU

1. Banda **2320 MHz (13 cm)**.
2. Primo fuoco, **120 cm**, f/D **0,6**, **Piena**, polarizzazione **Lineare**.
3. Classifica → **W2IMU dual-mode** (f/D ottimo 0,65).
4. **🎛️ Laboratorio**: G/T 6,29 dB/K, guadagno 26,9 dBi, S11 −29,8 dB; sensibilità e tolleranze (con ±0,1 mm resa 100 %); eventuale ottimizzazione e **✅ Applica**.
5. **📈 Simulazione & S11**: η 67,5 %, taper 12,4 dB, centro di fase 6,5 mm davanti all'apertura: metti lì il fuoco.
6. **Ingresso coassiale**: N o SMA, 1 sonda; poi Disegno, Output, openEMS per confermare l'S11 visto dal connettore.

### 20.2 6 cm: parabola offset

Banda **5760 MHz**, **Offset**, **Diametro + f/D (come nei datasheet)** con f/D offset 0,6 (o le misure del riflettore). cm-FeedLab calcola l'f/D equivalente vista dal feed (circa 0,69, quindi un feed stretto) e la classifica propone i feed adatti. Connettore **SMA**.

### 20.3 Frequenza libera

Con **Altra frequenza…** e per esempio **8400 MHz** tutto funziona come sulle bande fisse: la parabola parte dai valori tipici dei 6 cm, il feed e il connettore si calcolano per quella frequenza.

### 20.4 Una parabola a rete da 4,8 m da costruire

**🕸️ Costruisci la parabola**, **altre misure**, **480 cm**, f/D **0,5**, a 1296 MHz: 20 costole intere in tubo quadro di alluminio 20 × 20 × 1,5 mm, perdita 0,06 dB col feed nel fuoco della rete, rete da 6 mm con filo da 0,6 mm, peso della parabola circa 58 kg. Scarica i disegni PDF, traccia la dima dalla pagina 2, taglia la rete col piano di taglio (§16).

## 21. Domande frequenti

**Il Laboratorio dice che non sa calcolare il mio feed.** VE4MA, Chaparral e KB2SA hanno i choke, che il simulatore rapido non modella. Cambia le quote in 📐 Progetto feed e verificale con openEMS (sweep di un parametro). I feed septum si progettano nella loro scheda, con i risultati openEMS di riferimento.

**Perché l'efficienza della classifica è più alta di quella che misuro?** È calcolata su una parabola ideale: sulle parabole reali aspettati 12–15 punti in meno. Le differenze tra feed restano valide.

**La simulazione feed + parabola stima molte ore.** È normale: la parabola è grande in λ. Abbassa le «Celle per λ in aria» (non quelle del feed), usa «Solo script» e falla girare su un PC più potente o di notte.

**La rete è nel modello openEMS?** No: la parabola è simulata piena; la perdita della rete (Otoshi) si aggiunge dopo nel G/T.

**Il connettore che ho comprato non è tra quelli proposti.** Scegli **Altra** e scrivi le quote A–F, oppure carica il datasheet e controlla i valori letti.

**Non riesco a cambiare banda.** Scelto il feed, la frequenza del progetto è bloccata (§1.6): usa **🧭 Ricomincia dalla procedura guidata**. Se anche quel pulsante è grigio, openEMS sta simulando: aspetta la fine o premi **⏹️ Ferma la simulazione** (§12.3).

**cm-FeedLab mi dice se la mia parabola autocostruita regge il vento?** No: dà solo una stima del carico del vento. Telaio, palo e plinto li verifica un esperto di strutture (§16.7).

**Dove trovo i file generati?** Nella cartella output mostrata in 📦 Output di progetto (pulsante **📂 Apri la cartella**).

**Come segnalo un problema?** **🩺 Info diagnostica** → copia il testo → **🐞 Segnala un problema**.

cm-FeedLab è software libero (GNU GPL v3): github.com/IZ0JNY/FeedLab-cm.

## 22. Glossario

{GLOSSARY}
