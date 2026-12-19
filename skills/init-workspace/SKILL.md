---
name: init-workspace
description: >-
  Wizard iniziale semplice e guidato per configurare il workspace di studio (corso di studi, organizzazione e materie), deducendo automaticamente assistente AI, formato dei documenti e sigle. Attivare al primo avvio o quando si aggiunge un nuovo anno o periodo.
---

# Inizializzazione Workspace (`init-workspace`)

Seguire tutte le fasi in ordine. Non scrivere né modificare cartelle finché l'utente non conferma l'anteprima nella Fase 3.

## Stile e standard del dialogo di inizializzazione

Applicare queste regole **sempre** quando ci si rivolge all'utente durante la configurazione:

1. **Accessibilità universale**: usare un tono naturale, diretto e comprensibile da chiunque, anche da chi non ha competenze informatiche. **Non usare gergo tecnico** nelle domande (evitare termini come *harness*, *directory `.`*, *override*, *scaffolding*, *MCP*, *STEM/discursive*, *LaTeX/DOCX*, *schema*, *flag*).
2. **Sintetiche ma inequivocabili**: ogni domanda deve essere breve (1–2 righe), ma far capire chiaramente *che cosa* serve sapere e *come* rispondere.
3. **Esempi concreti generati sul momento**: accompagnare ogni domanda non ovvia (in particolare corso di studi, organizzazione nel tempo e materie) con 1–2 brevi esempi chiarificatori e naturali inventati contestualmente per mostrare il tipo di risposta attesa. Non dipendere da liste preconfezionate: scegliere esempi brevi, vari e facili da capire al volo.
4. **Un unico blocco leggero e ben distanziato**: raggruppare le poche domande necessarie in un solo messaggio, formattando **ogni domanda come sezione autonoma con un piccolo titolo Markdown** (`#### 1. ...`, `#### 2. ...`) separato da una riga vuota, evitando elenchi compatti `1. ` e blocchi citazione `>` che molte interfacce schiacciano visivamente.
5. **Divieto di chiedere ciò che l'IA deve dedurre**:
   - **Non chiedere mai** in che formato creare i file (`latex-pdf` o `docx`), né se il corso o le materie siano scientifiche, umanistiche o miste: è l'IA a dedurlo automaticamente dal corso di studi e dalla natura di ogni singola materia.
   - **Non chiedere** sigle o abbreviazioni delle materie: rassicurare esplicitamente l'utente che non servono perché le genererà l'IA.
   - **Non chiedere** dettagli tecnici già rilevabili automaticamente (sistema operativo, posizione locale o cloud, cartella radice `.`, scala voti standard).

## Fase 0 — Rilevamento silenzioso

1. Verificare se esiste `workspace.config.json`: se presente, leggerlo e chiedere in parole semplici se vuole aggiungere nuovi anni, periodi o materie (vai alla Fase 1, saltando le domande già note) oppure modificare le impostazioni esistenti. Controllare anche eventuali cartelle preesistenti per non sovrascrivere nulla.
2. Rilevare automaticamente senza chiedere all'utente:
   - Sistema operativo (`windows` / `macos` / `linux`).
   - Compilatori LaTeX disponibili (`tectonic` nel `PATH` o su Windows `%LOCALAPPDATA%\Programs\tectonic\tectonic.exe`, `xelatex`, `lualatex`, `pdflatex`), Python 3 (`python3`/`python`/`py` + modulo `docx`) e `pandoc`.
   - `storage` dal percorso della cartella corrente (`google-drive` se dentro un percorso Drive, `other-cloud` se OneDrive/Dropbox/iCloud, altrimenti `local`).
   - `harness` corrente, se chiaramente identificabile dal proprio ambiente di esecuzione.
   - Eventuali strumenti esterni già connessi o disponibili (`gdrive`/`gdocs`, `notebooklm-mcp`).

## Fase 1 — Domande essenziali (unico turno)

Porre all'utente in un **solo messaggio** poche domande chiare, formattate come **sezioni autonome con piccoli titoli Markdown** (`#### 1. ...`, `#### 2. ...`) separati da una riga vuota (evitando elenchi `1. ` e blocchi citazione `>`), rispettando lo stile definito sopra:

1. **Assistente AI (approccio ibrido, senza usare la parola "harness")**:
   - *Se in Fase 0 l'IA riconosce con certezza l'ambiente in cui sta girando*, proporre la conferma chiedendo se l'utente userà solo quello oppure anche altri sulla stessa cartella (con brevi esempi chiarificatori).
   - *Se non è sicura*, chiedere direttamente quale assistente AI (o quali) l'utente userà sulla cartella, accompagnando la domanda con brevi esempi chiarificatori generati sul momento.

2. **Corso di studi**: chiedere quale corso frequenta (e, se ha piacere, il livello e l'istituto/università), includendo un paio di brevi esempi chiarificatori generati sul momento.

3. **Organizzazione del percorso e materie**: chiedere:
   - come vuole suddividere il percorso nel tempo (anni, semestri, trimestri, moduli, oppure senza suddivisioni), accompagnando la domanda con un breve esempio;
   - quali materie vuole inserire subito, **specificando chiaramente di indicare per ciascuna il relativo periodo** (anno, semestre, ecc. se usati) e **chiarendo esplicitamente che non serve indicare alcuna sigla**, perché la genererà l'IA.

4. **Personalizzazioni facoltative (1–2 righe, solo se utili)**:
   - menzionare brevemente che per ogni materia verranno create di default le cartelle `Materiale`, `Appunti` ed `Esami` (mentre riassunti, simulazioni, guide e file interni nascono da soli quando servono), chiedendo se vuole aggiungerne altre;
   - se in Fase 0 è stato rilevato l'uso di strumenti esterni come Google Drive o NotebookLM, chiedere con parole semplici se desidera collegarli.

Se la risposta dell'utente è incompleta o ambigua (es. manca il periodo di una materia pur avendo scelto anni/semestri), fare una sola breve domanda mirata di chiarimento prima della Fase 3.

## Fase 2 — Deduzione automatica (silenziosa)

Senza porre ulteriori domande tecniche all'utente, determinare automaticamente:

1. **Area del corso e formato predefinito**:
   - Classificare `course.area` (`stem`, `discursive` o `mixed`) in base al corso di studi indicato.
   - Impostare `output.format` predefinito (`latex-pdf` per corsi `stem` e corsi `mixed` a prevalenza quantitativa; `docx` per corsi `discursive` e corsi `mixed` a prevalenza discorsiva).
2. **Formato specifico per singola materia** (indipendente dall'area generale del corso):
   - Materie quantitative, tecniche, con formule, grafici o codice → `latex-pdf`.
   - Materie discorsive, giuridiche, storico-letterarie o argomentative → `docx`.
   - Mantenere `output.allow_subject_override = true` così l'utente può comunque cambiarlo in qualsiasi momento.
3. **Sigle / alias**: generare automaticamente sigle brevi, chiare e univoche per ciascuna materia.
4. **Nomenclatura rigorosa di anni e periodi**:
   - **Anni**: usare **sempre e rigorosamente** il formato ordinale `<N>° Anno` con il simbolo `°` (es. `1° Anno`, `2° Anno`, `3° Anno`, `4° Anno`, `5° Anno`; mai `Anno 1`, `Primo Anno`, `PRIMO anno`, `1o Anno`).
   - **Periodi**: usare **sempre e rigorosamente** lo stesso formato `<N>° <Periodo>` (`1° Semestre`, `2° Semestre`, `1° Trimestre`, `2° Trimestre`, `1° Quadrimestre`, `2° Quadrimestre`, `1° Modulo`, `2° Modulo`, ...).
5. **Parametri di sistema**:
   - `grading_scale`: dedurre dal livello/contesto (`30` per università italiana, `10` per scuola superiore, altrimenti valore standard adeguato).
   - `workspace_root`: default `.` (salvo esplicita preferenza diversa dell'utente).
   - `harness` e relativi percorsi:
     - `Antigravity` / `Gemini CLI` → `GEMINI.md`, `.agents/skills`, `.agents/shared`, `.agents/scripts`, `.agents/state`
     - `Claude Code` → `CLAUDE.md`, `.claude/skills`, `.claude/shared`, `.claude/scripts`, `.claude/state`
     - `Cursor` → `.cursor/rules/workspace.mdc` + `AGENTS.md`, `.cursor/skills`, `.cursor/shared`, `.cursor/scripts`, `.cursor/state`
     - `OpenAI Codex` → `AGENTS.md`, `.agents/skills`, `.agents/shared`, `.agents/scripts`, `.agents/state`
     - `Altro / Multi-harness` → `AGENTS.md` (o nome scelto), `skills`, `shared`, `scripts`, `.study-state`

## Fase 3 — Anteprima (Dry-Run) e Conferma

Presentare in modo chiaro, leggibile e senza gergo inutile:
- **Riepilogo della configurazione dedotta**: corso, livello/istituto, scala voti, posizione e assistente rilevati, elenco materie con **sigla generata** e **formato scelto automaticamente** (es. PDF per materie con formule/calcoli, Word per materie discorsive), più quali strumenti risultano già pronti sul PC (PDF/LaTeX, Word/Python, eventuali collegamenti).
- **Struttura cartelle e file da creare** (senza cartelle di stato vuote: `<state_dir>/` nascerà on-demand solo al primo utilizzo di simulazioni o Feynman Coach), eventuale pulizia dei file di avvio degli altri assistenti e opzione per rimuovere `README.md`/`LICENSE` se la cartella è privata.
- Una riga chiara finale in cui si invita l'utente a confermare oppure a segnalare qualsiasi modifica (es. cambiare il formato di una materia, una sigla o aggiungere una cartella). Chiedere conferma esplicita prima di scrivere su disco.

## Fase 4 — Scaffolding deterministico e Consegna

Eseguire lo scaffolding in modo affidabile tramite lo script `scripts/init_workspace.py` (evitando spostamenti manuali file per file):

1. Scrivere nella directory temporanea di sistema (es. `%TEMP%\init_spec.json` su Windows o `/tmp/init_spec.json` su macOS/Linux) un file JSON conforme a `templates/workspace.config.schema.json` con le chiavi aggiuntive:
   - `remove_template_docs` (`true` solo se l'utente ha confermato di voler rimuovere `README.md`/`LICENSE`);
   - `create_info_md: true` (crea `<Materia>/INFO.md` da `templates/info-materia.md.tmpl` per ogni materia);
   - `subjects`: lista di oggetti `{ "name", "alias", "year", "period", "format" }` rispettando rigorosamente `<N>° Anno` e `<N>° <Periodo>`.
2. Eseguire (risolvendo Python secondo `shared/python-verify.md`, inclusa l'installazione assistita con conferma se Python manca; se l'utente rifiuta o non ha permessi di installazione, eseguire comunque lo scaffolding creando cartelle e file direttamente senza script):
   `<python> scripts/init_workspace.py --spec <temp>/init_spec.json`
   Lo script scrive `workspace.config.json`, sposta `skills/`, `shared/`, `scripts/` nelle cartelle target (`skills_dir`, `shared_dir`, `scripts_dir`), compila `<AGENT_DOC>` radice (e `.cursor/rules/workspace.mdc` per Cursor), rimuove gli stub inutilizzati, crea le materie con `<AGENT_DOC>` + `INFO.md` (senza creare `<state_dir>/` che nasce on-demand) ed esegue `update_inventory.py --all`.
3. Eliminare il file temporaneo `init_spec.json`.
4. Aggiornare `.gitignore` se l'utente vuole escludere anche le cartelle anno/configurazione, poi consegnare i link a `workspace.config.json` e `<AGENT_DOC>` con 3 passi rapidi per iniziare.
