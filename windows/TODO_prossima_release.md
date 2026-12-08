# cm-FeedLab — modifiche per la prossima release (dopo la 0.8)

Elenco delle modifiche già unite in `main` dopo la release **v0.8** (8/12/2026) e non ancora pubblicate.
Si pubblicano alzando la versione in `pyproject.toml` e `feedlab/__init__.py` (vedi «Come si pubblica» in fondo).
Ogni voce dice cosa cambia, perché e come è stata provata. Le voci della 0.8 sono nelle note di release
(`windows/RELEASE_NOTES.md`).

| # | Modifica | Stato |
|---|---|---|
| 1 | Feed septum N2UO: riferimento openEMS a 100 celle/λ nell'app (PR 41) | in `main` quando la PR 41 è unita, da pubblicare |

---

## 1. Feed septum N2UO: riferimento openEMS a 100 celle/λ

**Cosa cambia.** `feedlab/data/septum_ref/n2uo.json`: la scheda 🌀 Feed septum mostra per N2UO i risultati della
simulazione openEMS a 100 celle/λ (S11 −18,6 dB, isolamento 35,3 dB, AR 0,28 dB, η 76 % a f/D 0,5) invece di
quelli a 30 celle/λ. I file dei risultati sono già nella 0.8.

**Perché.** La run a 100 celle/λ è finita dopo che la build della 0.8 era partita.

**Come è provato.** Vedi la PR 41.

---

## Da controllare prima della prossima release

La prova della v0.6, v0.7 e v0.8 (AppImage scaricata, 23/13/9/6/3 cm, file scaricati e aperti) ha lasciato fuori
alcune cose che vanno provate a mano o con una simulazione vera:

- **Portabile Windows**: avvio di `cm-FeedLab.bat` su un PC Windows (dal container si controllano solo checksum e
  contenuto dello zip; l'installer lo avvia la build su GitHub).
- **Download che compaiono dopo una simulazione openEMS finita**: report HTML, «CSV + .dat W1GHZ», G/T in funzione
  dell'elevazione (.csv), campo lontano per CST (.txt).
- **🧪 Misure vs simulazione**: «Tabella del confronto (CSV)» dopo aver caricato delle misure.
- **⑦ Modello STEP (CST)**: «File openEMS (una cartella per porta)» dopo aver caricato uno STEP.

## Come si pubblica

1. Alzare la versione in `pyproject.toml` e `feedlab/__init__.py`, con l'ok di Ivan.
2. Scrivere le novità in `windows/RELEASE_NOTES.md` (IT e EN), prendendole da questo elenco.
3. Unire in `main`: `windows.yml` costruisce installer, portabile e AppImage e pubblica la release.
4. Scaricare e provare gli asset e i download dell'app; poi svuotare questo elenco.
