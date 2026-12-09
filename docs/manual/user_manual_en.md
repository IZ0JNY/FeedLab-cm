# cm-FeedLab — User Manual

**Feed design for dishes on 23, 13, 9, 6 and 3 cm (1.2–10.4 GHz)**
Version {VERSION} · Software designed by Ivan De Cesaris, IZ0JNY

## 1. Welcome to cm-FeedLab

cm-FeedLab designs the **feed** (the illuminator at the focus of the dish) for the low microwave amateur bands, where most EME is done: **23 cm, 13 cm, 9 cm and 6 cm**, plus a **free frequency from 1200 to 9500 MHz**, and since 0.4 the **3 cm band (10368 MHz)**, where the program becomes **mm-FeedLab 1.1.0** (see 1.5). Up to 0.3.1 it was called **FeedLab LSC**. It is the low-band sibling of **mm-FeedLab** (10–134 GHz): same method, but feeds, dishes, construction and simulations made for these wavelengths, where the dish is large, often mesh, and the feed is made of tube and sheet metal with an N or SMA connector.

Since **0.6** cm-FeedLab also designs **septum feeds** for circular polarisation (OK1DFC, OM6AA, W1GHZ and, since 0.8, N2UO: two connectors, one for RHCP and one for LHCP) and helps you **build your own mesh dish** on radial ribs, with the template to draw, the hub, the mesh cut into gores and the bill of materials.

The program brings together the published design rules (W1GHZ, VE4MA, WD5AGO, KB2SA, OE2IGL), a fast simulator that answers in a few seconds and, when needed, **openEMS**, a free full-wave simulator that cm-FeedLab installs and drives by itself. For **CST Studio Suite** users it also prepares the macro with feed and dish.

### 1.1 What cm-FeedLab does

- **Describe your dish**, home-made too: prime focus or offset, diameter in **cm**, f/D, focal length, depth or **measured points** on the surface, **solid or mesh** surface (four kinds of mesh), RMS accuracy, central blockage. If you do not know a value, cm-FeedLab starts from a typical average value for the band.
- **Chooses the feed** best suited among W2IMU dual-mode, VE4MA / Super-VE4MA, Chaparral, KB2SA and the septum feeds, according to your dish, the goal (gain for TX, G/T for RX and EME) and your tools (lathe or only sheet metal).
- **Designs the feed** for the chosen illumination and computes all dimensions; every dimension stays editable.
- **Prepares the coaxial input**: **N or SMA** connector, one or two probes, probe position and length, connector holes, screws and nuts, how the flange sits on the tube, 3D of the mounted connector. The feed **always has a coaxial output**, never a waveguide.
- **Simulates in a few seconds** the smooth-wall feeds (W2IMU): S11, modes, patterns, efficiency, G/T, with the **Laboratory**, sensitivity, optimisation and fabrication tolerances.
- Produces the **dimensioned PDF drawing**, the **STEP** and the **STL**, with the connector holes already in place.
- **Feed and dish in the same full-wave model** (Bill KB2SA's method) for openEMS and CST, at the **working elevation**, with **antenna temperature and G/T from 0° to 90°** computed with the **ANTC** code (Martin Macaš, Rastislav Galuščák).
- **Estimates the price** of the feed (Asia, Europe, USA, DIY), prepares the **STEP + sheet-metal DXF + bill of materials** package and lists the **online workshops** that accept it.
- **Compares measurements** (S11, pattern, sun and cold sky, pattern from CST/HFSS/GRASP) with the simulation and guides the **tuning of the feed with the sun**.
- **Septum feeds** (OK1DFC square, OM6AA round, W1GHZ with choke) on 23, 13 and 9 cm: dimensions already checked with openEMS, septum to cut in DXF, PDF drawing, STEP and STL, 3D of the complete feed with connectors and screws, 2-port openEMS scripts with the estimated time for your PC (§15).
- **Build the dish**: prime-focus mesh dish on radial ribs, with profile, dimensioned template to draw, number of ribs, spoked hub, rings, struts, cutting plan of the mesh, weights, a wind estimate and the DXF and PDF files (§16).
- **LNB holder ring**: opening 3D-printed adapter ring that clamps a round-neck feed in the dish's LNB holder, with STEP, STL and the recommended material (§17).

### 1.2 What cm-FeedLab does not do

- **It does not replace measurements**: the results are design estimates. On real dishes the efficiency is usually 12–15 points below the computed value (W1GHZ, WD5AGO); the **differences** between two variants, on the other hand, are reliable.
- **No waveguide feeds** on 23–6 cm: the feed is fed by a coaxial probe. There are no WR plates or flanges.
- **No dish catalogue**: you describe the dish. **Cassegrain** dishes are not covered.
- The **fast simulator does not compute chokes** (VE4MA, Chaparral, KB2SA): for these feeds openEMS or CST are the reference.
- **Septum feeds are not computed on the fly**: they are not rotationally symmetric, so the fast simulator does not handle them. The proposed dimensions are already checked with openEMS; if you change them, cm-FeedLab prepares the openEMS script for you.
- **No structural calculation** of the home-made dish: the wind is only an estimate; frame, mast and foundation must be checked by a structural engineer.

> **Rule of thumb.** Use the fast simulator to **choose and tune**, openEMS or CST to **confirm** with feed and dish together, and the noise of the sun and the cold sky to **check** the feed you built. cm-FeedLab takes you through all three steps.

### 1.3 The workflow in ten steps

| # | Where | What you do |
|---|---|---|
| 1 | Sidebar | choose band (or free frequency) and material |
| 2 | 🧭 Guided procedure | describe the dish, choose goal, tools and illumination; cm-FeedLab ranks the suitable feeds |
| 3 | 📐 Feed design | check and adjust the dimensions, the wall and the back plate |
| 4 | 🎛️ Laboratory · 📈 Simulation & S11 | try variants and look at S11, patterns, efficiency, G/T (smooth feeds) |
| 5 | 🌐 3D pattern · 🧊 3D model | look at the pattern and the part in 3D |
| 6 | Coaxial input | choose connector, probes and holes; feed struts and cable to the LNA |
| 7 | 📄 Drawing & STEP | download PDF, STEP and STL |
| 8 | 🖥️ Full-wave openEMS | (optional) simulate feed and dish together, at the working elevation |
| 9 | 📦 Project outputs | create the documents, estimate the price, prepare the package for the workshop, save the project |
| 10 | 🧪 Measurements vs simulation | with the feed built, compare the measurements and tune it with the sun |

With a **septum feed**, steps 3–7 are all done in the **🌀 Septum feed** tab (§15). If you build the dish yourself, the **🕸️ Build the dish** tab (§16) can be used at any time, even before choosing the feed. To get started, follow one of the **step-by-step tutorials** in chapter 18.

### 1.4 cm-FeedLab versions

| Version | Main news |
|---|---|
| **0.1.0** (4/12/2026) | first beta: 23, 13, 9, 6 cm; custom dishes (prime focus and offset, solid or mesh); W2IMU, VE4MA, Chaparral, KB2SA feeds; N/SMA coaxial input instead of WR waveguide; openEMS with a 50 Ω coaxial port checked at 100 cells/λ; ideas from KB2SA's 1.9 m station (mesh with Otoshi's formula, struts, probe isolation, dish from measured points, tuning with the sun) |
| **0.2.0** | **free frequency 1200–9500 MHz**; **feed + dish in the same** openEMS and CST model (Bill KB2SA's method); **antenna T and G/T versus elevation** with the ANTC code; complete KB2SA 1.9 m example |
| **0.2.1** (5/12/2026) | **«Other»** connector read from the datasheet (PDF or image) and dimensioned N/SMA drawing, 3D of the mounted connector with exploded view; flange seat (by hand, saddle adapter, flat spot); **four kinds of mesh** with a small dimensioned 3D; **price estimate** and **online workshops** with STEP + DXF + CSV package; dish dimensions **in cm**; **single working elevation**, tilted 3D of dish and feed and openEMS/CST scripts made for that elevation; bibliography for 23–6 cm |
| **0.3.0 / 0.3.1** | first **🌀 Septum feed** tab (OK1DFC, W1GHZ, OM6AA) with two connectors for RHCP and LHCP, septum drawings, 2-port openEMS simulation; OK1DFC + 1.9 m dish example for Bill KB2SA |
| **0.4** (5/12/2026) | new name **cm-FeedLab**, new installers and folders; **3 cm band (10368 MHz)** where the program is the **whole mm-FeedLab 1.1.0** (WR-90 or WR-75 waveguide, λ/4 plate, mounting, CNC, costs, no N or SMA); **project frequency locked** once the feed is chosen; SMA icon for the Coaxial input tab |
| **0.5** (6/12/2026) | **⑦ STEP model (CST)** sub-tab in Full-wave openEMS: the STEP of feed and dish made in CST simulated as it is (example: Bill KB2SA's KB2SA 1.9 m); portable zip with a **cm-FeedLab** folder and **cm-FeedLab.bat** |
| **0.6** (6/12/2026) | **septum feeds** in the feed list and in the guided procedure on 23, 13 and 9 cm, with their own **🌀 Septum feed** tab (the tabs of the normal feeds stay locked), 3D of the complete feed with connectors, screws and nuts, saddle adapter for the OM6AA, reference openEMS results and estimated simulation time; **SMA or N connector** and **screws and nuts** for every feed; new **🕸️ Build the dish** tab (mesh dish on ribs) |
| **0.7** (7/12/2026) | **pressing rings** and highest frequency of the mesh for the mesh dish; **name and callsign** («Designed by») on drawings, DXF and projects; **📘 Open example**; tutorial 4 (§19.4) feed + dish with openEMS or CST; diameter up to 15 m with a warning on out-of-range values; number fields without Enter; mouse wheel on 3D charts; septum only on 23, 13 and 9 cm; Credits with the IEEE bands |
| **0.8** (8/12/2026) | new **🖨️ LNB holder ring** tab (3D-printed opening ring to clamp the feed in the LNB holder); the guided procedure **always offers every feed**, first the suitable ones and then the others with a warning; new **N2UO septum feed**; English → Italian language change without errors; manuals completed with the 0.7 features |
| **0.9** (9/12/2026) | **start window** with the 9 cm Chaparral in aluminium and aluminium icon; while openEMS works the **band is locked** and **⏹️ Stop** asks for confirmation; openEMS bindings connected by themselves; **digit-by-digit number fields**; the guided procedure uses the dish of the open example; N2UO septum with the openEMS results at 100 cells/λ; **new manual** IT/EN |
| **1.0** (9/12/2026) | **3D zoom** with the **🔍+ / 🔍−** buttons in the chart bar (the wheel scrolls the page); **Credits**: Rainer DF5MO and Zdenek OK1DFC, the same contributors as mm-FeedLab |

### 1.5 3 cm: mm-FeedLab 1.1.0 inside cm-FeedLab

Choosing **10368 MHz (3 cm)** in the sidebar, the program **becomes mm-FeedLab 1.1.0**, with its tabs and feeds, but only for 10 GHz (no bands from 24 GHz up). On 10 GHz feeds are made on a lathe and **CNC** and are bolted to a waveguide, so:

- the feed has a **WR-90 or WR-75** waveguide output, never an N or SMA connector;
- there are the **🔩 Mounting** tab (M4 screws for WR-90, M3 for WR-75, holes and counterbores) and the **🔲 WR plate** tab (λ/4 matching plate, PDF and STEP);
- **📦 Project outputs** gives the production files, the CNC price estimate and the online CNC workshops;
- Credits, folders, updates and issue reports are those of cm-FeedLab.

Going back to 23, 13, 9 or 6 cm, the cm-FeedLab interface for 23–6 cm starts again, with the N/SMA coaxial input and the septum feed.

![At 10368 MHz the program becomes mm-FeedLab 1.1.0: WR-90/WR-75 waveguide, plate, mounting, CNC]({IMG}/s60_x3cm.jpg)

### 1.6 The project frequency is locked

Until you choose the feed you can change band freely, and the program takes you to the **🧭 Guided procedure**. Once the feed is chosen the frequency **stays the project's**: if you change it in the sidebar the app refuses, keeps the project frequency and shows a notice with two buttons, **🧭 Start again from the guided procedure** (moves to the new frequency, the chosen feed is lost) and **Keep this frequency**. The same holds for the septum feed.

![Feed chosen at 1296 MHz, band changed to 2320 MHz: the notice in the sidebar]({IMG}/s62_freqlock.jpg)

## 2. A little theory, for the bands from 23 to 6 cm

This chapter explains in a few pages what a feed must do and how to read the numbers cm-FeedLab shows: f/D, edge taper, spillover, efficiency, phase centre, cross-polarisation, S11, antenna temperature and G/T. The curves are computed with the same models as the app.

### 2.1 What a feed must do

The feed sits at the focus of the dish and turns the wave coming from the connector into a spherical wave that illuminates the reflector (in reception it does the opposite). A good feed:

- **illuminates the whole dish** and sends little energy past the rim (spillover);
- has **a single phase centre**, to be placed at the focus;
- has **equal patterns in the E and H planes**, so the illumination is symmetric and the cross-polarisation low (important with the circular polarisation of 23 cm EME);
- is **matched** (low S11, at least −20 dB) and has **low losses**;
- has a **small blockage** in front of the dish;
- for EME **sees little of the warm ground**: every kelvin of noise counts.

There is no best feed in absolute terms: there is the right feed for a dish, a band and a goal.

### 2.2 f/D and opening angle

The **f/D** ratio (focal length divided by diameter) sets the angle under which the feed sees the rim of the dish. The half angle is **θ₀ = 2 · arctan( 1 / (4 · f/D) )**.

![Left: three dishes with f/D 0.3, 0.45 and 0.7 and their opening angle; right: the half angle θ₀ and the space attenuation at the rim versus f/D]({IMG}/t01_geometry.jpg)

| f/D | θ₀ | Space attenuation at the rim | Typical use on 23–6 cm |
|---|---|---|---|
| 0.30 | 79.6° | 4.6 dB | deep dishes: Chaparral |
| 0.35 | 71.1° | 3.6 dB | 23 cm EME (KB2SA 1.9 m): KB2SA, VE4MA, septum |
| 0.40 | 64.0° | 2.9 dB | classic prime focus EME: VE4MA, KB2SA |
| 0.45 | 58.1° | 2.3 dB | shallow prime focus |
| 0.50 | 53.1° | 1.9 dB | |
| 0.60 | 45.2° | 1.4 dB | W2IMU, offset (equivalent f/D) |
| 0.70 | 39.3° | 1.0 dB | W2IMU, offset |

The rim is farther from the focus than the vertex: the signal reaches it weaker even with an isotropic feed (**space attenuation**, 40·log₁₀(1/cos(θ₀/2)) dB). The **edge taper** that cm-FeedLab shows is the sum of this and of the feed pattern level at θ₀. An **offset** dish is a piece of a larger paraboloid: the feed sees it under a smaller angle and cm-FeedLab uses the **equivalent f/D** of that piece.

### 2.3 Efficiency: spillover against illumination

The aperture efficiency η tells how much of the dish surface really works. cm-FeedLab splits it into factors that multiply:

| Factor | What it measures | How to improve it |
|---|---|---|
| **Spillover** | fraction of the feed power intercepted by the dish | narrower pattern or deeper dish |
| **Illumination** (taper) | how uniform the illumination is over the aperture | wider pattern |
| **Phase** | how much the reflected wave is in phase over the aperture | phase centre at the focus |
| **Polarisation** | part of the power in the wanted polarisation | equal E and H patterns |
| **Blockage** | shadow of feed and struts (prime focus) | small feed, thin or fibreglass struts |
| **Mesh** | power leaking through the mesh (Otoshi) | finer mesh compared with λ |
| **Ruze** | surface errors (RMS) | more accurate surface |

Spillover and illumination pull in opposite directions: their product has a flat maximum around **10–11 dB of edge taper**.

![Spillover, illumination and their product versus edge taper for an ideal cos^q feed on f/D 0.40. Yellow: the 10–12 dB zone (maximum gain); grey: 12–16 dB (G/T, EME)]({IMG}/t02_efficiency.jpg)

To **receive** (EME, sun) you choose a slightly stronger taper, **12–16 dB**: you lose a few tenths of a dB of gain, but the feed sees less warm ground, the antenna temperature goes down and the **G/T** goes up. This is what the «G/T» goal of the Guided procedure does.

### 2.4 Phase centre and feed position

The **phase centre** is the point the feed's wave seems to come from, and it goes at the focus. With choke feeds it often falls **inside** the feed: in the KB2SA on 23 cm the focus is about 65 mm behind the aperture. cm-FeedLab computes it (Simulation & S11, openEMS), and in openEMS tab ⑥ you can move the **feed position** with respect to the focus. On the feed you built the position is refined with the sun (§14.3).

### 2.5 E and H planes, modes, chokes

In an open circular waveguide the **TE11** mode gives a narrower pattern in the E plane than in the H plane. There are two classic ways to make them equal on these bands:

1. **Dual-mode (W2IMU)**: a step and a cone generate the **TM11** mode, and a phasing cylinder brings it in phase with the TE11 at the aperture. Narrow band, but enough for EME.
2. **Choke rings** (VE4MA, Chaparral, KB2SA): coaxial grooves around the aperture stop the currents on the outer rim, widen the E plane and reduce the back radiation. They suit deep dishes (f/D 0.3–0.45).

![Open circular waveguide of 1.3 λ: E plane much narrower than the H plane. With about 20 % of TM11 mode in phase (dual-mode) the E plane becomes almost equal to the H plane]({IMG}/t03_patterns.jpg)

### 2.6 The coaxial probe

On 23–6 cm the feed is fed by a **probe**: the pin of an N or SMA connector (extended with a rod) entering the input waveguide. The back of the guide is closed by a plate (**backshort**). Classic rules (W1GHZ, VE4MA, W2IMU):

- the probe sits **λg/4 from the back** (λg = wavelength in the guide): the short of the back becomes an open circuit at the probe and all the power goes towards the horn;
- the **second probe**, rotated by 90°, sits at **3λg/4**; with a 90° hybrid the two probes give **circular polarisation** (RHCP in TX, LHCP in RX for 23 cm EME);
- after the last probe at least **λg/2 of smooth guide** is needed;
- the **probe length** (≈ 0.23 λ) is trimmed in small steps for minimum S11; a thicker probe gives more bandwidth.

### 2.7 Noise, G/T and elevation

- **S11**: −20 dB means 1 % reflected, 0.04 dB of loss.
- **Losses before the LNA**: every tenth of a dB between the probe and the preamplifier adds about 7 K. With quiet antennas such as 23 cm EME dishes this costs about **0.3 dB of G/T for every 0.1 dB** of cable, relay or adapter (KB2SA measured up to 1 dB of sensitivity). Mount the LNA directly on the feed connector.
- **Antenna temperature**: the average of sky and ground seen by the pattern of the **whole antenna** (dish + feed). It depends on **elevation**: pointing low, the main lobe and the side lobes see the warm ground (about 290 K). With prime focus, raising the dish makes the feed look towards the ground and the spillover past the rim sees more and more ground: this is why G/T sometimes drops a little towards the zenith.
- **G/T** = gain − 10·log₁₀(Tsys), with Tsys = antenna + losses + preamplifier. For EME it counts more than gain.

### 2.8 Mesh dishes

On 23 and 13 cm many dishes are **mesh**. Part of the power leaks through the mesh (gain loss) and ground noise comes in from behind. cm-FeedLab uses **Otoshi**'s formula for welded square mesh and perforated sheet; for hexagonal and expanded mesh it uses an equivalent square mesh, on the safe side (the true loss is equal or lower). As a rule, on 23 cm a 12.7 mm (1/2") mesh with 1 mm wire lets about 3 % of the power through (0.12 dB).

### 2.9 cm-FeedLab feeds

| Feed | Principle | Typical f/D | Construction | Simulation |
|---|---|---|---|---|
| **W2IMU dual-mode** (Dick Turrin W2IMU) | round guide, cone, phasing cylinder | 0.55–0.7, offset | tube + sheet-metal cone | fast + openEMS |
| **VE4MA / Super-VE4MA** (Barry VE4MA, after Kumar; Super measured by WD5AGO) | round guide with one choke ring | 0.35–0.45 | tube + sheet-metal choke | openEMS / CST |
| **Chaparral** (Wohlleben; TVRO version with W6HD) | round guide with 3 shallow rings | 0.25–0.4 | lathe or sheet metal | openEMS / CST |
| **KB2SA, one deep choke** (Bill KB2SA, 2024) | choke Ø ≈ 2 λ, ≈ λ/2 deep, optimised for G/T | 0.33–0.40 | tube + sheet-metal choke | openEMS / CST |
| **Septum** OK1DFC, OM6AA, W1GHZ, N2UO (23, 13, 9 cm) | stepped septum: two ports, RHCP and LHCP | 0.33–0.43 (OM6AA with choke up to 0.50; N2UO 0.50–0.60) | sheet metal + septum cut from a sheet | openEMS (reference results included) |

Designers' notes, also shown in 📐 Feed design:

- **VE4MA**: about 79 % computed, 65 % measured (a record for prime focus). Moving the ring forward suits a larger f/D, backwards a smaller f/D. The bottom of the choke must make contact in at least 6 points or be λ/4 thick.
- **Chaparral**: 78 % computed at f/D 0.35 (63–64 % measured).
- **KB2SA**: the choke setback is adjusted for the f/D (KB2SA 30 mm, KA1GT 15 mm on f/D 0.33) with the sun and the cold sky, in 5 mm steps; the focus falls inside the feed.
- **W2IMU**: phase centre about at the aperture; narrow band because of the mode phasing.

## 3. Installation, start and updates

### 3.1 Windows

1. Open the **Releases** page of the GitHub repository **IZ0JNY/FeedLab-cm** and download the latest version.
2. Choose one of the two packages:
   - **Installer** `cm-FeedLab-Setup-{VERSION}.exe`: no administrator rights needed; cm-FeedLab appears in the Start menu and opens in its own window or in the browser. The language is chosen during installation.
   - **Portable** `cm-FeedLab-{VERSION}-portable.zip`: extract the folder wherever you like and double-click `cm-FeedLab.bat` (or `cm-FeedLab (browser).bat`). It installs nothing.
3. Optional: check the downloaded file with `SHA256SUMS.txt`, published with the release.

**SmartScreen warning.** While the installer is not signed, Windows may say «Windows protected your PC»: press **More info → Run anyway**.

**Updating.** Install the new version over the old one: settings, projects and openEMS simulations are kept. The **output** folder with your projects is not touched.

### 3.2 Linux (AppImage)

```
chmod +x cm-FeedLab-{VERSION}-x86_64.AppImage
./cm-FeedLab-{VERSION}-x86_64.AppImage
```

Python and all libraries are inside. The window uses GTK/WebKit2; if they are missing, cm-FeedLab opens in the browser.

### 3.3 From source

```
pip install -e .
feedlab-gui
```

Python 3.10 or newer is needed. Alternatively `streamlit run feedlab_main.py` opens the interface in the browser.

### 3.4 New versions

At every start cm-FeedLab asks GitHub for the latest release; if there is a new version a window shows the news and the button to download it. At any time you can press **🔄 Check for updates** in the sidebar: it checks cm-FeedLab and also the other program of the family, mm-FeedLab. No personal data is sent.

### 3.5 Where cm-FeedLab keeps its data

| What | Where |
|---|---|
| Settings, current project saved automatically, logs | `%APPDATA%\cm-FeedLab` on Windows, `~/.config/cm-FeedLab` on Linux |
| openEMS simulations | *Documents\cm-FeedLab\openEMS* |
| openEMS installed by the guided installation | `%LOCALAPPDATA%\Programs\openEMS` (proposed, can be changed) |
| Files created in 📦 Project outputs | `output\<file name>` inside the program folder (on Linux next to the AppImage); if not writable, *Documents\cm-FeedLab\output* |
| Name and callsign («Designed by», §3.6) | `author.json` in the settings folder |

### 3.6 Name and callsign at the first start

At the first start cm-FeedLab opens the **👤 Name and callsign** window: enter your name and your amateur radio callsign. They appear in the title block of every PDF drawing (row **Designed by**, or in the bottom right corner of the septum and mesh dish sheets) and in every DXF (a «Designed by: …» text line below the drawing), and they are saved in the project files: whoever receives one of your drawings or a shared project knows who made it. When you open a project made by someone else, the sidebar says «Project by …».

With **Later** the drawings come out without a name and the window opens again at the next start. The data stay on the computer and are never sent anywhere; change them at any time with the **👤 Name and callsign** button in the sidebar (§4.4).

### 3.7 Example projects

The **📘 Open example** button, at the top of the sidebar, opens an example feed for every band (1296, 2320, 3400, 5760 and 10368 MHz), with its dish, efficiency, gain and G/T. The examples are not in the installer: cm-FeedLab downloads them at that moment from the `esempi` folder of the GitHub repository, so they are updated without installing a new version. An Internet connection is needed; without one, cm-FeedLab says so and gives the address of the folder. Every example carries its author's callsign. The example replaces the open project; the 10368 MHz one switches by itself to the 3 cm interface (§1.5).

### 3.8 The start-up window

While the program gets ready (a few seconds, longer at the first start after installing) the **start-up window** appears: the **9 cm (3.4 GHz) Chaparral feed in aluminium**, the same as on the cover of this manual, the name **cm-FeedLab** with «cm» in light blue, the subtitle *Centimetre-wave feeds · 1.3–10 GHz* and the full-wave solver, **openEMS** (FDTD). It is the same window as mm-FeedLab's, which shows a copper feed. When the interface is ready the window gives way to the program; if the server does not start, the error message with the log folder appears instead of «starting…» (§4.5).

## 4. The screen and the sidebar

![cm-FeedLab at start: sidebar on the left, tabs at the top, no band chosen]({IMG}/s01_start.jpg)

### 4.1 The tabs

The window has the **sidebar** on the left and the **tabs** at the top, to be used from left to right:

| Tab | What you do there | Chapter |
|---|---|---|
| 🧭 **Guided procedure** | dish, goal, tools, illumination, ranking of the feeds | §5 |
| 📐 **Feed design** | dimensions, wall, back plate, section | §6 |
| 🎛️ **Laboratory** | variants, Δ S/N, G/T, sensitivity, optimisation, tolerances | §7 |
| 📈 **Simulation & S11** | S11, modes, pattern, efficiency, HPBW, G/T | §8 |
| 🌐 **3D pattern** · 🧊 **3D model** | feed pattern and feed solid | §9 |
| **Coaxial input** | connector, probes, holes, struts, cable to the LNA | §10 |
| 📄 **Drawing & STEP** | PDF, STEP, STL | §11 |
| 🖥️ **Full-wave openEMS** | installation, analysis, results, feed + dish | §12 |
| 📦 **Project outputs** | documents, price, workshops, projects | §13 |
| 🧪 **Measurements vs simulation** | S11, pattern, sun and cold sky, external pattern | §14 |
| 🌀 **Septum feed** | OK1DFC, OM6AA, W1GHZ, N2UO septum feeds: dimensions, connectors, septum to cut, 3D, openEMS | §15 |
| 🕸️ **Build the dish** | mesh dish on ribs: template, hub, mesh, weights, wind, DXF and PDF | §16 |
| 🖨️ **LNB holder ring** | 3D-printed adapter ring to clamp the feed in the LNB holder: STEP, STL, material | §17 |
| ℹ️ **Credits** | author, licence, contributors, sources | §18 |

**At start no band is chosen**: until you choose frequency, dish and feed, the tabs tell what is missing and where to choose it. So no result comes from a value you did not decide. The **material**, instead, starts as aluminium 6082/6061 T6, the most used for these feeds.

**Number fields.** The value you type is taken by itself about one second after the last key: there is no need to press Enter or leave the field. You can type a number **one digit at a time**, even slowly: the field does not jump back while you type (for «450» you see 4, then 45, then 450) and the value is checked only at the end. If you type a value out of range, cm-FeedLab puts the nearest limit in the field and writes a warning below it with the minimum, the maximum and the value used (for example «5000 cm is more than the allowed maximum (1500 cm): set to 1500 cm»). The **?** of every field always gives the allowed values.

**3D charts.** In every 3D view the **mouse wheel** scrolls the page, **🔍+ / 🔍−** in the chart toolbar zoom in and out, **dragging** rotates and **🏠** goes back to the whole view.

### 4.2 The sidebar, field by field

![Sidebar with 1296 MHz band, dish, feed and material]({IMG}/s08_sidebar.jpg)

| Field | What it is | Notes |
|---|---|---|
| **📡 cm-FeedLab {VERSION}** | name and version | quote it when you report a problem |
| **📘 Open example** | an example feed for every band, downloaded from the GitHub repository | §3.7 |
| **Band** | working frequency | **1296 MHz (23 cm)**, **2320 MHz (13 cm)**, **2304 MHz (13 cm, USA)**, **3400 MHz (9 cm)**, **5760 MHz (6 cm)**, **10368 MHz (3 cm**, mm-FeedLab 1.1.0, §1.5), or **Other frequency…**. Once the feed is chosen, the frequency is locked (§1.6). **While openEMS is running** the menu is greyed out even before that: see §12.3 |
| **Frequency (MHz)** | appears with «Other frequency…» | **1200–9500 MHz**, for example 8400 MHz |
| **λ** | free-space wavelength, in cm | all values «in λ» refer to it |
| **Dish / Feed** | summary of the dish (type, D in cm, f/D, opening angle) and of the chosen feed | appear after the choice |
| **ℹ️ About materials** | comparison table of the materials | §4.3 |
| **Feed material** | the metal of the feed | sets conductivity σ and roughness, so losses and noise; below: σ, skin depth δ at your frequency and a practical note |
| **Lingua / Language** | Italiano or English | changes interface, PDFs and messages |

![Free frequency: «Other frequency…» and the field in MHz (here 8400 MHz)]({IMG}/s02_free_freq.jpg)

### 4.3 About materials

![About materials: comparison with dot ratings]({IMG}/s03_materials.jpg)

The window shows for each material conductivity, roughness, density and **losses compared with copper**, then dot ratings (red = poor … green = excellent) for machinability, price, availability, weather resistance and finishes, with pros and cons. On 23–6 cm ohmic losses are tiny (thousandths of a dB): what counts more is that the feed is **easy to build** and **withstands the outdoors**. Aluminium is light and cheap; copper and brass are easy to solder.

### 4.4 Service buttons

| Button | What it does |
|---|---|
| **ℹ️ Credits** | author, version and sources (like the Credits tab) |
| **👤 Name and callsign** | your name and callsign, written under «Designed by» in drawings, DXF and project files (§3.6); below it, the current value |
| **🔄 Check for updates** | asks GitHub whether there is a new version |
| **📖 Manual** | opens this manual in PDF |
| **🐞 Report a problem** | opens the GitHub issue page with version, feed and band already filled in |
| **🩺 Diagnostic info** | text ready to copy for a report (§4.5) |
| **openEMS (optional)** | «✅ ready» if openEMS works, otherwise points to the Full-wave openEMS tab |

### 4.5 Diagnostic info and logs

![The «🩺 Diagnostic info» window]({IMG}/s09_diagnostics.jpg)

**🩺 Diagnostic info** opens a text to copy with: cm-FeedLab version, operating system, Python and packages; openEMS status and last simulations; current project (feed, frequency, material, f/D and diameter); the last lines of the log. In the window: **💾 Save as file**, **📂 Open the log folder**, **🐞 Report a problem**. cm-FeedLab sends nothing by itself: you copy the text. The full log is `logs/feedlab.log` in the configuration folder.

## 5. 🧭 Guided procedure

Here you describe the dish and what you want to achieve; cm-FeedLab proposes the suitable feeds. The page has three columns: **dish** on the left, **goal and illumination** in the middle, **dish summary** on the right. Below are the illumination charts and the ranking of the feeds.

![Guided procedure: 190 cm prime focus dish, f/D 0.35, mesh, circular polarisation, G/T goal]({IMG}/s04_wizard.jpg)

### 5.1 Kind of dish

**Prime focus** or **Offset**. On 23, 13 and 9 cm almost all EME dishes are prime focus; offset dishes are used mostly on 6 cm. There is no dish catalogue: you enter the dimensions, **in cm**.

### 5.2 Prime focus dish

| Field | What it is |
|---|---|
| **Diameter (cm)** | rim diameter of the dish, from 10 to 1500 cm (15 m) |
| **I know** | what you know about the dish: **f/D**, **Focal length**, **Depth at the centre** or **Measured points** |
| **f/D** | focal length / diameter ratio, from 0.2 to 2 |
| **Focal length (cm)** | distance from vertex to focus: cm-FeedLab computes f/D = focal length / diameter |
| **Depth (cm)** | depth at the centre, measured with a straight bar laid across the rim: f = D² / (16 · depth) |
| **Measured points** | table of points (distance from the centre, depth) taken on the real surface |

**Measured points.** Lay a straight bar across the rim, through the centre, and measure the depth of the surface at several distances from the centre (at least 3 points at different distances, better 6–10 on several diameters). cm-FeedLab finds the paraboloid that best fits the points (least squares) and gives **focal length**, **f/D**, **depth at the centre** and the **scatter of the points**, an upper estimate of the surface accuracy. It is KB2SA's method: the real dish often has an f/D different from the declared one.

### 5.3 Offset dish

| Data available | Fields |
|---|---|
| **Diameter + f/D (as in datasheets)** | **Diameter / width (cm)** and **offset f/D** (focal length divided by width, the makers' convention; 0.6 if you do not know it) |
| **Reflector dimensions (axes + depth)** | **Long axis**, **Short axis** and **Maximum depth** in cm, measured on the reflector |
| **Diameter + focal length** | **Projected diameter**, **Focal length of the parent paraboloid**, **Distance axis → lower rim** |
| **Diameter + illumination angle** | **Projected diameter** and **Required illumination angle** (total degrees) |

cm-FeedLab computes the **equivalent f/D seen by the feed**, which is what counts for the feed design.

![6 cm offset dish: the four ways to describe it]({IMG}/s59_offset.jpg)

### 5.4 Surface: solid or mesh

With **Mesh** you choose the **Kind of mesh** and enter its dimensions; a small 3D of a few meshes shows the letters of the fields, so you know what to measure.

| Kind of mesh | Fields | Computation |
|---|---|---|
| **Welded square mesh** | **A** pitch from wire centre to wire centre (the nominal size: 1/2" = 12.7 mm, 1/4" = 6.35 mm), **d** wire Ø | Otoshi's formula; free opening A − d |
| **Hexagonal (twisted) mesh** | **A** width of the hexagon across the flats, **d** wire Ø | Otoshi on an equivalent square mesh, on the safe side |
| **Expanded (diamond) mesh** | **A** long diagonal, **B** short diagonal of the diamond, **d** strand width | Otoshi on an equivalent square mesh, on the safe side |
| **Perforated sheet (round holes)** | **A** hole pitch, **B** hole Ø, **t** sheet thickness | Otoshi's formula for perforated sheet (IEEE MTT 1972); every hole is a small guide below cut-off, attenuating about 32 dB per diameter of thickness |

Below the drawing cm-FeedLab writes the loss and, for perforated sheet, the attenuation through the sheet; below 20 dB it warns that the holes are too large for the band.

![Welded square mesh: pitch A and wire d]({IMG}/s05_mesh.jpg)

### 5.5 Accuracy, central blockage and starting values

- **Surface accuracy RMS (mm)**: root-mean-square deviation of the surface from the ideal paraboloid; it gives the **Ruze loss**.
- **Central blockage Ø (mm)**: feed, support or anything else in front of the dish. **Empty** = the feed size computed by cm-FeedLab.

If you enter nothing, cm-FeedLab starts from typical average values for the band:

| Band | Prime focus Ø | Offset Ø | f/D | Mesh (pitch / wire) | RMS |
|---|---|---|---|---|---|
| 23 cm | 300 cm | 150 cm | 0.40 | 12.7 / 1.0 mm | 3.0 mm |
| 13 cm | 240 cm | 120 cm | 0.40 | 6.35 / 0.8 mm | 2.0 mm |
| 9 cm | 240 cm | 120 cm | 0.40 | 6.35 / 0.8 mm | 1.5 mm |
| 6 cm and above | 180 cm | 120 cm | 0.40 | 3.2 / 0.5 mm | 1.0 mm |

Dish values are kept per band: changing band you find the dish you entered for that band.

### 5.6 Goal, tools and illumination

| Field | Choices | Effect |
|---|---|---|
| **Polarisation** | Linear · Circular | with circular, cm-FeedLab accounts for the two probes and the cross-polarisation, and proposes the septum feeds too (23, 13, 9 cm) |
| **Goal** | **Maximum gain (TX/terrestrial)** · **Maximum G/T (RX, EME, sun)** · **Maximum RX performance (minimum noise)** | G/T balances gain and noise; RX performance chooses a softer illumination and feeds with lower side and back lobes |
| **Construction tools** | **Lathe / CNC** · **Only sheet metal and welding** | with only sheet metal cm-FeedLab prefers feeds made of tubes and sheets |
| **Estimate with fast simulation** | yes / no | the ranking uses mode matching (about 20 s) where possible |
| **Dish illumination** | **Automatic (recommended)** · **Edge taper chosen by me** | automatic: the feed is designed for the goal; otherwise you choose the taper |
| **Edge taper (dB)** | 6–25 dB | 10–12 dB maximum gain; 12–16 dB more G/T (EME, RX); below 10 dB more spillover |

### 5.7 The «Dish» box and the illumination

On the right cm-FeedLab sums up the dish: **f/D** (equivalent if offset), **opening angle**, **diameter in λ** with the estimated **HPBW**, **gain at 60 %**, **Ruze loss** and **mesh loss** with the percentage of power leaking through.

The **☀️ Dish illumination** box shows on the left the illumination along the diameter (in dB, with the −3 and −10 dB thresholds) and on the right the illuminated dish in 3D (light = more signal, green and red circles at −3 and −10 dB). Below: spillover, illumination, total efficiency of the cos^q model and the f/D the feed is designed for.

![Dish illumination: edge taper, spillover and efficiency]({IMG}/s06_illumination.jpg)

### 5.8 Find the best feed

Press **🔎 Find the best feed**. The table **always offers every feed**, on every band and whatever the f/D, and you choose yours: first the ones suited to the dish, then the ones **out of range**, with the warning «out of range: made for f/D …» in the **Warning** column (for choke feeds out of range the η is not estimated: check it with openEMS). The columns:

| Column | Meaning |
|---|---|
| **Estimated η %** | computed efficiency = illumination × spillover × phase × cross-pol × blockage (aperture model or design guide). On real dishes expect 12–15 points less |
| **Feed's optimum f/D** | for smooth feeds, the f/D where the feed performs best |
| **Size Ø mm** | outer diameter of the feed, which shadows the dish |
| **Why** | the reason, with published data (for example «Super-VE4MA: 79 % computed, 65 % measured») |

Choose the feed in **Feed to design** and press **➡️ Use this feed**: the sidebar shows the chosen feed at once and the other tabs work on it. On 23, 13 and 9 cm the ranking also lists the **septum feeds** (§15), in circular as well as in linear polarisation (with a warning that they are circular polarisation feeds).

![Ranking of the feeds for the 190 cm dish, f/D 0.35, on 23 cm, circular polarisation: the three septum feeds, then VE4MA, KB2SA, Chaparral]({IMG}/s07_ranking.jpg)

On deep dishes (f/D 0.33–0.45) choke feeds win; from f/D 0.5 upwards the W2IMU leads (and, in circular, the N2UO septum), the others follow as out of range:

![Ranking for a 120 cm solid dish, f/D 0.6, at 2320 MHz: W2IMU dual-mode]({IMG}/s45_ranking_w2imu.jpg)

## 6. 📐 Feed design

![Feed design: KB2SA dimensions at 1296 MHz and axial section]({IMG}/s10_design.jpg)

### 6.1 Feed type and dimensions

- **Feed type**: you can change feed here too, without going through the ranking. On 23, 13 and 9 cm the list ends with the three 🌀 septum feeds: choosing one opens the 🌀 Septum feed tab (§15).
- **Wall thickness (mm)**: 2.5 mm by default on all bands (common tubes and sheets). It changes the outside, not the inside.
- **Back plate thickness (mm)**: the backshort; «automatic» lets cm-FeedLab choose.
- **Dimensions (editable)**: all inner dimensions in mm, with their technical name. For choke feeds: **horn diameter** (horn_diam), ring **width**, **depth** and **setback** (ring_width, ring_depth, ring_setback), **ring wall thickness** (ring_wall), **length**. For the W2IMU: **input Ø A**, **aperture Ø B**, **cone half angle**, **phasing length C**.
- **Apply changes** uses the dimensions you entered; **Restore design** goes back to the computed design.

### 6.2 Section and notes

On the right the **axial section** (with the wall shown), the **side section** and the **view from the mouth**. Hovering on a dimension highlights the part on the drawing; hovering on the drawing shows the name of the dimension. Below:

- the f/D the feed is designed for and the edge taper on your dish;
- **total length** and **outer Ø**, in mm and in λ, and the **recommended tolerance** (±0.1 mm on 23 cm);
- the **designer's notes** (§2.9);
- **Design rule data**: the starting values of the published rule.

Connector, probes and holes are not chosen here but in the Coaxial input tab.

![Feed design of the W2IMU at 2320 MHz: input A, aperture B, cone and phasing cylinder]({IMG}/s46_design_w2imu.jpg)

## 7. 🎛️ Laboratory

The Laboratory lets you try variants of the feed and shows at once whether the signal-to-noise ratio gets better or worse. It uses the fast simulator (mode matching), which computes **smooth** feeds such as the **W2IMU**. For VE4MA, Chaparral and KB2SA the Laboratory says so and points to 📐 Feed design and to openEMS, where the **parameter sweep** tries several values of choke setback, depth and width and of the horn Ø by itself.

The examples in this chapter are a **W2IMU at 2320 MHz** on a 120 cm solid dish, f/D 0.6.

![Laboratory: edge taper, use case and W2IMU dimensions]({IMG}/s47_lab.jpg)

### 7.1 Taper and use case

- **Edge taper (dB)**: the same as in the Guided procedure, kept in step.
- **Use case (dish, receiver, sky)**: **Goal** (TX maximum gain, RX maximum G/T, EME gain + G/T), **Elevation (°)** (the same working elevation as the openEMS 3D), **LNA NF (dB)**, **Line loss (dB)** between feed and LNA, **Surface RMS (mm)**, **Zenith attenuation (dB)** of the atmosphere.

### 7.2 Feed dimensions and result

Every dimension has a slider with the value in mm, in λ and the percentage change from the design. The W2IMU has **aperture Ø B**, **phasing length C**, **flare half angle** and **input Ø A**; below, cm-FeedLab writes the cone length and the total length.

**Result compared with the starting design**:

| Value | Example W2IMU 2320 MHz |
|---|---|
| **Δ S/N** | +0.00 dB (variant equal to the design) |
| **Efficiency** | 57.3 % (with blockage and struts) |
| **Gain** | 26.88 dBi |
| **G/T** | 6.29 dB/K |
| **Antenna T** | 33.4 K |
| **S11** | −29.8 dB |
| **Edge taper** | 12.4 dB |

Below: ohmic loss of the feed (0.005 dB in aluminium), breakdown of **Tsys** (antenna, losses, preamplifier), effect of the **feed struts** (set in Coaxial input), breakdown of the efficiency and position of the phase centre. On the right the **pattern** of the variant (solid) over that of the design (dashed) and the **efficiency vs f/D**.

![Result compared with the design, variant/design pattern and efficiency vs f/D]({IMG}/s48_lab_result.jpg)

### 7.3 Advice

**💡 Advice** comments on the result: taper in the good zone, feed's optimum f/D compared with the dish, how much G/T the feed→LNA line costs, where to put the phase centre. **✅ Apply these dimensions to the design** takes the Laboratory dimensions into 📐 Feed design, so drawing, STEP and openEMS use them.

![Laboratory advice]({IMG}/s49_lab_advice.jpg)

### 7.4 Sensitivity

**Compute sensitivity (≈ 7 points per dimension)** changes one dimension at a time and plots how G/T and S11 change: you see at once which dimensions are critical and in which direction to move them.

![Sensitivity: G/T and S11 as each dimension changes]({IMG}/s50_lab_sens.jpg)

### 7.5 Automatic optimisation

Choose the **Dimensions to optimise**, the **Maximum evaluations** and the **Maximum accepted S11**, then **Optimise for** the goal of the use case. cm-FeedLab looks for the best dimensions with the fast simulator and shows the result before applying it.

![Automatic optimisation]({IMG}/s51_lab_opt.jpg)

### 7.6 Fabrication tolerances and yield

Every machined dimension varies within its tolerance: with a **Monte Carlo** cm-FeedLab estimates how efficiency, gain, G/T and S11 of the parts produced are spread.

| Field | Meaning |
|---|---|
| **Fabrication tolerance ± (mm)** | general tolerance (±0.1 mm recommended on 13 cm) |
| **Distribution of the dimensions** | uniform in the interval (cautious) or normal |
| **Accepted loss (dB)** | how much G/T loss you accept |
| **Maximum S11 (dB)** | limit for the yield |

**🎲 Analyse tolerances** gives the **yield** (good parts), the average G/T loss, the efficiency (5–95 %), the worst S11, the histogram and the table of **critical dimensions** with the recommended tolerance for each. **Robust optimisation** looks for the dimensions with the best average result minus k·σ within the tolerances, instead of the nominal peak.

![Fabrication tolerances and yield: on 13 cm with ±0.1 mm the yield is 100 %]({IMG}/s52_lab_tol.jpg)

## 8. 📈 Simulation & S11

Fast simulation of the feed (mode matching), for smooth feeds. For feeds with rings or chokes the tab says so and shows the efficiency expected from the W1GHZ/WD5AGO simulations and the design data; the true results come from openEMS (§12). With a septum feed the tab shows the septum's reference openEMS results (§15.5).

![Fast simulation: controls and S11 of the W2IMU at 2320 MHz]({IMG}/s54_sim.jpg)

At the top of the tab: a short box reminding you to check the final design with openEMS and the **📖 Glossary: what the terms on this page mean** (S11, modes, taper, spillover, phase centre, HPBW and the others), with figures next to the entries, and at the end the terms of the **septum feed** and of the **mesh dish** (ribs, gores, template…). The same glossary is chapter 21 of this manual.

### 8.1 Controls

**Analysis band ± %**, **Frequency points**, **Modes (accuracy)**: more modes = more accurate and slower.

### 8.2 S11 and modes

The chart shows the **S11** over the band with the design frequency. Below: S11 at the frequency (in the example −29.1 dB), the power balance (must be 1.000) and the **mode content at the aperture** (W2IMU: TM11 0.263 relative to TE11, phase −19°). The fast S11 does not include the probe: the true one, seen from the connector, comes from openEMS.

### 8.3 Pattern and efficiency

![Feed pattern in the E and H planes, polar and Cartesian, with the dish rim]({IMG}/s55_sim_pattern.jpg)

The **pattern** in the E (φ = 0°) and H (φ = 90°) planes, polar and Cartesian, with the dish rim and the −10 dB angle. Then the **dish efficiency vs f/D** broken down (total, spillover, illumination, phase, cross-pol) with your dish marked, and the values:

| Value | Example W2IMU 2320 MHz, 120 cm f/D 0.6 |
|---|---|
| **η on your dish** | 67.5 % |
| **Edge taper** | 12.4 dB |
| **Feed's optimum f/D** | 0.65 |
| **Phase centre** | +6.46 mm (in front of the aperture) |
| **Dish HPBW** | 7.1° (E 7.16° / H 7.05°) |
| **First side lobe** | −20.3 dB |
| **Theoretical gain** | 27.6 dBi (real ≈ 26.7 dBi, 13 points less) |

The **G/T (prime focus, W1GHZ 2014 model)** box computes the G/T with receiver NF and zenith attenuation.

![Efficiency vs f/D and values of the feed on the dish]({IMG}/s56_sim_eff.jpg)

## 9. 🌐 3D pattern and 🧊 3D model

**🌐 3D pattern** shows the feed pattern in 3D (after the fast simulation), with adjustable **Dynamic range (dB)**.

![3D pattern of the W2IMU at 2320 MHz]({IMG}/s57_lobe3d.jpg)

**🧊 3D model** shows the solid of the feed in the chosen material, with the **Quarter cut (see the inside)** box. The model is the same as the STEP and STL, with the connector holes. In all 3D views: the **wheel** scrolls the page, **🔍+ / 🔍−** in the chart toolbar zoom in and out, **drag** rotates, **🏠** goes back to the whole part.

![3D model of the KB2SA at 1296 MHz, quarter cut]({IMG}/s12_model3d.jpg)

![3D model of the W2IMU at 2320 MHz]({IMG}/s58_model3d_w2imu.jpg)

## 10. Coaxial input

The feed is fed by a **coaxial probe**: an **N or SMA** connector screwed on the wall of the input guide, with the pin (or a rod soldered to the pin) entering the guide. The back of the guide is closed by a flat plate (backshort). cm-FeedLab computes where to drill the holes and puts them in the 3D model, in the STEP/STL and in the PDF drawing. For the connector cm-FeedLab only deals with holes and mounting: it does not design plates or adapters.

![Coaxial input: connector, probes, flange, probe position and holes]({IMG}/s13_coax.jpg)

### 10.1 Connector, probes, flange

| Field | Choices |
|---|---|
| **Connector** | **N** (recommended on 23 and 13 cm, power) · **SMA** (small, on 9 and 6 cm or for RX) |
| **Probes** | **1 probe** (linear polarisation) · **2 probes at 90°** (dual linear, or circular with a 90° hybrid) |
| **Connector flange** | **25.4 mm** (Telegärtner J01021A0202 / J01021C0103, Amphenol 172117) · **17.5 mm** (Coax-Connectors 25-371-2-B3, G-Wave N-KFD0901) · **Other: I enter the dimensions of my connector** |

4-hole N flanges are not all the same: the two proposed are the most common commercial ones, with dimensions taken from the makers' drawings. Before drilling, check the datasheet of the connector you buy.

### 10.2 Probe position

The table gives, for the chosen feed (example: KB2SA at 1296 MHz):

| Item | Example |
|---|---|
| Inner Ø of the input guide | 200.1 mm |
| λ in air / λg in the guide | 231.3 / 314.5 mm |
| Probe 1: from the inner back (backshort) | 78.6 mm (λg/4) |
| Probe 1: from the outer base of the feed | 81.6 mm, 0° |
| Probe length (from the inner wall) | 53.2 mm (≈ 0.23 λ, to be trimmed) |
| Probe Ø | 4.0 mm |
| Minimum input guide (back → horn) | 235.9 mm |
| Back plate thickness | 3.0 mm |

With two probes the second one is at 3λg/4 from the back, rotated by 90°. If the guide is wide enough to let the TM01 mode propagate too, cm-FeedLab says so in yellow: the probe must stay well centred.

### 10.3 Holes for the connector

![Holes for the N connector and mounting steps]({IMG}/s14_coax_holes.jpg)

**Fixing holes on the feed**: **threaded in the wall** or **through holes with screw and nut** (the nuts sit inside the guide and do not matter at these frequencies). The table gives the **centre hole** (lets the PTFE through, Ø 7.0 mm for the N), the **flange** (25.4 × 25.4 mm), the **spacing of the 4 holes** (18.25 mm), the **flange holes** (Ø 3.30 mm: M3 clearance), the **tap drill** (M3: Ø 2.50 mm), the **through holes** (Ø 3.4 mm), the **screw length** (M3 × 5), the **centre pin** and the **maximum frequency** of the connector.

**How to mount it**, step by step:

1. Mark on the tube the probe position (from the base) and the line of the connector; for two probes the second is at 90° around the tube.
2. Drill the centre at the PTFE diameter, then lay the connector on it and mark the 4 fixing holes.
3. Drill and tap the 4 holes (or through holes, with the nuts inside).
4. Solder to the pin a brass or copper rod of the given diameter and cut it a little longer than computed: it is shortened in small steps while measuring S11.
5. Close the back with the plate (backshort): it must make good contact all around.

Below are the **recommended connectors** with links to the datasheets.

### 10.4 Your connector («Other»)

With **Other: I enter the dimensions of my connector** the fields of your connector appear with a **dimensioned drawing** explaining the letters:

| Field | What it is |
|---|---|
| **Load the datasheet** | PDF or image of the mechanical drawing: cm-FeedLab reads the text (with OCR too, offline) and proposes the values, **to be checked** |
| **A · Flange side** | side of the square flange |
| **B · Hole spacing** | distance between hole centres |
| **C · Flange hole Ø** | to choose the screw |
| **D · Centre hole Ø (PTFE)** | the hole to drill in the tube |
| **E · Pin Ø** | to choose the probe rod |
| **F · Screw** | M2, M2.5, M3, M4… |
| **Tap drill Ø** | proposed from the screw, can be changed |

![«Other» connector: fields A–F and dimensioned drawing of the N connector]({IMG}/s19_coax_custom.jpg)

### 10.5 How the flange sits on the tube

The flange is flat, the tube is round: a gap remains at the corners (in the example 0.79 mm on a Ø 205 mm tube). Three ways:

| Choice | What cm-FeedLab does |
|---|---|
| **by hand (file or shim)** | tells how big the gap is; file a small seat, or put a shaped shim or some solder under the flange, so the connector does not bend when tightening the screws |
| **saddle adapter** | draws a small plate, flat on top and curved underneath like the tube, with the holes: STEP and STL to print or mill |
| **flat spot on the feed** | makes a small flat area on the tube (in the 3D and in the drawing) and warns if the wall gets too thin |

![Saddle adapter: curved plate with the connector holes]({IMG}/s18_coax_saddle.jpg)

### 10.6 The mounted connector (3D)

The 3D shows the input guide cut open, the back plate, the flange, the connector body, the PTFE in the centre hole, the pin, the probe and the screws (with the nuts, if the holes go through). **Exploded view** separates the parts. Rotate with the mouse. Under the 3D the **🔩 Screws** line tells how many screws are needed, of which kind and length (for example 4 ISO 4762 M3 × 5 mm socket head cap screws, stainless A2); the same line is on the PDF drawing.

![The N connector mounted on the feed, exploded view]({IMG}/s16_coax_3d.jpg)

### 10.7 Feed struts and probe isolation

The feed struts shadow the dish and reflect some ground noise; with two probes, the load (or the TX line) of the other port enters reception attenuated by the isolation. cm-FeedLab includes them in the G/T of the Laboratory, of the openEMS analysis and of the project file.

| Field | Example (190 cm on 23 cm) |
|---|---|
| **Struts (no.)** | 4 |
| **Strut width (mm)** | 20 |
| **Material** | metal or fibreglass |
| **Isolation between the probes (dB)** | 25 (with 2 probes) |
| → Strut shadow on the dish | 2.68 % |
| → Gain lost to the shadow | −0.24 dB |
| → Ground noise reflected by the struts | +2.3 K |

Fibreglass struts give much less shadow and noise (KB2SA: about 3 K less on 1.9 m at 23 cm).

### 10.8 Cable between the probe and the preamplifier

The table shows how much noise and how much G/T every loss between the probe and the LNA costs (0.05–0.5 dB). In the example **every 0.1 dB costs 0.29 dB of G/T**. Put the LNA directly on the feed connector, with the best coaxial relay you have and no adapters or cables in between.

![Feed struts, probe isolation and cable to the LNA]({IMG}/s17_coax_struts.jpg)

## 11. 📄 Drawing & STEP

![Drawing & STEP: material, title, tolerance, file name and buttons]({IMG}/s21_drawing.jpg)

| Field / button | What it does |
|---|---|
| **Material** | title block text (material and inner finish) |
| **Title** | drawing title |
| **General fabrication tolerance ±** | recommended for the frequency (±0.1 mm on 23 cm) |
| **File name** | name of the files created |
| **📄 Create PDF** | dimensioned drawing in A4 landscape: axial section with dimensions, table of dimensions in mm and λ, design notes and title block; second sheet with the **connector holes** |
| **🧊 Create STEP** | 3D model for CAD/CAM, with the holes |
| **🖨️ Create STL** | for 3D printing |
| **🧾 JSON parameters** | all dimensions in a text file |

![The PDF drawing of the KB2SA, first sheet]({IMG}/s22_drawing_pdf1.jpg)

![The PDF drawing, sheet with the connector holes]({IMG}/s22_drawing_pdf2.jpg)

## 12. 🖥️ Full-wave openEMS

cm-FeedLab works without openEMS too: the other tabs use the fast simulator. At the top of the tab the **🔬 openEMS is optional, but recommended** box explains why the final feed should be checked with a full-wave simulator (the same text in cm-FeedLab and mm-FeedLab). **openEMS** (FDTD, free) is used for a reference analysis and for choke feeds. A simulation takes from minutes to many hours: you start it and it runs in the background, even if you close cm-FeedLab.

| Sub-tab | What it does |
|---|---|
| **① openEMS installation** | guided installation and check |
| **② New analysis** | feed simulation: single, mesh convergence, parameter sweep |
| **③ Simulations** | running and finished simulations |
| **④ Results** | analysis of the results and G/T vs elevation from a CST far field |
| **⑤ Space mapping** | openEMS corrects the fast model (smooth feeds) |
| **⑥ Feed+Dish simulation** | openEMS scripts and CST macro of feed and dish together, 3D at the working elevation |
| **⑦ STEP model (CST)** | the STEP of feed and dish made in CST or in a CAD, simulated as it is |

### 12.1 ① openEMS installation

![Guided installation of openEMS]({IMG}/s23_openems.jpg)

On **Windows** the guided installation downloads the latest official version from GitHub (about 100 MB), extracts it in a user folder (no administrator rights), sets `OPENEMS_INSTALL_PATH`, installs the Python bindings in cm-FeedLab's Python and runs a test simulation. Source: **Download from GitHub**, **Zip already downloaded** or **Already installed in a folder**. **🔎 Show the latest available version** and **⬇️ Install openEMS** do the rest. On **Linux/macOS** install openEMS from the package manager or build it, then give the folder.

**Python bindings by themselves.** If openEMS is installed but its Python bindings are not linked to cm-FeedLab's Python (for example after updating cm-FeedLab), the first time you open the tab cm-FeedLab puts them back by itself: «Connecting openEMS to cm-FeedLab (Python bindings, once after every update)…» shows for a few seconds. It does this once per session; if it fails, the warning and the button to install them by hand stay.

### 12.2 ② New analysis

![New analysis: kind, band, mesh]({IMG}/s24_openems_new.jpg)

At the top, the feed that will be simulated (type, frequency, aperture Ø, length). If a simulation is already running, the line **⏳ openEMS is working** (feed, progress, time left) with **⏹️ Stop the simulation** comes first (§12.3).

| Field | Meaning |
|---|---|
| **Kind of analysis** | **Single simulation** · **Mesh convergence** (same geometry at several densities) · **Parameter sweep** (one dimension varied: for chokes setback, depth, width, horn Ø) |
| **Band ± %** | 2–25 %, default 10 % |
| **Pattern frequencies** | 1, 3, 5 or 7 |
| **End of simulation (energy −dB)** | 30–60 dB: higher = more accurate and longer |
| **CPU threads (0 = all)** | how many cores to use |
| **Cells per λ** | mesh density in the feed, never below 100 (default 150) |
| **Full sphere at f0** | true directivity and radiated power |
| **Save the E field (ParaView)** | to look at the field with ParaView |
| **Air around the feed (λ)** | default 0.5 λ |
| **Label** | goes into the simulation name |
| **Cells per λ in air** | outside the feed the mesh grows gradually (default 20) |
| **Mesh grading** | maximum ratio between neighbouring cells (1.2–1.5) |
| **Symmetry** | **whole model**: the coaxial probe is not symmetric |
| **Feed + dish in the same model** | see §12.6 |

The **Coaxial input** line sums up the model: connector, probe Ø and length, distance from the back, **50 Ω lumped port** between wall and probe. The **S11 is the one seen from the connector**.

![Estimate of cells, RAM and duration, start or script only]({IMG}/s25_openems_new2.jpg)

The table estimates **cells (M)**, **RAM** and **duration** (in the example KB2SA on 23 cm, 150 cells/λ: 64 M cells, 5.9 GB, about 11 hours on a typical desktop PC; the estimate calibrates itself on the simulations already run). **▶️ Run in the background** starts the simulation; **📦 Script only (for another PC)** downloads the script to run elsewhere.

### 12.3 ③ Simulations

List of the simulations with status (queued, running, completed, error, stopped), progress and last lines of the log. For each: **⏹️ Stop** (in plain sight on the line of the running simulation), and in the **⋯** menu **📂 Open folder**, **🗑️ Delete**, **📊 See the results**. **🔄 Refresh status** reads everything again.

![③ Simulations with openEMS running: band locked in the sidebar and confirmation before stopping]({IMG}/s96_oems_stop.jpg)

**Stopping a simulation.** At the top of ② and ③, while openEMS is running, there is the line **⏳ openEMS is working** with feed, percentage and time left, and the red **⏹️ Stop the simulation** button. Every Stop asks for confirmation (**Stop openEMS?** for the button at the top, **Stop this simulation?** for the one on a line): the results of the running simulation are lost. **⏹️ Yes, stop** interrupts it, **↩️ No, keep it running** lets it go on. A stopped simulation stays in the list with the status *stopped*: you can delete it or start it again from ②.

**The band is locked while openEMS is running.** The simulation uses the geometry and the frequency of the open project: changing them halfway would make the results impossible to read. So, while a simulation is running, in the sidebar the **Band** menu, **Other frequency** and **🧭 Start again from the guided procedure** are greyed out and the warning **⏳ Simulation running: wait for it to finish or stop it** appears below, with the same **⏹️ Stop the simulation**. The warning refreshes by itself every few seconds: when openEMS ends, or when you stop it, the band unlocks with nothing to do. The other tabs work as usual.

### 12.4 ④ Results

- **📥 CST far field of the whole antenna: antenna T and G/T against elevation.** For those who simulate dish + feed in CST, like Bill KB2SA: export the far field (Farfield > Export, ASCII, θ and φ in 1° steps) and load it here. Choose **Frequency (MHz)**, **LNA NF**, **Line loss** and **Sky and ground**: **ANTC (KB2SA)** (tables of the ANTC code) or **cm-FeedLab atmosphere**. cm-FeedLab does the ANTC computation and plots **G/T and antenna T from 0° to 90°**. The far field produced by cm-FeedLab's openEMS scripts works too, as it uses the same format.
- **…or load a results.json** produced on another PC or by a script.
- For completed simulations: efficiency on the dish, directivity, gain, G/T, phase centre, HPBW, first side lobe, **S11** (and **S21**, the isolation between the probes, with two probes), co- and cross-polar patterns, efficiency vs f/D, downloadable report.

![④ Results: loading the far field of the whole antenna]({IMG}/s26_results_antc.jpg)

![G/T and antenna T from 0° to 90° for the KB2SA 1.9 m dish (openEMS far field): antenna T 54.2 / 20.5 / 10.5 K at 10° / 30° / 90°]({IMG}/s27_results_antc2.jpg)

### 12.5 ⑤ Space mapping

The **fast model** explores, **openEMS** checks a few candidates and the differences **correct** the fast model, which is optimised again, until the full-wave result stops improving. Every iteration is a background simulation. Available for smooth feeds (W2IMU).

### 12.6 ⑥ Feed+Dish simulation

This is **Bill KB2SA's method**: feed and dish in the same full-wave model, because the interaction between feed and dish changes gain, isolation, axial ratio and pattern. Antenna temperature and G/T versus elevation are computed with the **ANTC** code by Martin Macaš and Rastislav Galuščák (2009).

![⑥ Scripts for full-wave simulators with feed + dish]({IMG}/s29_feeddish.jpg)

| Field | Meaning |
|---|---|
| **Band ± %**, **Cells per λ**, **Pattern frequencies** | as in ② |
| **Feed + dish in the same model** | on: the dish goes into the model |
| **Feed position: focus from the aperture (mm)** | where the focus falls relative to the feed aperture (negative = inside the feed; KB2SA: −65 mm) |
| **Struts** | taken from Coaxial input (e.g. 4 × Ø 20 mm, metal) |
| **Both probes (2 simulations)** | with 2 probes, one simulation per port: S11, S21 and circular polarisation |

The dish is modelled **solid and perfectly conducting**: the mesh is not in the model; the power leaking through it (Otoshi) is added after the analysis. The feed keeps its full resolution; in the air and on the dish «Cells per λ in air» applies.

**🧊 3D model: dish + feed, at the working elevation.** The model that goes into the simulation: feed with back plate and probes, dish, struts and focus (red dot), on the mast at the chosen elevation, with ground and horizon. In yellow the main beam; around the rim the **spillover**, red where it looks at the warm ground (290 K) and light blue where it looks at the cold sky. The **Elevation °** slider changes the **working elevation** of the whole project (the same as in the Laboratory and in Results, saved in the project). Next to it: **antenna T**, **Tsys**, **G/T** and **Gain** of the fast model and the G/T curve with the point at the chosen elevation.

![190 cm dish and KB2SA feed at 30° elevation: antenna T 36.8 K, Tsys 63.5 K, G/T 6.82 dB/K]({IMG}/s30_feeddish_3d.jpg)

Under the 3D cm-FeedLab estimates the simulation (cells, RAM, duration: with the dish it is many hours and many GB, to be run on a powerful PC or overnight) and prepares:

- **⬇️ openEMS script at the chosen elevation (.zip)**: Python script with the model, the far field of the whole antenna, **antenna T and G/T at that elevation with the ANTC method** (tilted far field, sky and ground from the ANTC table, NF 0.3 dB, line loss 0.1 dB) and the **curve from 0° to 90°** (`gt_vs_elevation.csv`), plus the far field in CST format for ANTC; options `--elev N` and `--antc` to change elevation or redo only the computation.
- **⬇️ CST macro at the chosen elevation (.zip)**: VBA macro (.bas) that builds feed, probes, struts and dish in CST Studio Suite (old and new versions), with ports and far-field monitors, plus the `antc_feedlab.py` script to run ANTC on the far field exported from CST.

Every zip contains the instructions (README).

![Simulation estimate and the openEMS and CST script buttons]({IMG}/s31_feeddish_scripts.jpg)

**A real example.** KB2SA feed with two N probes and a 1.9 m prime focus dish, f/D 0.35, focus 65 mm inside the feed, 4 struts Ø 20 mm, simulated with openEMS at 100 cells/λ in the feed: gain 25.8 dBi, efficiency 57 %, S11 −14.5 dB, isolation 17.8 dB, HPBW 8.7° (E) and 7.6° (H). With the far field of this simulation the original ANTC code (Matlab) and cm-FeedLab give the same G/T within 0.02 dB: 10.2 dB/K at the zenith, 9.2 dB/K at 30°, 6.8 dB/K at 10°. The files are in the `examples/kb2sa_1900` folder of the repository.

### 12.7 ⑦ STEP model (CST)

If you already have the complete 3D model of the antenna (made in CST or in a CAD), cm-FeedLab simulates it **as it is**, without redrawing it. Load the **STEP file** (AP203/AP214/AP242, in millimetres): feed, probes with their coax, septum, choke, prime focus dish and rim. Every solid becomes a **perfect conductor** in openEMS without changing shape; solids named «Air» stay empty; every coax (pin inside a tube, flush with the outer end) becomes a **50 Ω port**. There is one simulation per port, as in CST.

Fields: **Frequency (MHz)**, **Cells per λ in the feed** (100 for results, 30 for a quick test), **Cells per λ in air** (16; 24 for the convergence check), **Band from / to (MHz)** (to compare with CST use the same band, Bill KB2SA: 1200–1400 MHz) and **End of simulation** (−35 dB for results). After reading (about a minute) cm-FeedLab gives diameter, f/D and focus position of the dish it found and how many ports it saw, then offers **📦 openEMS files (one folder per port)** and **▶️ Run here in the background**. When the simulations are over, ④ Results opens by itself on all ports. Example in the repository: `examples/kb2sa_step_1900` (Bill KB2SA's KB2SA 1.9 m).

![⑦ STEP model (CST)]({IMG}/s61_step_cst.jpg)

## 13. 📦 Project outputs

![Project outputs: documents to create]({IMG}/s33_output.jpg)

### 13.1 The documents

Choose which documents to create (**✅ Select all** for the complete package), press **⚙️ Generate** and download the files one by one or all together in a ZIP.

| Document | Content |
|---|---|
| **📄 Complete project report (PDF)** | cover with the results, simulations, dish, drawing, openEMS, data table |
| **📈 Fast simulations of the feed (PDF)** | gain, G/T, efficiencies, taper, S11, phase centre, E/H pattern |
| **🖥️ openEMS simulations of the feed (PDF)** | the results of the completed simulations of this feed |
| **📡 Dish: data and efficiency (PDF)** | dish data, illumination and efficiency breakdown |
| **🧪 Scripts for simulators: openEMS + CST macro** | as in ⑥ (§12.6) |
| **📐 Feed drawing (PDF)** | the dimensioned drawing with the connector holes |
| **🧊 3D model of the feed (STEP + STL)** | as in Drawing & STEP |
| **📋 Table of all dimensions and data (PDF + CSV)** | everything in a table |
| **💾 Project file (.json)** | the project, to open again in cm-FeedLab or to share |

**File name** names all the files. **💾 Also save in the output folder** (on) copies them to the folder shown below, with **📂 Open the folder**.

![Documents created, ready to download]({IMG}/s34_output_gen.jpg)

### 13.2 What does it cost to make? Price estimate

cm-FeedLab estimates the price **from the feed dimensions**: commercial tube cut and faced on a lathe, laser-cut sheet (back plate, rings, developed cone), rolled sheet where a commercial tube is not enough, joints (TIG for aluminium, brazing for copper and brass) and connector holes. The table gives the price part by part in **Asia**, **Europe** and **USA**, for **1 feed** and **10 feeds** (each), the **total** and the **DIY** line (tube and sheets already cut, you roll and rivet or solder).

It is only an **estimate** (about ±40 %), VAT and shipping excluded: the real price comes from the workshop when you upload the package. Rolling and welding of wide cylinders and of the cone: few sites price them at once, often a request or a local workshop is needed. Instead of welding, rivets or screws are fine, as long as the electrical contact is continuous along the whole joint.

![Price estimate of the KB2SA on 23 cm: tube, back plate, choke, joints, total and DIY]({IMG}/s35_price.jpg)

### 13.3 Package for the quote and online workshops

**📦 Prepare the package (STEP + DXF + CSV)** creates the STEP of the feed, the **DXF of the sheets** to laser-cut (back plate, choke bottoms, developed cone, with part number and thickness) and the **parts list** in CSV. cm-FeedLab sends no file: you upload it to a workshop's site.

**🌍 Online workshops** lists the services that accept these files, grouped in **laser cutting and sheet bending**, **CNC turning and milling** and **3D printing**, for Asia, Europe and USA, with the link.

![Online workshops for sheet metal, CNC and 3D printing]({IMG}/s36_shops.jpg)

### 13.4 Opening and comparing projects

- **📂 Open a project file**: load a cm-FeedLab `.json` and press **📂 Open project**; all tabs come back as when you saved it (dish, feed, dimensions, connector, struts, elevation, measurements).
- **📁 Open from my feeds**: the projects saved in the output folder, the most recent at the top.
- **🌐 Projects from the public repository**: ready projects (project file, PDF drawing, STEP) in the `projects` folder of the GitHub repository.
- **📊 Compare projects**: load two or more project files (with different f/D, frequencies or dishes too) and compare them; cm-FeedLab uses the results saved in the files, without computing again.

![Open a project, my feeds, public projects and comparison]({IMG}/s37_projects.jpg)

## 14. 🧪 Measurements vs simulation

Load the measurements made on the feed and on the station: cm-FeedLab overlays them on the simulation of the same feed on the same dish. Measurements are saved in the project file. Every sub-tab has **📘 How to make the measurement**.

### 14.1 ① S11 / VSWR

Load the S11 measurement (**Touchstone .s1p/.s2p** or **CSV** frequency, dB): cm-FeedLab overlays it on the simulation and says whether the agreement is good, fair or poor. Shorten the probe in small steps until the S11 minimum falls on the working frequency.

![① S11 / VSWR]({IMG}/s38_measure.jpg)

### 14.2 ② Radiation pattern

cm-FeedLab gives the **minimum source–feed distance** (2D²/λ and in any case more than 10 λ: about 2.3 m on 23 cm). Paste the measured table (angle; E level; H level, in dB) or load a .csv/.txt file. Options: **Levels in linear power** (mW, µW) and **Correct the rotator zero** (centres the −3 dB points).

![② Radiation pattern]({IMG}/s39_measure_pattern.jpg)

### 14.3 ③ Sun and cold sky

Tune the station for the **maximum sun/cold sky ratio**, not for the maximum sun: maximum sun is maximum gain (TX), maximum ratio is maximum G/T (RX). The two points are not the same (KB2SA).

**🎯 Tuning feed and choke with the sun and the cold sky**:

1. Mount the feed with cm-FeedLab's dimensions and the computed feed position (with choke feeds the focus often falls inside the feed).
2. Choose a cold sky far from the Milky Way, above 40° elevation, and the sun above 40°.
3. Read the noise on the cold sky, then on the sun: write down the difference in dB.
4. Move the **feed** back and forth in **10 mm steps** and repeat: keep the position with the highest difference.
5. With a choke feed, move the **choke setback in 5 mm steps** and repeat.
6. Repeat steps 3–5 two or three times: the adjustments interact.

The receiver: AGC, noise reduction and noise blanker **off**, narrow bandwidth, **linear** receiver (lower the RF gain until the sun does not saturate it). The sun changes from day to day: compare adjustments a few minutes apart.

**Station at the time of the measurement**: elevation of the cold sky and of the sun, preamplifier NF, loss between feed and preamplifier, ground temperature, zenith attenuation, dish RMS. **Measurements**: **Y ground / cold sky** and **Y sun / cold sky** in dB. **Solar flux**: at your frequency (SFU) or interpolated from the **RSTN 1415, 2695 and 4995 MHz** data. With the simulated pattern (openEMS) cm-FeedLab compares the measured ratio with the expected one.

![③ Sun and cold sky: the tuning guide]({IMG}/s40_measure_sun.jpg)

![Station, Y measurements and solar flux]({IMG}/s41_measure_sun2.jpg)

### 14.4 ④ Pattern from CST / HFSS / GRASP

Load the feed pattern exported from another simulator (**CST .txt**, **HFSS .csv/.ffd**, **GRASP .cut**): cm-FeedLab compares it with its own simulation and computes the efficiency on your dish with the same formulas. **Feed polarised along y** swaps the E and H planes. For the far field of the **whole antenna** (feed + dish) use openEMS ④ Results instead (§12.4).

![④ Pattern from CST / HFSS / GRASP]({IMG}/s42_measure_cst.jpg)

## 15. 🌀 Septum feed

The **septum feed** gives **circular polarisation without a hybrid**: a **stepped septum** (a cut metal sheet) splits the guide into two halves, each with its own probe and **N or SMA** connector. One port receives **RHCP**, the other **LHCP**: with the dish, one to transmit and one to receive the EME echo (which comes back with the opposite sense). cm-FeedLab offers four of them, on **23, 13 and 9 cm** (not on 6 and 3 cm):

| Feed | Guide | Suitable f/D | Notes |
|---|---|---|---|
| **OK1DFC square septum** | square, side 0.63 λ | 0.35–0.40 | dimensions from OK1DFC's calculation sheet (1296 MHz) scaled with λ; the most built in EME |
| **OM6AA circular septum** | round, Ø 0.8 λ | 0.35–0.40 (with choke 0.38–0.50) | OM6AA did not publish the steps: OK1DFC proportions taken into a round guide and optimised with openEMS; optional **choke** for shallower dishes |
| **Square septum with round choke, W1GHZ** | square with choke | 0.33–0.43 | round choke flush with the mouth (W1GHZ) |
| **N2UO dual-mode circular septum** | round, Ø 0.8 λ, then a cone to the horn Ø 1.32 λ | 0.50–0.60 | dimensions by Marc Franco N2UO at 1296 MHz (guide Ø 184, 5-step septum, horn Ø 304.8) scaled with λ; optimised for f/D 0.55; the package also has the flat patterns of the cone and of the aperture tube (DXF) |

### 15.1 How to choose it

The septum appears **only on 23, 13 and 9 cm**, in two places:

- in the **ranking of the 🧭 Guided procedure** (§5.8), with the normal feeds: with **Circular** polarisation it is often at the top, because no hybrid is needed;
- in the **Feed type** list of **📐 Feed design**, at the bottom, with the 🌀 icon.

![Ranking at 1296 MHz, 190 cm mesh dish f/D 0.35, circular polarisation: the three septum feeds at the top]({IMG}/s63_ranking_septum.jpg)

Once a septum is chosen, cm-FeedLab opens the **🌀 Septum feed** tab. The tabs of the rotationally symmetric feeds (📐 Feed design, 🎛️ Laboratory, 🧊 3D model, Coaxial input, 📄 Drawing & STEP) **stay locked** and show two buttons: **🌀 Go to Septum feed** and **🧭 Start again from the guided procedure** (to go back to a normal feed). **📈 Simulation & S11** and **🌐 3D pattern** show the septum's reference openEMS results instead. The frequency stays locked as for the other feeds (§1.6).

![With a septum chosen the tabs of the normal feeds stay locked]({IMG}/s72_septum_blocked.jpg)

### 15.2 Feed data

![The 🌀 Septum feed tab: type, frequency, connector, sheets, flange, holes]({IMG}/s64_septum.jpg)

- **Septum feed**: OK1DFC, OM6AA, W1GHZ or N2UO (you can change it here; the project follows the choice).
- **Frequency**: the one in the sidebar, locked for the project.
- **Connector**: **N** or **SMA** (proposed according to the band).
- **Septum sheet (mm)**: proposed according to λ; **Waveguide wall (mm)**: 2.5 mm by default, as for the other feeds.
- **OM6AA choke (f/D 0.5)**: OM6AA only, a 0.61 λ × 0.47 λ ring, 0.15 λ behind the mouth, for shallower dishes.
- **Connector flange**: square 4-hole flanges change between makers (for example 25.4 mm with holes at 18.25 mm); check the datasheet of your connector. With **Other** the dimensions entered in the Coaxial input tab are used (§10.4).
- **Fixing holes**: **threaded in the wall** or **through holes with nut** inside (better with thin walls, below 2.5 mm with M3).
- **How the flange sits on the tube** (OM6AA only, round guide): **direct**, **saddle adapter** in aluminium (STEP and STL in the package) or **flat spot**. With the square guide the flange sits on the flat wall.
- **Probes (tuning)**: probe length and distance from the back, already optimised with openEMS. Trim the probe for minimum S11.

Under the data, a box explains **how cm-FeedLab handles the septum**: the fast simulations only apply to rotationally symmetric feeds, so the septum is not computed on the fly; the proposed dimensions are already checked with openEMS at 100 cells/λ. If you change probes, sheet, wall or choke a warning appears: the reference results no longer apply and you should simulate your feed with openEMS (§15.6). A green or yellow box tells whether the **dish f/D** is within the feed's range.

![The simple 3D and the table: guide, septum, steps, probes, guide cut-off, screws]({IMG}/s65_septum2.jpg)

The table next to the 3D sums up frequency, guide (inner side or Ø, wall), length, septum sheet, probes (Ø, length, distance from the back), guide cut-off frequency, the dimensions of every step and the **Screws** (for example 8 ISO 4762 M3 × 5 mm socket head cap screws, stainless A2).

![The N2UO septum feed at 1296 MHz: round guide Ø 184 mm, 5-step septum and dual-mode horn, for f/D 0.50–0.60]({IMG}/s97_septum_n2uo.jpg)

### 15.3 The complete feed in 3D

The 3D shows the feed **as it is built**: guide and back plate, septum, probes soldered to the centre pin, the two connectors with flange, body and PTFE, the screws (and nuts), the choke and, for the OM6AA, the saddle adapter. **Quarter cut** opens the guide to show the septum; **Exploded view of the connectors** moves connectors and screws apart. Below: the **🔩 Screws** line and, for the round guide, the dimensions of the saddle (thickness at the centre and at the edges) or of the flat spot.

![The complete OK1DFC feed with the quarter cut]({IMG}/s66_septum_3d.jpg)

![OM6AA in round guide with the saddle adapter (blue) and the exploded view]({IMG}/s74_om6aa_3d.jpg)

### 15.4 Septum to cut and files

The drawing of the **septum to cut** is dimensioned step by step (length × height), from the back towards the mouth. The buttons:

- **✂️ Septum DXF (1:1)**: for laser or plasma cutting, or to print and cut by hand;
- **📐 Waveguide flat pattern DXF**: the guide sheet with the connector holes and the bends (square guide) or the template to wrap around the tube (round guide);
- **📄 PDF drawing**: A3 with the dimensioned septum, the section, the front view, the connector holes and the flat pattern;
- **🧊 Prepare STEP, STL and the whole package** → **⬇️ Complete package** (DXF, PDF, STEP, STL; for the OM6AA the saddle too).

![Septum to cut and file buttons]({IMG}/s68_septum_cut.jpg)

### 15.5 Reference results (openEMS)

These are the openEMS results at **100 cells/λ** of the feed as cm-FeedLab designs it (port 1; port 2 gives the other polarisation with the same numbers). The dimensions scale with λ, so they also hold on 13 and 9 cm. You read **S11 at f0**, **isolation** between the ports, **axial ratio**, **port 1 polarisation** and **efficiency on your dish**, then the charts of S11 and coupling S21, of the on-axis axial ratio and the **radiation pattern** in circular polarisation (co- and cross-polar at φ 0°, 45°, 90°). For the OK1DFC: S11 −24 dB, isolation 29.5 dB, axial ratio 2.1 dB, η 72 % on an f/D 0.35 dish.

![OK1DFC reference results at 1296 MHz]({IMG}/s69_septum_ref.jpg)

### 15.6 openEMS simulation

If you change dimensions, simulate your feed. The model is a full 3D one (the septum has no symmetry) with **two 50 Ω coaxial ports**: in each run one port is fed and the other one ends on 50 Ω; two runs give RHCP and LHCP, the isolation and the axial ratio. cm-FeedLab rule: **100 cells per λ in the feed**. With **Feed + dish in one model** the simulation also gives the pattern of the whole antenna (many hours).

The blue box gives the **estimate for this PC**, computed from the processor cores and the RAM (for example with 4 threads and 16 GB: about 2 h per port, 4 and a half hours for the two ports). The buttons:

- **📦 openEMS files (2 ports)**: scripts for port 1 and port 2, `run_both.py` and instructions, to run on any PC with openEMS;
- **▶️ Run here in the background (2 ports)**: if openEMS is installed (§12.1); the runs are followed in 🖥️ Full-wave openEMS → ③ Simulations;
- **📦 CST macro**: VBA macro for CST Studio Suite (old and new versions), same model with two 50 Ω discrete ports.

In **openEMS results** you load the `results.json` of the two ports (made here, on another PC or with the GitHub workflow): cm-FeedLab shows the same quantities as the reference results for your feed. The runs started here also appear in 🖥️ Full-wave openEMS, with G/T against elevation and the far field for CST when the dish is in the model.

![openEMS simulation of the septum: time estimate and files]({IMG}/s71_septum_oems.jpg)

> **Sources.** OK1DFC, septum calculation sheet (23 cm) and feed page; R. Galuščák OM6AA and P. Hazdra, *Prime-focus circular waveguide feed with septum polarization transformer*; P. Wade W1GHZ, *Septum Polarizers and Feeds*; M. Franco N2UO, *Computer Optimized Dual Mode Circularly Polarized Feedhorn*; checks with feed and reflector in one model as asked by Bill KB2SA.

## 16. 🕸️ Build the dish

This tab helps you **build your own prime-focus mesh dish**: radial **ribs** like sun rays clamped on a **hub**, **mesh** fixed on the ribs, **rings**, back **struts** to a node on the axis and **feed legs**. The rib profile is **Y = X² / (4F)**, as in the classic spreadsheet; on top of it cm-FeedLab gives the **dimensioned drawing to draw the template**, the **error of the mesh** stretched straight between the ribs and **how many ribs you need**, the **mesh gores** and their **cutting plan**, the **hub**, the **bill of materials**, the **weights** and a **wind estimate**.

The tab can be used **without choosing a feed**. In this chapter's example: a **480 cm, f/D 0.5 dish at 1296 MHz**.

![The 🕸️ Build the dish tab: dish and ribs]({IMG}/s75_db_top.jpg)

### 16.1 The dish

- **Dish**: **the one of the project** (diameter and f/D from the guided procedure, if prime focus) or **other dimensions**: enter **Diameter (cm)** and **f/D**. With an offset dish in the project a prime-focus dish is built anyway.
- **Frequency**: the project's (locked) or, without a project, a band of your choice. It is used for the mesh error and for the allowed rib deflection.

### 16.2 Ribs

- **Automatic number**: cm-FeedLab proposes the smallest number of full ribs (a multiple of 4) with **mesh loss between the ribs ≤ 0.1 dB** at your frequency, with the feed at the focus of the mesh. Unticking it you enter the number (**Full ribs**): if it is too low a notice says how many are needed.
- **Half ribs**: a short rib between two full ones, from a ring to the rim, halving the mesh span where it is widest, with less material (OK1DFC 8 m: 18 + 36). **Half ribs start at** a percentage of the radius.
- **Correct the focal length of the ribs**: the mesh stretched straight between two ribs makes a slightly shorter paraboloid; bending the ribs with a slightly longer focal length, the mesh makes exactly the wanted F.
- **Rib**: **bent tube or profile** (bent on the template) or **shaped plate** (aluminium or plywood, cut with the DXF outline; enter the height at the hub and at the rim).
- **Table step**: 10, 5 or 1 cm.
- **Material**: aluminium (default), galvanised steel or stainless steel. **Rib section**: square, rectangular or round tube, round or flat bar, L, U or T profiles (b width, h height, t thickness). With **Suggested size** cm-FeedLab picks the smallest square tube whose tip, under its own weight and the mesh's, bends less than **λ/50 (3 mm at most)** with the dish pointing at the horizon (□ 20 × 20 × 1.5 mm in the example).

### 16.3 Hub, rings, frame and mesh

![Hub, rings, back frame and mesh]({IMG}/s76_db_hub.jpg)

- **Ø of the hub plates (cm)** and **Rib inside the hub (mm)**: the **spoked hub** clamps the ribs between two plates, two bolts per rib. **Mast hole** and **Bolt holes**.
- **Intermediate rings**: besides the rim ring (and the one where the half ribs start).
- **Feed legs**: 3 or 4. The number of ribs must be a multiple of the legs, so every leg starts from a rib (otherwise a warning).
- **Back struts** (none, one or two rows) and **Strut node behind the vertex (cm)**.
- **Mesh overlap on each side (cm)**: how much the gore extends over the rib to tie it.
- **Mesh**: **mesh pitch** and **wire Ø** (taken from the guided procedure's mesh, if any) and **material**.
- **Mesh on the market**: the kind of mesh you buy, with the widths it is sold in: **galvanised welded mesh** (Europe: 50, 60, 80, 90, 100, 120, 125, 150, 180, 200 cm), **hexagonal triple-twist mesh** (50, 80, 90, 100, 150 cm), **aluminium or fibreglass insect screen** (60, 80, 100, 120, 150, 160 cm), **hardware cloth or screen** USA (24, 36, 48, 60 inches = 61, 91, 122, 152 cm), **expanded or perforated sheet** (100 × 200 and 125 × 250 cm sheets). The cutting plan (§16.8) tries them all.
- **Other roll width (cm)**: a width of your own (for example your supplier's), tried together with the ones on the market.
- **Fixing the mesh to the ribs**, four choices (no plastic cable ties: the sun breaks them):

| Fixing | How | Pitch |
|---|---|---|
| **Screwed pressure strip** (recommended) | an aluminium flat bar as wide as the rib (at least 15 mm; 3 mm thick from 25 mm or on dishes of 3 m and more) presses the mesh along the whole rib | one screw every 15 cm |
| **Self-tapping screws with large washer** | stainless Ø 4.2 screw with a 20 mm washer | every 10 cm |
| **Self-drilling screws with washer head** | stainless Ø 4.2 self-drilling screw, no pilot hole | every 10 cm |
| **Stainless wire ties** | Ø 0.8 stainless wire around the rib | every 7.5 cm |

cm-FeedLab puts strips, screws or wire in the right quantity in the bill of materials, and the chosen fixing appears in construction detail C and in the instructions.

![Mesh, mesh on the market, other width and fixing of the mesh (3 m dish, f/D 0.4)]({IMG}/s91_db_mesh_fix.jpg)

**Pressing rings.** Mesh gores stretched straight from rib to rib leave a flat zone between the ribs: on 23 cm it stays within tolerance, but it matters on the higher bands. The **pressing rings** are hoops of solid aluminium rod bent to the circle of the dish, laid **in front of** the mesh and fixed to every rib with a U-bolt or a screw with washer: between the ribs they push the mesh onto the right profile.

- **Pressing rings in front of the mesh**: «recommended» or 0 to 4. «Recommended» is the fewest rings that halve the mesh error, usually 2 or 3; the number chosen is written under the box.
- **Ø of the rings' rod (mm)**: 0 = suggested, 6 to 12 mm depending on the gap between the ribs.

cm-FeedLab places the rings where the rms error is smallest, with the feed at the focus of the mesh, and the results give the rms and peak error **before and after** the rings. The **Pressing rings** table gives for each ring the Ø, the radius, the **distance along the rib** to mark, the depth below the rim plane, the length of rod to cut and the number of fixings. The rings are blue in the 3D view and appear in the dimensioned sketch, in the PDF drawings (front view, section, table and detail **E) Pressing ring between two ribs**) and in the bill of materials, with rods, bars, U-bolts and sleeves.

**Up to which frequency this mesh works.** From the chosen mesh and wire, cm-FeedLab tells up to which frequency the mesh is **good** (at most 1 % of the power leaks through) and **usable** (at most 3 %), with Otoshi's formula as used by KB2SA. The table gives for 23, 13, 9, 6 and 3 cm the attenuation through the mesh, the power that leaks, the shape loss (Ruze, with the rings if there are any), the **largest mesh** for that wire and the verdict ✅ / ⚠️ / ❌. As a rule a mesh dish on ribs works up to 6 cm; not on 3 cm, where a solid dish is needed.

### 16.4 Results, 3D and dimensioned sketch

At the top: **depth at the centre**, **rim angle from the focus**, **length of one rib**, **mesh area**, **largest mesh span**. The coloured box gives the **error of the mesh** stretched straight between the ribs: rms and peak path error and loss with the feed at F. The mesh makes a paraboloid with a slightly shorter focal length: with the feed's phase centre there (a few cm closer to the dish) the loss drops further. Green up to 0.1 dB, yellow up to 0.5 dB, red beyond.

![Results: 20 ribs, mesh error 6.2 mm rms, loss 0.06 dB with the feed at the focus of the mesh]({IMG}/s77_db_results.jpg)

Then the **dish in 3D** (ribs, rings, struts, hub and mast, feed legs, focus) and the **dimensioned sketch** (front view with the ribs and side section with F, depth, legs and struts).

![Dish in 3D]({IMG}/s78_db_3d.jpg)

![Dimensioned sketch: front view and section]({IMG}/s79_db_2d.jpg)

The **Loss of the mesh between the ribs** chart shows the loss versus the number of ribs (feed at F and feed at the focus of the mesh; the red dashed line is your choice), next to the **bill of materials**.

![Loss versus number of ribs and bill of materials]({IMG}/s80_db_loss.jpg)

### 16.5 Rib profile and template

The **Rib profile** table gives, for every r: depth Y, height below the rim plane, the distance **along the rib** to mark on the straight tube (from the end inside the hub) before bending it, and the slope. Every mark must end up at its depth on the template.

**Template to draw full size.** A 5 m dish does not fit on a sheet of paper: the template is drawn on a board (in the example at least 260 × 80 cm) with a **straight reference edge**.

1. Mark on the straight edge the axis and the **stations X** (every 10 cm), always measured from the axis along the edge.
2. At every station, with a square, mark the height **R** (mesh line, the front of the rib) and **D** (back of the rib, where the template is cut).
3. Drive a small nail at every point and lay a **flexible batten** against them: it gives the curve. Cut along D.
4. Bend every rib on the template, checking the marks made along the tube.

The dimensioned drawing with these instructions is the **second page of the PDF drawings**. For dishes up to **150 cm** there is also the **1:1 template on A4 sheets** (print at 100 %, check the 100 mm bar, join the sheets at the crosses).

![Template table: X, R, D, along the rib]({IMG}/s82_db_template.jpg)

![The template page of the PDF drawings]({IMG}/s90_db_pdf_template.jpg)

### 16.6 Rings, struts, gores and details

**Rings and struts**: radius, depth, position along the rib and length of every ring (also as N straight pieces), of every strut (with its angle from the axis) and of the feed legs. **Mesh gore**: N equal gores from rib to rib, with length, width at the hub and at the rim and the overlap on each side. **Stretch the mesh well** and hold it on the ribs with the chosen fixing (§16.3): the error computation takes it straight from rib to rib.

![Rings, struts and mesh gore]({IMG}/s83_db_rings.jpg)

**Construction details** (dimensions in mm): A) the **spoked hub** seen from above, with the ribs between two plates and two bolts each; A1) the section along two opposite ribs, exploded; B) the **ring under the ribs** with a small angle bracket and two bolts; C) the **mesh on top of the rib**, the two gores overlapping, held by the chosen fixing (strip, screws or wire); D) the **strut** with flattened ends and one bolt.

![Construction details: spoked hub, ring, mesh on the rib, strut]({IMG}/s84_db_details.jpg)

### 16.7 Shopping, weights and wind

**Weight of the dish** (ribs, rings, struts, legs, hub, mesh and hardware; without feed and mast), **weight of the mesh**, **net mesh and mesh to buy**, **6 m bars** and **tip deflection of a rib** (own weight + mesh, dish at the horizon, compared with λ/50). If the deflection is too much, a warning suggests a stronger section or one more row of struts. The table lists every item with quantity, notes and kg (57.8 kg in all in the example, 16.3 kg of which is mesh).

![Shopping and weights]({IMG}/s86_db_weights.jpg)

**Wind (estimate)**: pressure and force on the mesh dish at 50, 80, 100, 130 and 150 km/h, in N and kgf, with the solid dish for comparison. The mesh counts for its solid area (pitch and wire), plus ribs and struts; dish facing the wind.

> ⚠️ **The wind load is only an ESTIMATE.** The real load comes from the standards (EN 1991-1-4) or from a CFD simulation, and the support (frame, ribs, mast and foundation plinth) must be checked with a finite element analysis (FEM) or a structural calculation made by a structural engineer. The author of cm-FeedLab takes no responsibility for any damage to property or persons.

![Wind (estimate) with the warning]({IMG}/s87_db_wind.jpg)

### 16.8 Cutting plan of the mesh: the options

**Choose how to cut the mesh.** cm-FeedLab tries all the widths of the chosen **mesh on the market**, plus your **other width**, each in two ways:

- **whole gores**, side by side and **alternated**: one with the wide part up and the next one down, so the wide part sits next to the narrow one;
- **gores in two halves (sewn)**: each gore is cut in two along its centre line and the halves are laid **head to tail and mirrored**, with the slanted sides next to each other; then they are sewn overlapping by one overlap. It often wastes much less mesh, and it is needed when the gore with its overlaps is wider than the roll.

Every combination is an **Option** (1, 2, 3…), sorted from the cheapest (least m² to buy; for the same mesh, whole gores first): the ⭐ one is Option 1. For each there is the drawing of one strip of the roll with the pieces in green and below: **roll** (or **sheet**) and width, whole gores or two halves, **m² to buy**, **metres of roll** and **waste** in %. With sheets, a strip longer than the sheet is not offered. Choose the option in **Chosen option**: everything else (plan, DXF, bill of materials) follows.

![The cutting plan options: 3 m dish, f/D 0.4, welded mesh; Option 1 200 cm roll, whole gores, 12.6 m², 28 % waste]({IMG}/s92_db_cut_options.jpg)

For the chosen option: **gores to cut**, **gores per strip**, **mesh to buy** (metres × roll width) and **waste** (with half gores, how much is saved compared with whole gores). The drawing shows the gore with its dimensions (width at the hub and at the rim, overlap per side, length) and the roll with the numbered strips and the cuts. Below, **How to cut it**, step by step: lay out the roll and mark a straight cut every strip length; on every strip draw the gores (or halves) with the given dimensions; cut along the green outline, which already includes the overlap; with halves, sew along the centre line. The 1:1 DXF of the cutting plan and of the gore are in the package.

![Dimensioned gore, roll with the strips and «How to cut it»]({IMG}/s94_db_cut_steps.jpg)

### 16.9 Files and bill of materials

**Files to build it**: **📏 Rib / template DXF (1:1)**, **🕸️ Mesh gore DXF (1:1)**, **⚙️ Hub plate DXF**, **✂️ Mesh cutting plan DXF**, **📊 Profile every cm (CSV)** and the **🧾 Bill of materials** in **CSV** (semicolon separated, for Excel or LibreOffice) and **PDF** (A4 landscape): what to buy with weights (bars, mesh, strips, screws or wire, bolts, cord) and then the pieces to cut. With **📄 Prepare PDF drawings and package** you get the **📄 PDF drawings** (sketch, dimensioned template, hub, details, cutting plan, bill of materials), the **🖨️ 1:1 template on A4 sheets** (up to 150 cm) and **📦 Everything in one zip**.

![Files to build it, with the bill of materials in CSV and PDF]({IMG}/s95_db_files.jpg)

### 16.10 Step by step

1. Choose diameter, f/D and frequency; keep the **automatic number** of ribs and the **suggested size** of the section.
2. Look at the mesh loss: if you want fewer ribs, try the **half ribs**.
3. Choose hub, rings, legs and struts; check the rib deflection and the weight.
4. Choose the cutting plan option, buy the material from the bill (6 m bars, mesh to buy, fixings) and cut the mesh.
5. Draw the **template** (page 2 of the PDF) and bend the ribs; make the hub plates from the DXF.
6. Mount the ribs in the hub, then rings and struts; stretch the mesh gores on the ribs and hold them with the chosen fixing.
7. Mount the legs and the feed: the feed's phase centre goes at the **focus of the mesh** given in the results.
8. Have the support (mast, foundation, frame) checked by someone who does structural calculations.

> **Sources.** Profile Y = X²/(4F) as in the *Dish calculator* spreadsheet; K2RIW, *A 12-Foot Stressed Parabolic Dish* (ARRL Handbook); OK1DFC, *Construction of 8 m offset dish for EME operation*; IK3GHY, *A Portable Foldable 2.5 m Dish* (DUBUS 2/2026); IK1HGI, 120 cm mesh dish; J. Ruze, loss from surface error. The error of the mesh between the ribs is computed by cm-FeedLab from the geometry.

## 17. 🖨️ LNB holder ring

A **3D-printed adapter ring** that closes around the neck of the feed, so the feed is clamped in the dish's **LNB holder** like an ordinary LNB. The tab is there at every band (23–3 cm) for feeds with a **round neck**; septum feeds (square guide) and rectangular horns have no round neck and the tab says so.

### 17.1 What you set

- **Outer diameter**: the collar of the LNB holder, **40 mm** on satellite (Ku) dishes; measure it with a caliper if yours is different. If the feed neck is thicker than 36 mm the proposed value is neck + 20 mm.
- **Height**: how long the collar is along the feed (usually 20–30 mm, 25 mm proposed).
- The **inner diameter** is not set: it is the **feed neck**, that is the thinnest outer cylinder of the body (the input guide behind the horn or the choke). The tab shows its Ø and the longest free stretch, away from the N/SMA connector.

![The 🖨️ LNB holder ring tab at 5760 MHz (W2IMU, the 6 cm example): feed neck Ø 44.56 mm, 65 mm ring, closed with 2 M3 × 20 mm screws and 2 nuts]({IMG}/s98_lnb_ring.jpg)

If the outer diameter is not larger than the neck, the tab refuses it: you need a larger LNB holder. If the **free neck is shorter than the ring**, the tab tells you to **make the feed neck longer** by the millimetres needed (input guide, 📐 Feed design tab).

### 17.2 The opening ring

The ring is split in **two halves** along a diameter, so it fits on the neck without taking the feed out. A 0.6 mm gap is left between the halves: tightening the screws clamps the ring on the neck.

- With a thick enough wall: **2 socket head screws** (ISO 4762, M3, M2.5 or M2 depending on the wall) **+ 2 nuts** (ISO 4032), one on each side; the head sits in the counterbore of one half, the nut in the hex pocket of the other. The tab gives size and length of the screws.
- With a thin wall: the screws are driven **straight into the plastic** (pilot hole, no nuts).
- With a wall too thin for screws: two plain halves, held closed by the LNB holder's clamp.

The **3D** shows the feed with the ring on its neck (in the middle of the free stretch), with screws, nuts and connectors; **Show the ring open** moves the two halves apart. On the dish you slide the ring along the neck until the feed's phase centre is at the focus.

![Show the ring open: the two halves apart, with screws and nuts, on the feed neck]({IMG}/s99_lnb_open.jpg)

### 17.3 Files and material

- **🧊 Make STEP**: the two halves closed, the way they sit on the neck (for CAD).
- **🖨️ Make STL**: the two halves **lying flat on the bed**, apart, ready for the slicer: no supports, and the layers run around the ring, so the pull of the screws does not split them.

The recommended material is **PETG**: it stands the heat of the dish in the sun (75–80 °C), UV and water, it is a little elastic and prints easily. **PLA** softens already at 55–60 °C and deforms under the load of the screws: tests only. **ABS** stands the heat but yellows and turns brittle in the sun, and prints badly without an enclosure; **ASA** is even better than PETG outdoors. Print in a light colour, 4 perimeters, 40–50 % infill (100 % with a thin wall). The ring sits behind the mouth of the feed, out of the field: it changes neither pattern nor match.

## 18. ℹ️ Credits

The tab shows version, author and contacts, the **💙 Support cm-FeedLab** box (Aluminium 5 €, Brass 10 €, Copper 20 €, Silver 50 €, Gold 100 €, Platinum free amount, with **Donate with PayPal**), the **licence** GNU GPL v3, the **contributors and beta testers** (among them **Bill KB2SA** for the feed + dish model, G/T against elevation, the ANTC code and the tables) and the **technical sources** for 23–6 cm: W1GHZ, VE4MA, WD5AGO, KB2SA, OK1DFC, OM6AA, KA1GT, Otoshi, Ruze, Kildal, Balanis, ANTC (Macaš, Galuščák), and for the home-made mesh dish K2RIW, OK1DFC, IK3GHY, IK1HGI and W1GHZ.

![Credits: author, donations, licence]({IMG}/s43_credits.jpg)

The title is «cm-FeedLab — Microwave Feed/Illuminator Design Lab». The table **Operating bands (IEEE Std 521-2019)** links each amateur band to its IEEE letter:

| Band | Frequency | IEEE band | IEEE range |
|---|---|---|---|
| 23 cm | 1.296 GHz | L | 1–2 GHz |
| 13 cm | 2.320 / 2.304 GHz | S | 2–4 GHz |
| 9 cm | 3.400 GHz | S | 2–4 GHz |
| 6 cm | 5.760 GHz | C | 4–8 GHz |
| 3 cm | 10.368 GHz | X | 8–12 GHz |

![Technical sources]({IMG}/s44_credits_sources.jpg)

## 19. Step-by-step tutorials

Four complete paths: from starting the program to the files to build, and from the designed feed to the full-wave simulation of the whole antenna. Every step tells **where** to click, **what** to enter and **what to check** before moving on.

### 19.1 Tutorial 1: KB2SA feed on 23 cm with N connector, for EME

**Goal**: a feed for a 190 cm mesh dish, f/D 0.35, circular polarisation with two N probes and a hybrid, maximum G/T.

1. **Start cm-FeedLab** (§3). At start no band is chosen.
2. **Sidebar → Band**: **1296 MHz (23 cm)**. **Feed material**: keep aluminium 6082/6061 T6. The program jumps to the 🧭 Guided procedure.
3. **🧭 Guided procedure, Dish column**: **Prime focus**; **Diameter (cm)** 190; **I know** f/D; **f/D** 0.35. If the dish is home-made or second-hand, better measure the **points** (§5.2): the real f/D is often different from the declared one.
4. **Surface**: **Mesh** → **Welded square mesh**, **A** 12.7 mm, **d** 1 mm. Check under the small 3D: mesh loss about −0.12 dB. **RMS accuracy** 3 mm, **central blockage** empty.
5. **Middle column**: **Polarisation** Circular; **Goal** Maximum G/T; **Tools** Only sheet metal and welding; **Illumination** Automatic.
6. **Check the Dish box** on the right: opening angle 142°, diameter in λ, estimated gain. In the ☀️ Dish illumination box the taper should be in the 12–16 dB zone (G/T).
7. **🔎 Find the best feed**. At the top are the septum feeds (no hybrid), then VE4MA, KB2SA, Chaparral. In **Feed to design** choose **KB2SA, one deep choke** → **➡️ Use this feed**. From now on the frequency is locked (§1.6).
8. **📐 Feed design**: read the dimensions (horn Ø 200.1 mm, choke Ø 460 mm 110 mm deep, setback 30 mm, length 472 mm) and the designer's notes. **Wall thickness** 2.5 mm; if your tube has another wall, enter it here. Do not change the inner dimensions without checking them with openEMS.
9. **🎛️ Laboratory** and **📈 Simulation & S11**: with chokes the fast simulator does not compute; read the expected efficiency and move on.
10. **🧊 3D model**: look at the part with the **quarter cut**.
11. **Coaxial input**: **Connector** N; **Probes** 2 probes at 90°; **Flange** 25.4 mm (or **Other** with your connector's dimensions or its datasheet). Write down: probe 1 at 78.6 mm from the back, 53.2 mm long, Ø 4 mm; second probe at 3λg/4, rotated by 90°. **Fixing holes**: threaded M3 (or through with nut). **Flange seat**: look at the gap at the corners and choose by hand, saddle or flat spot. Read the **🔩 Screws** line. **Struts**: 4 × 20 mm (fibreglass if you can), **isolation** 25 dB. In the cable table: put the LNA on the connector.
12. **📄 Drawing & STEP**: **📄 Create PDF** (two sheets: dimensioned section and connector holes), **🧊 Create STEP**, **🖨️ Create STL**.
13. **🖥️ Full-wave openEMS** (optional): ① install openEMS; ② **Single simulation**, 150 cells/λ, **▶️ Run in the background** for the S11 seen from the connector; ⑥ **Feed + dish**, feed position −65 mm, both probes, working elevation 30°: download the openEMS scripts or the CST macro and run them on a powerful PC. ④ Results → G/T from 0° to 90°. The complete path, step by step, is tutorial 4 (§19.4).
14. **📦 Project outputs**: **✅ Select all** → **⚙️ Generate** → **⬇️ Download all**. Look at the **price estimate** and, if you want it made, **📦 Prepare the package** and upload it to a workshop from the list. Save the **project file**.
15. **Building**: cut the tube, drill the connector centre at the PTFE Ø, mark and tap the 4 holes, solder the rod to the pin a little longer, close the back (§10.3).
16. **🧪 Measurements vs simulation**: ① load the measured S11 and shorten the probe in small steps; ③ with the sun and the cold sky move the feed in 10 mm steps and the choke setback in 5 mm steps, keeping the maximum sun/cold sky ratio.

### 19.2 Tutorial 2: OK1DFC septum feed on 23 cm

**Goal**: a circularly polarised feed without hybrid (port 1 and port 2 for the two senses) for the same 190 cm dish, f/D 0.35.

1. **Sidebar → Band** 1296 MHz. In the 🧭 Guided procedure enter the dish as in tutorial 1, with **Polarisation Circular** (the septum exists only on 23, 13 and 9 cm).
2. **🔎 Find the best feed** → choose **OK1DFC square septum (0.63λ)** → **➡️ Use this feed**. The **🌀 Septum feed** tab opens; the tabs of the normal feeds stay locked (alternatively: 📐 Feed design → Feed type → 🌀 OK1DFC).
3. **Check the f/D**: the green box says 0.35 is within the feed's range (0.35–0.40). If it is yellow, consider W1GHZ or the OM6AA with choke.
4. **Connector** N; **Septum sheet** as proposed; **Wall** 2.5 mm. **Flange** 25.4 mm (holes at 18.25 mm) or your connector's. **Fixing holes** threaded, or through with nut if the wall is thin.
5. **Probes (tuning)**: keep the optimised values. If you change them, a warning says the reference results no longer apply.
6. **Look at the complete 3D** (quarter cut, then exploded view) and the **🔩 Screws** line (8 M3 × 5 screws for the two connectors).
7. **Reference results**: S11 −24 dB, isolation 29.5 dB, axial ratio 2.1 dB, η 72 % on the dish. Port 1 gives one sense, port 2 the other.
8. **Files**: **✂️ Septum DXF (1:1)** to cut the septum; **📐 Waveguide flat pattern DXF** for the guide sheet, with the connector holes and the bends; **📄 PDF drawing**; **🧊 Prepare STEP, STL and the whole package** → **⬇️ Complete package**.
9. **If you changed dimensions**: **📦 openEMS files (2 ports)** (or **▶️ Run here**), look at the estimated time for your PC, then load the two `results.json` in **openEMS results**.
10. **Building**: bend the guide from the flat pattern, solder or rivet the septum in the middle of the guide, mount the two connectors with the screws, close the back; trim the probes for minimum S11 on each port and measure the isolation between the ports.

### 19.3 Tutorial 3: a 3 m mesh dish for 23 cm

**Goal**: build a 300 cm prime-focus dish, f/D 0.40, for 1296 MHz, with 12.7 mm square mesh, 1 mm wire.

1. Open **🕸️ Build the dish**. If the project already has a prime-focus dish choose **the one of the project**, otherwise **other dimensions**: **Diameter** 300 cm, **f/D** 0.40. Frequency 1296 MHz.
2. **Ribs**: keep **Automatic number** (16 full ribs: mesh loss between the ribs ≤ 0.1 dB with the feed at the focus of the mesh). **Rib**: bent tube; **Material** aluminium; **Suggested size** (□ 10 × 10 × 1 mm square tube: the tip bends about 2.4 mm, below the 3 mm allowed).
3. **Hub, rings and frame**: proposed hub plate Ø, rib inside the hub 120 mm, mast hole for your mast, M6 bolts (6.5 mm hole); 1 intermediate ring; **4 feed legs** (16 is a multiple of 4); one row of struts.
4. **Mesh**: pitch 12.7 mm, wire 1 mm, galvanised steel; **Mesh on the market** galvanised welded mesh, and in **Other width** your supplier's if different; **Fixing** screwed pressure strip.
5. **Read the results**: depth at the centre 46.9 cm, rim angle ±64°, mesh error 6.9 mm rms, loss −0.15 dB with the feed at F, −0.08 dB with the feed's phase centre 3 cm closer to the dish (focus of the mesh). For the exact F, tick **Correct the focal length of the ribs**.
6. **Check 3D, dimensioned sketch and bill of materials**: 16 ribs about 151 cm long developed, rings, struts, 4 legs about 167 cm.
7. **Shopping and weights**: dish about 20 kg (mesh about 9 kg), 15 bars of 6 m, about 24 m² of mesh to buy. Read the **wind estimate** and the warning: mast and foundation must be checked by a structural engineer.
8. **📄 Prepare PDF drawings and package** → **📄 PDF drawings** and **📦 Everything in one zip**. For 300 cm there is no A4 template (only up to 150 cm).
9. **Draw the template** from page 2 of the PDF: a board of at least 170 × 60 cm with a straight edge, 4 cm below the vertex; stations every 10 cm from the axis; at each station mark R and D with a square, small nails, flexible batten, cut along D.
10. **Ribs**: mark on the straight tube the distances «along the rib», bend each rib on the template until every mark falls on its station.
11. **Hub**: cut the two plates from the **hub DXF**, clamp the ribs between the plates with two bolts each, check that all the tips lie in the same plane (300 cm diameter).
12. **Rings and struts**: mount the intermediate ring (r ≈ 79 cm) and the rim ring under the ribs with the angle brackets; the struts from the node behind the vertex.
13. **Mesh**: in the cutting plan choose the option (the ⭐ one wastes least), cut the 16 gores (or the 32 halves to sew) with the DXF, lay them well stretched on the ribs and hold them with the strip, one screw every 15 cm. Download the **🧾 Bill of materials** (CSV or PDF) for shopping.
14. **Feed**: mount the 4 legs and the feed with its phase centre at the **focus of the mesh** given in the results; then refine with the sun (§14.3).

### 19.4 Tutorial 4: design the feed and export the feed + dish simulation (openEMS or CST)

**Goal**: start from the KB2SA feed of tutorial 1 (190 cm dish, f/D 0.35, two N probes) and get **antenna T and G/T from 0° to 90° elevation** computed on the far field of the whole antenna, simulated full-wave with **openEMS** (free) or with **CST Studio Suite**. This is Bill KB2SA's method (§12.6). The same path works for every rotationally symmetric feed with a coaxial input; septum feeds have the 2-port script of the 🌀 tab (§15), and a model made in a CAD goes through ⑦ STEP model (§12.7).

**Part A: feed and dish in the project**

1. **Sidebar → Band** 1296 MHz. In the **🧭 Guided procedure** enter the dish: **Prime focus**, **Diameter (cm)** 190, **f/D** 0.35, surface **Mesh**, **Polarisation** Circular (steps 2–6 of tutorial 1).
2. **🔎 Find the best feed** → in **Feed to design** choose **KB2SA** → **➡️ Use this feed**. From here the frequency is locked (§1.6).
3. **Coaxial input**: **Connector** N, **Probes** 2 probes at 90°, **Struts** 4 × 20 mm. The probes and struts chosen here go into the simulation model: set them before exporting.

**Part B: prepare the feed + dish simulation**

4. Open **🖥️ Full-wave openEMS** → sub-tab **⑥ Feed+Dish simulation**.

![Tutorial 4, steps 4–6: the settings of the feed + dish simulation]({IMG}/s29_feeddish.jpg)

5. **Band ± %** 10 (1166 to 1426 MHz); **Cells per λ** the proposed value (150 in the feed; never below 100 for results); **Pattern frequencies** 3.
6. **Feed + dish in one model**: on. **Feed position: focus from the aperture (mm)**: −65 (the focus falls 65 mm inside the feed, as in Bill KB2SA's station; if you don't know the value, start from the proposed one). **Both probes (2 runs)**: on, so you get S11, S21 (isolation) and circular polarisation.
7. **Look at the 🧊 3D model**: feed, probes, struts, dish and focus (red dot). With the **Elevation °** slider set the **working elevation**, for example 30°: it is the same as in the Laboratory and in Results and applies to the whole project. Next to it read antenna T, Tsys and G/T of the fast model: they are the reference to compare the simulation with.

![Tutorial 4, step 7: the 3D at the working elevation and the G/T of the fast model]({IMG}/s30_feeddish_3d.jpg)

8. **Read the estimate** under the 3D: millions of cells, RAM and duration on a typical desktop PC (in the example, at 150 cells/λ: 132.6 M cells, 11.8 GB, about 28 hours). With the dish it is many hours and many GB: if your PC is not enough, download the scripts and run them on a more powerful PC or overnight.

9. **Download the files**: **⬇️ openEMS script at 30° (.zip)** (for openEMS) or **⬇️ CST macro at 30° (.zip)** (for CST). The file name gives feed, frequency and elevation, for example `kb2sa_1p296GHz_openems_el30.zip` and `kb2sa_1p296GHz_cst_el30.zip`.

![Tutorial 4, steps 8–9: the estimate and the two export buttons]({IMG}/s31b_feeddish_buttons.jpg)

**Part C1: with openEMS**

10. **Zip contents**: `sim_kb2sa.py` (the script, with geometry and settings inside: cm-FeedLab is not needed), `feed.json` (readable copy of the geometry) and `LEGGIMI_README.txt` (instructions in Italian and English).
11. **Install openEMS** with its Python bindings (on Windows the ① Installation wizard does it, §12.1). Before the long run check the model: `python -u sim_kb2sa.py --preview` opens it in AppCSXCAD without simulating.
12. **Start the simulation**: `python -u sim_kb2sa.py`. With two probes copy the script into another folder and start the second one with `python -u sim_kb2sa.py --port 2`. On the same PC you can also use **② New analysis** with **Feed + dish in one model** on and **▶️ Start in background**: follow it in **③ Simulations**.
13. **When the run ends** the folder holds `results.json`, the curve `gt_vs_elevation.csv` (0° to 90°) and the far field in CST format; the script prints antenna T, Tsys and G/T at 30° by the ANTC method (NF 0.3 dB, line loss 0.1 dB). For another elevation, in a few seconds and without simulating again: `python -u sim_kb2sa.py --antc --elev 20`.

```
python -u sim_kb2sa.py --preview        (model only, in AppCSXCAD)
python -u sim_kb2sa.py                  (port 1 -> results.json, gt_vs_elevation.csv)
python -u sim_kb2sa.py --port 2         (second probe, in another folder)
python -u sim_kb2sa.py --antc --elev 20 (ANTC computation only, at 20°)
```

**Part C2: with CST Studio Suite**

14. **Zip contents**: the macro `kb2sa_1p296GHz.bas`, the script `antc_feedlab.py`, `feed.json` and `LEGGIMI_README.txt`.
15. In CST: **File > New**, empty **MW & RF & Optical** project; then **Home > Macros > Run Macro…** and pick the `.bas` macro. The History List holds units (mm, GHz), band, PEC feed with backshort and probes (a 50 Ω discrete port per probe), struts, dish, open boundaries, mesh and far-field monitors.
16. **Check the model** (for losses assign copper to the feed) and start the **Time Domain Solver**. With two probes S21 is the isolation; for circular polarisation combine the far fields of ports 1 and 2 with 90° of phase (**Farfield > Combine**).
17. **Export the far field**: **Farfields > Export > ASCII**, θ and φ in 1° steps, preferably as **Gain** (so losses and port mismatch are included). Then `python antc_feedlab.py farfield.txt` gives antenna T, Tsys and G/T at 30° and writes `gt_vs_elevation.csv`; add `--elev 20` for another elevation.

**Part D: read the results back in cm-FeedLab**

18. Open **🖥️ Full-wave openEMS → ④ Results**. For openEMS load `results.json` in **…or upload a results.json (from another PC)** (simulations started here appear by themselves); for CST, or for the far field written by the openEMS script, open **📥 CST far field of the whole antenna** and load the `.txt` file.

![Tutorial 4, step 18: the far field of the whole antenna loaded in ④ Results, with the results.json upload below]({IMG}/s28_results_antc3.jpg)

19. **Read the results**: gain, efficiency, S11 and S21, HPBW, and the **G/T and antenna T from 0° to 90°** curve with the point at the working elevation. In **Dish and receiver for the analysis** change LNA NF, line loss, surface RMS and elevation; **Sky and ground** ANTC (KB2SA) or cm-FeedLab atmosphere; with two probes **Circular polarisation (hybrid)**.
20. **Download**: **G/T vs elevation (.csv)** and **Far field in CST format (.txt, for ANTC)** → **Download the far field (.txt)**, to compare with the original ANTC code or another simulator.

**Check against the real example.** With these data (openEMS, 100 cells/λ in the feed) the repository has the results in `examples/kb2sa_1900`: gain 25.8 dBi, efficiency 57 %, S11 −14.5 dB, isolation 17.8 dB; antenna T 54.2 / 20.5 / 10.5 K at 10° / 30° / 90°. Fed to `antc_feedlab.py`, the far field of the example gives at 30° antenna T 20.5 K, Tsys 47.3 K and G/T 8.90 dB/K (NF 0.3 dB, line loss 0.1 dB, surface RMS 3 mm). If your numbers are very different, check feed position, probes and struts before changing the dimensions.

## 20. More examples

The complete paths for a 23 cm feed with N, an OK1DFC septum, a 3 m mesh dish and the feed + dish simulation with openEMS or CST are the tutorials of chapter 18. Here are a few cases in short.

### 20.1 13 cm: 120 cm solid dish with W2IMU

1. Band **2320 MHz (13 cm)**.
2. Prime focus, **120 cm**, f/D **0.6**, **Solid**, polarisation **Linear**.
3. Ranking → **W2IMU dual-mode** (optimum f/D 0.65).
4. **🎛️ Laboratory**: G/T 6.29 dB/K, gain 26.9 dBi, S11 −29.8 dB; sensitivity and tolerances (with ±0.1 mm yield 100 %); optional optimisation and **✅ Apply**.
5. **📈 Simulation & S11**: η 67.5 %, taper 12.4 dB, phase centre 6.5 mm in front of the aperture: put the focus there.
6. **Coaxial input**: N or SMA, 1 probe; then Drawing, Outputs, openEMS to confirm the S11 seen from the connector.

### 20.2 6 cm: offset dish

Band **5760 MHz**, **Offset**, **Diameter + f/D (as in datasheets)** with offset f/D 0.6 (or the reflector dimensions). cm-FeedLab computes the equivalent f/D seen by the feed (about 0.69, so a narrow feed) and the ranking proposes the suitable feeds. **SMA** connector.

### 20.3 Free frequency

With **Other frequency…** and for example **8400 MHz** everything works as on the fixed bands: the dish starts from the typical 6 cm values, feed and connector are computed for that frequency.

### 20.4 A 4.8 m mesh dish to build

**🕸️ Build the dish**, **other dimensions**, **480 cm**, f/D **0.5**, at 1296 MHz: 20 full ribs in 20 × 20 × 1.5 mm square aluminium tube, loss 0.06 dB with the feed at the focus of the mesh, 6 mm mesh with 0.6 mm wire, dish weight about 58 kg. Download the PDF drawings, draw the template from page 2, cut the mesh with the cutting plan (§16).

## 21. Frequently asked questions

**The Laboratory says it cannot compute my feed.** VE4MA, Chaparral and KB2SA have chokes, which the fast simulator does not model. Change the dimensions in 📐 Feed design and check them with openEMS (parameter sweep). The septum feeds are designed in their own tab, with reference openEMS results.

**Why is the efficiency in the ranking higher than what I measure?** It is computed on an ideal dish: on real dishes expect 12–15 points less. The differences between feeds still hold.

**The feed + dish simulation estimates many hours.** That is normal: the dish is large in λ. Lower the «Cells per λ in air» (not those of the feed), use «Script only» and run it on a more powerful PC or overnight.

**Is the mesh in the openEMS model?** No: the dish is simulated solid; the mesh loss (Otoshi) is added afterwards in the G/T.

**The connector I bought is not among those proposed.** Choose **Other** and enter the dimensions A–F, or load the datasheet and check the values read.

**I cannot change the band.** The project frequency is locked once the feed is chosen (§1.6): use **🧭 Start again from the guided procedure**. If that button is greyed out too, openEMS is simulating: wait for the end or press **⏹️ Stop the simulation** (§12.3).

**Can cm-FeedLab tell me whether my home-made dish withstands the wind?** No: it gives only an estimate of the wind load. Frame, mast and foundation must be checked by a structural engineer (§16.7).

**Where do I find the files created?** In the output folder shown in 📦 Project outputs (**📂 Open the folder** button).

**How do I report a problem?** **🩺 Diagnostic info** → copy the text → **🐞 Report a problem**.

cm-FeedLab is free software (GNU GPL v3): github.com/IZ0JNY/FeedLab-cm.

## 22. Glossary

{GLOSSARY}
