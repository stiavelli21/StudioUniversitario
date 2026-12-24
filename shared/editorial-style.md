> File di policy condivisa destinato esclusivamente agli agenti AI (non all'utente).

# Standard Editoriale e Stile Estetico (`latex-pdf`)

Questo standard unifica l'aspetto di tutti i documenti di studio e consultazione generati dalle skill (`riassunto-corso`, `guida-esame-scritto`, `eserciziario` e, in variante compatta, `scheda-formulario`), **indipendentemente dall'area disciplinare** (materie tecnico-scientifiche, umanistiche, giuridiche, mediche o economiche). **Non** si applica a `simulazione-esame`, che deve replicare fedelmente il layout reale del docente.

## 1. Separazione navigazione / contenuto (zero riquadri colorati invasivi)

Riservare i colori alla sola struttura di navigazione, mantenendo il corpo in **nero e scala di grigi** così che ogni accento cromatico conservi forza visiva:

- **Rosso spento (`#9E2A2B`, `TitoloPrincipale`)**: solo titolo principale e macroargomenti (`\section`).
- **Blu sobrio (`#1D4E89`, `TitoloSecondario`)**: solo sottotitolo e sottoargomenti (`\subsection`, `\subsubsection`).
- **Nero e grigi**: tutto il testo, le parole chiave in grassetto, le etichette, i listati e **tutte le voci dell'indice/sommario** (`linkcolor=black` in `hyperref`, mantenendo i link cliccabili).
- **Ambra/ocra (`#9A5B13`, `warncol`)**: riservato **solo a casi eccezionali** (max **1–3 richiami o trappole critiche** per documento tramite ambiente `notaatt` con barra sinistra ambra `2.2pt` e sfondo tenuissimo `#FDF8F2`, senza barre colorate in testa).

## 2. Font, margini e ritmo (documenti standard `riassunto-corso`, `guida-esame-scritto`, `eserciziario`)

- **Nucleo editoriale comune**:
  - `\documentclass[10pt,a4paper]{article}`, `\usepackage[italian]{babel}`, **Palatino** (`\usepackage{newpxtext}`, oppure `\usepackage{fontspec}` con `TeX Gyre Pagella` / `Palatino Linotype` su `tectonic`/`xelatex`/`lualatex` quando la prosa richiede caratteri Unicode/alfabeti estesi come greco antico o tedesco), **senza** `inputenc`/`fontenc` su `tectonic`/`xelatex`/`lualatex`.
  - `geometry` (`top=2.2cm, bottom=2.2cm, left=2.5cm, right=2.5cm, headheight=14pt`), `microtype`, `\linespread{1.08}`, `\parindent=0pt`, `\parskip=3.5pt`, `enumitem` (`itemsep=2pt, topsep=2pt, parsep=0pt`), `booktabs` (`\renewcommand{\arraystretch}{1.15}`), `titlesec` (`nobottomtitles*`), `tcolorbox` (`skins,breakable` solo per filetto laterale grigio e `notaatt`), `fancyhdr` + `lastpage`, `hyperref` (`linkcolor=black`).
- **Estensione scientifica (solo quando la materia ha formule, grafici o codice)**:
  - Aggiungere `amsmath`, `amsthm`, `mathtools` e `\usepackage[vvarbb]{newpxmath}` (**senza** `amssymb`), più `tikz`/`circuitikz`/`pgfplots`/`listings` solo se effettivamente usati.
  - Per materie puramente discorsive/umanistiche omettere questi pacchetti così da mantenere il sorgente leggero e la compilazione rapida.

## 3. Distinzione semantica degli elementi

Etichette sempre in **maiuscoletto grassetto** (`\textsc{\textbf{...}}`) con eventuale titolo in grassetto nero, **senza box colorati**:

- **Per `riassunto-corso`**:
  - *Materie matematiche/tecniche (`stem`)*: `DEFINIZIONE` (tondo), `TEOREMA` (corsivo con **sottile linea verticale grigia** `1.4pt` a sinistra, senza sfondo), `PROPOSIZIONE`/`COROLLARIO` (corsivo senza linea), `DIMOSTRAZIONE` (grigio scuro, tondo, $\square$), `ALGORITMO` (tra due soli filetti orizzontali `0.8pt` su sfondo bianco), `ESEMPIO` (grigio scuro, tondo).
  - *Materie discorsive/umanistiche/giuridiche/mediche (`discursive`)*: etichette come `DEFINIZIONE` (tondo), `PRINCIPIO / NORMA` (con **sottile linea verticale grigia** `1.4pt` a sinistra, senza sfondo), `CONCETTO CHIAVE`, `MODELLO` o `SCHEMA` (tra due soli filetti orizzontali `0.8pt` su sfondo bianco), `ESEMPIO / CASO` (grigio scuro, tondo), più tabelle comparative pulite con `booktabs` (`longtable` / ripetizione intestazione se superano una pagina).
- **Per `guida-esame-scritto`**:
  - `PROCEDURA PASSO-PASSO`: tra due soli filetti orizzontali `0.8pt` su sfondo bianco (stesso stile di `ALGORITMO`).
  - `REGOLA / FORMULA CHIAVE` (o `CRITERIO / SCHEMA CHIAVE` per materie discorsive): con **sottile linea verticale grigia** a sinistra, senza sfondo colorato.
  - Non usare l'ambiente `ESEMPIO` per macro-esempi svolti (solo micro-richiami inline di 1–2 righe quando necessari).
  - `notaatt`: solo per 1–3 errori, vincoli o trappole davvero critiche d'esame (barra sinistra ambra `#9A5B13`, sfondo tenuissimo).

## 4. Intestazione centrata, indice e testatina/piè di pagina

- **Nessuna riga grigia di metadati**: non inserire mai righe grigie con `Materia`, `Livello` o `Fonte` né `Fonte:` nel piè di pagina.
- **Gerarchia centrata**:
  - In cima il nome della materia in **MAIUSCOLO**, rosso (`#9E2A2B`) e grassetto — oppure riga unica se è un documento sull'intera materia.
  - Sotto il titolo del documento/modulo in rosso (`#9E2A2B`) e grassetto.
  - Sotto il sottotitolo in blu (`#1D4E89`) e grassetto.
- **Separazione e Indice**: chiudere l'intestazione con una linea orizzontale, inserire l'indice (`\tableofcontents` se `> 3` pagine, e per `riassunto-corso` sempre, interamente in nero con link cliccabili), chiudere con una seconda linea orizzontale.
- **Testatina e piè di pagina**: testatina pulita (nome materia a sinistra, titolo breve o modulo a destra) e piè di pagina con sola numerazione `Pagina N di Tot` a destra.

## 5. Variante compatta per `scheda-formulario`

Mantiene la stessa identità visiva sobria e leggibile anche in bianco e nero (`#9E2A2B` per intestazioni di blocco, `#1D4E89` per sottoblocchi, zero box colorati invasivi, filetti sottili e maiuscoletto), adattata al formato ultra-compatto A4 (1–2 pagine, senza indice/sommario):

- `\documentclass[8pt,a4paper]{extarticle}` (fallback `9pt` `article`), Palatino (`newpxtext` + `[vvarbb]{newpxmath}` solo se presenti formule, senza `amssymb`), margini stretti (`0.8cm–1.0cm`), `multicol` (2 o 3 colonne), tabelle sinottiche pulite con `booktabs`, niente `\tableofcontents`.

## 6. Palette dedicata ai livelli di difficoltà per `eserciziario`

`eserciziario` eredita interamente lo stile editoriale standard (Palatino, titoli macro-argomento `\section` in `#9E2A2B`, sottotitolo blu `#1D4E89`, testo in nero, zero box colorati invasivi) e aggiunge 3 soli accenti cromatici sobri, ben leggibili su fondo bianco, riservati esclusivamente alle intestazioni/etichette di livello (con eventuale sottile filetto orizzontale o laterale):

- **Livello 0 — Fondamenta (`LivZero`, `#5A626A`)**: grigio ardesia.
- **Livello 1 — Base (`LivUno`, `#2E6F40`)**: verde bosco sobrio.
- **Livello 2 — Intermedio (`LivDue`, `#967100`)**: giallo scuro / oro scuro, distinto dall'ambra `warncol` (`#9A5B13`).
