---
name: init-workspace
description: >-
  Wizard iniziale per configurare il workspace di studio (assistente AI, area STEM o umanistica, PDF/Word, gerarchia e materie). Attivare al primo avvio o quando si aggiunge un nuovo anno o periodo.
---

# Inizializzazione Workspace (`init-workspace`)

Seguire tutte le fasi in ordine. Non scrivere né modificare cartelle finché l'utente non conferma l'anteprima nella Fase 4.

## Fase 0 — Rilevamento silenzioso

1. Verificare se esiste `workspace.config.json`: se presente, leggerlo e chiedere se aggiungere anno/periodo/materie (vai a Fase 3) oppure riconfigurare harness/formato/integrazioni. Controllare anche eventuali cartelle preesistenti per non sovrascrivere nulla.
2. Rilevare OS (`windows`/`macos`/`linux`), compilatori LaTeX (`tectonic` nel `PATH` o su Windows `%LOCALAPPDATA%\Programs\tectonic\tectonic.exe`, `xelatex`, `lualatex`, `pdflatex`), Python 3 (`python3`/`python`/`py` + modulo `docx`) e `pandoc`.

## Fase 1 — Harness, Storage e Radice

Porre domande brevi e raggruppate:
1. **Assistente AI (harness)**:
   - `Antigravity` / `Gemini CLI` → `GEMINI.md`, `.agents/skills`, `.agents/shared`, `.agents/scripts`
   - `Claude Code` → `CLAUDE.md`, `.claude/skills`, `.claude/shared`, `.claude/scripts`
   - `Cursor` → `.cursor/rules/workspace.mdc` + `AGENTS.md`, `.cursor/skills`, `.cursor/shared`, `.cursor/scripts`
   - `OpenAI Codex` → `AGENTS.md`, `.agents/skills`, `.agents/shared`, `.agents/scripts`
   - `Altro / Multi-harness` → `AGENTS.md` (o nome scelto), `skills`, `shared`, `scripts`
2. **Dove risiedono i file**: `Solo locale`, `Google Drive` o `Altro cloud`.
3. **Cartella radice**: directory corrente (`.`) oppure sottocartella dedicata.

## Fase 2 — Corso di studi, Formato e Integrazioni

1. **Corso di studi** (es. Ingegneria, Fisica, Giurisprudenza, Lettere, Medicina, Economia) + ateneo/livello opzionale (`triennale`, `magistrale`, `ciclo-unico`, `superiori`, `master`, `altro`).
2. **Proposta formato documenti**:
   - **Area tecnico-scientifica (`stem`)** → `latex-pdf` (ideale per formule, matrici, grafici, codice).
   - **Area umanistica / giuridica / medica (`discursive`)** → `docx` Word (ideale per testo argomentativo, norme, saggi, casi).
   - **Area mista (`mixed`)** → far scegliere il default (`latex-pdf` o `docx`), con override possibile per singola materia.
   - Informare brevemente quali strumenti sono già pronti sul PC.
3. **Scala voti**: default `30` (o `100`, `10`, `altro`).
4. **Integrazioni opzionali**: se `Google Drive`, chiedere se usa `gdrive`/`gdocs`; chiedere se usa `NotebookLM` (`notebooklm-mcp`).

## Fase 3 — Gerarchia e Materie

1. **Anni**: sì (es. `Primo Anno/`, `Secondo Anno/`) o no.
2. **Periodi**: `Semestri`, `Trimestri`, `Quadrimestri`, `Moduli` o `Nessuno`.
3. **Elenco materie**: formato `Nome Materia (SIGLA)` per ciascun anno/periodo; se `mixed`, chiedere eventuali override di formato (`latex-pdf` vs `docx`).
4. **Sottocartelle materia**: proporre `Slide/`, `Appunti/`, `Esami/` (spiegando che `ai/`, `Riassunti/`, `Simulazioni/`, `Guide/` nascono on-demand), chiedendo eventuali cartelle extra (`Laboratorio/`, `Casi Studio/`, ecc.).

## Fase 4 — Anteprima (Dry-Run) e Conferma

Mostrare: configurazione scelta, albero cartelle/file da creare (incluso `.study-state/`), pulizia stub degli altri harness ed eventuale rimozione di `README.md`/`LICENSE` se il workspace è privato. Chiedere conferma esplicita prima di scrivere.

## Fase 5 — Scaffolding e Consegna

1. Scrivere `workspace.config.json` rispettando `templates/workspace.config.schema.json` (includendo `skills_dir`, `shared_dir`, `scripts_dir`, `state_dir`).
2. Se `skills_dir` != `skills`, spostare `skills/`, `shared/`, `scripts/` nelle rispettive directory target (es. `.agents/skills/`, `.agents/shared/`, `.agents/scripts/`) e rimuovere le cartelle vuote alla radice.
3. Compilare `templates/root-agent-doc.md.tmpl` nel `<AGENT_DOC>` scelto (`alwaysApply: true` per `.cursor/rules/workspace.mdc`) ed eliminare gli stub bootstrap inutilizzati (`CLAUDE.md`, `GEMINI.md`, `AGENTS.md` non usati, salvo `Multi-harness`). Rimuovere `README.md`/`LICENSE` solo se confermato in Fase 4.
4. Creare le cartelle delle materie, `.study-state/{templates,history/simulazioni,history/orali}`, e per ogni materia generare `<Materia>/<AGENT_DOC>` da `templates/subject-agent-doc.md.tmpl`.
5. Eseguire `<scripts_dir>/update_inventory.py --all` per popolare subito gli inventari.
6. Aggiornare `.gitignore` se l'utente vuole escludere le cartelle anno, poi consegnare i link a `workspace.config.json` e `<AGENT_DOC>` con 3 passi rapidi per iniziare.
