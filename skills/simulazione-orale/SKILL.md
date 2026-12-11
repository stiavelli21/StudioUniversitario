---
name: simulazione-orale
description: >-
  Conduce un'interrogazione orale socratica (una domanda alla volta con follow-up e voto nella scala configurata) usando domande reali e materiali del corso. Attivare quando l'utente chiede un orale o un'interrogazione.
---

# Simulazione d'Esame Orale

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `state_dir`, `course.area`, `course.grading_scale`, `integrations`).

## Fase 1 — Materia e fonti

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>` ed eventuale `<Materia>/Esami/<AGENT_DOC>` per capire la struttura dell'orale reale.
2. Caricare le fonti preferendo `ai/**/*.md` rispetto ai `.pdf`: leggere prima l'`AUTO-TOC` e poi solo le sezioni necessarie con `StartLine`/`EndLine` (aprire il PDF solo se manca `.md` o per figure). Controllare `Esami/Orali/`, `Slide/`, `Appunti/` ed eventuali `.gdoc` / `notebooklm-mcp` se abilitati.
3. Controllare `<state_dir>/history/orali/<slug-materia>.md` per evitare domande recenti e riprendere lacune passate.
4. **Fallback**: se mancano sia domande orali sia materiali del corso, fermarsi e chiedere all'utente di caricarli.

## Fase 2 — Setup rapido

Se non specificato, proporre in 2–3 righe (partendo invece subito con **Orale completo / Esame reale** se l'utente chiede di iniziare subito):
- **Modalità**:
  - **Orale completo** *(default)*: rispecchia l'orale reale della materia (per `stem`: definizioni, ipotesi, dimostrazioni, mini-esercizi carta e penna; per `discursive`: inquadramento normativo/concettuale, collegamenti tra istituti/autori/quadri, casi pratici).
  - **Allenamento mirato**: focus su un argomento scelto o sulle lacune precedenti.
- **Stile**: **Esame reale** (nessun aiuto spontaneo, severo su ipotesi e terminologia) o **Guidato**.

## Fase 3 — Interrogazione socratica

1. **Una sola domanda alla volta** (eventuali sottopunti sullo stesso tema); mai anticipare la scaletta.
2. Valutare correttezza formale, **completezza delle ipotesi/presupposti**, rigore terminologico e chiarezza.
3. Se la risposta è parziale, porre **1–2 follow-up** mirati; poi dare un micro-feedback sintetico (cosa va bene, cosa mancava, risposta modello essenziale) e passare alla domanda successiva.
4. **Comandi rapidi**: `suggerimento`/`aiuto` (indizio minimo), `salta` (risposta chiave in 3–5 righe e avanti), `stop`/`voto`/`basta` (vai a Fase 4).

## Fase 4 — Valutazione e storico

1. Fornire in chat: voto stimato nella scala configurata (`course.grading_scale`, es. `X/30`), punti di forza e **lacune emerse** collegate ai file locali esatti da ripassare.
2. Aggiornare `<state_dir>/history/orali/<slug-materia>.md` (mai scrivere report `.md` nelle cartelle delle materie) con data, modalità, voto, domande poste e argomenti solidi vs da riprendere.
