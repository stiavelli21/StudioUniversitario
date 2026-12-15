---
name: riassunto-corso
description: >-
  Genera riassunti su 3 livelli (L1 Mappa, L2 Struttura, L3 Completo) in PDF (LaTeX) o Word (.docx) dentro `<Materia>/Appunti/Riassunti/<Livello>/`. Attivare quando l'utente chiede riassunti, sintesi o dispense.
---

# Riassunti del Corso a 3 Livelli (`latex-pdf` o `docx`)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`, `output.format`, `integrations`), `<Materia>/<AGENT_DOC>` (eventuale override formato) e seguire `<shared_dir>/output-policy.md` e (per esempi numerici o riferimenti svolti ex novo) `<shared_dir>/python-verify.md`.

## 3 Livelli di dettaglio (calibrazione sulla densità informativa)

Se il livello (`L1`, `L2`, `L3`) non è esplicito, **chiedere prima in chat** riassumendo le 3 opzioni in 1 riga ciascuna. Lunghezza e numero di sezioni seguono la **densità informativa reale** (zero verbosità, mai gonfiare slide scarne né tagliare nozioni portanti in `L3`).

| Livello | Uso | Cosa include (STEM e Umanistiche) | Cosa esclude |
|---|---|---|---|
| **`L1 — Mappa`** | Visione d'insieme (1–2h) | Architettura, macro-blocchi, dipendenze, concetti/teoremi/istituti in 1 riga | Dimostrazioni, formule secondarie, conti, esempi |
| **`L2 — Struttura`** | Ossatura operativa (2–4gg) | Definizioni chiave, enunciati/norme con ipotesi/presupposti, formule/principi, idea algoritmi, confronti, link esami | Dimostrazioni estese, algebra lunga, casi articolati |
| **`L3 — Completo`** | Padronanza totale (4–5 sett.) | Tutto senza tagli: definizioni formali, teoremi/norme con **tutte le ipotesi/presupposti** e dimostrazioni o ratio portanti, algoritmi passo-passo, esempi/casi svolti, trappole d'esame | Prosa riempitiva, ripetizioni, concetti assenti nelle fonti |

## Fase 1 — Perimetro, riutilizzo `L1` e lettura per sezioni

1. Individuare `<Materia>/` dalla mappa radice e leggere `<Materia>/<AGENT_DOC>`.
2. Confermare livello (`L1`/`L2`/`L3`) e fonti (`Slide/`, `Appunti/`, `.gdoc` via `gdrive`/`gdocs` se abilitati).
3. **Riutilizzo `L1`**: per `L2`/`L3`, se esiste già un `L1` sullo stesso perimetro (`Appunti/Riassunti/L1_Mappa/` o `Sorgenti/L1_Mappa/`), leggerlo prima e riutilizzarne l'ossatura.
4. **Modularità**: per corsi estesi (`L3` o `L2` multi-modulo), chiedere se preferisce un file unico (`Riassunto_<Liv>_<slug>`) o 1 file per modulo (`Riassunto_<Liv>_01_<slug>`).
5. **Lettura fonti**: preferire sempre `ai/**/*.md`, leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie (usando `grep` se un argomento del programma non figura esplicitamente nei titoli dell'indice). Aprire il `.pdf` solo se manca `.md` o per `[FIGURA / SCHEMA]`; per PDF > 20 MB senza `.md`, leggere per intervalli.

## Fase 2 — Strategia di generazione

- **Materiale contenuto o `L1`**: lavorare in un solo contesto senza subagenti.
- **Materiale esteso/denso (`L2`/`L3`)**: usare Map-Reduce nella directory temporanea di sistema (`study-agent-kit/riassunto-corso/<slug>/`):
  1. Il coordinatore prepara una sola volta `preamble.tex` (con gli ambienti editoriali puliti: `definizione`, `teorema` con filetto laterale grigio, `proposizione`/`corollario`, `dimostrazione`, `algoritmo`, `esempio`, `notaatt` solo per casi eccezionali — adattati alla materia) oppure il template/helper `.docx`, più un breve **glossario di notazione condiviso** (simboli e convenzioni esatte del docente) da passare identico a tutti i subagenti.
  2. Dividere per moduli/chunk proporzionati alla densità (per `L3`: ~30–60 slide standard o 10–20 pagine fitte per chunk), tagliando preferibilmente su confini di capitolo/sezione (con 1–2 pagine di contesto ai confini se un teorema/argoritmo è a cavallo e assegnazione univoca); delegare ai subagenti in parallelo se supportati, altrimenti elaborare un chunk alla volta in temp.
  3. Ogni subagente legge solo le proprie fonti, rispetta il glossario condiviso e scrive `chunk_NN` (solo corpo); il coordinatore concatena i frammenti via script nella directory temp senza rileggere tutte le slide ed esegue un controllo sistematico sul file assemblato (assenza di `\label` duplicate o macro mancanti, uniformità della notazione e assenza di salti/ripetizioni ai confini tra chunk).

## Fase 3 — Destinazione e stile

- **Sottocartelle di livello on-demand**: creare **solo** quella del livello generato: `Appunti/Riassunti/L1_Mappa/`, `L2_Struttura/` o `L3_Completo/` (e `Sorgenti/<Livello>/` solo per `latex-pdf`, con un unico `.tex` autocontenuto).
- **Standard editoriale comune (niente riquadri colorati invasivi)**:
  - **Separazione navigazione / contenuto**: usare i colori solo per l'orientamento strutturale e mantenere il corpo in **nero e scala di grigi**, così da non abituare l'occhio e preservare il risalto:
    - **Rosso spento (`#9E2A2B`)**: solo titolo principale e macroargomenti (`\section` / `Heading 1`).
    - **Blu sobrio (`#1D4E89`)**: solo sottotitolo e sottoargomenti (`\subsection`/`\subsubsection` / `Heading 2-3`).
    - **Nero e grigi**: tutto il resto, inclusi **indice/sommario** (voci in nero, cliccabili), grassetti chiave ed etichette in **maiuscoletto grassetto** (`DEFINIZIONE`, `TEOREMA`, `PRINCIPIO`, `ESEMPIO`, ecc.).
    - **Sottile linea verticale grigia a sinistra** (senza sfondo) per teoremi, enunciati, norme/principi o spiegazioni importanti.
    - **Ambra/ocra (`#9A5B13`)**: riservato **solo a casi eccezionali** (max 1–3 richiami/trappole d'esame per documento: barra sinistra ambra + sfondo tenuissimo, senza barra colorata in testa).
  - **Attuazione `latex-pdf`** (materie formali e discorsive): `\documentclass[10pt,a4paper]{article}`, `babel[italian]`, `amsmath`, `amsthm`, `mathtools`, **Palatino** (`newpxtext` + `[vvarbb]{newpxmath}`, senza `amssymb`), `geometry` (`top=2.2cm, bottom=2.2cm, left=2.5cm, right=2.5cm, headheight=14pt`), `\linespread{1.08}`, `\parindent=0pt`, `\parskip=3.5pt`, `enumitem` (`itemsep=2pt, topsep=2pt, parsep=0pt`), `booktabs` (`\arraystretch` `1.15`), `titlesec` (`nobottomtitles*`), `hyperref` (`linkcolor=black`), `fancyhdr` (`N / Tot`). Ambienti `amsthm` con `\textbf{\textsc{...}}`, filetto grigio `1.4pt` sui teoremi/enunciati portanti, algoritmi tra due filetti orizzontali su sfondo bianco, `notaatt` ambra solo per eccezioni.
  - **Attuazione `docx`** (materie umanistiche / discorsive / giuridiche / mediche): font **Palatino Linotype** (fallback **Georgia**, `10.5pt`), margini `2.2 cm` sup/inf e `2.5 cm` lat, interlinea `1.15`, spaziatura dopo paragrafo `3.5–4 pt`, sommario/indice in nero, etichette in **maiuscoletto grassetto** (o grassetto compatto) per `DEFINIZIONE`, `PRINCIPIO / NORMA`, `CONCETTO CHIAVE`, `ESEMPIO / CASO`, **bordo sinistro grigio sottile sul paragrafo** (senza sfondo) per enunciati, principi, citazioni o spiegazioni portanti, e riquadro sobrio con bordo sinistro ambra (`#9A5B13`) e sfondo tenuissimo (`#FDF8F2`) **solo** per rari avvisi critici (evitando di chiudere tutto il testo in tabelle-box colorate).
- **Intestazione, indice e testatina/piè di pagina** (valido per `latex-pdf` e `docx`):
  - **Nessuna riga grigia di metadati**: non inserire mai righe con `Materia`, `Livello` o `Fonte` sotto il titolo né `Fonte:` nel piè di pagina; il documento deve presentarsi come un semplice riassunto pulito.
  - **Nessuna sigla di livello esplicita nel documento**: non scrivere mai `L1`, `L2`, `L3` o `Livello ...` né nell'intestazione né in testatina/metadati del file; esprimere il livello di dettaglio **a parole** nel sottotitolo blu, seguito da `:` e dagli argomenti principali in poche parole:
    - `L1` → `Mappa Concettuale: <argomenti principali>`
    - `L2` → `Riassunto Strutturato: <argomenti principali>`
    - `L3` → `Riassunto Completo: <argomenti principali>` (o `Riassunto Dettagliato: ...`)
  - **Gerarchia e centratura del titolo** (centrato rispetto alla pagina):
    - **Modulo/argomento**: in cima il nome della materia in **MAIUSCOLO**, rosso (`#9E2A2B`) e grassetto; sotto il titolo del riassunto/modulo in rosso (`#9E2A2B`) e grassetto; sotto il sottotitolo in blu (`#1D4E89`) e grassetto, leggermente più piccolo del titolo (`<Livello a parole>: <argomenti principali>`).
    - **Intera materia**: un'unica riga di titolo in **MAIUSCOLO**, rosso (`#9E2A2B`) e grassetto con il solo nome della materia, seguita dal sottotitolo blu e grassetto.
  - **Separazione e Indice**: chiudere l'intestazione con una linea orizzontale, inserire subito l'**indice** (`\tableofcontents` in LaTeX o sommario/indice in `.docx`), chiudere con una seconda linea orizzontale e far iniziare subito dopo il riassunto vero e proprio.
  - **Testatina e piè di pagina**: testatina pulita (nome materia a sinistra, titolo modulo o livello a parole a destra) e piè di pagina con sola numerazione `Pagina N di Tot`.

## Fase 4 — Build, verifica, inventario e consegna

1. Generare, validare (verifica visiva PDF o controllo integrità `.docx`), copiare a destinazione e pulire la directory temporanea secondo `<shared_dir>/output-policy.md`.
2. Eseguire `<scripts_dir>/update_inventory.py --subject "<Materia>"`.
3. Consegnare i link cliccabili ai file creati, livello generato, fonti coperte, mappa sezioni e numero di pagine.
