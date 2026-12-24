---
name: scheda-formulario
description: >-
  Genera un formulario o una scheda sintetica ultra-compatta A4 (2–3 colonne, 1–2 pagine fronte-retro) in PDF (da LaTeX) dentro `<Materia>/Appunti/Formulari/` con sorgente `.tex` in `Appunti/Formulari/Sorgenti/`. Attivare quando l'utente chiede un formulario, un cheat-sheet o una scheda sintetica di consultazione rapida.
---

# Scheda Formulario / Cheat-Sheet (LaTeX → PDF)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `course.area`, `integrations`), `<Materia>/<AGENT_DOC>` e seguire `<shared_dir>/output-policy.md`, `<shared_dir>/editorial-style.md` (variante compatta) e `<shared_dir>/python-verify.md`.

## Principio editoriale

- **Massima densità operativa, zero prosa discorsiva**:
  - *Materie tecnico-scientifiche / quantitative*: includere esclusivamente formule, trasformate, criteri di stabilità/convergenza, identità, tabelle chiave, condizioni di validità e scheletri algoritmici in 3–5 righe.
  - *Materie discorsive / umanistiche / giuridiche / mediche*: includere esclusivamente articoli/norme chiave, date e cronologie essenziali, definizioni lampo, tabelle sinottiche/comparative, presupposti/requisiti, classificazioni o criteri diagnostici.
- **Formato target**: **1–2 pagine A4** (fronte o fronte-retro) a **2–3 colonne**, ordinato per flusso di utilizzo e leggibile anche stampato in bianco e nero.
- **Differenza da `riassunto-corso`**: anche `L1 — Mappa` è concettuale e discorsiva; `scheda-formulario` è uno strumento puramente operativo di consultazione rapida o d'esame.

## Fase 1 — Materia, perimetro e vincoli d'esame

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>` ed eventuale `INFO.md` (verificando in particolare se l'esame ammette formulario/scheda e relativi limiti di pagine o formato).
2. Confermare con l'utente (se non già esplicito nel prompt):
   - **Perimetro**: intero corso oppure singolo modulo/compitino;
   - **Formato**: 1 o 2 pagine A4, 2 o 3 colonne.
3. Caricare le fonti preferendo `ai/**/*.md` (leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie con `StartLine`/`EndLine`, più `grep` per formule, norme o definizioni specifiche). Aprire i file originali solo se manca `.md` o per verificare figure/tabelle.

## Fase 2 — Estrazione e verifica

1. Raccogliere esclusivamente le **convenzioni, notazioni e terminologia esatte del docente** (es. segni, pedici, definizioni di trasformata, convenzioni, riferimenti normativi o tassonomie).
2. Eseguire la verifica obbligatoria secondo `<shared_dir>/python-verify.md`:
   - *Materie quantitative/STEM*: per identità derivate, tabelle, forme chiuse o calcoli di controllo, usare Python nella directory temporanea (`study-agent-kit/verify/`), emettendo direttamente i frammenti LaTeX/tabelle pronti ed eliminando lo script al termine.
   - *Materie discorsive*: verificare puntualmente ogni articolo, data, autore o requisito sulle fonti locali (zero citazioni a memoria).

## Fase 3 — Generazione in directory temporanea (`study-agent-kit/scheda-formulario/<slug-materia>/`)

- **Destinazione finale**: `<Materia>/Appunti/Formulari/` (creata on-demand) con nome `Formulario_<slug-materia>.pdf` per materie quantitative oppure `Scheda_<slug-materia>.pdf` per materie discorsive (aggiungendo `_<slug-modulo>` se richiesta solo su un modulo/compitino), più il relativo sorgente `.tex` unico autocontenuto in `<Materia>/Appunti/Formulari/Sorgenti/<nome>.tex`.
- **Layout compatto LaTeX** (variante compatta di `<shared_dir>/editorial-style.md`, senza indice):
  - `\documentclass[8pt,a4paper]{extarticle}` (fallback `9pt` `article`), margini `0.8cm–1.0cm`, `multicol` (2 o 3 colonne), `booktabs`, `titlesec`, `enumitem`; includere `amsmath`/`mathtools`/`newpxmath` e `tikz`/`circuitikz`/`pgfplots` solo se la materia ha formule o micro-schemi essenziali (altrimenti usare il profilo discorsivo leggero di `<shared_dir>/output-policy.md`).

## Fase 4 — Validazione, consegna e inventario

1. Seguire `<shared_dir>/output-policy.md`: compilare e validare nella directory temporanea (ispezionando visivamente **tutte** le pagine del PDF, verificando assenza di overflow di colonna, tagli o sovrapposizioni). Se necessario ricalibrare spaziatura/colonne e ricompilare.
2. Copiare a destinazione il `.pdf` finale validato in `<Materia>/Appunti/Formulari/` e il sorgente `.tex` in `<Materia>/Appunti/Formulari/Sorgenti/`, poi rimuovere la directory temporanea.
3. Eseguire `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"` (risolvendo Python secondo `<shared_dir>/python-verify.md`).
4. Rispondere con i link cliccabili al `.pdf` e al sorgente `.tex`, il numero di pagine/colonne e l'elenco sintetico delle sezioni coperte (segnalando eventualmente ciò che è stato escluso per rispettare il limite di pagine).
