---
name: trascrizione-pdf
description: >-
  Trascrive fedelmente specifici `.pdf` (slide o esami) in Markdown + LaTeX dentro `<Materia>/ai/`, generando l'`AUTO-TOC` e aggiornando l'inventario. Attivare quando l'utente chiede di trascrivere o convertire PDF in `.md`.
---

# Trascrizione Affidabile PDF → Markdown + LaTeX (per Agenti AI)

Leggere `workspace.config.json` (`agent_doc_filename` → `<AGENT_DOC>`, `shared_dir`, `scripts_dir`).

## Principi non negoziabili

1. **Zero alterazioni agli originali**: i `.pdf` originali non vanno mai modificati, spostati o rinominati.
2. **Trascrizione integrale, mai riassunto**: includere tutte le ipotesi, dimostrazioni, tabelle, snippet, norme/articoli, tracce, punteggi e note.
3. **Tracciabilità per pagina**: inserire `<!-- Pagina N -->` prima di ogni pagina `1..pages` (anche copertine/indici).
4. **Onestà visiva**: mai ricostruire a memoria formule tagliate o grafici; rimandare sempre al PDF originale.
5. **Solo file per agenti**: i `.md` generati vivono esclusivamente in `<Materia>/ai/`.

## Fase 1 — Perimetro e destinazione

1. Risolvere `<Materia>/` dalla mappa radice e leggere `<Materia>/<AGENT_DOC>` (e eventuale `INFO.md` se utile).
2. Identificare gli specifici `.pdf` richiesti (se *"converti tutto"* su decine di PDF, proporre di procedere per blocchi).
3. Mappare la destinazione preservando la sottostruttura relativa:
   - `Materiale/.../<nome>.pdf` → `<Materia>/ai/Materiale/.../<nome>.md`
   - `Appunti/.../<nome>.pdf` (escluse le cartelle di elaborati generati `Riassunti/`, `Formulari/`, `Guide/`, `Eserciziari/`) → `<Materia>/ai/Appunti/.../<nome>.md`
   - `Esami/.../<nome>.pdf` → `<Materia>/ai/Esami/.../<nome>.md`
   - Legacy `Orali/.../<nome>.pdf` → `<Materia>/ai/Esami/Orali/.../<nome>.md`
   - Legacy `Compitini/.../<nome>.pdf` → `<Materia>/ai/Esami/Compitini/.../<nome>.md`
   - Altre cartelle fonti configurate (es. `Laboratorio/.../<nome>.pdf`) → `<Materia>/ai/<Cartella>/.../<nome>.md`
   - Se il `.md` esiste già, chiedere conferma prima di sovrascriverlo.

## Fase 2 — Parallelizzazione e chunking per PDF lunghi

1. **1–2 PDF piccoli** (`< 20` pag.): gestibili direttamente.
2. **Più PDF o corposi**: delegare 1 PDF per subagente se supportato, altrimenti procedere un PDF alla volta.
3. **PDF > 25–30 pagine o > 10 MB**: non leggere in un'unica passata. Prima di dividere, stabilire uno **schema gerarchico unico dei titoli** (`#` = capitolo/parte principale, `##` = sezione/argomento, `###` = sottosezione) da imporre identico a tutti i blocchi. Dividere poi temporaneamente in blocchi da **15–20 pagine** nella directory temporanea di sistema (`study-agent-kit/pdf-split/<slug>/` via `pypdf`/`pymupdf`/`qpdf`), trascrivere per blocchi, assemblare nell'unico `.md` finale ed eliminare subito temp.

## Fase 3 — Regole di formato Markdown + LaTeX

1. **Frontmatter obbligatorio** in testa al file:
   ```yaml
   ---
   source_pdf: "<percorso relativo, es. Materiale/Lezione_01.pdf>"
   category: "Materiale" # oppure "Esami"
   pages: <numero pagine>
   transcribed_at: "<YYYY-MM-DD>"
   reliability_notes: "<es. testo integrale verificato; N figure rimandano al PDF originale>"
   ---
   ```
   Seguito da: ``> Trascrizione fedele per agenti AI da `<source_pdf>` (file originale preservato).``
2. **Pagine e titoli**: `<!-- Pagina N -->` per ogni pagina; titoli `#`, `##`, `###` coerenti con la gerarchia reale (servono per generare l'`AUTO-TOC`).
3. **Matematica, tabelle, codice ed esami**: `$...$` inline, `$$...$$` in blocco, `\$` fuori dai code fence per dollari letterali; tabelle Markdown (`| ... |`) o LaTeX `array`; codice in fence con linguaggio; prove d'esame con intestazione, punteggi, varianti, risposte e soluzioni.
4. **Figure e parti illeggibili**:
   - ``> **[FIGURA / SCHEMA — Vedi PDF originale `<source_pdf>`, pag. N]**: <descrizione strutturata>``
   - `[ILLEGIBILE / VERIFICARE SU PDF — <source_pdf>, pag. N: <nota>]`

## Fase 4 — Controllo qualità e generazione `AUTO-TOC`

1. Eseguire uno **script Python di sanity-check** nella directory temporanea (`study-agent-kit/verify/`) sul `.md` generato per verificare meccanicamente:
   - copertura continua `<!-- Pagina 1 --> .. <!-- Pagina N -->` senza buchi, duplicati o pagine vuote;
   - bilanciamento di `$$`, `\begin{...}/\end{...}` e fence ` ``` `, e assenza di caratteri corrotti (`\ufffd`);
   - se `pypdf`/`pymupdf` è disponibile, confronto rapido del numero di pagine e della presenza di testo pagina per pagina rispetto al PDF originale (per individuare eventuali pagine troncate). Eliminare poi lo script temporaneo.
2. Confrontare col PDF originale 3–5 pagine dense a campione **più tutte le pagine ad alto rischio** (tabelle/K-map, matrici numeriche, enunciati o articoli normativi con condizioni/segni critici).
3. **Generare l'indice sezioni automatico** (risolvendo Python secondo `<shared_dir>/python-verify.md`) e verificare assenza di `WARN` su `stderr`:
   `<python> <scripts_dir>/update_toc.py "<percorso_file.md>"`
4. Verificare assenza di file temporanei nel workspace e integrità dei PDF originali.

## Fase 5 — Aggiornamento inventario e consegna

1. Aggiornare `<Materia>/<AGENT_DOC>` eseguendo (risolvendo Python secondo `<shared_dir>/python-verify.md`):
   `<python> <scripts_dir>/update_inventory.py --subject "<Materia>"`
   (Se `<Materia>/<AGENT_DOC>` manca, proporre `setup-materia` o crearne uno essenziale con i marker `<!-- BEGIN AUTO-INVENTORY -->` / `<!-- END AUTO-INVENTORY -->`.)
2. Consegnare i link ai `.md` creati e a `<Materia>/<AGENT_DOC>`, con pagine coperte, esito controlli, figure segnalate e integrità dei PDF originali.
