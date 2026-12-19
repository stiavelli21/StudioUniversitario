---
name: setup-materia
description: >-
  Configura e indicizza una materia creando o aggiornando `<Materia>/<AGENT_DOC>` (con blocco `AUTO-INVENTORY`) e `<Materia>/INFO.md`, allineando la mappa radice. Attivare quando si aggiunge una materia, nuovi materiali o si chiede di indicizzare un corso.
---

# Setup e Indicizzazione Materia

Seguire tutte le fasi in ordine. Leggere prima `workspace.config.json` per ricavare `agent_doc_filename` (`<AGENT_DOC>`), `skills_dir`, `shared_dir`, `scripts_dir`, `hierarchy`, `output` e `integrations` (usando `<shared_dir>/python-verify.md` per l'esecuzione degli script).

## Fase 1 — Individuazione e audit locale

1. Risolvere `<Materia>/` dalla tabella **Mappa delle materie** nel `<AGENT_DOC>` radice (se nuova, chiedere/dedurre anno e periodo secondo `hierarchy` e crearla rispettando rigorosamente la convenzione ordinale `<N>° Anno`, es. `1° Anno`, `2° Anno`, e `<N>° <Periodo>`, es. `1° Semestre`, `2° Semestre`, o analogo per `Trimestre`/`Quadrimestre`/`Modulo`).
2. Ispezionare file e sottocartelle **senza modificare, rinominare o spostare mai file originali** (inclusi file con spazi, senza estensione o `.md` originali).
3. Se la materia è vuota, creare le cartelle canoniche di `hierarchy.subject_folders` (default `Materiale/`, `Appunti/`, `Esami/`); dentro `Esami/` creare sottocartelle adattive (`Scritti/`, `Orali/`, `Pretest/`, `Compitini/`, `Casi/`, ecc.) solo se previste dal corso.

## Fase 2 — Metadati, `INFO.md`, esami e formato materia

1. Leggere `<Materia>/INFO.md` (se presente) per ricavare link, docenti, date appelli e modalità d'esame. Se `<Materia>/INFO.md` manca, crearlo usando `init-workspace/templates/info-materia.md.tmpl` (nella cartella `<skills_dir>/init-workspace/templates/info-materia.md.tmpl`), compilandolo con le informazioni ricavate dai materiali locali e segnalando eventuali campi rimasti da completare. Iniziarlo sempre direttamente con `# <Materia> — Informazioni sul Corso`.
2. Se `integrations.google_drive_cli == true` e ci sono `.gdoc`, leggerli via `gdrive` + `gdocs` annotando Document ID e link.
3. Leggere programmi/syllabus/modalità d'esame e 1–3 prove recenti in `Esami/` (per PDF > 20 MB leggere solo le prime pagine/indice).
4. Se `integrations.notebooklm_mcp == true`, annotare eventuali notebook indicati dall'utente ("consultare solo quando pertinente").
5. Dedurre automaticamente `Formato output materia` (`latex-pdf` o `docx`) in base alla natura della materia: se `output.allow_subject_override == true` e la materia ha natura diversa dal default del corso, applicare l'override automaticamente e riportarlo nel riepilogo finale (così l'utente può sempre chiedere di cambiarlo).

## Fase 3 — Creazione/aggiornamento `<Materia>/<AGENT_DOC>`

1. Se `<Materia>/<AGENT_DOC>` esiste già, leggerlo prima per preservare note manuali ed eccezioni documentate.
2. Seguire la struttura di `<skills_dir>/init-workspace/templates/subject-agent-doc.md.tmpl` (riga 1: `> File di istruzioni e indice destinato esclusivamente agli agenti AI (non all'utente).`), mantenendo in `## 4. Struttura e inventario locale` i marker:
   ```markdown
   <!-- BEGIN AUTO-INVENTORY -->
   <!-- END AUTO-INVENTORY -->
   ```
3. Popolare automaticamente l'inventario eseguendo (risolvendo Python secondo `<shared_dir>/python-verify.md`):
   `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"`

## Fase 4 — Allineamento `<AGENT_DOC>` radice e consegna

1. Aggiornare la tabella **Mappa delle materie** nel `<AGENT_DOC>` radice (alias, percorso, formato `PDF`/`DOCX`, indice `<AGENT_DOC> presente`).
2. Consegnare i link cliccabili a `<Materia>/<AGENT_DOC>` e `<Materia>/INFO.md`, un riepilogo di fonti/modalità/formato ed eventuali materiali o dettagli mancanti.
