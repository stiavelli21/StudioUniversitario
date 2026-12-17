---
name: guida-esame-scritto
description: >-
  Analizza gli appelli scritti reali per individuare le tipologie fisse di prova e genera una guida operativa passo-passo in PDF o Word (.docx) in `<Materia>/Esami/Guide/`. Attivare quando l'utente chiede come risolvere lo scritto.
---

# Guida Pratica all'Esame Scritto (`latex-pdf` o `docx`)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `output.format`, `integrations`), `<Materia>/<AGENT_DOC>` e seguire `<shared_dir>/output-policy.md`, `<shared_dir>/editorial-style.md` e `<shared_dir>/python-verify.md`.

## Principio editoriale

- **Solo ciò che serve allo scritto**: procedure operative, algoritmi, formule, schemi di svolgimento (pareri, temi, casi clinici/aziendali) e criteri di valutazione richiesti negli appelli scritti reali.
- **Tagliare la teoria non da scritto**: escludere dimostrazioni lunghe e teoria puramente orale; ridurre eventuali prerequisiti teorici a controlli rapidi (*"Verifica prima che..."*).

## Fase 1 — Raccolta appelli scritti

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>`, eventuale `<Materia>/Esami/<AGENT_DOC>` ed eventuali `INFO.md`/`INFO_*.md`.
2. Se `<Materia>/Esami/report_esami.md` è già presente, consultarlo prima come mappa interna di tipologie e varianti; campionare comunque **5–8 appelli recenti** (ultimi 2–3 anni) da `Esami/` (`Scritti/`, `Compitini/`, `Testi/`, `Soluzioni/`, `Casi/`), preferendo `ai/Esami/*.md` (via `AUTO-TOC`) e le soluzioni ufficiali del docente. Consultare `.gdoc` o `notebooklm-mcp` se abilitati e pertinenti.
3. **Fallback**: se non esistono prove scritte leggibili né fonti esterne sugli scritti, **fermarsi** e avvisare l'utente.

## Fase 2 — Classificazione tipologie e verifica

1. Verificare se lo scritto ha **tipologie fisse**, **pool ricorrente** o **struttura imprevedibile** (in tal caso avvisare l'utente prima di forzare uno schema inesistente).
2. Per ciascuna tipologia mappare:
   - **Identikit** (ordine, peso, varianti osservate);
   - **Prerequisiti minimi** (sole formule, norme o definizioni indispensabili);
   - **Procedura passo-passo** deterministica (scelta, tie-breaking, arresto, formato risposta);
   - **Micro-esempio guidato**;
   - **Errori tipici e checklist pre-consegna**.
3. **Verifica obbligatoria** (`<shared_dir>/python-verify.md`): per materie quantitative/STEM verificare tutti i conti in Python nella directory temporanea (emettendo direttamente i frammenti LaTeX/tabelle pronti ed eliminando lo script al termine); per materie discorsive verificare riferimenti normativi/concettuali e griglie.

## Fase 3 — Generazione, consegna e inventario

- Destinazione: `<Materia>/Esami/Guide/Guida_Scritto_<slug-materia>.<pdf|docx>` (o `_<slug-parte>.<pdf|docx>`), più (per `latex-pdf`) il relativo sorgente `.tex` unico autocontenuto in `<Materia>/Esami/Guide/Sorgenti/Guida_Scritto_<slug-materia>.tex` (o `_<slug-parte>.tex`).
- Aprire con una **Mappa Sintetica dello Scritto**; una sezione principale per tipologia, sottosezioni per varianti/passi e gli ambienti di `<shared_dir>/editorial-style.md` (**`PROCEDURA PASSO-PASSO`**, **`REGOLA / FORMULA CHIAVE`**, **`ESEMPIO`** e **`notaatt`** per max 1–3 richiami critici; `\tableofcontents`/sommario se `> 3` pag.).
- Generare in directory temporanea, validare e consegnare secondo `<shared_dir>/output-policy.md`.
- Eseguire `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"` (risolvendo Python secondo `<shared_dir>/python-verify.md`).
- Rispondere con il link al file creato, gli appelli analizzati, le tipologie individuate e cosa è stato escluso perché non da scritto.
