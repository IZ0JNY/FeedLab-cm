# cm-FeedLab — modifiche per la prossima release (dopo la 0.9)

Elenco delle modifiche già unite in `main` dopo la release **v0.9** (9/12/2026) e non ancora pubblicate.
Si pubblicano alzando la versione in `pyproject.toml` e `feedlab/__init__.py` (vedi «Come si pubblica» in fondo).
Ogni voce dice cosa cambia, perché e come è stata provata. Le voci della 0.9 sono nelle note di release
(`windows/RELEASE_NOTES.md`).

| # | Modifica | Stato |
|---|---|---|
| 1 | **Palace (F-Solver)** per tutti, senza server (Ivan 28/12/2026): scheda «🖥️ Simulazione full-wave» con la scelta T-Solver openEMS / F-Solver Palace e il confronto | ✅ in main |
| 2 | Archivi di Palace (Linux e WSL): li compila `palace.yml`; la release nuova li allega da sola, e solo da lì funziona «Installa Palace» | ✅ pronto, esce con la release |
| 3 | Manuale IT/EN: §12 si chiama ancora «Full-wave openEMS»; aggiungere Palace e rifare le schermate | ⬜ da fare prima della release |

---

## Da controllare prima della prossima release

La prova della v0.6, v0.7, v0.8 e v0.9 (AppImage scaricata, 23/13/9/6/3 cm, file scaricati e aperti) ha lasciato fuori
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
