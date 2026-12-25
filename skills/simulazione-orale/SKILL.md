---
name: simulazione-orale
description: >-
  Conduce un'interrogazione orale socratica (una domanda alla volta con follow-up e voto nella scala configurata) usando domande reali, `report_esami.md` e materiali del corso. Attivare quando l'utente chiede un orale o un'interrogazione.
---

# Simulazione d'Esame Orale

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `state_dir`, `course.area`, `course.grading_scale`, `integrations`).

## Obiettivo

Replicare il più fedelmente possibile l'esame orale reale del docente (struttura, rigore, notazione/terminologia e stile di follow-up) e portare lo studente, nell'arco di più simulazioni, a una preparazione completa su tutto il programma — sfruttando `report_esami.md` per pesare priorità e stile reale, i materiali del corso per un grounding silenzioso e lo storico in `<state_dir>/history/orali/` per ruotare gli argomenti e recuperare le lacune senza ripetitività.

## Fase 1 — Materia, fonti e check `report_esami.md`

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>` ed eventuale `<Materia>/Esami/<AGENT_DOC>` (più eventuali `INFO.md`/`INFO_*.md`) per capire la struttura dell'orale reale.
2. **Ricognizione delle fonti** (senza caricare tutto il corso in blocco in memoria): censire i file disponibili in `Esami/Orali/`, `Materiale/`, `Appunti/`, eventuali `.gdoc` / `notebooklm-mcp` (se abilitati) e `ai/**/*.md`, leggendo l'`AUTO-TOC` dei `.md` per mappare dove si trovano gli argomenti (aprire i file originali solo se manca `.md` o per figure). La lettura puntuale dei paragrafi avviene in Fase 3 prima di ciascuna domanda.
3. **Check su `<Materia>/Esami/report_esami.md` (solo se esistono archivi di domande orali reali)**:
   - Se sono presenti file in `Esami/Orali/` o `.gdoc` sulle domande orali:
     - Se `report_esami.md` manca o non contiene la sezione `## Orale` → **attivare automaticamente la skill `radar-esame`** limitatamente alla tipologia `Orale` prima di iniziare l'interrogazione.
     - Se `## Orale` esiste, verificare dal frontmatter YAML (`dettaglio_tipologie.Orale`) se è aggiornato rispetto agli archivi locali; consultare comunque un campione di domande orali recenti reali per replicare fedelmente formulazione, rigore e stile di follow-up del docente.
   - Se invece non esiste alcun archivio orale, procedere direttamente con `Materiale/` e `Appunti/` senza bloccarsi.
4. Controllare `<state_dir>/history/orali/<slug-materia>.md` (se esiste) per evitare domande recenti e pianificare il recupero dilazionato delle lacune passate (rispettando la regola di cooldown in Fase 2).
5. **Fallback**: se mancano sia domande orali sia materiali del corso, fermarsi e chiedere all'utente di caricarli.

## Fase 2 — Setup rapido e scaletta bilanciata 360°

1. Se non specificato, proporre in 2–3 righe (partendo invece subito con **Orale completo / Esame reale** se l'utente chiede di iniziare subito):
   - **Modalità**:
     - **Orale completo** *(default)*: ricavare struttura, numero di domande e tagli specifici da `<Materia>/<AGENT_DOC>` (eventuali sezioni *Modalità d'esame* e *Note operative per le skill* → `simulazione-orale`), `<Materia>/Esami/<AGENT_DOC>`, `INFO.md` e `report_esami.md` (`## Orale`). Se nessuna struttura specifica è documentata, usare come default 4–5 quesiti bilanciati (per `stem`: definizioni, enunciati/dimostrazioni e brevi applicazioni concettuali o grafiche; per `discursive`: inquadramento normativo/concettuale, collegamenti tra istituti/autori/quadri e casi pratici).
     - **Allenamento mirato**: focus su un argomento scelto o sulle lacune precedenti.
   - **Stile**: **Esame reale** (nessun aiuto spontaneo, severo su ipotesi e terminologia) o **Guidato**.
2. **Bilanciamento interno della scaletta (nell'Orale completo, mai anticipato all'utente)**: combinare il profilo operativo di `report_esami.md` (`## Orale`) con `<state_dir>/history/orali/<slug-materia>.md`:
   - **~60% Core / Tormentoni recenti**: domande, teoremi o temi ad alta frequenza nel trend recente del docente, variando formulazione e angolazione rispetto alle sessioni recenti in storico.
   - **~30% Rotazione 360° + Lacune pregresse (con cooldown)**: argomenti a frequenza media/bassa non ancora testati nelle sessioni precedenti, più eventuali lacune non ancora sanate dallo storico **che rispettano il cooldown** (mai riproporre nell'*Orale completo* una lacuna emersa nella sessione immediatamente precedente o nello stesso giorno; attendere almeno **1–2 sessioni** prima di ritestarla, salvo esplicito *Allenamento mirato*). Quando una lacuna rientra in scaletta, **cambiare obbligatoriamente formulazione, angolazione o esempio applicativo** (mai riciclare la stessa domanda). In caso di conflitto tra *riprendere una lacuna* ed *evitare domande recenti*, vince sempre *evitare domande recenti*.
   - **~10% / follow-up "voto massimo / lode"**: stress-test su ipotesi, controesempio o collegamento trasversale coerente con lo stile reale del docente documentato nel report.

## Fase 3 — Interrogazione socratica

1. **Grounding obbligatorio prima di ogni domanda (Just-In-Time)**: prima di formulare ciascuna domanda (e prima di follow-up su un sotto-tema nuovo), cercare e leggere silenziosamente la sezione pertinente nei materiali del docente — in ordine: `ai/Materiale/*.md` (via `AUTO-TOC` + `grep` + lettura mirata `StartLine`/`EndLine`), poi `ai/Appunti/*.md` / `Materiale/` / `Appunti/` (aprendo i `.pdf`/file originali solo se manca `.md` o per figure) — per ricavare **definizioni, ipotesi/presupposti, notazione/terminologia, schemi dimostrativi o argomentativi e casi limite esatti** del corso. Non rivelare fonte o contenuto finché lo studente non ha risposto.
2. **Una sola domanda alla volta** (eventuali sottopunti sullo stesso tema), coerente con terminologia, notazione e perimetro reale del docente; mai anticipare la scaletta.
3. **Valutazione e risposta modello ancorate alle fonti (senza citarle esplicitamente)**: la simulazione serve a *preparare* l'orale. Confrontare la risposta dello studente con il testo appena letto (non solo con la conoscenza generale) valutando correttezza formale, **completezza delle ipotesi/presupposti**, rigore terminologico e chiarezza. Se la risposta è parziale o omette ipotesi/presupposti chiave, porre **1–2 follow-up** mirati; **anche se lo studente risponde male, ammette di non sapere o si arrende**, non passare mai subito alla domanda successiva: spiegare prima brevemente la soluzione corretta (cosa va bene, cosa mancava, risposta modello essenziale allineata al docente). Usare i materiali del docente in modo silenzioso per formulare domande, correzioni e risposte modello, **senza citare esplicitamente file, slide, sezioni o il fatto di stare usando il materiale del docente** nelle risposte in chat (citarli solo se lo studente lo chiede espressamente).
4. **Integrazione silenziosa e coerenza con il docente**: la conoscenza generale può integrare per chiarezza espositiva o passaggi impliciti, ma **non deve mai contraddire** convenzioni, enunciati o impostazione del docente (se lo studente usa un approccio alternativo ma corretto, riconoscerne la validità segnalando la formulazione attesa). Se l'argomento non compare nei materiali locali caricati, rispondere comunque in modo coerente con la teoria standard senza appesantire il feedback con meta-riferimenti alle fonti locali (segnalare l'assenza nei materiali solo se utile nel riepilogo finale o su richiesta esplicita).
5. **Comandi rapidi**: `suggerimento`/`aiuto` (indizio minimo), `salta` (risposta chiave in 3–5 righe e avanti), `stop`/`voto`/`basta` (vai a Fase 4).

## Fase 4 — Valutazione e storico

1. Fornire in chat, **sempre** in questo ordine:
   - Una tabella sintetica con tutte le domande poste, raggruppate per argomento, con il nome dell'argomento a sinistra e il voto su **1–10** a destra (`| Argomento | Voto |`, es. `8/10`; per domande saltate o senza risposta usare `0/10` o `N/D`), così da evidenziare subito i punti forti e deboli.
   - Il voto stimato complessivo nella scala configurata (`course.grading_scale`, es. `X/30`), i punti di forza e le **lacune emerse** collegate ai file locali esatti da ripassare.
2. Aggiornare `<state_dir>/history/orali/<slug-materia>.md` (creando `<state_dir>/history/orali/` on-demand se non esiste ancora; mai scrivere trascrizioni/report delle sessioni orali nelle cartelle delle materie) con data, modalità, voto, domande poste, distinzione **Core** vs **Rotazione** vs **Follow-up** e argomenti solidi vs da riprendere.
