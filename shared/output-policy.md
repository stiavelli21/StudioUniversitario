> Policy condivisa per gli agenti AI (non destinata all'utente).

# Policy Centralizzata di Generazione Documenti (`latex-pdf` e `docx`)

Questa policy vale per `riassunto-corso`, `guida-esame-scritto`, `eserciziario`, `scheda-formulario` e `simulazione-esame`. Non duplicare queste regole altrove. Per l'aspetto visivo dei documenti di studio seguire anche `<shared_dir>/editorial-style.md` (inclusa la variante compatta per `scheda-formulario` e la palette livelli per `eserciziario`).

## 1. Isolamento build in directory temporanea di sistema

- Scrivere i sorgenti intermedi e compilare/generare **esclusivamente** nella directory temporanea di sistema:
  - **Windows**: `%TEMP%\study-agent-kit\<nome-skill>\<slug-materia>\`
  - **macOS / Linux**: `/tmp/study-agent-kit/<nome-skill>/<slug-materia>/`
- **Mai** lasciare file intermedi (`.aux`, `.log`, `.out`, `.toc`, `.fls`, `.fdb_latexmk`, `.synctex.gz`, `.nav`, `.snm`, script temporanei) nelle cartelle delle materie.

---

## 2. Percorso A — Formato `latex-pdf` (materie tecnico-scientifiche / quantitative)

1. **Risoluzione del compilatore**:
   - Cercare nell'ordine: `tectonic` nel `PATH` (su Windows anche `"$env:LOCALAPPDATA\Programs\tectonic\tectonic.exe"`), poi `xelatex` → `lualatex` → `pdflatex` (verificando con `--version`).
   - Se manca tutto: **chiedere conferma esplicita all'utente** prima di installare `tectonic` (preferendo gestori ufficiali firmati: `winget install --id TectonicTypesetting.Tectonic -e` su Windows, `brew install tectonic` su macOS, package manager di sistema su Linux, evitando download manuali non verificati).
   - **Fallback estremo** (se l'installazione fallisce o non è desiderata): salvare l'unico `.tex` autocontenuto nella cartella di destinazione (per `riassunto-corso` in `Appunti/Riassunti/Sorgenti/<Livello>/`, per `guida-esame-scritto` in `Appunti/Guide/Sorgenti/`, per `eserciziario` in `Appunti/Eserciziari/Sorgenti/`), eliminare la directory temporanea e avvisare l'utente.
2. **Compatibilità del preambolo e compilazione**:
   - `tectonic`, `xelatex`, `lualatex`: UTF-8 e `fontspec` nativi — **non** usare `\usepackage[utf8]{inputenc}` né `\usepackage[T1]{fontenc}`.
   - `pdflatex`: adattare il `.tex` in temp aggiungendo `\usepackage[utf8]{inputenc}` e `\usepackage[T1]{fontenc}`, evitando `fontspec`.
   - **Compilazione multi-passaggio**: eseguire **2 passaggi** ogniqualvolta sono presenti `\tableofcontents`, riferimenti incrociati (`\ref`/`\pageref`) oppure diagrammi `tikz` con `remember picture` / `overlay`.
   - **Sicurezza compilazione**: è **vietato** abilitare l'esecuzione di comandi shell da LaTeX (`--shell-escape`, `-enable-write18`, `-Z shell-escape` o equivalenti), ed è **vietato** includere percorsi assoluti o file esterni alla directory temporanea di build tramite `\input`, `\include`, `\openin` o `\openout`.
   - Compilare in temp fino a exit code `0` senza errori critici.
3. **Verifica visiva obbligatoria del PDF (in temp, prima della consegna)**:
   - **Documenti `≤ 10` pagine**: ispezionare tutte le pagine del `.pdf` generato.
   - **Documenti `> 10` pagine (log-driven)**: filtrare `.log`/stdout cercando `Overfull \hbox`, `Overfull \vbox`, warning di box/float o errori; ispezionare pagina 1, **2–4 pagine campione** ad alta densità (inclusa almeno una pagina per ogni blocco con `tikz`/`circuitikz`/`pgfplots` o tabelle complesse), l'ultima pagina, **eventuali pagine di confine tra chunk** (in caso di Map-Reduce) e **tutte le pagine segnalate nel log**.
   - Se emergono sbordamenti, tagli o difetti grafici, correggere il `.tex` in temp, ricompilare e riverificare.
4. **Consegna e pulizia**:
   - Copiare a destinazione **esclusivamente il `.pdf` finale validato** (*eccezioni `riassunto-corso`, `guida-esame-scritto` ed `eserciziario`*: salvare anche l'unico `.tex` autocontenuto rispettivamente in `Appunti/Riassunti/Sorgenti/<Livello>/`, `Appunti/Guide/Sorgenti/` e `Appunti/Eserciziari/Sorgenti/`).
   - Eliminare subito la directory temporanea.

---

## 3. Percorso B — Formato `docx` (materie umanistiche / discorsive / giuridiche / mediche)

1. **Toolchain**:
   - Verificare Python 3 + `python-docx` (`import docx`).
   - In fallback verificare `pandoc` (`pandoc --version`) per convertire Markdown/HTML strutturato in `.docx`.
   - Se manca `python-docx` ma Python è presente e l'utente accetta, installare `pip install python-docx` (oppure generare un `.html`/`.rtf` ben formattato come fallback di emergenza segnalandolo all'utente).
2. **Cura editoriale e impaginazione Word**:
   - Margini da manuale universitario (`2.2 cm` sup/inf, `2.5 cm` lat), font pulito (**Palatino Linotype** o **Georgia** `10.5pt`, interlinea `1.15`, spaziatura dopo paragrafo coerente `3.5–4 pt`).
   - **Gerarchia visiva**: `Heading 1` bordeaux sobrio (`#9E2A2B`), `Heading 2` / `Heading 3` blu (`#1D4E89`); tutto il resto (indice/sommario, testo, etichette in maiuscoletto grassetto) in nero e scala di grigi.
   - **Enunciati e richiami**: **bordo sinistro grigio sottile sul paragrafo** (senza sfondo) per principi, norme, enunciati o spiegazioni portanti; riservare il riquadro con bordo sinistro ambra (`#9A5B13`) e sfondo tenuissimo (`#FDF8F2`) **solo** a rari casi eccezionali / trappole d'esame (evitando di racchiudere il testo ordinario in box colorati).
   - Tabelle comparative con intestazione sobria, bordi puliti e ripetizione intestazione su cambio pagina; interruzione pagina netta (`doc.add_page_break()`) tra traccia d'esame e soluzioni/griglia.
3. **Controllo qualità e consegna**:
   - Eseguire uno script Python di validazione in temp sul `.docx` generato per verificare che sia apribile e integro (sezioni/headings attesi, tabelle ben formate e non vuote, interruzioni di pagina tra traccia e soluzioni, assenza di segnaposto non risolti come `TODO`/`TBD`/`{{...}}`). Se `soffice` (LibreOffice) è disponibile, convertire in PDF in temp e ispezionare visivamente l'impaginazione prima della consegna.
   - Copiare il `.docx` validato a destinazione (non serve `Sorgenti/`) ed eliminare subito la directory temporanea.
