> File di policy condivisa destinato esclusivamente agli agenti AI (non all'utente).

# Standard Editoriale e Stile Estetico (`latex-pdf` e `docx`)

Questo standard unifica l'aspetto di tutti i documenti di studio e consultazione generati dalle skill (`riassunto-corso`, `guida-esame-scritto`, `eserciziario` e, in variante compatta, `scheda-formulario`). **Non** si applica a `simulazione-esame`, che deve replicare fedelmente il layout reale del docente.

## 1. Separazione navigazione / contenuto (zero riquadri colorati invasivi)

Riservare i colori alla sola struttura di navigazione, mantenendo il corpo in **nero e scala di grigi** così che ogni accento cromatico conservi forza visiva:

- **Rosso spento (`#9E2A2B`, `TitoloPrincipale`)**: solo titolo principale e macroargomenti (`\section` / `Heading 1`).
- **Blu sobrio (`#1D4E89`, `TitoloSecondario`)**: solo sottotitolo e sottoargomenti (`\subsection`/`\subsubsection` / `Heading 2-3`).
- **Nero e grigi**: tutto il testo, le parole chiave in grassetto, le etichette, i listati e **tutte le voci dell'indice/sommario** (`linkcolor=black` in `hyperref`, mantenendo i link cliccabili).
- **Ambra/ocra (`#9A5B13`, `warncol`)**: riservato **solo a casi eccezionali** (max **1–3 richiami o trappole critiche** per documento tramite ambiente `notaatt` in LaTeX o bordo sinistro ambra `2.2pt` con sfondo tenuissimo `#FDF8F2` in `.docx`, senza barre colorate in testa).

## 2. Font, margini e ritmo (documenti standard `riassunto-corso`, `guida-esame-scritto`, `eserciziario`)

- **Percorso `latex-pdf`**:
  - `\documentclass[10pt,a4paper]{article}`, `\usepackage[italian]{babel}`, `amsmath`, `amsthm`, `mathtools`, **Palatino** (`\usepackage{newpxtext}` e `\usepackage[vvarbb]{newpxmath}`, **senza** `amssymb` né `inputenc`/`fontenc` su `tectonic`/`xelatex`/`lualatex`).
  - `geometry` (`top=2.2cm, bottom=2.2cm, left=2.5cm, right=2.5cm, headheight=14pt`), `microtype`, `\linespread{1.08}`, `\parindent=0pt`, `\parskip=3.5pt`, `enumitem` (`itemsep=2pt, topsep=2pt, parsep=0pt`), `booktabs` (`\renewcommand{\arraystretch}{1.15}`), `titlesec` (`nobottomtitles*`), `tcolorbox` (`skins,breakable` solo per filetto laterale grigio e `notaatt`), `fancyhdr` + `lastpage`, `hyperref` (`linkcolor=black`), più `tikz`/`circuitikz`/`pgfplots`/`listings` se necessari.
- **Percorso `docx`**:
  - Margini da manuale universitario (`2.2 cm` sup/inf, `2.5 cm` lat), font **Palatino Linotype** (fallback **Georgia**) `10.5pt`, interlinea `1.15`, spaziatura dopo paragrafo `3.5–4 pt`, tabelle comparative sobrie con bordi puliti e ripetizione intestazione su cambio pagina.

## 3. Distinzione semantica degli elementi

Etichette sempre in **maiuscoletto grassetto** (o grassetto compatto in `.docx`) con eventuale titolo in grassetto nero, **senza box colorati**:

- **Per `riassunto-corso`**:
  - *Materie matematiche/tecniche (`stem`)*: `DEFINIZIONE` (tondo), `TEOREMA` (corsivo con **sottile linea verticale grigia** `1.4pt` a sinistra, senza sfondo), `PROPOSIZIONE`/`COROLLARIO` (corsivo senza linea), `DIMOSTRAZIONE` (grigio scuro, tondo, $\square$), `ALGORITMO` (tra due soli filetti orizzontali `0.8pt` su sfondo bianco), `ESEMPIO` (grigio scuro, tondo).
  - *Materie discorsive/umanistiche/giuridiche/mediche (`discursive`)*: etichette come `DEFINIZIONE`, `PRINCIPIO / NORMA`, `CONCETTO CHIAVE`, `MODELLO`, `ESEMPIO / CASO` e **sottile linea verticale grigia a sinistra** sul paragrafo (senza sfondo) per principi, norme, enunciati, citazioni o spiegazioni portanti.
- **Per `guida-esame-scritto`**:
  - `PROCEDURA PASSO-PASSO`: tra due soli filetti orizzontali `0.8pt` su sfondo bianco (stesso stile di `ALGORITMO`).
  - `REGOLA / FORMULA CHIAVE` (o `CRITERIO / SCHEMA CHIAVE`): con **sottile linea verticale grigia** a sinistra, senza sfondo colorato.
  - Non usare l'ambiente `ESEMPIO` per macro-esempi svolti (solo micro-richiami inline di 1–2 righe quando necessari).
  - `notaatt`: solo per 1–3 errori, vincoli o trappole davvero critiche d'esame (barra sinistra ambra `#9A5B13`, sfondo tenuissimo).

## 4. Intestazione centrata, indice e testatina/piè di pagina

- **Nessuna riga grigia di metadati**: non inserire mai righe grigie con `Materia`, `Livello` o `Fonte` né `Fonte:` nel piè di pagina.
- **Gerarchia centrata**:
  - In cima il nome della materia in **MAIUSCOLO**, rosso (`#9E2A2B`) e grassetto — oppure riga unica se è un documento sull'intera materia.
  - Sotto il titolo del documento/modulo in rosso (`#9E2A2B`) e grassetto.
  - Sotto il sottotitolo in blu (`#1D4E89`) e grassetto.
- **Separazione e Indice**: chiudere l'intestazione con una linea orizzontale, inserire l'indice/sommario (`\tableofcontents` in LaTeX se `> 3` pagine, e per `riassunto-corso` sempre; sommario in nero in `.docx`), chiudere con una seconda linea orizzontale.
- **Testatina e piè di pagina**: testatina pulita (nome materia a sinistra, titolo breve o modulo a destra) e piè di pagina con sola numerazione `Pagina N di Tot` a destra.

## 5. Variante compatta per `scheda-formulario`

Mantiene la stessa identità visiva sobria e leggibile anche in bianco e nero (`#9E2A2B` per intestazioni di blocco, `#1D4E89` per sottoblocchi, zero box colorati invasivi, filetti sottili e maiuscoletto), adattata al formato ultra-compatto A4 (1–2 pagine, senza indice/sommario):

- **Percorso `latex-pdf`**: `\documentclass[8pt,a4paper]{extarticle}` (fallback `9pt` `article`), Palatino (`newpxtext` + `[vvarbb]{newpxmath}`, senza `amssymb`), margini stretti (`0.8cm–1.0cm`), `multicol` (2 o 3 colonne), niente `\tableofcontents`.
- **Percorso `docx`**: formato A4 a 2 colonne, margini stretti (`1.0 cm`), font **Palatino Linotype** (fallback **Georgia**) `8.5–9pt`, interlinea compatta (`1.05`), tabelle sinottiche pulite, niente sommario.

## 6. Palette dedicata ai livelli di difficoltà per `eserciziario`

`eserciziario` eredita interamente lo stile editoriale standard (Palatino, titoli macro-argomento `\section`/`Heading 1` in `#9E2A2B`, sottotitolo blu `#1D4E89`, testo in nero, zero box colorati invasivi) e aggiunge 3 soli accenti cromatici sobri, ben leggibili su fondo bianco, riservati esclusivamente alle intestazioni/etichette di livello (con eventuale sottile filetto orizzontale o laterale, sia in `latex-pdf` sia in `docx`):

- **Livello 0 — Fondamenta (`LivZero`, `#5A626A`)**: grigio ardesia.
- **Livello 1 — Base (`LivUno`, `#2E6F40`)**: verde bosco sobrio.
- **Livello 2 — Intermedio (`LivDue`, `#967100`)**: giallo scuro / oro scuro, distinto dall'ambra `warncol` (`#9A5B13`).
