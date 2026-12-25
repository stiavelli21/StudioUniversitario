---
name: visualizzazione-interattiva
description: >-
  Genera una pagina web HTML autocontenuta (visualizzazione, linea del tempo, mappa concettuale o laboratorio interattivo) dal design chiaro, moderno e minimalista per far comprendere in profondità e visivamente un argomento. Attivare quando l'utente chiede un'animazione, un'app interattiva, un sito web didattico o una visualizzazione dinamica di un concetto.
---

# Visualizzazione Interattiva (HTML autocontenuto)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir` → `<shared_dir>`, `scripts_dir` → `<scripts_dir>`, `course.area`).
Seguire in ordine tutte le fasi rispettando `<AGENT_DOC>` radice e `<shared_dir>/python-verify.md`.

## Principio editoriale, tono e comprensione profonda

Affidarsi a chiarezza visiva, confronti immediati e interazione diretta invece che a muri di testo:

- **Tono rigorosamente impersonale** (salvo diversa richiesta esplicita dell'utente): niente riferimenti personali all'utente, toni da quiz scolastico (*"Bravo!"*, *"Hai sbagliato!"*) o giudizi sugli errori individuali. Ogni feedback resta oggettivo, neutro e strutturale (es. `Vincolo s₁ non attivo: rapporto minimo su s₂ (4 < 6)` oppure `Requisito mancante: nullità ex art. 1418`).
- **Bottoni ed etichette**: bottoni con sola icona (`title` + `aria-label`) o max **1–2 parole** (`Avvia`, `Pausa`, `Reset`, `Fissa rif.`); etichette controlli max **2–3 parole** + simbolo/unità (es. `Smorzamento ζ`, `Periodo storico`). Zero paragrafi nel pannello controlli.
- **Micro-spiegazione causale compatta**: sotto l'area visiva usare un blocco compatto di **max 2 righe** che separa **Cosa avviene** e **Perché** (legato a una condizione matematica, fisica, logica o normativa precisa), accompagnato da eventuale **micro-badge semantico** nel pannello (es. `y_B < 0 → non ottimo` oppure `Art. 1418 → nullità`). Evitare didascalie puramente descrittive.
- **Niente spoiler**: nelle simulazioni a passi o linee del tempo progressive non mostrare in anticipo risultati o passaggi futuri in grigio; rivelarli solo quando accadono.
- **Approfondimenti opzionali**: formule estese, citazioni normative, definizioni o note teoriche in un popover/drawer **chiuso di default** (icona `?`, `fx` o `i`).

## Design system, layout adattivo e regole anti-collisione

Tema chiaro, bordi addolciti, colori usati **solo con significato semantico** (mai decorativi):

```css
:root {
  --bg: #F8F9FB;          /* sfondo pagina */
  --surface: #FFFFFF;     /* card, canvas, pannelli */
  --border: #E5E7EB;      /* bordi sottili 1px */
  --text: #111827;        /* testo primario */
  --muted: #6B7280;       /* assi, etichette secondarie, ghost */
  --primary: #1D4E89;     /* blu sobrio: input, elemento attivo, focus */
  --teal: #0F766E;        /* uscita, stato stabile, invariante, target */
  --danger: #9E2A2B;      /* errore, vincolo attivo, taglio, criticità */
  --warn: #B45309;        /* attenzione, gradiente, soglia critica */
  --radius: 14px;         /* bordi addolciti (12px–16px) */
}
```

- **Anatomia coerente a 3 fasce** (tutto visibile su desktop `≥ 1280×720` **senza scrolling**):
  1. **Header compatto**: titolo + sottotitolo sintetico | preset contrastanti a pillole (se utili) | eventuale toggle `Esplora | Sfida` | badge passo/stato + `?`/`fx`/`i`.
  2. **Main *canvas-first* (adattivo al concetto)** — scegliere la composizione più efficace per l'argomento:
     - *Area grafica singola + pannello stato/formule/dettagli* (`65–72% / 28–35%`): ideale per algoritmi, geometria, strutture, linee del tempo o equazioni/tabelle sincronizzate.
     - *Doppia vista grafica sincronizzata + pannello compatto*: ideale quando la comprensione nasce dal legame fra due domini (es. piano $s$ ↔ risposta nel tempo, circuito ↔ retta $V$-$I$, iterazioni ↔ curva d'errore, domanda/offerta ↔ surplus).
     L'area grafica integra sempre la barra inferiore (micro-spiegazione causale + legenda).
  3. **Footer essenziale**: mostrare **solo i controlli realmente utili all'archetipo scelto** (`Reset`, `←`, `Avvia/Pausa`, `→` per processi a passi; `Reset`, `Fissa rif.` e controlli/slider diretti per sistemi continui, **omettendo `Avvia/Pausa`** se non c'è una vera evoluzione temporale o iterativa) + scorciatoie discrete.
- **Superfici e tipografia**: card bianche su `--bg`, bordi `1px solid var(--border)`, ombre leggerissime (`0 4px 18px rgba(17, 24, 39, 0.05)`), font di sistema (`system-ui, -apple-system, "Segoe UI", sans-serif`) e **`font-variant-numeric: tabular-nums` obbligatorio** su tutti i valori dinamici (readout, assi, date, badge).
- **Regole grafiche anti-collisione e leggibilità (SVG / Canvas)**:
  - **Alone bianco dietro ogni etichetta sul grafico** (`paint-order: stroke; stroke: #fff; stroke-width: 4px` in SVG, o pillola `rgba(255,255,255,0.9)` su Canvas) + offset perpendicolare rispetto a rette/vettori/archi, **mai** dentro la fascia dei tick/numeri degli assi (rispettare un padding minimo dagli assi).
  - **Legenda sempre fuori dall'area dati** (nella barra inferiore del canvas o nell'header, mai sopra la griglia o i nodi).
  - **Stato fantasma (*ghosting*) per confronto Prima/Dopo**: quando un parametro cambia o si avanza di passo, mostrare una traccia leggera/tratteggiata dello stato precedente o di riferimento (o un toggle compatto `Fissa rif.`) così che la variazione differenziale e l'eventuale invariante siano visibili a colpo d'occhio.
  - **Regioni escluse/tagliate leggibili**: usare tratteggio diagonale leggero (es. `<pattern>` SVG) per semipiani inammissibili o aree eliminate; accompagnare sempre il color coding con forme, tratteggi o simboli.
  - **Transizioni fluide**: usare `transition` CSS leggere (`0.35s–0.45s ease`) sui movimenti chiave (punti lungo spigoli/curve, nodi o linee disegnate progressivamente) invece di salti istantanei.

## Stack tecnico e focus concettuale

- **File singolo autocontenuto `.html`** (HTML + CSS + JS vanilla inline): zero build, zero `node_modules`, zero file sparsi nel workspace, apribile con doppio clic.
- **Focus su 1 concetto chiave**: mantenere codice pulito, leggibile e privo di feature decorative o controlli ridondanti, dimensionando il file quanto serve alla qualità didattica e grafica dell'argomento senza sacrificare chiarezza o interazioni essenziali per un limite rigido di righe.
- **Matematica in vero LaTeX (KaTeX per materie STEM/quantitative)**: quando presenti formule, matrici o simboli matematici (`stem` o concetti quantitativi), includere **KaTeX via CDN** (`katex.min.css`, `katex.min.js`, `auto-render.min.js` da jsDelivr) evitando formule complesse costruite a mano con HTML/Unicode, con helper `renderMath(el)` protetto da `try/catch` (fallback leggibile offline). Per visualizzazioni puramente discorsive, storiche o giuridiche senza notazione matematica, omettere KaTeX così da restare 100% offline-first.
- **Motore grafico**: preferire **SVG** (schemi, geometria, poliedri, grafi, circuiti, macchine a stati, mappe concettuali, linee del tempo — nitido, animabile via CSS e facile da collegare agli eventi) oppure **HTML5 Canvas 2D** (curve dense, fisica, segnali, campi a 60 fps) scalato con `window.devicePixelRatio` e `ResizeObserver`.

## Fase 1 — Fonti, contratto pedagogico e archetipo interattivo

1. **Materia e convenzioni**: se l'argomento appartiene a una materia del workspace, risolvere `<Materia>/` da `<AGENT_DOC>` radice e leggere `<Materia>/<AGENT_DOC>`. Preferire `ai/**/*.md` (leggendo prima l'`AUTO-TOC` e caricando solo le sezioni necessarie con lettura mirata, più `grep` per simboli, norme o convenzioni). Aprire file originali solo se manca il `.md` o per controllare figure/notazioni/fonti del docente. Mantenere **esattamente notazione, segni, terminologia e convenzioni** del corso.
2. **Contratto pedagogico (prima di progettare il layout)**: definire in modo sintetico 4 pilastri specifici per l'argomento:
   - *Nucleo visivo e punto contro-intuitivo*: quale sottigliezza concettuale o trappola classica della teoria (in generale e in forma impersonale — es. sovraelongazione legata a $\zeta$ e non alla sola $\operatorname{Re}(s)$, potenza interna non conservata in Thévenin, o distinzione fra nullità e annullabilità) diventa evidente osservando la visualizzazione.
   - *Invariante chiave* (quando applicabile): quale proprietà resta costante mentre lo stato o i parametri cambiano, da rendere visivamente riconoscibile.
   - *Rappresentazioni accoppiate*: quali 2 viste sincronizzare con **cross-highlighting bidirezionale** (`hover`/`click` tramite `data-id`), es. algebra ↔ geometria, dominio A ↔ dominio B, struttura/norme ↔ metriche/stato.
   - *Leva esplorativa ("what-if")*: quale manipolazione diretta (drag su grafico, slider continui, filtri) e/o quali **2–3 preset contrastanti** (*Standard*, *Critico/Degenere/Eccezione*, *Caso limite*) mettono in luce sia il funzionamento tipico sia i casi in cui il modello cambia regime.
3. **Scelta flessibile dell'archetipo interattivo** (combinabili in forma ibrida quando l'argomento lo richiede):
   - **Archetipo A — Algoritmo / Processo a passi / Linea del tempo**: timeline (`←`/`→`, `Avvia/Pausa`), rivelazione progressiva senza spoiler, preset contrastanti, ghost dello step precedente.
   - **Archetipo B — Sistema / Relazione continua** *(controllo, circuiti, funzioni, metodi numerici, economia, fisica)*: manipolazione diretta sul grafico (drag di punti, poli, vettori o curve) e/o slider continui con aggiornamento in tempo reale, doppia vista grafica sincronizzata se il fenomeno lega due domini, ghost di riferimento (`Fissa rif.`).
   - **Archetipo C — Teorema / Equivalenza / Costruzione / Struttura** *(geometria, equivalenze, reti logiche, mappe concettuali o normative)*: scomposizione/costruzione progressiva o morphing controllato con evidenziazione esplicita dell'**invariante** e dei nessi causa-effetto.
4. **Modalità `Esplora | Sfida` (opzionale, quando cognitivamente pertinente)**:
   - Includere un toggle compatto nell'header (default `Esplora`) quando l'argomento si presta a micro-previsioni o obiettivi diretti sul grafico (es. individuare il vincolo che si satura, il prossimo nodo/pivot, posizionare un polo in una regione target, trovare il punto di equilibrio o il nesso causale corretto).
   - In `Sfida`, nascondere l'esito del passo o il target e richiedere una micro-azione diretta sulla visualizzazione, mostrando subito un feedback **impersonale e strutturale** sulla condizione soddisfatta o violata.
   - **Ometterla** senza forzature quando l'argomento è puramente esplorativo, comparativo o strutturale.

## Fase 2 — Correttezza dei contenuti e generazione dati via Python

1. Per calcoli, trasformazioni o simulazioni multi-passo (`stem` o quantitativi), usare Python nella directory temporanea di sistema (`study-agent-kit/verify/`) seguendo `<shared_dir>/python-verify.md` (eliminando lo script al termine) per verificare i risultati e — nei casi algoritmici/a preset — **stampare direttamente il JSON compatto degli scenari/passi** da incorporare nel JS (`const SCENARIOS = ...`), evitando solver complessi e fragili scritti a mano in JavaScript.
2. Per visualizzazioni discorsive, storiche, giuridiche o concettuali, verificare ogni data, norma, sequenza causale o definizione sulle fonti locali del corso (`Materiale/`, `Appunti/`, `Esami/`).
3. Gestire esplicitamente i casi limite nel JS (divisione per zero, singolarità, valori fuori scala, auto-scaling o clamp) senza produrre `NaN` o schermate rotte.

## Fase 3 — Generazione del file `.html`

- **Destinazione**: `<Materia>/Appunti/Interattivi/<Argomento_Breve>.html` (creando `Appunti/Interattivi/` on-demand). Se l'argomento non è legato a nessuna materia specifica, chiedere all'utente dove salvarlo.
- **Usabilità essenziale**: controlli coerenti con l'archetipo scelto; scorciatoie da tastiera (`←`/`→` per passi o regolazione fine, `R` per Reset, `Spazio` per Avvia/Pausa solo se presente); `requestAnimationFrame` con `dt` limitato per animazioni continue.

## Fase 4 — Verifica e consegna

1. **Verifica sintattica**: estrarre il JS in un file temporaneo nella directory temp di sistema ed eseguire `node --check` (se `node` è disponibile), eliminando subito il file temporaneo.
2. **Checklist visiva e didattica**: verificare rendering KaTeX anche sugli aggiornamenti dinamici (se usato), zero collisioni tra etichette/assi/legenda, layout senza scroll su desktop, niente spoiler, ghosting chiaro, cross-highlighting bidirezionale funzionante, tono impersonale, coerenza dei preset e della modalità `Sfida` (se presente), `tabular-nums` attivi e ridimensionamento nitido. Se disponibile un ambiente di preview locale/browser, ispezionare visivamente la resa prima della consegna (senza lasciare server o processi attivi).
3. Se `<Materia>/<AGENT_DOC>` esiste, eseguire (risolvendo Python secondo `<shared_dir>/python-verify.md`):
   `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"`
4. Rispondere in chat con:
   - il link cliccabile al file `.html` generato;
   - 2–3 righe su cosa si può esplorare/manipolare, eventuale modalità `Sfida` e scorciatoie da tastiera disponibili.
