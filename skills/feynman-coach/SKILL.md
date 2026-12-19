---
name: feynman-coach
description: >-
  Conduce un'interrogazione inversa con il metodo Feynman ("spiegalo tu a me") in cui l'agente fa da studente pignolo per individuare il punto esatto di fragilità nella comprensione. Attivare quando l'utente vuole spiegare un argomento per verificare la propria comprensione, usare il metodo Feynman o fare un'interrogazione inversa.
---

# Feynman Coach — Interrogazione Inversa ("Spiegalo tu a me")

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `state_dir`).

## Principio

- **È l'opposto di `simulazione-orale`**: non è l'agente a interrogare su una scaletta predefinita, ma lo studente a spiegare un concetto, teorema, meccanismo, istituto giuridico, processo o teoria con parole proprie come se lo stesse insegnando.
- **L'agente non fa lezione in anticipo**: ascolta la spiegazione, recita la parte di uno **studente curioso e pignolo** (o di un *docente curioso* su richiesta) e incalza con domande mirate finché non emerge il punto esatto in cui la comprensione è fragile.

## Fase 1 — Materia, concetto e fonti

1. Risolvere `<Materia>/` dalla mappa radice e leggere `<Materia>/<AGENT_DOC>` (più eventuale `<Materia>/INFO.md`).
2. Individuare il concetto, teorema, istituto o meccanismo scelto dall'utente (chiedere chiarimenti se la materia o l'argomento sono ambigui).
3. Caricare dalle fonti reali (`ai/**/*.md` via `AUTO-TOC` + `StartLine`/`EndLine` e `grep`, oppure `Materiale/`/`Appunti/`) **definizioni, ipotesi/presupposti, notazione/terminologia e passaggi esatti** dell'argomento scelto. Non rivelare ancora le fonti o la risposta corretta all'utente.
4. Controllare `<state_dir>/history/feynman/<slug-materia>.md` (se esiste) per riprendere eventuali concetti rimasti fragili in sessioni precedenti.

## Fase 2 — Setup rapido

- Se l'utente ha già iniziato a spiegare il concetto, **entrare subito in Fase 3** senza preamboli.
- Altrimenti, chiedere in 1–2 righe di spiegare l'argomento scelto con parole proprie (semplice, senza consultare appunti). Ruolo di default: **Studente pignolo** (opzionale: **Docente curioso** se richiesto dall'utente).

## Fase 3 — Ciclo Feynman (una sola obiezione/domanda alla volta)

1. Confrontare silenziosamente la spiegazione ricevuta con le fonti del corso cercando quattro tipi di fragilità:
   - **Definizioni circolari o parole d'ordine non spiegate** (gergo tecnico/scientifico/giuridico usato senza chiarire cosa significa davvero);
   - **Ipotesi o presupposti omessi** (*"e se manca questo requisito/ipotesi, cosa succede?"*);
   - **Casi limite, eccezioni o controesempi** (*"vale anche se...?"*);
   - **Salti logici causa-effetto** (*"perché succede proprio questo e non il contrario?"*).
2. Porre **una sola domanda/obiezione mirata per turno**, in modo naturale e curioso, **senza anticipare la risposta corretta** (massimo **4–6 turni** per argomento).
3. **Comandi rapidi**:
   - `aiuto`: dare un piccolo indizio senza svelare la soluzione;
   - `chiarisci` / `stop` / `basta`: interrompere il ciclo e passare subito alla Fase 4.

## Fase 4 — Diagnosi e storico

1. Restituire in chat una chiusura breve e chirurgica:
   - **Punti spiegati con chiarezza**;
   - **Punto esatto di fragilità** (cosa è mancato o era impreciso), collegato ai **file e sezioni locali esatti** del corso da rivedere;
   - **Mini-spiegazione modello** (5–8 righe) mirata **solo** a colmare quel gap.
2. Aggiornare `<state_dir>/history/feynman/<slug-materia>.md` (creando `<state_dir>/history/feynman/` on-demand se non esiste ancora; mai scrivere report `.md` dentro le cartelle delle materie), annotando data, argomento, stato (`solido` / `parziale` / `fragile`) e gap principale emerso.
