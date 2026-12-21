> Policy condivisa per gli agenti AI (non destinata all'utente).

# Policy di Verifica (Calcoli Python e Controllo Contenuti)

Questa policy si applica a `simulazione-esame`, `guida-esame-scritto`, `eserciziario`, `scheda-formulario` e agli esempi o casi svolti ex novo in `riassunto-corso` (la risoluzione dell'interprete Python vale anche per gli script in `<scripts_dir>/`).

## 1. Materie tecnico-scientifiche / quantitative (`stem` o esercizi numerici in `mixed`)

- **Verifica in Python obbligatoria**: prima di generare il documento finale, scrivere ed eseguire uno script di verifica nella directory temporanea di sistema (`study-agent-kit/verify/`) ed eliminarlo al termine.
- **Risoluzione interprete Python**: provare nell'ordine `python3`, `python`, `py` (e su Windows anche `%LOCALAPPDATA%\Programs\Python\Python*\python.exe`, ignorando eventuali stub del Microsoft Store).
  - **Installazione assistita (con conferma)**: se Python 3 manca sul computer, **chiedere prima conferma esplicita all'utente** e installarlo dal canale ufficiale (`winget install --id Python.Python.3.13 -e` su Windows, `brew install python` su macOS, package manager di sistema su Linux). Su Windows, se il `PATH` della sessione corrente non si aggiorna subito dopo l'installazione, risolvere direttamente `%LOCALAPPDATA%\Programs\Python\Python*\python.exe`.
- **Aritmetica esatta prima dei float**: usare `fractions.Fraction` (libreria standard, sempre disponibile) o `sympy.Rational` per simplesso, matrici, sistemi lineari, soluzioni di base ed espressioni razionali, evitando errori di arrotondamento.
- **Librerie scientifiche**: se disponibili, usare `scipy`, `sympy`, `networkx`, `numpy`, `cmath` per controlli incrociati su ottimizzazione, algebra simbolica, grafi/flussi, circuiti e analisi numerica (con fallback pulito alla libreria standard se non installate).
- **Controlli minimi**:
  - **Convenzioni del docente**: esplicitare nello script (commenti/asserzioni) le convenzioni adottate dal corso (es. segni, unità di misura, valore efficace vs ampiezza, regole di tie-breaking) verificate dalle fonti locali.
  - **Controllo incrociato indipendente**: sostituire le soluzioni calcolate direttamente nei vincoli/equazioni originali per verificare ammissibilità, condizioni di arresto e coerenza dei segni.
  - **Anti-refuso Python → documento**: per `latex-pdf`, lo script Python in temp deve **stampare direttamente frammenti LaTeX pronti da incollare** (`sympy.latex(...)`, generatori di righe/tabelle LaTeX, matrici e frazioni formattate), copiandoli fedelmente nel `.tex` invece di trascrivere numeri "a occhio". Per `docx`, confrontare puntualmente ogni valore o tabella con l'output formattato dello script.
- **Codice non numerico** (es. JavaScript, HTML, CSS, PHP, SQL, Verilog, Assembler): quando le soluzioni contengono codice, validare sintassi ed espressioni regolari con strumenti locali in temp (`node --check`, `php -l`, test Python/Node su casi limite) e verificare coerenza di tag/selettori/registri prima della consegna.

## 2. Materie umanistiche / discorsive (`discursive` o parti teoriche in `mixed`)

- **Zero citazioni a memoria**: ogni articolo di legge, sentenza, data, autore o definizione tecnica riportata nei documenti generati deve essere verificata sulle fonti locali del corso (`Materiale/`, `Appunti/`, `Esami/`); se un dettaglio manca nelle fonti, ometterlo o segnalarlo esplicitamente come nota esterna da verificare.
- Verificare rispetto alle fonti del corso (`Materiale/`, `Appunti/`, `Esami/`):
  - correttezza dei riferimenti normativi, giurisprudenziali, storici o bibliografici;
  - precisione della terminologia tecnica e della cronologia;
  - coerenza tra quesiti/casi proposti, tempo simulato e criteri della griglia di valutazione.
