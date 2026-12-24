---
name: verifica-organizzazione
description: >-
  Controlla la conformità di cartelle e file rispetto a `workspace.config.json`, sposta solo i casi certi, pulisce residui temporanei e aggiorna gli inventari. Attivare quando l'utente chiede di verificare o riordinare il workspace.
---

# Verifica Organizzazione Workspace

Leggere prima `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `skills_dir`, `shared_dir`, `scripts_dir`, `state_dir`, `hierarchy`) e seguire `<shared_dir>/python-verify.md` per l'esecuzione degli script.

## Schema di riferimento atteso

1. **Radice / Anno / Periodo**: solo cartelle previste da `hierarchy` (con nomenclatura rigorosa `<N>° Anno`, es. `1° Anno`, `2° Anno`, e `<N>° <Periodo>`, es. `1° Semestre`, `2° Semestre`, o periodo analogo), file di config (`workspace.config.json`, `<AGENT_DOC>`, `<skills_dir>/`, `<shared_dir>/`, `<scripts_dir>/`, `<state_dir>/`, `README.md`, `LICENSE`). Vietati file di studio sciolti.
2. **Materia (`<Materia>/`)**: cartelle `hierarchy.subject_folders` + `ai/` (salvo eccezioni documentate in `<Materia>/<AGENT_DOC>`). Alla radice ammessi solo `<AGENT_DOC>`, `INFO.md`, eventuali `README.*` legacy e documenti ufficiali di programma/regole.
3. **Sottocartelle**:
   - `Materiale/`: materiale ufficiale del docente.
   - `Appunti/`: appunti personali, più `Appunti/Riassunti/<Livello>/` (`L1_Mappa/`, `L2_Struttura/`, `L3_Completo/` + eventuali file legacy in radice `Riassunti/`), `Appunti/Formulari/` (on-demand), `Appunti/Guide/` (on-demand) e `Appunti/Eserciziari/` (on-demand) in `.pdf`, oltre a `Appunti/Riassunti/Sorgenti/<Livello>/`, `Appunti/Formulari/Sorgenti/`, `Appunti/Guide/Sorgenti/` e `Appunti/Eserciziari/Sorgenti/` per i relativi sorgenti `.tex`, e `Appunti/Interattivi/` (on-demand) per le visualizzazioni `.html`.
   - `Esami/`: prove reali (`Scritti/`, `Orali/`, `Pretest/`, `Compitini/`, `Testi/`, `Soluzioni/`, `Casi/`), `<AGENT_DOC>`, `report_esami.md` (generato da `radar-esame`), `.gdoc`, più `Esami/Simulazioni/` (direttamente o in sottocartelle per tipologia es. `Scritti/`, `Pretest/`, `Compitini/`, `Casi/` con i `.pdf`, e `Esami/Simulazioni/Sorgenti/` per i relativi sorgenti `.tex`).
   - `ai/`: solo `.md` in `ai/Materiale/`, `ai/Appunti/`, `ai/Eserciziari/` e `ai/Esami/`.
4. **Pulizia e formati**: nessun residuo LaTeX (`.aux`, `.log`, `.out`, `.toc`, `.fls`, `.fdb_latexmk`, `.synctex.gz`, `.nav`, `.snm`) o script temporaneo Python nel workspace; nessun `.md` destinato all'utente (ammessi i file informativi condivisi Utente + AI `INFO.md` / `INFO_*.md` / `Esami/report_esami.md` e i `.md` originali protetti).

## Fase 1 — Perimetro ed eccezioni

Determinare il perimetro e leggere `<AGENT_DOC>` radice + tutti i `<Materia>/<AGENT_DOC>` interessati per rispettare **eccezioni storiche** e **file protetti**.

## Fase 2 — Scansione anti-falso-positivo

Inventariare file e cartelle (escludendo `.git/`, `<skills_dir>/`, `<shared_dir>/`, `<scripts_dir>/`, `<state_dir>/`). **Non affidarsi mai al solo nome file**: per ogni PDF sospetto ispezionare solo le prime 1–2 pagine (mai PDF > 20 MB interi); per `.gdoc` sospetti usare `gdrive`/`gdocs` se abilitati.
Verificare inoltre:
- **Coerenza `ai/`**: per ogni `.md` in `ai/`, controllare la presenza dei marker `<!-- BEGIN AUTO-TOC -->` / `<!-- END AUTO-TOC -->` e l'esistenza del file sorgente indicato nel frontmatter (`source_pdf:` / `source_pdfs:` oppure `source_file:` per `ai/Eserciziari/`).
- **Disallineamenti `AUTO-INVENTORY` (pre-modifica)**: eseguire `<python> <scripts_dir>/update_inventory.py --all --check` per individuare gli indici non aggiornati.

## Fase 3 — Casi Certi vs Casi Particolari

- **A. Casi Certi** (spostamento automatico ammesso **solo se non esiste collisione a destinazione**):
  - Prove d'esame confermate in cartella errata → `Esami/` (o sottocartella univoca già usata).
  - Materiale ufficiale del docente confermato in cartella errata → `Materiale/`.
  - Riassunti fuori posto → `Appunti/Riassunti/<Livello>/` (se livello univoco) o `Appunti/Riassunti/`.
  - Formulari o schede sintetiche fuori posto → `Appunti/Formulari/`; `.tex` di formulari fuori da `Sorgenti/` → `Appunti/Formulari/Sorgenti/`.
  - `.tex` di riassunti fuori da `Sorgenti/` → `Appunti/Riassunti/Sorgenti/<Livello>/` (o `Sorgenti/`).
  - Simulazioni fuori posto → `Esami/Simulazioni/` (o relativa sottocartella di tipologia es. `Scritti/`, `Pretest/`, `Compitini/`, `Casi/` se presente); `.tex` di simulazioni fuori da `Sorgenti/` → `Esami/Simulazioni/Sorgenti/` (o sottocartella tipologia); guide allo scritto fuori posto → `Appunti/Guide/`; `.tex` di guide fuori da `Sorgenti/` → `Appunti/Guide/Sorgenti/`; eserciziari fuori posto → `Appunti/Eserciziari/`; `.tex` di eserciziari fuori da `Sorgenti/` → `Appunti/Eserciziari/Sorgenti/`.
  - Visualizzazioni interattive `.html` generate fuori posto → `Appunti/Interattivi/`.
  - File `.md` in `ai/` privi di blocco `AUTO-TOC` → rigenerare l'indice con `<python> <scripts_dir>/update_toc.py`.
  - Residui LaTeX temporanei (verificato che non siano file voluti) → eliminare.
- **B. Casi Particolari** (chiedere sempre prima di agire): file sciolti in Radice/Anno/Periodi, file ibridi/ambigui, `.gdoc` illeggibili, sottocartella `Esami/` incerta, cartelle non canoniche o mancanti, collisioni, `.md` anomali, trascrizioni in `ai/` orfane (il file sorgente dichiarato in `source_pdf`/`source_pdfs`/`source_file` non esiste più o è stato rinominato — non eliminare automaticamente), materie senza `<Materia>/<AGENT_DOC>` o assenti dalla tabella radice.

## Fase 4 — Esecuzione e aggiornamento inventari

1. Applicare i soli Casi Certi e verificarne l'esito.
2. Eseguire `<python> <scripts_dir>/update_inventory.py --all` (risolvendo Python secondo `<shared_dir>/python-verify.md`) per riallineare tutti i `<Materia>/<AGENT_DOC>`.

## Fase 5 — Report

Riportare:
1. Materie/cartelle conformi (con eccezioni rispettate);
2. Interventi automatici eseguiti (`File | Da → A | Motivazione`);
3. Casi particolari in attesa di decisione (con percorso, motivo e 2–3 opzioni);
4. Eventuali materie non configurate da indicizzare con `setup-materia`;
5. Disallineamenti `AUTO-INVENTORY` rilevati in Fase 2 (pre-modifica) ed esito dei controlli di coerenza `ai/` (eventuali file privi di `AUTO-TOC` sistemati o trascrizioni orfane segnalate).
