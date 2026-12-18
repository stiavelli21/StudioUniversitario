# Blueprint Strutturale `docx` — Simulazione Prova Discorsiva

Usare questo blueprint con `python-docx` quando la materia usa `output.format = "docx"` e non esiste ancora un layout più specifico estratto dagli appelli reali. Seguire sempre `<shared_dir>/output-policy.md` Sezione 3 (margini `2.2 cm` sup/inf, `2.5 cm` lat, Palatino Linotype / Georgia `10.5pt`, interlinea `1.15`, colori sobri `#9E2A2B` e `#1D4E89`).

## Parte 1 — Traccia d'Esame (pagine iniziali)

1. **Intestazione centrata**:
   - Riga 1 (MAIUSCOLO, `#9E2A2B`, grassetto `14pt`): `{{SUBJECT_NAME}}`
   - Riga 2 (`#1D4E89`, grassetto `11.5pt`): `{{EXAM_TYPE}} — Simulazione n. {{SIM_NUMBER}}`
   - Riga 3 (`#444444`, `9.5pt`): `Tempo a disposizione: {{DURATION}} | Punteggio massimo: {{MAX_SCORE}} | Materiali ammessi: {{ALLOWED_MATERIALS}}`
2. **Riquadro dati studente**: tabella compatta a 1 riga e 2 colonne (`Cognome e Nome: ______________________` | `Matricola: ____________`) con bordo inferiore leggero, seguita da spaziatura.
3. **Consegna / Casi / Tracce**:
   - Per prove a **domande aperte**: ogni domanda numerata con titolo breve e indicazione del punteggio massimo tra parentesi, es. `Domanda 1 (max 10 punti)`.
   - Per prove su **caso pratico / parere giuridico / caso clinico / analisi aziendale**: descrizione completa del caso con i dati necessari, seguita dai quesiti specifici e dal peso di ciascun punto.
   - Per **saggio / tema argomentativo**: traccia principale, eventuali vincoli di estensione e criteri di valutazione attesi.

## Separazione obbligatoria

- Inserire `doc.add_page_break()` netto prima della Parte 2.

## Parte 2 — Soluzioni Modello e Griglia di Valutazione

1. **Titolo Parte 2**: `{{SUBJECT_NAME}} — Soluzioni Modello e Griglia di Valutazione`.
2. **Svolgimento per ciascun quesito / caso**:
   - Struttura chiara della risposta attesa (punti essenziali, riferimenti normativi/teorici/bibliografici verificati sulle fonti del corso, passaggi argomentativi chiave).
   - Evidenziare gli errori comuni o le trappole critiche con un paragrafo a bordo sinistro grigio sottile (senza box colorati invasivi).
3. **Tabella Griglia di Valutazione**:
   - Colonne: `Criterio / Quesito` | `Indicatori di completezza` | `Punteggio max`.
   - Intestazione tabella sobria con ripetizione su cambio pagina (`cantSplit` sulle righe, `tblHeader` sull'intestazione).
