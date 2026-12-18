---
name: aggiorna-template
description: >-
  Controlla e scarica dal repository GitHub `StudioUniversitario` gli aggiornamenti di skill, policy condivise e script senza toccare configurazione personale, materie o appunti. Attivare quando l'utente chiede di aggiornare il template o le funzioni dell'IA.
---

# Aggiorna Template (`aggiorna-template`)

Leggere `workspace.config.json` (`scripts_dir`, `shared_dir`) e risolvere Python secondo `<shared_dir>/python-verify.md`.

## Fase 1 — Controllo novità (sola lettura)

1. Eseguire `<python> <scripts_dir>/update_template.py --check`.
2. Se non ci sono file nuovi né aggiornabili, avvisare subito l'utente che il workspace è già all'ultima versione.

## Fase 2 — Conferma utente

Presentare all'utente in parole semplici e senza gergo tecnico quali funzioni o file verranno aggiornati o aggiunti (specificando che i suoi appunti, materie, `workspace.config.json` e impostazioni personali non verranno toccati), e chiedere conferma esplicita.

## Fase 3 — Applicazione e verifica

1. Dopo la conferma, eseguire `<python> <scripts_dir>/update_template.py --apply`.
2. Comunicare l'esito dell'aggiornamento e le eventuali nuove funzioni disponibili.
