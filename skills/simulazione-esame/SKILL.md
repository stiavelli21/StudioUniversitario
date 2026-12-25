---
name: simulazione-esame
description: >-
  Genera una simulazione d'esame inedita nello stile del docente in PDF (da LaTeX) con traccia e soluzioni su pagine separate e sorgente `.tex` in `Esami/Simulazioni/Sorgenti/`, basata su `report_esami.md`, verifica rigorosa e storico anti-duplicazione. Attivare quando l'utente chiede una simulazione o fac-simile.
---

# Simulazione d'Esame (LaTeX → PDF)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `state_dir`, `course.area`, `integrations`), `<Materia>/<AGENT_DOC>` e seguire `<shared_dir>/output-policy.md` e `<shared_dir>/python-verify.md`.

## Obiettivo

Generare prove d'esame originali indistinguibili dal prossimo appello reale del docente (per struttura, tono, notazione/terminologia, difficoltà e impaginazione) e portare lo studente, nell'arco di più simulazioni, a coprire l'intero programma d'esame — sfruttando `report_esami.md`, i template in `<state_dir>/templates/` e lo storico in `<state_dir>/history/simulazioni/` per evitare duplicazioni e bilanciare argomenti cardine e rotazione.

## Fase 1 — Materia, tipologia e check `report_esami.md`

1. Risolvere `<Materia>/` dalla mappa radice; leggere `<Materia>/<AGENT_DOC>` ed eventuale `<Materia>/Esami/<AGENT_DOC>` (più eventuali `INFO.md`/`INFO_*.md`).
2. Ispezionare `Materiale/`, `Appunti/` ed `Esami/` (incluse sottocartelle adattive) per rilevare tutte le tipologie di prove scritte/pratiche della materia (es. `Pretest`, `Scritto`, `Compitino`, `Casi`).
3. **Disambiguazione tipologia**: se esistono più tipologie di prove e l'utente non ha indicato quale simulare, **chiedere quale tipologia vuole affrontare** prima di procedere.
4. **Fallback**: se non esistono esami leggibili né fonti esterne configurate, **fermarsi** e chiedere all'utente se caricare un appello di riferimento o procedere con un layout universitario standard.
5. **Check obbligatorio su `<Materia>/Esami/report_esami.md`**:
   - Se `report_esami.md` non esiste, oppure manca la sezione relativa alla tipologia richiesta → **attivare automaticamente la skill `radar-esame`** per generare/completare il report prima di progettare la prova.
   - Se il report esiste, verificare dal frontmatter YAML (`dettaglio_tipologie.<Tipologia>.ultimo_appello_incluso` e `n_appelli`) se in `Esami/` sono presenti nuovi appelli della tipologia richiesta non ancora inclusi; in caso affermativo, aggiornare prima la sezione relativa con `radar-esame`.

## Fase 2 — Verifica diretta sugli appelli recenti, anti-duplicazione e campionamento 360°

1. **Verifica diretta sugli esami reali**: oltre a leggere `report_esami.md`, consultare sempre **2–3 appelli reali più recenti** preferendo `ai/Esami/*.md` (via `AUTO-TOC`) e aprendo 1–2 file originali per replicare fedelmente intestazione, font, margini, punteggi, durata, tabelle, schemi, tono delle consegne e difficoltà.
2. **Programma e mappatura fonti**: verificare in `ai/Materiale/*.md` (via `AUTO-TOC` + `grep`) o `Materiale/`/`Appunti/` che ogni quesito/esercizio rientri nel programma, individuando le sezioni pertinenti e gli eventuali svolgimenti ufficiali in `Esami/.../Soluzioni/` da consultare in Fase 4.
3. **Anti-duplicazione**: controllare `<state_dir>/history/simulazioni/<slug-materia>.md` (se esiste) e i file già presenti in `<Materia>/Esami/Simulazioni/` (inclusa l'eventuale sottocartella di tipologia): tutti i quesiti, esercizi e casi devono essere **originali** (non copiati né banalmente ri-parametrizzati).
4. **Campionamento bilanciato (Core + Copertura 360°)** usando il profilo operativo di `report_esami.md` e lo storico in `<state_dir>/history/simulazioni/<slug-materia>.md`:
   - **~60–70% Core (alta frequenza recente)**: argomenti cardine del trend recente del docente, proposti con scenari e sottocasi originali.
   - **~20–30% Rotazione (copertura 360°)**: argomenti a frequenza media/bassa o varianti meno viste dal report che **non sono ancora usciti** nelle simulazioni precedenti, così nell'arco di 4–6 prove si copre tutto il programma d'esame.
   - **~10% / 1 sottopunto "variante docente"**: piccola variante o caso limite coerente con anomalie/trappole reali segnalate nel report (mai fuori programma).

## Fase 3 — Template di stile LaTeX

- Verificare `<state_dir>/templates/<slug-materia>.tex` (oppure `<slug-materia>_<tipologia>.tex` quando la materia ha tipologie con impaginazioni diverse). Se esiste, usarlo come base estetica allineata agli appelli recenti.
- Se non esiste ancora:
  - se ci sono appelli reali in `Esami/`, estrarne la struttura e salvarla in `<state_dir>/templates/<slug-materia>.tex` (creando `<state_dir>/templates/` on-demand, senza testi d'esame);
  - se non esistono appelli reali di riferimento (fallback da Fase 1), partire dai template generici in `<skills_dir>/simulazione-esame/templates/`:
    - `default-stem-scritto.tex` per scritti/compitini quantitativi;
    - `default-stem-pretest.tex` per pretest/quiz a risposta multipla;
    - `default-discursive-prova.tex` per prove discorsive (domande aperte, casi pratici/giuridici/clinici, saggi o temi argomentativi).
- Non mettere mai template personalizzati per docente o storici in `<skills_dir>/` né in `Esami/Simulazioni/`.

## Fase 4 — Grounding sul docente, progettazione e verifica obbligatoria

1. **Grounding obbligatorio su slide, appunti e soluzioni reali**: prima di progettare testo e svolgimento/griglia di ciascun esercizio, quesito o caso (in particolare per **pretest, quiz, vero/falso, domande teoriche, casi pratici e procedimenti passo-passo**), leggere le sezioni pertinenti di `ai/Materiale/*.md` (o `Materiale/`/`Appunti/`) e, se presenti, gli svolgimenti ufficiali del docente per replicarne fedelmente **notazione/terminologia, convenzioni, definizioni, ipotesi/presupposti, metodi risolutivi o criteri di analisi e livello di formalismo**. Non sostituire il metodo del docente con approcci alternativi da manuale; se un dettaglio manca nei materiali locali, segnalarlo brevemente nel riepilogo finale senza spoilerare le soluzioni.
2. Progettare per intero ogni esercizio/quesito/caso e la relativa soluzione o griglia di correzione prima di generare il documento.
3. Seguire `<shared_dir>/python-verify.md`:
   - **Materie quantitative/STEM**: verifica obbligatoria in Python (`fractions.Fraction`/`sympy`/`scipy`/`networkx`/`numpy`) nella directory temporanea prima di scrivere il sorgente.
   - **Materie discorsive**: verificare correttezza normativa, concettuale, terminologica e coerenza tempi/punteggi.

## Fase 5 — Generazione in directory temp, nomenclatura senza data, consegna e storico

1. **Cartella di destinazione e nome file** (sempre **senza data**, solo ordinamento progressivo):
   - **Materia con più tipologie di prova**: creare/usare una sottocartella dedicata dentro `<Materia>/Esami/Simulazioni/` (es. `Scritti/`, `Pretest/`, `Compitini/`, `Casi/`) e nominare il file `Simulazione_<Tipologia>_<NN>.pdf` (es. `Simulazione_Scritto_01.pdf`, `Simulazione_Casi_01.pdf`), salvando il sorgente `.tex` unico in `<Materia>/Esami/Simulazioni/Sorgenti/<Tipologia>/Simulazione_<Tipologia>_<NN>.tex`.
   - **Materia con un solo tipo di prova**: salvare direttamente in `<Materia>/Esami/Simulazioni/` con nome `Simulazione_<NN>.pdf` (es. `Simulazione_01.pdf`, `Simulazione_02.pdf`) e il sorgente `.tex` unico in `<Materia>/Esami/Simulazioni/Sorgenti/Simulazione_<NN>.tex`.
   - Calcolare `<NN>` (`01`, `02`, `03`, ...) incrementando il massimo numero progressivo tra i file già presenti nella cartella di destinazione (riconoscendo anche eventuali file legacy `Simulazione_<NN>_<YYYY-MM-DD>.*`, senza mai rinominare file esistenti).
2. **Struttura obbligatoria su pagine separate**:
   - **Parte 1 — Traccia**: fedele allo stile del docente, senza anticipazioni sulle soluzioni.
   - **Separazione netta**: `\clearpage` con `\newif\ifshowsolutions \showsolutionstrue` nel preambolo.
   - **Parte 2 — Soluzioni / Griglia di valutazione**: svolgimento completo e motivato di ogni quesito (o soluzioni modello + griglia di valutazione per prove discorsive) racchiuso in `\ifshowsolutions ... \fi`.
3. Compilare in temp, eseguire la verifica visiva obbligatoria del PDF, copiare `.pdf` e `.tex` nelle destinazioni sopra e pulire temp secondo `<shared_dir>/output-policy.md`.
4. Aggiornare `<state_dir>/history/simulazioni/<slug-materia>.md` (creando `<state_dir>/history/simulazioni/` on-demand se non esiste ancora; registrare tipologia, nome file, data di generazione, appelli di riferimento, punteggi e argomenti coperti distinguendo **Core** vs **Rotazione** vs **Variante docente**) ed eseguire `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"` (risolvendo Python secondo `<shared_dir>/python-verify.md`).
5. Consegnare i link cliccabili al `.pdf` e al sorgente `.tex` e un breve riepilogo della struttura (tipologia, quesiti, argomenti, punteggio, durata) **senza spoilerare risultati o soluzioni** in chat.
