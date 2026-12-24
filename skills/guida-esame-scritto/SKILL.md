---
name: guida-esame-scritto
description: >-
  Analizza gli appelli scritti reali per individuare tutte le tipologie e varianti di prova e genera una guida operativa passo-passo autocontenuta in PDF (da LaTeX) in `<Materia>/Appunti/Guide/` con sorgente `.tex` in `Appunti/Guide/Sorgenti/` (spiegando ogni passaggio come a chi affronta la materia per la prima volta, senza macro-esempi svolti né riferimenti agli appelli passati). Attivare quando l'utente chiede come risolvere lo scritto.
---

# Guida Pratica all'Esame Scritto (LaTeX → PDF)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `course.area`, `integrations`), `<Materia>/<AGENT_DOC>` e seguire `<shared_dir>/output-policy.md`, `<shared_dir>/editorial-style.md` e `<shared_dir>/python-verify.md`.

## Principio editoriale

- **Guida operativa completa e autocontenuta**: scrivere come se il documento dovesse essere letto da una persona che affronta la materia per la prima volta, senza dare nulla per scontato (includere anche formule elementari, definizioni di base, convenzioni di segno/metodo o schemi fondamentali di impostazione).
- **Chiarezza implicita nei titoli e nel testo**: i titoli devono indicare esclusivamente l'argomento trattato. Non scrivere mai espressioni meta come *"da zero"*, *"spiegato da zero"* o simili nei titoli, nei sottotitoli o nel corpo del documento: l'approccio graduale ed esplicativo deve essere implicito nella spiegazione stessa.
- **Copertura esaustiva di tutte le tipologie e varianti possibili**: coprire sia le tipologie fisse sia tutte le varianti meno frequenti osservate negli appelli reali.
- **Nessun riferimento esplicito agli appelli vecchi nel documento**: l'analisi degli appelli passati serve solo in fase preparatoria per capire la struttura dell'esame e le possibili varianti. Nel documento finale **non** inserire elenchi di appelli vecchi, tabelle per data/anno, tabelle riassuntive di tipologie/varianti in apertura, conteggi statistici sugli appelli o citazioni puntuali (es. *"appello del ..."*, *"appelli 2022–2026"*). Presentare direttamente le regole pratiche della prova (durata, materiali ammessi, soglia, eventuali argomenti esclusi) in un breve testo introduttivo e poi passare alle procedure.
- **Niente macro-esempi svolti**: non inserire esercizi, temi o casi d'esame completi svolti per esteso. Sono ammessi al massimo micro-richiami simbolici/numerici o schemi di 1–2 righe inline solo quando aiutano a chiarire una regola di segno, un passaggio algebrico o una distinzione di criterio.
- **Restare focalizzati sullo scritto**: escludere dimostrazioni lunghe, teoria puramente orale e capitoli mai chiesti allo scritto. Se una condizione teorica serve solo come controllo rapido, ridurla a una regola secca (*"Verifica prima che..."*).

## Fase 1 — Raccolta appelli scritti

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>`, eventuale `INFO.md` / `INFO_*.md` ed eventuale `<Materia>/Esami/<AGENT_DOC>`.
2. Se `<Materia>/Esami/report_esami.md` è già presente, consultarlo prima come mappa interna di tipologie e varianti; campionare comunque un arco ampio di appelli reali (**almeno 10–15 appelli** degli ultimi 3–5 anni accademici, o tutti quelli disponibili se inferiori) da `Esami/` (`Scritti/`, `Compitini/`, `Testi/`, `Soluzioni/`, `Casi/`), preferendo `ai/Esami/*.md` (via `AUTO-TOC`) e leggendo prioritariamente le soluzioni ufficiali del docente, per intercettare tutte le varianti possibili. Consultare `.gdoc` o `notebooklm-mcp` se abilitati e pertinenti. *(Questi materiali servono esclusivamente per l'analisi interna dell'agente e non vanno citati per data nel documento finale.)*
3. **Fallback**: se non esistono prove scritte leggibili né fonti esterne sugli scritti, **fermarsi** e avvisare l'utente.

## Fase 2 — Classificazione tipologie e verifica

1. Classificare la struttura dello scritto:
   - **Tipologie fisse** o **pool ricorrente** → procedere.
   - **Struttura variabile/imprevedibile** → segnalarlo all'utente prima di forzare uno schema inesistente.
2. Per ciascuna tipologia mappare:
   - **Identikit e tutte le varianti osservate** (collocazione nella prova e casi possibili);
   - **Fondamenti e prerequisiti essenziali** (incluse basi elementari, convenzioni di segno, definizioni o norme chiave, spiegati per un lettore alla prima lettura);
   - **Procedura passo-passo deterministica per ogni variante** (criteri di scelta/tie-breaking, condizioni di arresto, formato risposta);
   - **Errori tipici e checklist pre-consegna**.
3. **Verifica obbligatoria** (`<shared_dir>/python-verify.md`): per materie quantitative/STEM verificare in Python nella directory temporanea tutti i numeri, le conversioni, le formule derivate e gli eventuali micro-richiami numerici (emettendo direttamente i frammenti LaTeX/tabelle pronti ed eliminando lo script al termine); per materie discorsive verificare riferimenti normativi/concettuali e griglie sulle fonti locali.

## Fase 3 — Generazione, consegna e inventario

- Destinazione: `<Materia>/Appunti/Guide/Guida_Scritto_<slug-materia>.pdf` (o `_<slug-parte>.pdf`), più il relativo sorgente `.tex` unico autocontenuto in `<Materia>/Appunti/Guide/Sorgenti/Guida_Scritto_<slug-materia>.tex` (o `_<slug-parte>.tex`).
- Struttura visiva: aprire con un breve paragrafo sulle regole pratiche della prova (durata, materiali ammessi, soglia, argomenti esclusi) senza tabelle riassuntive in apertura; una sezione principale per tipologia (o fondamenti comuni), sottosezioni per varianti/passi e gli ambienti di `<shared_dir>/editorial-style.md` (**`PROCEDURA PASSO-PASSO`**, **`REGOLA / FORMULA CHIAVE`** o **`CRITERIO / SCHEMA CHIAVE`**, tabelle riepilogative e **`notaatt`** per max 1–3 richiami critici; `\tableofcontents` se `> 3` pag.). Non usare l'ambiente `ESEMPIO` per macro-esempi svolti.
- Compilare in directory temporanea, eseguire la verifica visiva del PDF, salvare `.pdf` e `.tex` e pulire temp secondo `<shared_dir>/output-policy.md`.
- Eseguire `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"` (risolvendo Python secondo `<shared_dir>/python-verify.md`).
- Rispondere con i link al `.pdf` e al sorgente `.tex` creati, gli appelli analizzati, le tipologie individuate e cosa è stato escluso perché non da scritto.
