---
name: riassunto-corso
description: >-
  Genera riassunti LaTeX → PDF su 3 livelli (L1 Mappa, L2 Struttura, L3 Completo) in `<Materia>/Appunti/Riassunti/<Livello>/` con sorgente `.tex` unico in `Sorgenti/<Livello>/`. Attivare quando l'utente chiede riassunti, sintesi o dispense.
---

# Riassunti del Corso a 3 Livelli (LaTeX → PDF)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `course.area`, `integrations`), `<Materia>/<AGENT_DOC>` e seguire `<shared_dir>/output-policy.md`, `<shared_dir>/editorial-style.md` e (per esempi numerici o riferimenti svolti ex novo) `<shared_dir>/python-verify.md`.

## Obiettivo

Trasformare i materiali del corso in dispense pulite, fedeli alla notazione/terminologia del docente e prive di verbosità, calibrate sulla fase di studio dello studente (`L1` primo orientamento da zero, `L2` ossatura operativa, `L3` padronanza completa) senza mai gonfiare contenuti scarichi né tagliare nozioni portanti.

## 3 Livelli di dettaglio (calibrazione sulla densità informativa)

Se il livello (`L1`, `L2`, `L3`) non è esplicito, **chiedere prima in chat** riassumendo le 3 opzioni in 1 riga ciascuna. Lunghezza e numero di sezioni seguono la **densità informativa reale** (zero verbosità, mai gonfiare slide scarne né tagliare nozioni portanti in `L3`).

| Livello | Uso | Cosa include (STEM e Umanistiche) | Cosa esclude |
|---|---|---|---|
| **`L1 — Mappa`** | Primo approccio da zero (1–2h) | Spiegazione intuitiva per chi non ha mai studiato l'argomento: architettura, macro-blocchi, collegamenti, a cosa serve ogni concetto/istituto, termini tecnici chiariti in parole semplici, micro-esempi/analogie brevi | Dimostrazioni, formule secondarie, conti, esercizi/casi articolati, gergo non spiegato |
| **`L2 — Struttura`** | Ossatura operativa (2–4gg) | Definizioni chiave, enunciati/norme con ipotesi/presupposti, formule/principi, idea algoritmi, confronti, link esami | Dimostrazioni estese, algebra lunga, casi articolati |
| **`L3 — Completo`** | Padronanza totale (4–5 sett.) | Tutto senza tagli: definizioni formali, teoremi/norme con **tutte le ipotesi/presupposti** e dimostrazioni o ratio portanti, algoritmi passo-passo, esempi/casi svolti, trappole d'esame | Prosa riempitiva, ripetizioni, concetti assenti nelle fonti |

### Principi di scrittura per `L1 — Mappa` (approccio "primo benvenuto")

- **Destinatario a conoscenza zero**: scrivere come se ci si rivolgesse a qualcuno che incontra per la prima volta quell'argomento o quella materia. `L1` è il primo benvenuto allo studio: serve a orientarsi e capire il quadro prima di approfondire, non è uno schema telegrafico per chi ha già studiato.
- **Sintesi al servizio della chiarezza**: condensare il materiale senza mai tagliare ciò che serve a farlo capire. Meglio 2–3 frasi scorrevoli che spiegano *cos'è* un concetto e *perché esiste* piuttosto che una riga compressa all'osso ma criptica.
- **Nessun termine dato per scontato**: ogni termine tecnico, sigla, notazione o categoria giuridica/scientifica introdotta va tradotta subito in linguaggio accessibile, chiarendo quale problema risolve e come si collega ai blocchi precedenti e successivi.
- **Intuizione prima del formalismo**: privilegiare il filo logico (problema/contesto → idea/ratio → soluzione) e, davanti a concetti astratti, usare una micro-analogia o un esempio lampo di 1–2 righe invece di definizioni formali a freddo.
- **Confine con `L2`/`L3`**: lasciare fuori dimostrazioni, casi particolari, calcoli ed esercizi svolti; al termine della lettura di `L1`, lo studente deve avere chiaro *di cosa parla la materia, a cosa servono i suoi concetti principali e come stanno insieme*.

## Fase 1 — Perimetro, riutilizzo `L1` e lettura per sezioni

1. Individuare `<Materia>/` dalla mappa radice e leggere `<Materia>/<AGENT_DOC>` (più eventuale `<Materia>/INFO.md`).
2. Confermare livello (`L1`/`L2`/`L3`) e fonti (`Materiale/`, `Appunti/`, `.gdoc` via `gdrive`/`gdocs` se abilitati).
3. **Riutilizzo `L1`**: per `L2`/`L3`, se esiste già un `L1` sullo stesso perimetro (`Appunti/Riassunti/L1_Mappa/` o `Sorgenti/L1_Mappa/`), leggerlo prima e riutilizzarne l'ossatura.
4. **Modularità**: per corsi estesi (`L3` o `L2` multi-modulo), chiedere se preferisce un file unico (`Riassunto_<Liv>_<slug>`) o 1 file per modulo (`Riassunto_<Liv>_01_<slug>`).
5. **Lettura fonti**: preferire sempre `ai/**/*.md`, leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie (usando `grep` se un argomento del programma non figura esplicitamente nei titoli dell'indice). Aprire il `.pdf` solo se manca `.md` o per `[FIGURA / SCHEMA]`; per PDF > 20 MB senza `.md`, leggere per intervalli.

## Fase 2 — Strategia di generazione

- **Materiale contenuto o `L1`**: lavorare in un solo contesto senza subagenti.
- **Materiale esteso/denso (`L2`/`L3`)**: usare Map-Reduce nella directory temporanea di sistema (`study-agent-kit/riassunto-corso/<slug>/`):
  1. Il coordinatore prepara una sola volta `preamble.tex` (scegliendo il profilo completo o discorsivo leggero secondo `<shared_dir>/output-policy.md`, con gli ambienti editoriali puliti adattati alla materia: es. `definizione`, `teorema` / `principio` con filetto laterale grigio, `proposizione`/`corollario`, `dimostrazione`, `algoritmo` / `schema`, `esempio` / `caso`, `notaatt` solo per casi eccezionali), più un breve **glossario di notazione e terminologia condiviso** (simboli, termini e convenzioni esatte del docente) da passare identico a tutti i subagenti.
  2. Dividere per moduli/chunk proporzionati alla densità (per `L3`: ~30–60 slide standard o 10–20 pagine fitte per chunk), tagliando preferibilmente su confini di capitolo/sezione (con 1–2 pagine di contesto ai confini se un teorema/argomento/algoritmo è a cavallo e assegnazione univoca); delegare ai subagenti in parallelo se supportati, altrimenti elaborare un chunk alla volta in temp.
  3. Ogni subagente legge solo le proprie fonti, rispetta il glossario condiviso e scrive `chunk_NN.tex` (solo corpo); il coordinatore concatena i frammenti via script nella directory temp senza rileggere tutte le fonti ed esegue un controllo sistematico sul `.tex` assemblato (assenza di `\label` duplicate o macro mancanti, uniformità della notazione/terminologia e assenza di salti/ripetizioni ai confini tra chunk).

## Fase 3 — Destinazione e stile

- **Sottocartelle di livello on-demand**: creare **solo** quelle del livello generato: `Appunti/Riassunti/L1_Mappa/`, `L2_Struttura/` o `L3_Completo/` per il `.pdf` finale, e `Appunti/Riassunti/Sorgenti/<Livello>/` per l'unico sorgente `.tex` autocontenuto.
- **Standard editoriale comune**: seguire integralmente `<shared_dir>/editorial-style.md` (separazione navigazione/contenuto, zero box colorati invasivi, Palatino, etichette in maiuscoletto grassetto, indice cliccabile in nero).
- **Regole specifiche per `riassunto-corso` su intestazione e testatina**:
  - **Nessuna riga grigia di metadati**: non inserire mai righe con `Materia`, `Livello` o `Fonte` sotto il titolo né `Fonte:` nel piè di pagina; il documento deve presentarsi come un semplice riassunto pulito.
  - **Nessuna sigla di livello esplicita nel documento**: non scrivere mai `L1`, `L2`, `L3` o `Livello ...` né nell'intestazione né in testatina/metadati del file; esprimere il livello di dettaglio **a parole** nel sottotitolo blu, seguito da `:` e dagli argomenti principali in poche parole:
    - `L1` → `Mappa Concettuale: <argomenti principali>`
    - `L2` → `Riassunto Strutturato: <argomenti principali>`
    - `L3` → `Riassunto Completo: <argomenti principali>` (o `Riassunto Dettagliato: ...`)
  - **Gerarchia e centratura del titolo** (centrato rispetto alla pagina):
    - **Modulo/argomento**: in cima il nome della materia in **MAIUSCOLO**, rosso (`#9E2A2B`) e grassetto; sotto il titolo del riassunto/modulo in rosso (`#9E2A2B`) e grassetto; sotto il sottotitolo in blu (`#1D4E89`) e grassetto, leggermente più piccolo del titolo (`<Livello a parole>: <argomenti principali>`).
    - **Intera materia**: un'unica riga di titolo in **MAIUSCOLO**, rosso (`#9E2A2B`) e grassetto con il solo nome della materia, seguita dal sottotitolo blu e grassetto.
  - **Separazione e Indice**: chiudere l'intestazione con una linea orizzontale, inserire subito l'**indice** (`\tableofcontents` sempre in nero cliccabile), chiudere con una seconda linea orizzontale e far iniziare subito dopo il riassunto vero e proprio.
  - **Testatina e piè di pagina**: testatina pulita (nome materia a sinistra, titolo modulo o livello a parole a destra) e piè di pagina con sola numerazione `Pagina N di Tot`.

## Fase 4 — Build, verifica, inventario e consegna

1. Compilare in temp, eseguire la verifica visiva obbligatoria del PDF, copiare `.pdf` e `.tex` a destinazione e pulire la directory temporanea secondo `<shared_dir>/output-policy.md`.
2. Eseguire `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"` (risolvendo Python secondo `<shared_dir>/python-verify.md`).
3. Consegnare i link cliccabili al `.pdf` e al sorgente `.tex`, livello generato, fonti coperte, mappa sezioni e numero di pagine.
