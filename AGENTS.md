# Workspace Universitario — Bootstrap Universale

Questo repository è un **template multi-harness** per gestire materiali di studio, riassunti, formulari, guide allo scritto, trascrizioni e simulazioni d'esame (o verifiche Feynman) assistite da agenti AI.

## Regola di avvio (Bootstrap)

1. Controlla se alla radice del workspace esiste il file `workspace.config.json`.
2. **Se `workspace.config.json` NON esiste**:
   - Il workspace non è ancora stato inizializzato.
   - Leggi ed esegui immediatamente la skill [init-workspace](skills/init-workspace/SKILL.md) per guidare l'utente nella configurazione (corso di studi, organizzazione e materie, configurando automaticamente assistente AI, sigle e formato dei documenti).
3. **Se `workspace.config.json` esiste già**:
   - Segui le istruzioni del file di configurazione indicato dal campo `agent_doc_filename` (es. `GEMINI.md`, `CLAUDE.md`, `AGENTS.md` o `.cursor/rules/workspace.mdc`) e carica le skill dalla cartella indicata in `skills_dir`.
