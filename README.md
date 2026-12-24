# Spazio di Studio Assistito dall'IA

Un modello pronto all'uso per trasformare la tua cartella dell'università (o della scuola) in un ambiente organizzato dove l'intelligenza artificiale ti aiuta davvero a studiare: crea riassunti ordinati, guide pratiche per gli scritti, simulazioni d'esame, interrogazioni orali su misura per i tuoi corsi e tanto altro.

Funziona con qualsiasi corso di studi e con i principali assistenti AI: **Google Antigravity**, **Claude Code**, **Codex** e altri.

---

## Come iniziare

Apri il tuo assistente AI nella cartella in cui vuoi creare il tuo spazio di studio e incolla questo messaggio:

```text
Scarica il repository da https://github.com/stiavelli21/StudioUniversitario in questa cartella e poi inizializza il mio spazio di studio.
```

L'IA scaricherà i file, ti farà poche domande chiare (che corso frequenti, come organizzi il percorso e quali materie vuoi inserire) e creerà da sola tutte le cartelle pronte per i tuoi materiali.

---

## Cosa puoi chiedergli (e come lo fa)

Una volta caricati i materiali nelle cartelle delle materie (`Materiale/`, `Appunti/`, `Esami/`), ti basta chiedere in italiano cosa ti serve.

- **Configurare una nuova materia**
  - *Cosa chiedi*: *"Prepara la materia Diritto Privato"* oppure *"Ho caricato nuove slide in Analisi 1, aggiornala"*.
  - *Come lavora*: legge programma, modalità d'esame e qualche appello di esempio, poi crea un indice interno della materia (che resta aggiornato automaticamente) così da sapere sempre dove si trovano i tuoi file e come funziona l'esame di quel professore.

- **Raccogliere o aggiornare le informazioni ufficiali dei corsi**
  - *Cosa chiedi*: *"Trova le informazioni sui corsi del 2° semestre del 2° anno"* oppure *"Aggiorna le date degli appelli e il ricevimento di Analisi 1"*.
  - *Come lavora*: cerca solo su fonti ufficiali dell'ateneo docenti, programma, testi, modalità d'esame e appelli, ti chiede conferma in chat sui nomi dei docenti prima di scrivere, e crea o aggiorna `INFO.md` in modo sintetico ed esaustivo senza toccare le tue note personali.

- **Cercare e raccogliere il materiale di studio dal web**
  - *Cosa chiedi*: *"Preparami tutto il materiale per il 2° semestre del 2° anno"* oppure *"Cerca slide, esami passati e i migliori appunti di Fisica 1"*.
  - *Come lavora*: dopo aver verificato corsi e docenti con te, cerca online slide e appelli ufficiali (da fonti istituzionali) e i migliori appunti pubblici di studenti, li valuta in locale senza saturare la chat, ti mostra il piano di acquisizione per conferma (segnalando con link diretti ciò che è dietro login), li inserisce nelle cartelle giuste e prepara in automatico `INFO.md` e l'indice della materia.

- **Creare riassunti su 3 livelli di dettaglio**
  - *Cosa chiedi*: *"Fammi un riassunto L1 del corso di Fisica"* oppure *"Riassumi in modo completo (L3) il modulo 2"*.
  - *Come lavora*: adatta liberamente numero di sezioni e lunghezza alla densità reale delle informazioni (mappa intuitiva "primo benvenuto" nel livello 1 per partire da zero, scheletro operativo nel livello 2, trattazione integrale senza tagli nel livello 3), salvando ogni livello nella propria sottocartella dedicata.

- **Creare un formulario o una scheda sintetica ultra-compatta**
  - *Cosa chiedi*: *"Fammi un formulario di Elettrotecnica su 2 pagine"* oppure *"Preparami una scheda sintetica di Diritto Pubblico per il ripasso rapido"*.
  - *Come lavora*: comprime in 1–2 pagine A4 a più colonne pronte da stampare solo ciò che serve per la consultazione rapida (formule, trasformate e criteri con validità nelle materie scientifiche; articoli chiave, date, definizioni lampo e tabelle comparative nelle materie discorsive), senza prosa inutile.

- **Preparare una guida pratica per superare lo scritto**
  - *Cosa chiedi*: *"Analizza gli esami scritti di Analisi 2 e fammi una guida pratica"*.
  - *Come lavora*: confronta gli appelli reali passati del docente per individuare tutte le tipologie e varianti possibili, taglia via la teoria chiesta solo all'orale e scrive una guida passo-passo completa e autocontenuta su come affrontare ogni esercizio (nelle materie scientifiche ricontrolla anche tutti i calcoli automaticamente).

- **Generare un eserciziario graduale (con spiegazioni passo-passo su richiesta)**
  - *Cosa chiedi*: *"Fammi un eserciziario di Fisica 1"* oppure *"Spiegami l'esercizio 2.3"*.
  - *Come lavora*: organizza esercizi inediti per tipologie d'esame su 3 livelli (Fondamenta, Base, Intermedio) con sole soluzioni sintetiche in fondo. Separa la stesura delle tracce dalla verifica indipendente e salva uno specchio interno che gli permette di spiegarti passo-passo qualsiasi singolo esercizio numerato basandosi sul materiale del tuo docente.

- **Analizzare gli appelli passati e scoprire cosa esce di più**
  - *Cosa chiedi*: *"Analizza gli appelli di Analisi 1"* oppure *"Fammi un report sugli esami di Diritto Commerciale"*.
  - *Come lavora*: esamina tutte le prove disponibili adattandosi al formato (esercizi lunghi, quiz a crocette, tracce/casi o domande orali), calcola frequenze reali, cambiamenti rispetto agli anni precedenti e anomalie, e salva un unico riepilogo `Esami/report_esami.md` suddiviso per tipologia d'esame.

- **Generare simulazioni d'esame inedite**
  - *Cosa chiedi*: *"Fammi una simulazione d'esame di Fisica 1"*.
  - *Come lavora*: legge (o genera in automatico) il report degli appelli `report_esami.md`, consulta slide, appunti ed eventuali soluzioni reali del docente per rispettarne notazione, definizioni e metodo, e controlla gli esami più recenti e le simulazioni già svolte per replicare fedelmente il docente senza ripetere gli stessi esercizi e coprendo gradualmente tutto il programma. Se la materia ha più prove (es. pretest, scritti, compitini), le ordina in sottocartelle dedicate numerandole in sequenza. Mette la traccia nella prima parte e le soluzioni complete su pagine separate (ricontrollando automaticamente i calcoli nelle materie scientifiche).

- **Allenarti all'esame orale**
  - *Cosa chiedi*: *"Interrogami su Storia Contemporanea"* oppure *"Facciamo una simulazione d'orale su Diritto Penale"*.
  - *Come lavora*: se hai un archivio di domande orali reali, sfrutta il report degli appelli e lo storico per alternare le domande più frequenti, gli argomenti ancora non testati e le tue lacune pregresse. Prima di formulare ogni domanda e la relativa risposta modello consulta le slide e gli appunti del corso, ti fa una domanda alla volta come un vero docente, ti incalza con approfondimenti se manca un dettaglio e alla fine ti dà una stima del voto indicandoti esattamente quali file ripassare.

- **Verificare quanto hai capito davvero col metodo Feynman ("spiegalo tu a me")**
  - *Cosa chiedi*: *"Voglio spiegarti il principio di induzione col metodo Feynman"* oppure *"Fammi un'interrogazione inversa su un istituto di Diritto Privato"*.
  - *Come lavora*: si ribaltano i ruoli — sei tu a spiegare l'argomento con parole tue, mentre l'IA fa lo studente curioso e pignolo (senza anticipare la risposta) e ti incalza su ipotesi mancanti, casi limite e salti logici finché non emerge il punto esatto ancora fragile, indicandoti cosa ripassare nei tuoi file.

- **Stimare quante ore ti servono per studiare**
  - *Cosa chiedi*: *"Quante ore mi servono per preparare Fisica 1?"*, *"Ho già passato lo scritto, quanto manca per l'orale?"* oppure *"Stima il carico del semestre"*.
  - *Come lavora*: analizza in locale dimensioni, densità ed esami dei tuoi materiali e ti restituisce direttamente in chat una stima realistica per blocchi di argomento, con un intervallo ottimistico/prudenziale e — se lo chiedi — un piano settimanale calibrato sulla data dell'appello.

- **Creare visualizzazioni e animazioni interattive**
  - *Cosa chiedi*: *"Fammi una visualizzazione interattiva del circuito RC"* oppure *"Crea una linea del tempo dinamica della Rivoluzione Francese"*.
  - *Come lavora*: genera una singola pagina web `.html` apribile offline con un doppio clic, con slider, controlli passo-passo e scorciatoie da tastiera per esplorare il concetto in modo visivo.

- **Tenere in ordine le cartelle**
  - *Cosa chiedi*: *"Controlla se i file del workspace sono tutti al posto giusto"*.
  - *Come lavora*: verifica la struttura delle cartelle, sposta da solo i file finiti chiaramente nella cartella sbagliata (dopo averne controllato il contenuto) e ti chiede sempre conferma prima di toccare qualsiasi caso dubbio.

- **Rendere leggibili PDF pesanti o pieni di formule**
  - *Cosa chiedi*: *"Trascrivi questo PDF delle slide così lo leggi meglio"*.
  - *Come lavora*: converte il PDF in una copia di testo fedele pagina per pagina in una cartella nascosta dedicata all'IA, senza mai toccare o modificare il tuo PDF originale.

- **Aggiornare il progetto all'ultima versione**
  - *Cosa chiedi*: *"Aggiorna le skill all'ultima versione"*.
  - *Come lavora*: confronta le novità su GitHub con i file originali salvati all'installazione e con eventuali tue modifiche locali. Aggiorna automaticamente ciò che non hai personalizzato, lascia intatte le tue modifiche e — se una skill che hai cambiato è cambiata anche su GitHub — unisce le novità senza annullare le tue preferenze (chiedendoti conferma prima di applicare ogni modifica dubbia o strutturale). Non tocca mai le tue materie, i tuoi appunti o la tua configurazione.

---

## Documenti curati in PDF per ogni corso

Per tutte le materie — sia tecnico-scientifiche sia umanistiche, giuridiche o mediche — i riassunti, i formulari/schede sintetiche, le guide allo scritto, gli eserciziari e le simulazioni d'esame vengono impaginati con lo stesso standard editoriale in **LaTeX → PDF** (compilati automaticamente con `tectonic` o altro compilatore LaTeX disponibile, con il relativo sorgente `.tex` salvato ordinatamente in `Sorgenti/`):

- **Materie tecnico-scientifiche** *(con formule, matrici, grafici o codice)* → impaginazione scientifica completa e verifica automatica dei calcoli.
- **Materie discorsive** *(giuridiche, storiche, letterarie, mediche, argomentative)* → stessa qualità tipografica da manuale universitario, adattata a definizioni, norme, principi, casi e tabelle comparative.

---

## Compatibilità

Funziona con **Google Antigravity**, **Claude Code**, **Cursor**, **OpenAI Codex** e altri assistenti AI: durante la configurazione iniziale il progetto si adatta automaticamente al programma che stai usando.

Distribuito sotto licenza [MIT](LICENSE).
