> Policy condivisa per gli agenti AI (non destinata all'utente).

# Policy Centralizzata di Generazione Documenti (`latex-pdf`)

Questa policy vale per **tutte le materie** (tecnico-scientifiche, umanistiche, giuridiche, mediche, economiche o miste) e per tutte le skill che producono documenti di studio o d'esame: `riassunto-corso`, `guida-esame-scritto`, `eserciziario`, `scheda-formulario` e `simulazione-esame`. Non duplicare queste regole altrove. Per l'aspetto visivo seguire anche `<shared_dir>/editorial-style.md` (inclusa la variante compatta per `scheda-formulario` e la palette livelli per `eserciziario`).

## 1. Isolamento build in directory temporanea di sistema

- Scrivere i sorgenti intermedi e compilare **esclusivamente** nella directory temporanea di sistema:
  - **Windows**: `%TEMP%\study-agent-kit\<nome-skill>\<slug-materia>\`
  - **macOS / Linux**: `/tmp/study-agent-kit/<nome-skill>/<slug-materia>/`
- **Mai** lasciare file intermedi (`.aux`, `.log`, `.out`, `.toc`, `.fls`, `.fdb_latexmk`, `.synctex.gz`, `.nav`, `.snm`, script temporanei) nelle cartelle delle materie.

## 2. Profilo del preambolo LaTeX (unico flusso, pacchetti mirati)

Tutti i documenti vengono redatti come un **unico sorgente `.tex` autocontenuto** e compilati in `.pdf`, selezionando solo i pacchetti realmente necessari alla materia:

- **Profilo completo** *(materie con formule, matrici, grafici, circuiti o codice)*: include `amsmath`, `amsthm`, `mathtools`, Palatino (`newpxtext` + `[vvarbb]{newpxmath}`, **senza** `amssymb`) e `tikz`/`circuitikz`/`pgfplots`/`listings` solo quando effettivamente usati.
- **Profilo discorsivo leggero** *(materie umanistiche, giuridiche, storico-letterarie o discorsive senza matematica)*: omette i pacchetti matematici e grafici superflui (`amsmath`, `amsthm`, `mathtools`, `newpxmath`, `tikz`, `circuitikz`, `pgfplots`, `listings`) e carica il solo nucleo editoriale (`babel[italian]`, Palatino con `newpxtext` oppure `fontspec` su `tectonic`/`xelatex`/`lualatex` quando servono caratteri Unicode/alfabeti estesi come greco o tedesco, `geometry`, `microtype`, `enumitem`, `booktabs`, `titlesec`, `tcolorbox`, `fancyhdr`, `lastpage`, `hyperref`). Prestare particolare attenzione all'escaping dei caratteri speciali ricorrenti nella prosa (`\%`, `\&`, `\_`, `\#`, `\$`).

## 3. Risoluzione del compilatore LaTeX

1. Cercare nell'ordine:
   - `tectonic` nel `PATH` (su Windows anche `"$env:LOCALAPPDATA\Programs\tectonic\tectonic.exe"`).
   - Se `tectonic` non è trovato, cercare un compilatore LaTeX alternativo equivalente: `xelatex` → `lualatex` → `pdflatex` (verificando con `--version`).
2. **Se non è installato alcun compilatore LaTeX**:
   - **Chiedere conferma esplicita all'utente** prima di installare `tectonic` dal gestore ufficiale firmato (`winget install --id TectonicTypesetting.Tectonic -e` su Windows, `brew install tectonic` su macOS, package manager di sistema su Linux, evitando download manuali non verificati). Su Windows, se il `PATH` della sessione corrente non si aggiorna subito, risolvere `"$env:LOCALAPPDATA\Programs\tectonic\tectonic.exe"`.
3. **Fallback estremo** (se l'installazione fallisce o l'utente rifiuta): salvare comunque l'unico `.tex` autocontenuto nella rispettiva cartella `Sorgenti/` di destinazione (vedi Sez. 6), eliminare la directory temporanea e avvisare l'utente.

## 4. Compatibilità del preambolo, compilazione e sicurezza

- `tectonic`, `xelatex`, `lualatex`: UTF-8 e `fontspec` nativi — **non** usare `\usepackage[utf8]{inputenc}` né `\usepackage[T1]{fontenc}`.
- `pdflatex`: adattare il `.tex` in temp aggiungendo `\usepackage[utf8]{inputenc}` e `\usepackage[T1]{fontenc}`, evitando `fontspec`.
- **Compilazione multi-passaggio**: eseguire **2 passaggi** ogniqualvolta sono presenti `\tableofcontents`, riferimenti incrociati (`\ref`/`\pageref`, `LastPage`) oppure diagrammi `tikz` con `remember picture` / `overlay` *(su `tectonic` la gestione dei passaggi è automatica, ma verificare comunque che non restino riferimenti `??` nel log)*.
- **Sicurezza compilazione**: è **vietato** abilitare l'esecuzione di comandi shell da LaTeX (`--shell-escape`, `-enable-write18`, `-Z shell-escape` o equivalenti), ed è **vietato** includere percorsi assoluti o file esterni alla directory temporanea di build tramite `\input`, `\include`, `\openin` o `\openout`.
- Compilare in temp fino a exit code `0` senza errori critici.

## 5. Verifica visiva obbligatoria del PDF (in temp, prima della consegna)

- **Documenti `≤ 10` pagine**: ispezionare tutte le pagine del `.pdf` generato.
- **Documenti `> 10` pagine (log-driven)**: filtrare `.log`/stdout cercando `Overfull \hbox`, `Overfull \vbox`, warning di box/float o errori; ispezionare pagina 1, **2–4 pagine campione** ad alta densità (inclusa almeno una pagina per ogni blocco con tabelle complesse, schemi o `tikz`/`circuitikz`/`pgfplots`), l'ultima pagina, **eventuali pagine di confine tra chunk** (in caso di Map-Reduce) e **tutte le pagine segnalate nel log**.
- Se emergono sbordamenti, tagli, sillabazioni errate o difetti grafici, correggere il `.tex` in temp, ricompilare e riverificare.

## 6. Consegna, salvataggio sorgente `.tex` e pulizia

- Copiare a destinazione **il `.pdf` finale validato** e **l'unico sorgente `.tex` autocontenuto** nella rispettiva cartella `Sorgenti/` (creata on-demand):
  - `riassunto-corso` → `Appunti/Riassunti/<Livello>/<Nome>.pdf` + `Appunti/Riassunti/Sorgenti/<Livello>/<Nome>.tex`
  - `guida-esame-scritto` → `Appunti/Guide/<Nome>.pdf` + `Appunti/Guide/Sorgenti/<Nome>.tex`
  - `eserciziario` → `Appunti/Eserciziari/<Nome>.pdf` + `Appunti/Eserciziari/Sorgenti/<Nome>.tex`
  - `scheda-formulario` → `Appunti/Formulari/<Nome>.pdf` + `Appunti/Formulari/Sorgenti/<Nome>.tex`
  - `simulazione-esame` → `Esami/Simulazioni/[<Tipologia>/]<Nome>.pdf` + `Esami/Simulazioni/Sorgenti/[<Tipologia>/]<Nome>.tex`
- Eliminare subito la directory temporanea di build.
