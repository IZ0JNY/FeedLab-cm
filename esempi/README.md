# Progetti di esempio / Example projects

Un feed di esempio per ogni banda, aperto da cm-FeedLab con **📘 Apri esempio** nella barra laterale.
One example feed per band, opened in cm-FeedLab with **📘 Open example** in the sidebar.

Gli esempi **non sono nell'installer**: cm-FeedLab scarica `index.json` e il file scelto da questa cartella
(raw.githubusercontent.com), così gli esempi si aggiornano senza una nuova versione. Ogni file porta il nome e il
nominativo dell'autore (`designer`, «Progettato da»).
The examples are **not in the installer**: cm-FeedLab downloads `index.json` and the chosen file from this folder,
so the examples are updated without a new release. Every file carries the author's name and callsign (`designer`).

| Banda / band | File | Autore / author |
|---|---|---|
| 23 cm, 1296 MHz | `23cm_1296MHz_kb2sa_3m_fD0.40.feedlab.json` | Ivan IZ0JNY |
| 13 cm, 2320 MHz | `13cm_2320MHz_ve4ma_2.4m_fD0.40.feedlab.json` | Ivan IZ0JNY |
| 9 cm, 3400 MHz | `9cm_3400MHz_chaparral_2.4m_fD0.40.feedlab.json` | Ivan IZ0JNY |
| 6 cm, 5760 MHz | `6cm_5760MHz_w2imu_1.8m_fD0.55.feedlab.json` | Ivan IZ0JNY |
| 3 cm, 10368 MHz | `3cm_10368MHz_ve4ma_1.2m_fD0.40.feedlab.json` | Ivan IZ0JNY |

Si rigenerano con / rebuilt with `python tools/build_examples.py`. Per aggiungere un esempio: salva il progetto da
cm-FeedLab (con nome e nominativo impostati), mettilo qui e aggiungi una riga in `index.json`.
To add an example: save the project from cm-FeedLab (with name and callsign set), put it here and add it to `index.json`.
