---
name: visualizzazione-interattiva
description: >-
  Genera una pagina web HTML autocontenuta (animazione, linea del tempo, mappa concettuale o visualizzazione interattiva) dal design chiaro, moderno e minimalista per spiegare visivamente e dinamicamente un argomento. Attivare quando l'utente chiede un'animazione, un'app interattiva, un sito web didattico o una visualizzazione dinamica di un concetto.
---

# Visualizzazione Interattiva (HTML autocontenuto)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir` → `<shared_dir>`, `scripts_dir` → `<scripts_dir>`, `course.area`).
Seguire in ordine tutte le fasi rispettando `<AGENT_DOC>` radice e `<shared_dir>/python-verify.md`.

## Principio editoriale e didattico ("show, don't tell")

Affidarsi a chiarezza visiva e interazione diretta invece che a muri di testo:

- **Bottoni ed etichette**: bottoni con sola icona (`title` + `aria-label`) o max **1–2 parole** (`Avvia`, `Pausa`, `Reset`); etichette controlli max **2–3 parole** + simbolo/unità (es. `Smorzamento ζ`, `Periodo storico`). Zero paragrafi nel pannello controlli.
- **Feedback contestuale e micro-causa**: max **1 riga breve** (caption dinamica) sotto l'area visiva + eventuale **micro-badge semantico** nel pannello per chiarire il *perché* del passo corrente (es. `y_B < 0 → non ottimo` oppure `Art. 1418 → nullità`).
- **Niente spoiler**: nelle simulazioni a passi o linee del tempo progressive non mostrare in anticipo risultati o passaggi futuri in grigio; rivelarli solo quando accadono.
- **Approfondimenti opzionali**: formule estese, citazioni normative, definizioni o note teoriche in un popover/drawer **chiuso di default** (icona `?`, `fx` o `i`).

## Design system, layout e regole anti-collisione

Tema chiaro, bordi addolciti, colori usati **solo con significato semantico** (mai decorativi):

```css
:root {
  --bg: #F8F9FB;          /* sfondo pagina */
  --surface: #FFFFFF;     /* card, canvas, pannelli */
  --border: #E5E7EB;      /* bordi sottili 1px */
  --text: #111827;        /* testo primario */
  --muted: #6B7280;       /* assi, etichette secondarie */
  --primary: #1D4E89;     /* blu sobrio: input, elemento attivo, focus */
  --teal: #0F766E;        /* uscita, stato stabile, target */
  --danger: #9E2A2B;      /* errore, vincolo attivo, taglio, criticità */
  --warn: #B45309;        /* attenzione, gradiente, soglia critica */
  --radius: 14px;         /* bordi addolciti (12px–16px) */
}
```

- **Anatomia coerente a 3 fasce** (tutto visibile su desktop **senza scrolling**):
  1. **Header compatto**: titolo + sottotitolo sintetico | eventuali preset a pillole | badge passo/stato + `?`/`fx`/`i`.
  2. **Main *canvas-first* (65–72% / 28–35%)**: area grafica a sinistra con barra inferiore integrata (caption + legenda) e pannello stato/formule/dettagli sincronizzato a destra.
  3. **Footer**: controlli coerenti (`Reset`, `←`, `Avvia/Pausa`, `→`, slider/step, scorciatoie discrete).
- **Superfici e tipografia**: card bianche su `--bg`, bordi `1px solid var(--border)`, ombre leggerissime (`0 4px 18px rgba(17, 24, 39, 0.05)`), font di sistema (`system-ui, -apple-system, "Segoe UI", sans-serif`) e **`font-variant-numeric: tabular-nums` obbligatorio** su tutti i valori dinamici (readout, assi, date, badge).
- **Regole grafiche anti-collisione (SVG / Canvas)**:
  - **Alone bianco dietro ogni etichetta sul grafico** (`paint-order: stroke; stroke: #fff; stroke-width: 4px` in SVG, o pillola `rgba(255,255,255,0.9)` su Canvas) + offset perpendicolare rispetto a rette/vettori/archi, **mai** dentro la fascia dei tick/numeri degli assi (rispettare un padding minimo dagli assi).
  - **Legenda sempre fuori dall'area dati** (nella barra inferiore del canvas o nell'header, mai sopra la griglia o i nodi).
  - **Regioni escluse/tagliate leggibili**: usare tratteggio diagonale leggero (es. `<pattern>` SVG) per semipiani inammissibili o aree eliminate; accompagnare sempre il color coding con forme, tratteggi o simboli.
  - **Transizioni fluide**: usare `transition` CSS leggere (`0.35s–0.45s ease`) sui movimenti chiave (es. punti che scorrono lungo spigoli/curve, nodi o linee disegnate progressivamente) invece di salti istantanei.

## Stack tecnico e budget di codice

- **File singolo autocontenuto `.html`** (HTML + CSS + JS vanilla inline): zero build, zero `node_modules`, zero file sparsi nel workspace, apribile con doppio clic. Puntare a codice pulito e focalizzato su **1 concetto chiave** (target indicativo ~350–550 righe totali).
- **Matematica in vero LaTeX (KaTeX di default per materie con formule)**: per materie matematiche/ingegneristiche/scientifiche (`stem` o concetti quantitativi) includere **KaTeX via CDN** (`katex.min.css`, `katex.min.js`, `auto-render.min.js` da jsDelivr) evitando matrici e formule complesse costruite a mano con HTML/Unicode. Prevedere una mini-funzione helper `renderMath(el)` per aggiornare il DOM dinamico con `try/catch` (fallback leggibile se aperto offline). Per visualizzazioni puramente discorsive, storiche o giuridiche senza formule, evitare dipendenze esterne così da restare 100% offline-first.
- **Motore grafico**: preferire **SVG** (schemi, geometria, poliedri, grafi, circuiti, macchine a stati, mappe concettuali, linee del tempo — nitido, animabile via CSS e facile da collegare agli eventi) oppure **HTML5 Canvas 2D** (curve dense, fisica, campi a 60 fps) scalato con `window.devicePixelRatio` e `ResizeObserver`.

## Fase 1 — Materia, fonti, metafora visiva e interattività

1. Se l'argomento appartiene a una materia del workspace, risolvere `<Materia>/` da `<AGENT_DOC>` radice e leggere `<Materia>/<AGENT_DOC>`. Preferire `ai/**/*.md` (leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie con lettura mirata, più `grep` per simboli, norme o convenzioni). Aprire file originali solo se manca il `.md` o per controllare figure/notazioni/fonti del docente.
2. Mantenere **esattamente notazione, segni, terminologia e convenzioni** del corso.
3. Progettare un **laboratorio visivo** (non una semplice slide animata):
   - *Modello base*: **timeline passo-passo** (algoritmi, processi, macchine a stati, linee del tempo storiche, iter procedimentali), **slider / manipolazione diretta con viste collegate** (sistemi, funzioni, fisica, modelli economici) o **costruzione progressiva** (geometria, teoremi, mappe concettuali o normative).
   - **Cross-highlighting bidirezionale**: quando esistono elementi accoppiati (es. algebra ↔ geometria, vincoli ↔ poliedro, nodi ↔ tabella, norme ↔ fasi), collegare `hover`/`click` tra pannello e grafico tramite `data-id`.
   - **Almeno 1 leva esplorativa ("what-if")**: dove semplice e robusto, 1 parametro manipolabile direttamente sul grafico o via mini-slider (es. trascinare un vettore/punto o filtrare un criterio); per algoritmi multi-fase o percorsi complessi, fornire **2–3 preset didattici contrastanti** (es. *Standard*, *Caso degenere/eccezione*, *Caso limite*).

## Fase 2 — Correttezza dei contenuti e generazione dati via Python

1. Per calcoli, trasformazioni o simulazioni multi-passo (`stem` o quantitativi), usare Python nella directory temporanea di sistema (`study-agent-kit/verify/`) seguendo `<shared_dir>/python-verify.md` (eliminando lo script al termine) per verificare i risultati e — nei casi algoritmici/a preset — **stampare direttamente il JSON compatto degli scenari/passi** da incorporare nel JS (`const SCENARIOS = ...`), evitando solver complessi e fragili scritti a mano in JavaScript.
2. Per visualizzazioni discorsive, storiche, giuridiche o concettuali, verificare ogni data, norma, sequenza causale o definizione sulle fonti locali del corso (`Materiale/`, `Appunti/`, `Esami/`).
3. Gestire esplicitamente i casi limite nel JS (divisione per zero, singolarità, valori fuori scala, auto-scaling o clamp) senza produrre `NaN` o schermate rotte.

## Fase 3 — Generazione del file `.html`

- **Destinazione**: `<Materia>/Appunti/Interattivi/<Argomento_Breve>.html` (creando `Appunti/Interattivi/` on-demand). Se l'argomento non è legato a nessuna materia specifica, chiedere all'utente dove salvarlo.
- **Usabilità essenziale**: controlli `Play/Pause`, `Reset` (e `Step` se applicabile) sempre raggiungibili; scorciatoie `Spazio` (Avvia/Pausa), `←`/`→` (passo o regolazione), `R` (Reset); `requestAnimationFrame` con `dt` limitato per animazioni continue.

## Fase 4 — Verifica e consegna

1. Controllare: assenza errori di sintassi JS (usando `node --check` su un file temporaneo nella directory temp di sistema, se `node` è disponibile), rendering KaTeX funzionante anche sugli aggiornamenti dinamici (se usato), zero collisioni tra etichette/assi/legenda, niente spoiler dei passi futuri, cross-highlighting coerente, layout senza scroll su desktop, `tabular-nums` attivi e ridimensionamento nitido.
2. Se `<Materia>/<AGENT_DOC>` esiste, eseguire (risolvendo Python secondo `<shared_dir>/python-verify.md`):
   `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"`
3. Rispondere in chat con:
   - il link cliccabile al file `.html` generato;
   - 2–3 righe su cosa si può manipolare e sulle scorciatoie da tastiera disponibili.
