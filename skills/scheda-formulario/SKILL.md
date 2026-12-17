---
name: scheda-formulario
description: >-
  Genera un formulario o una scheda sintetica ultra-compatta A4 (2–3 colonne, 1–2 pagine fronte-retro) in PDF (LaTeX) o Word (.docx) dentro `<Materia>/Appunti/Formulari/`. Attivare quando l'utente chiede un formulario, un cheat-sheet o una scheda sintetica di consultazione rapida.
---

# Scheda Formulario / Cheat-Sheet (`latex-pdf` o `docx`)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `output.format`, `integrations`), `<Materia>/<AGENT_DOC>` (eventuale override formato) e seguire `<shared_dir>/output-policy.md`, `<shared_dir>/editorial-style.md` (variante compatta) e `<shared_dir>/python-verify.md`.

## Principio editoriale

- **Massima densità operativa, zero prosa discorsiva**:
  - *Materie tecnico-scientifiche / quantitative (`latex-pdf`)*: includere esclusivamente formule, trasformate, criteri di stabilità/convergenza, identità, tabelle chiave, condizioni di validità e scheletri algoritmici in 3–5 righe.
  - *Materie discorsive / umanistiche / giuridiche / mediche (`docx`)*: includere esclusivamente articoli/norme chiave, date e cronologie essenziali, definizioni lampo, tabelle sinottiche/comparative, presupposti/requisiti, classificazioni o criteri diagnostici.
- **Formato target**: **1–2 pagine A4** (fronte o fronte-retro) a **2–3 colonne** (2 colonne per `.docx`), ordinato per flusso di utilizzo e leggibile anche stampato in bianco e nero.
- **Differenza da `riassunto-corso`**: anche `L1 — Mappa` è concettuale e discorsiva; `scheda-formulario` è uno strumento puramente operativo di consultazione rapida o d'esame.

## Fase 1 — Materia, perimetro e vincoli d'esame

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>` ed eventuale `INFO.md` (verificando in particolare se l'esame ammette formulario/scheda e relativi limiti di pagine o formato).
2. Confermare con l'utente (se non già esplicito nel prompt):
   - **Perimetro**: intero corso oppure singolo modulo/compitino;
   - **Formato**: 1 o 2 pagine A4, 2 o 3 colonne (`2` colonne in `.docx`).
3. Caricare le fonti preferendo `ai/**/*.md` (leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie con `StartLine`/`EndLine`, più `grep` per formule, norme o definizioni specifiche). Aprire i file originali solo se manca `.md` o per verificare figure/tabelle.

## Fase 2 — Estrazione e verifica

1. Raccogliere esclusivamente le **convenzioni, notazioni e terminologia esatte del docente** (es. segni, pedici, definizioni di trasformata, convenzioni, riferimenti normativi o tassonomie).
2. Eseguire la verifica obbligatoria secondo `<shared_dir>/python-verify.md`:
   - *Materie quantitative/STEM*: per identità derivate, tabelle, forme chiuse o calcoli di controllo, usare Python nella directory temporanea (`study-agent-kit/verify/`), **emettendo direttamente frammenti LaTeX pronti** (`sympy.latex(...)` o righe di tabella formattate) da incollare nel `.tex` per azzerare i refusi di ricopiatura. Eliminare lo script temporaneo al termine.
   - *Materie discorsive*: verificare puntualmente ogni articolo, data, autore o requisito sulle fonti locali (zero citazioni a memoria).

## Fase 3 — Generazione in directory temporanea (`study-agent-kit/scheda-formulario/<slug-materia>/`)

- **Destinazione finale**: `<Materia>/Appunti/Formulari/` (creata on-demand), con nome `Formulario_<slug-materia>.<pdf|docx>` per materie quantitative oppure `Scheda_<slug-materia>.<pdf|docx>` per materie discorsive (aggiungendo `_<slug-modulo>` se richiesta solo su un modulo/compitino).
- **Layout compatto** (variante compatta di `<shared_dir>/editorial-style.md`, senza indice/sommario):
  - *`latex-pdf`*: `\documentclass[8pt,a4paper]{extarticle}` (fallback `9pt` `article`), Palatino (`newpxtext` + `[vvarbb]{newpxmath}`, senza `amssymb`), margini stretti (`0.8cm–1.0cm`), `multicol` (2 o 3 colonne), `amsmath`, `mathtools`, `booktabs`, `xcolor`, `titlesec`, `enumitem` (più `tikz`/`circuitikz`/`pgfplots` solo per micro-schemi essenziali); zero box colorati invasivi, filetti sottili, maiuscoletto per le etichette, `#9E2A2B` per intestazioni di blocco e `#1D4E89` per sottoblocchi.
  - *`docx`*: A4 a 2 colonne, margini `1.0 cm`, Palatino Linotype (fallback Georgia) `8.5–9pt`, interlinea compatta (`1.05`), tabelle sinottiche pulite, intestazioni `#9E2A2B` / `#1D4E89` e corpo in nero/grigi.

## Fase 4 — Validazione, consegna e inventario

1. Seguire `<shared_dir>/output-policy.md`: generare e validare nella directory temporanea (ispezionando visivamente **tutte** le pagine del PDF o l'integrità/impaginazione del `.docx`, verificando assenza di overflow di colonna, tagli o sovrapposizioni). Se necessario ricalibrare spaziatura/colonne e rigenerare.
2. Copiare a destinazione **esclusivamente il file finale validato** in `<Materia>/Appunti/Formulari/` e rimuovere la directory temporanea.
3. Eseguire `<scripts_dir>/update_inventory.py --subject "<Materia>"`.
4. Rispondere con il link cliccabile al file creato, il numero di pagine/colonne e l'elenco sintetico delle sezioni coperte (segnalando eventualmente ciò che è stato escluso per rispettare il limite di pagine).
