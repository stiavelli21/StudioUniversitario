---
name: visualizzazione-interattiva
description: >-
  Genera una pagina web HTML autocontenuta (animazione, linea del tempo, mappa concettuale o visualizzazione interattiva) dal design chiaro, moderno e minimalista per spiegare visivamente e dinamicamente un argomento. Attivare quando l'utente chiede un'animazione, un'app interattiva, un sito web didattico o una visualizzazione dinamica di un concetto.
---

# Visualizzazione Interattiva (HTML autocontenuto)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir` → `<shared_dir>`, `scripts_dir` → `<scripts_dir>`).
Seguire in ordine tutte le fasi rispettando `<AGENT_DOC>` radice e `<shared_dir>/python-verify.md`.

## Principio editoriale e budget testuale ("show, don't tell")

Affidarsi all'intuito dell'utente e alla chiarezza visiva invece che a muri di testo:

- **Bottoni**: solo icona (con `title` e `aria-label`) oppure max **1–2 parole** (es. `Avvia`, `Pausa`, `Passo`, `Reset`). Mai frasi come *"Premi questo pulsante per avviare la simulazione"*.
- **Etichette controlli**: max **2–3 parole** + eventuale simbolo/unità (es. `Smorzamento ζ`, `Frequenza ω (rad/s)`, `Periodo storico`).
- **Zero paragrafi nel pannello controlli**: non spiegare ogni slider o pulsante.
- **Feedback contestuale**: al massimo **1 riga breve** (caption dinamica) vicino all'area visiva quando lo stato cambia.
- **Approfondimenti opzionali**: se una formula, citazione normativa, fonte o nota teorica serve davvero, racchiuderla in un popover/drawer **chiuso di default** (icona `?`, `fx` o `i`), mantenendo la schermata pulita.

## Design system e stile visivo

Usare un'estetica moderna, tema chiaro, bordi addolciti e colori usati **solo con significato semantico** (mai decorativi):

```css
:root {
  --bg: #F8F9FB;          /* sfondo pagina */
  --surface: #FFFFFF;     /* card, canvas, pannelli */
  --border: #E5E7EB;      /* bordi sottili 1px */
  --text: #111827;        /* testo primario */
  --muted: #6B7280;       /* assi, etichette secondarie */
  --primary: #1D4E89;     /* blu sobrio: input, elemento attivo, focus */
  --teal: #0F766E;        /* uscita, stato stabile, target */
  --danger: #9E2A2B;      /* errore, vincolo attivo, criticità */
  --warn: #B45309;        /* attenzione, soglia critica */
  --radius: 14px;         /* bordi addolciti (12px–16px) */
}
```

- **Superfici e profondità**: card bianche su `--bg`, bordi `1px solid var(--border)`, ombre leggerissime (`0 4px 18px rgba(17, 24, 39, 0.05)`).
- **Tipografia**: font sans-serif di sistema (`system-ui, -apple-system, "Segoe UI", sans-serif`). **Obbligatorio** `font-variant-numeric: tabular-nums` su tutti i valori numerici dinamici (readout, assi, date, badge) per evitare scatti orizzontali durante l'interazione.
- **Layout *canvas-first***: la visualizzazione occupa **65–75%** dello spazio utile; controlli raccolti in una barra laterale compatta o una barra inferiore. L'intera app deve rientrare comodamente in una singola schermata desktop **senza scrolling**.
- **Color coding coerente**: mantenere fisso il significato dei colori per tutta la visualizzazione (es. ingresso/causa sempre blu, uscita/effetto sempre teal, errore/conflitto sempre rosso) e accompagnare sempre la distinzione cromatica con forme, tratteggi o brevi simboli.

## Stack tecnico

- **File singolo autocontenuto `.html`** (HTML + CSS + JS vanilla inline): zero build, zero `node_modules`, zero file sparsi nel workspace, apribile offline con un doppio clic.
- **Motore grafico**: preferire **SVG** (ottimo per schemi, grafi, circuiti, macchine a stati, mappe concettuali, linee del tempo, nodi interattivi) oppure **HTML5 Canvas 2D** (ottimo per curve dense, fisica, campi, animazioni a 60 fps) scalato correttamente con `window.devicePixelRatio` su schermi HiDPI e ridimensionamento fluido (`ResizeObserver`).
- **Offline-first**: non importare librerie esterne salvo stretta necessità (es. Three.js per scene davvero 3D o KaTeX per formule molto complesse); in tal caso prevedere comunque un fallback leggibile.

## Fase 1 — Materia, fonti e metafora visiva

1. Se l'argomento appartiene a una materia del workspace, risolvere `<Materia>/` da `<AGENT_DOC>` radice e leggere `<Materia>/<AGENT_DOC>`. Preferire `ai/**/*.md` (leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie con lettura mirata, più `grep` per simboli o termini chiave). Aprire PDF/DOCX originali solo se manca il `.md` o per controllare figure/notazioni/fonti del docente.
2. Mantenere **esattamente notazione, segni, terminologia e convenzioni** del corso.
3. Scegliere il **modello di interazione** più adatto all'argomento prima di scrivere codice:
   - *Algoritmi / processi / macchine a stati / linee del tempo storiche / iter procedimentali*: **timeline passo-passo** con `Indietro / Avvia-Pausa / Avanti`, stato attivo evidenziato e variabile/fase corrente leggibile a colpo d'occhio.
   - *Sistemi / funzioni / fisica / fenomeni parametrici / modelli economici*: **slider o manipolazione diretta** con **viste collegate** (es. tempo ↔ frequenza, parametri ↔ grafico, cause ↔ effetti).
   - *Geometria / teoremi / dimostrazioni visive / mappe concettuali o normative*: **costruzione progressiva** o grafo interattivo guidato da uno scrubber o da nodi/punti selezionabili direttamente sulla vista.

## Fase 2 — Correttezza dei contenuti e casi limite

1. Per formule, trasformazioni, integrazioni o simulazioni numeriche non banali, verificare i risultati chiave su casi noti tramite Python nella directory temporanea di sistema (`study-agent-kit/verify/`) seguendo `<shared_dir>/python-verify.md` (ed eliminare lo script temporaneo al termine).
2. Per visualizzazioni discorsive, storiche, giuridiche o concettuali, verificare ogni data, norma, sequenza causale o definizione sulle fonti locali del corso (`Materiale/`, `Appunti/`, `Esami/`).
3. Gestire esplicitamente i casi limite nel JS (divisione per zero, risonanza, matrici singolari, valori fuori scala, auto-scaling o clamp degli assi) senza produrre `NaN` o schermate rotte.

## Fase 3 — Generazione del file `.html`

- **Destinazione**: `<Materia>/Appunti/Interattivi/<Argomento_Breve>.html` (creando `Appunti/Interattivi/` on-demand). Se l'argomento non è legato a nessuna materia specifica, chiedere all'utente dove salvarlo.
- **Usabilità essenziale**:
  - controlli `Play/Pause`, `Reset` (e `Step` se applicabile) sempre raggiungibili;
  - scorciatoie da tastiera: `Spazio` (Avvia/Pausa), `←`/`→` (passo indietro/avanti o regolazione), `R` (Reset);
  - transizioni fluide (`requestAnimationFrame` con `dt` limitato per le animazioni continue; `transition` CSS leggere sui controlli).

## Fase 4 — Verifica e consegna

1. Controllare assenza di errori di sintassi JS (usando `node --check` su un file temporaneo nella directory temp di sistema, se `node` è disponibile), nessun testo verboso nei controlli, layout pulito senza scroll verticale/orizzontale su desktop, colori coerenti, `tabular-nums` attivi e ridimensionamento nitido del canvas/SVG.
2. Se `<Materia>/<AGENT_DOC>` esiste, eseguire (risolvendo Python secondo `<shared_dir>/python-verify.md`):
   `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"`
3. Rispondere in chat con:
   - il link cliccabile al file `.html` generato;
   - 2–3 righe su cosa si può manipolare e sulle scorciatoie da tastiera disponibili.
