---
name: simulazione-esame
description: >-
  Genera una simulazione d'esame inedita nello stile del docente in PDF o Word (.docx) con traccia e soluzioni su pagine separate, verifica rigorosa e storico anti-duplicazione. Attivare quando l'utente chiede una simulazione o fac-simile.
---

# Simulazione d'Esame (`latex-pdf` o `docx`)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `state_dir`, `course.area`, `output.format`, `integrations`), `<Materia>/<AGENT_DOC>` e seguire `<shared_dir>/output-policy.md` e `<shared_dir>/python-verify.md`.

## Fase 1 — Materia e fonti

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>` ed eventuale `<Materia>/Esami/<AGENT_DOC>`.
2. Ispezionare `Slide/`, `Appunti/` ed `Esami/` (incluse sottocartelle adattive).
3. **Fallback**: se non esistono esami leggibili né fonti esterne configurate, **fermarsi** e chiedere all'utente se caricare un appello di riferimento o procedere con un layout universitario standard.

## Fase 2 — Analisi stile, programma e anti-duplicazione

1. Analizzare 3–5 appelli recenti preferendo `ai/Esami/*.md` (via `AUTO-TOC`), aprendo 1–2 PDF reali per replicare fedelmente intestazione, font, margini, punteggi, durata, tabelle, schemi e difficoltà.
2. Verificare `Slide/` e `Appunti/` per allineamento al programma.
3. Controllare `<state_dir>/history/simulazioni/<slug-materia>.md` e i file già presenti in `<Materia>/Esami/Simulazioni/`: tutti i quesiti, esercizi e casi devono essere **originali** (non copiati né banalmente ri-parametrizzati).

## Fase 3 — Template di stile (solo `latex-pdf`)

- Verificare `<state_dir>/templates/<slug-materia>.tex`: se esiste usarlo come base estetica allineata agli appelli recenti; altrimenti crearlo dagli appelli reali (senza testi d'esame) e salvarlo lì. Non mettere mai template o storici in `skills/` né in `Esami/Simulazioni/`.

## Fase 4 — Progettazione e verifica obbligatoria

1. Progettare per intero ogni esercizio/quesito/caso e la relativa soluzione o griglia di correzione prima di generare il documento.
2. Seguire `<shared_dir>/python-verify.md`:
   - **Materie quantitative/STEM**: verifica obbligatoria in Python (`fractions.Fraction`/`sympy`/`scipy`/`networkx`/`numpy`) nella directory temporanea prima di scrivere il sorgente.
   - **Materie discorsive**: verificare correttezza normativa, concettuale, terminologica e coerenza tempi/punteggi.

## Fase 5 — Generazione in directory temp, consegna e storico

1. Calcolare il progressivo `<NN>` (`01`, `02`, ...) e nominare `Simulazione_<NN>_<YYYY-MM-DD>.<pdf|docx>`.
2. **Struttura obbligatoria su pagine separate**:
   - **Parte 1 — Traccia**: fedele allo stile del docente, senza anticipazioni sulle soluzioni.
   - **Separazione netta**: `\clearpage` (in `latex-pdf`, con `\newif\ifshowsolutions \showsolutionstrue` nel preambolo) oppure `doc.add_page_break()` (in `docx`).
   - **Parte 2 — Soluzioni / Griglia di valutazione**: svolgimento completo e motivato di ogni quesito (in `latex-pdf` racchiuso in `\ifshowsolutions ... \fi`).
3. Generare, validare visivamente/strutturalmente, copiare in `<Materia>/Esami/Simulazioni/` e pulire temp secondo `<shared_dir>/output-policy.md`.
4. Aggiornare `<state_dir>/history/simulazioni/<slug-materia>.md` ed eseguire `<scripts_dir>/update_inventory.py --subject "<Materia>"`.
5. Consegnare il link cliccabile al file e un breve riepilogo della struttura **senza spoilerare risultati o soluzioni** in chat.
