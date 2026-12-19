---
name: aggiorna-template
description: >-
  Controlla e applica in modo intelligente gli aggiornamenti dal repository GitHub `StudioUniversitario` tramite three-way merge (`<state_dir>/template-base/` + `<state_dir>/customizations.md`), preservando le personalizzazioni dell'utente e proponendo modifiche mirate a `<AGENT_DOC>` per eventuali cambiamenti strutturali. Attivare quando l'utente chiede di aggiornare il template, le skill o le direttive del progetto.
---

# Aggiorna Template (`aggiorna-template`)

Leggere `workspace.config.json` (`agent_doc_filename`, `skills_dir`, `shared_dir`, `scripts_dir`, `state_dir`) e risolvere Python secondo `<shared_dir>/python-verify.md`.

## Regola sulle personalizzazioni dell'utente

Quando l'utente chiede in qualsiasi momento di modificare o personalizzare una skill, policy o script:
- modificare **solo** il file attivo in `<skills_dir>/`, `<shared_dir>/` o `<scripts_dir>/`;
- **non toccare mai** `<state_dir>/template-base/` (deve restare lo snapshot originale pulito);
- annotare (o aggiornare) una breve riga con **il motivo/intento** della scelta in `<state_dir>/customizations.md` (es. `- skills/riassunto-corso/SKILL.md: paragrafi più brevi e tono più discorsivo`).

## Fase 1 — Controllo novità (sola lettura)

1. Eseguire `<python> <scripts_dir>/update_template.py --check --show-diffs`.
2. Se esiste `<state_dir>/customizations.md`, leggerlo per avere chiaro l'intento delle personalizzazioni fatte dall'utente.
3. Se non ci sono file `NEW`, `AUTO_UPDATE`, `MERGE_REQUIRED`, `DIFFERENT_NO_BASE`, `REMOVED_UPSTREAM` né `[STRUTTURALE]`, avvisare subito l'utente che il workspace è già allineato.

## Fase 2 — Piano di aggiornamento e conferma utente

Presentare all'utente in parole semplici e senza gergo tecnico:
- quali file nuovi o non personalizzati verranno aggiunti/aggiornati automaticamente (`NEW`, `AUTO_UPDATE`);
- quali file personalizzati resteranno intatti (`PRESERVED`);
- per ogni `MERGE_REQUIRED`: spiegare brevemente **cosa vuole preservare l'utente** (`BASE -> LOCALE`) e **cosa aggiunge GitHub** (`BASE -> UPSTREAM`), proponendo un merge che integri le novità compatibili senza annullare le scelte dell'utente;
- per ogni `REMOVED_UPSTREAM` o `DIFFERENT_NO_BASE`: proporre chiaramente le opzioni (mantenere locale, adottare GitHub, o unire);
- se è presente `[STRUTTURALE]` (`root-agent-doc.md.tmpl` cambiato): confrontare il diff con `<AGENT_DOC>` radice e proporre eventuali aggiornamenti mirati senza toccare materie, link o regole personali.

**Regola sui dubbi**: ogni volta che non è chiaro se una novità di GitHub sia compatibile con una personalizzazione dell'utente, oppure se una modifica strutturale possa cambiare il modo di lavorare dell'utente, **fermarsi e chiedere esplicitamente all'utente** prima di modificare quel file.

Chiedere conferma esplicita prima di applicare le modifiche.

## Fase 3 — Applicazione sicura e merge guidato

1. Dopo la conferma, eseguire `<python> <scripts_dir>/update_template.py --apply` per applicare i soli aggiornamenti sicuri (`NEW`, `AUTO_UPDATE`, `CONVERGED`) e aggiornare la baseline dei file non personalizzati.
2. Per ogni file `MERGE_REQUIRED` (o `DIFFERENT_NO_BASE`) concordato con l'utente:
   - applicare la versione unita nel file locale preservando le personalizzazioni confermate;
   - eseguire `<python> <scripts_dir>/update_template.py --mark-merged <chiave_file>` per avanzare **solo** `<state_dir>/template-base/` alla nuova versione upstream (lasciando intatto il file locale personalizzato).
3. Per eventuali `[STRUTTURALE]` approvati, aggiornare in modo mirato `<AGENT_DOC>` senza sovrascrivere sezioni personali.
4. Comunicare un riepilogo chiaro dell'esito e delle eventuali nuove funzioni disponibili.
