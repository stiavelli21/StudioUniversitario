---
name: eserciziario
description: >-
  Genera un eserciziario strutturato per tipologie d'esame su 3 livelli (L0 Fondamenta grigio, L1 Base verde, L2 Intermedio giallo scuro — leggermente sotto la difficoltà d'esame) con soluzioni sintetiche finali, sorgente salvato (PDF da LaTeX o Word `.docx` per materie discorsive) e specchio Markdown in `<Materia>/ai/Eserciziari/` per spiegazioni passo-passo su richiesta. Attivare quando l'utente chiede un eserciziario o una raccolta di esercizi, OPPURE quando chiede di spiegare, correggere o risolvere un esercizio numerato (es. "spiegami l'esercizio 2.3") di un eserciziario esistente.
---

# Eserciziario Graduale per Tipologie d'Esame + Spiegazioni Passo-Passo

Leggere prima `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `skills_dir`, `shared_dir`, `scripts_dir`, `state_dir`, `output.format`, `integrations`). Seguire scrupolosamente `<AGENT_DOC>`, `<shared_dir>/editorial-style.md`, `<shared_dir>/output-policy.md` e `<shared_dir>/python-verify.md`.

Questa skill supporta **due modalità**:
- **Modalità A — Generazione eserciziario** (quando l'utente chiede di creare/aggiornare un eserciziario su una materia o su specifici argomenti).
- **Modalità B — Spiegazione passo-passo di un esercizio** (quando l'utente chiede es. *"Spiegami l'esercizio 2.3"*, *"Non mi torna l'1.7"*, *"Come si risolve il 3.4?"*).

---

## Modalità B — Spiegazione passo-passo di un esercizio esistente

1. **Individuare l'eserciziario Markdown**:
   - Risolvere `<Materia>/` da `<AGENT_DOC>` e cercare `<Materia>/ai/Eserciziari/*.md`.
   - Se esistono più eserciziari nella materia e l'utente non ha specificato quale (né il codice `M.k` è univoco), chiedere in 1 riga a quale eserciziario si riferisce.
   - Se non esiste nessun file in `ai/Eserciziari/`, segnalarlo chiaramente e chiedere il testo dell'esercizio.
2. **Leggere la scheda dell'esercizio**:
   - Leggere l'`AUTO-TOC` in testa al `.md` (o usare `grep` su `Esercizio M.k`) e caricare solo la sezione del macro-argomento `M` e la scheda di `Esercizio M.k` (traccia esatta, soluzione sintetica, riferimenti al materiale e note di verifica).
3. **Grounding obbligatorio sul materiale del docente**:
   - Prima di spiegare, leggere le sezioni di `ai/Materiale/*.md` (via `AUTO-TOC`) — o di `Materiale/`/`Appunti/` se manca il `.md` — elencate nei riferimenti del macro-argomento.
   - Usare **esattamente** i termini, le definizioni, la notazione, le convenzioni di segno, i riferimenti normativi o il metodo risolutivo del materiale del corso.
4. **Spiegazione completa passo-passo**:
   - Richiamare brevemente la definizione/formula/norma/procedura pertinente dal materiale del corso.
   - Svolgere l'esercizio **passo dopo passo** in modo chiaro e didattico fino a riottenere la soluzione sintetica riportata nell'eserciziario (se servono passaggi intermedi numerici non già annotati, verificarli nella directory temporanea di sistema con Python secondo `<shared_dir>/python-verify.md`).
   - Chiudere con 1–2 righe sull'errore tipico da evitare o sul collegamento con la variante d'esame.

---

## Modalità A — Generazione di un nuovo eserciziario

### Fase 1 — Materia, formato, controllo esami e raccolta fonti

1. Risolvere `<Materia>/` da `<AGENT_DOC>`; leggere `<Materia>/<AGENT_DOC>`, eventuali `INFO.md` / `<Materia>/Esami/<AGENT_DOC>` / `INFO_*.md` e le integrazioni attive in `workspace.config.json`.
2. **Formato di output**:
   - Leggere `output.format` da `workspace.config.json` (o eventuale override in `<Materia>/<AGENT_DOC>`).
   - **Materie `stem` / `mixed` con formule, circuiti, grafici o algoritmi**: **`latex-pdf`** (con salvataggio del sorgente `.tex` unico autocontenuto in `Appunti/Eserciziari/Sorgenti/`).
   - **Materie puramente discorsive/umanistiche/giuridiche** (senza formule/circuiti/algoritmi significativi) oppure su richiesta esplicita dell'utente: **`.docx`**.
3. **Controllo presenza esami e fallback obbligatorio**:
   - Ispezionare `Esami/` (incluse sottocartelle adattive come `Scritti/`, `Pretest/`, `Compitini/`, `Casi/`, `Orali/`).
   - **Se NON esistono esami leggibili** (né `report_esami.md` né fonti esterne sugli esami): **fermarsi e chiedere all'utente** se preferisce **caricare prima gli appelli** oppure **procedere comunque basandosi solo sul materiale del corso**. Non iniziare la generazione senza conferma.
   - **Se esistono più tipologie di prova** (es. `Pretest`, `Scritto`, `Compitino`, `Casi`, `Orale`) e l'utente non ha indicato quale: **chiedere** su quale prova calibrare l'eserciziario (o se focalizzarsi solo su alcuni argomenti).
4. **Analisi degli esami (riutilizzo `radar-esame` + calibrazione diretta)**:
   - Se `<Materia>/Esami/report_esami.md` è presente e aggiornato per la tipologia scelta, usarlo come mappa di base delle tipologie e frequenze; se manca o non include gli appelli più recenti, attivare `radar-esame` (oppure analizzare gli **ultimi ~10 appelli reali**, o tutti se inferiori, preferendo `ai/Esami/*.md` via `AUTO-TOC`).
   - Ispezionare sempre direttamente **3–5 appelli recenti** per rilevare lunghezza media degli esercizi/quesiti, stile delle consegne, punteggi e soprattutto il **livello di difficoltà reale d'esame** (riferimento superiore che il Livello 2 non deve raggiungere).
5. **Mappatura del materiale del docente**:
   - Consultare `ai/Materiale/*.md` (via `AUTO-TOC` + `grep`) o `Materiale/`/`Appunti/` per abbinare ogni macro-argomento alle **sezioni esatte delle slide/dispense/testi** e redigere un **glossario condiviso** di simboli, definizioni, convenzioni (o riferimenti normativi/concettuali) del docente.

---

### Fase 2 — Macro-argomenti, taratura livelli e bilanciamento quantità

1. **Struttura per Macro-argomenti / Tipologie**:
   - Suddividere l'eserciziario in macro-argomenti/tipologie (`1`, `2`, ..., `K`) allineati alle tipologie reali d'esame (o ai moduli del programma se mancano gli esami).
   - **Numerazione rigorosa**: dentro il macro-argomento `M`, numerare gli esercizi progressivamente **`M.1`, `M.2`, ..., `M.N`** attraversando in continuità L0 → L1 → L2 senza resettare tra livelli (es. `1.1–1.3` in L0, `1.4–1.7` in L1, `1.8–1.10` in L2).
   - Sotto ogni titolo rosso di macro-argomento, inserire **al massimo 1–2 righe asciutte** solo se davvero utili a chiarire il perimetro del blocco (o omettere del tutto se il titolo è già autoesplicativo). **Evitare** blocchi descrittivi, spiegazioni teoriche o mini-procedure (che appartengono a `riassunto-corso` e `guida-esame-scritto`): l'eserciziario deve andare subito agli esercizi.
2. **Taratura rigorosa dei 3 livelli di difficoltà**:
   - **Livello 0 — Fondamenta** *(Grigio ardesia `#5A626A`)*: esercizi/quesiti atomici e mirati sulle basi pure dell'argomento (una singola definizione, formula, regola di segno, norma, proprietà o micro-passaggio isolato; dati puliti, nessuna trappola).
   - **Livello 1 — Base** *(Verde bosco `#2E6F40`)*: struttura già vicina a quella d'esame ma **molto accessibile** (caso standard lineare, pochi passaggi, istanze ridotte, assenza di casi degeneri o eccezioni intrecciate).
   - **Livello 2 — Intermedio** *(Giallo scuro `#967100`, distinto dall'ambra `warncol` `#9A5B13`)*: struttura **molto simile all'esame reale**, ma difficoltà **intenzionalmente leggermente inferiore all'esame** (es. un vincolo/sottopunto/nodo o una norma in meno rispetto all'appello tipico, senza incastri estremi di trappole o casi patologici multipli; la difficoltà piena d'esame è demandata a `simulazione-esame`).
3. **Quantità adattiva (inversa alla lunghezza degli esercizi d'esame)**:
   - Calibrare il numero di esercizi per macro-argomento in base alla durata/lunghezza media di quella tipologia nell'esame reale:
     | Taglia media esercizio all'esame | Es. tipici per prova reale | Target per macro-argomento | Ripartizione indicativa (L0 / L1 / L2) |
     |---|---|---|---|
     | **Breve** (quiz, V/F, micro-calcoli, domande flash) | $\ge 8$–$10$ quesiti | **12–16 esercizi** | 4 L0 · 5–6 L1 · 3–6 L2 |
     | **Medio** (problemi standard a 2–3 punti, domande strutturate) | $4$–$7$ esercizi | **8–10 esercizi** | 3 L0 · 3–4 L1 · 2–3 L2 |
     | **Lungo** (problemi articolati multi-step, casi estesi, temi) | $1$–$3$ esercizi | **5–7 esercizi** | 2 L0 · 2–3 L1 · 1–2 L2 |
   - **Varietà e originalità**: ogni esercizio deve testare un aspetto, una variante o un caso distinto (**zero esercizi fotocopia** con numeri o nomi banalmente cambiati). **Non copiare mai** testi di appelli reali, così gli esami restano intatti per le prove autonome dello studente.
   - **Equilibrio quantità / correttezza**: se la materia ha moltissimi macro-argomenti e il piano supera ~55–65 esercizi medi/lunghi complessivi, **proporre all'utente** se preferisce un volume più selettivo oppure suddividere l'eserciziario in moduli (es. `Parte1`, `Parte2`) così da mantenere una verifica impeccabile su ogni singolo esercizio.

---

### Fase 3 — Architettura a Subagenti: Separazione Autore vs Solutore/Verificatore Indipendente

Per evitare saturazione di contesto, cali di qualità negli ultimi capitoli e *confirmation bias* sulle soluzioni, **separare sempre la redazione delle tracce dalla risoluzione/verifica indipendente** e mantenere ogni blocco entro **$\le 12$–$15$ esercizi** (1 macro-argomento, o al massimo 2 se brevi).

*(Se l'ambiente/harness corrente non supporta subagenti paralleli, eseguire i due ruoli in passaggi distinti sequenziali, rileggendo solo `block_MM_tracce.*` e le fonti del corso nella fase di verifica.)*

1. **Preparazione del coordinatore (nella directory temporanea di sistema)**:
   - Cartella di build: `<temp_dir>/study-agent-kit/eserciziario/<slug-materia>/` (vedi `<shared_dir>/output-policy.md`).
   - Creare `plan.md` in temp con: mappa macro-argomenti, numerazione esatta `M.1..M.N`, target L0/L1/L2, riferimenti alle sezioni di `ai/Materiale/` e **glossario/convenzioni esatte del docente**.
   - Per `latex-pdf`, scrivere una sola volta `preamble.tex` in temp conforme a `<shared_dir>/editorial-style.md` (Sez. 6).
2. **Step A — Autori (solo tracce)**:
   - Se ci sono $\ge 2$ blocchi e l'harness supporta subagenti, lanciarli in parallelo; per un singolo blocco piccolo ($\le 12$ esercizi) può redigere le tracce direttamente il coordinatore.
   - Ogni Autore legge **solo** le sezioni assegnate di `ai/Materiale/` (o `Materiale/`/`Appunti/`) + `plan.md`, redige l'eventuale nota di perimetro (0–2 righe) e tutte le tracce L0/L1/L2 (verificando che L2 resti sotto la difficoltà piena d'esame e che i dati siano sensati), e salva in temp `block_MM_tracce.tex` (o `block_MM_tracce.md` per `.docx`). **Non** produce le soluzioni definitive.
3. **Step B — Solutori/Verificatori Indipendenti (*blind solver*, sempre separato dall'Autore)**:
   - Per **ogni** blocco (anche quando c'è un solo blocco!), lanciare un Solutore/Verificatore distinto passando **solo** `block_MM_tracce.*`, il glossario del docente e i riferimenti al materiale (**nessuna soluzione preconfezionata**).
   - Il Solutore/Verificatore deve:
     1. Risolvere **da zero** ogni esercizio `M.k`:
        - **Esercizi quantitativi, algoritmici o di codice**: eseguire obbligatoriamente script di verifica in `<temp_dir>/study-agent-kit/verify/` secondo `<shared_dir>/python-verify.md` (aritmetica esatta `Fraction`/`sympy`, controllo incrociato indipendente sostituendo i risultati nei vincoli/equazioni originali, verifica sintassi/esecuzione per codice) facendo **stampare direttamente da Python** i frammenti LaTeX/testo delle soluzioni sintetiche.
        - **Domande discorsive / teoriche / casi**: verificare ogni quesito direttamente sulle fonti del corso (zero citazioni a memoria) e formulare la soluzione sintetica come **1 riga di 2–4 parole chiave / punti essenziali**.
     2. Segnalare subito qualsiasi **traccia ambigua, ipotesi mancante, calcolo sproporzionato o esercizio L2 troppo vicino/superiore all'esame reale**.
     3. Scrivere in temp:
        - `block_MM_soluzioni.tex` (o `.md` per `.docx`: solo le righe sintetiche `M.k`, zero svolgimenti);
        - `block_MM_ai.md` (scheda per ogni `M.k` con: traccia identica, livello, soluzione sintetica identica, **note/passaggi di verifica Python o punti chiave dalle fonti** e riferimenti `ai/Materiale/`).
4. **Step C — Riconciliazione mirata**:
   - Se un Solutore segnala tracce difettose o mal tarate, correggere solo quelle tracce e ri-verificarle prima dell'assemblaggio finale.

---

### Fase 4 — Impaginazione, compilazione e verifica visiva

#### Struttura visiva comune (PDF e DOCX)
1. **Intestazione centrata** secondo `<shared_dir>/editorial-style.md` (materia in MAIUSCOLO rosso, titolo `Eserciziario` rosso, sottotitolo blu, indice/sommario tra due filetti orizzontali). **Nessuna legenda dei livelli** né paragrafo introduttivo prima del primo macro-argomento: dopo l'indice/sommario si inizia direttamente con la prima sezione.
2. **Corpo per Macro-argomenti**:
   - Titolo di sezione (`\section` / `Heading 1`) in rosso spento (`#9E2A2B`) per ogni tipologia/macro-argomento.
   - Testo introduttivo sotto il titolo **assente oppure limitato a 1–2 righe essenziali** (nessuna mini-lezione o spiegazione di metodo).
   - 3 blocchi ordinati (**Livello 0 — Fondamenta** in `#5A626A`, **Livello 1 — Base** in `#2E6F40`, **Livello 2 — Intermedio** in `#967100`) con intestazione colorata sobria e filetto leggero (zero box pieni invasivi).
   - Esercizi numerati **`Esercizio M.k`** in grassetto, senza suggerimenti né svolgimenti inline.
3. **Sezione finale `Soluzioni`** (dopo `\clearpage` / interruzione di pagina):
   - Elenco leggero e compatto raggruppato per macro-argomento (`1.1` risultato; `1.2` risultato; … — eventualmente in 2 colonne con `multicol` se le soluzioni sono brevi).
   - **Soluzioni strettamente sintetiche e pulite**: solo il risultato finale (o risposta secca V/F/lettera, oppure 2–4 parole chiave su 1 riga per domande aperte discorsive), evitando parentesi ridondanti o mini-spiegazioni. **Mai** inserire svolgimenti estesi.
   - **Divieto di riferimenti interni all'IA**: nel documento destinato allo studente (`.pdf`/`.docx`) **non menzionare mai** lo specchio Markdown, `ai/Eserciziari/`, l'IA, Python o meccanismi interni degli agenti.

#### Percorso `latex-pdf`
1. Assemblare in temp un **unico `.tex` autocontenuto** (`preamble.tex` + `block_01_tracce.tex`... + `\clearpage` + sezione Soluzioni con `block_01_soluzioni.tex`... + `\end{document}`), controllando assenza di `\label` duplicate, macro non definite e coerenza della numerazione `M.k`.
2. Seguire `<shared_dir>/output-policy.md`: compilare in temp (2 passaggi per `\tableofcontents`/`LastPage`), eseguire la **verifica visiva obbligatoria** (tutte le pagine se $\le 10$ pp., log-driven + pagine campione e confini blocco se $> 10$ pp.).

#### Percorso `docx`
1. Generare il `.docx` in `<temp_dir>/study-agent-kit/eserciziario/<slug-materia>/` via script Python (`python-docx`) riproducendo fedelmente la stessa gerarchia cromatica (`#9E2A2B`, `#1D4E89`, `#5A626A`, `#2E6F40`, `#967100`), margini puliti, interruzione di pagina prima delle Soluzioni e piè di pagina con numero pagina.
2. Se `python-docx` non è disponibile, chiedere conferma all'utente se installarlo oppure generare il PDF via LaTeX.
3. Seguire `<shared_dir>/output-policy.md` Sez. 3 per validare programmaticamente (e visivamente via LibreOffice se disponibile) che il `.docx` contenga tutte le sezioni, tutti gli esercizi `M.k` e tutte le soluzioni corrispondenti prima della copia a destinazione.

---

### Fase 5 — Specchio Markdown per l'IA (`<Materia>/ai/Eserciziari/`) e check 1:1

Solo **dopo** che il documento finale (`.pdf` o `.docx`) è stato validato:
1. Assemblare in temp il file `Eserciziario_<slug>.md` dai `block_MM_ai.md` definitivi con:
   - frontmatter YAML (`materia`, `tipologia_esame`, `source_file: Appunti/Eserciziari/<nome-file>`, `totale_esercizi`);
   - per ogni macro-argomento `## M. <Titolo>`: elenco puntuale delle **sezioni di `ai/Materiale/`** (o `Materiale/`) usate + eventuale nota di perimetro;
   - per ogni esercizio `### Esercizio M.k — Livello <0|1|2>`: **Traccia** (identica al PDF/DOCX), **Soluzione sintetica** (identica al PDF/DOCX) e **Note di svolgimento / verifica** (passaggi verificati dal Solutore/Python o concetti chiave dalle fonti).
2. **Verifica automatica di allineamento 1:1 (script Python in temp)**: controllare che l'insieme dei codici `M.k` presenti nel `.tex` (o `.docx`) coincida esattamente con quello nella sezione Soluzioni e con quello nel `.md` (nessun esercizio mancante, duplicato o disallineato).

---

### Fase 6 — Consegna, pulizia e aggiornamento inventario

1. **Destinazioni on-demand**:
   - **Documento utente**: `<Materia>/Appunti/Eserciziari/Eserciziario_<slug>.pdf` *(o `.docx`)* — includere `_<Tipologia>` se la materia ha più tipologie di prova (es. `Eserciziario_Scritto_<slug>.pdf`) o `_<modulo>` se mirato a una parte del corso;
   - **Sorgente LaTeX unico** *(solo per PDF)*: `<Materia>/Appunti/Eserciziari/Sorgenti/Eserciziario_<slug>.tex`;
   - **Specchio Markdown IA**: `<Materia>/ai/Eserciziari/Eserciziario_<slug>.md`.
2. Generare l'`AUTO-TOC` sul `.md` appena salvato eseguendo (risolvendo Python secondo `<shared_dir>/python-verify.md`):
   `<python> <scripts_dir>/update_toc.py "<percorso-completo-del-md>"`
3. Eliminare immediatamente tutte le directory temporanee create in `<temp_dir>/study-agent-kit/`.
4. Se `<Materia>/<AGENT_DOC>` esiste, aggiornare l'inventario:
   `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"`
5. Rispondere all'utente con:
   - link al `.pdf`/`.docx` (e `.tex` se presente);
   - tabella sintetica dei macro-argomenti con conteggio esercizi (L0 / L1 / L2 / Totale) e fonti/appelli usati;
   - nota finale che lo specchio IA è pronto e che può chiedere in qualsiasi momento *"Spiegami l'esercizio M.k"* per ottenere lo svolgimento passo-passo basato sul materiale del docente.
