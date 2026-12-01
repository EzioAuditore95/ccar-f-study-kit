---
name: scaffold-migration
description: Crea lo scheletro di una migrazione del database per una tabella (file di migrazione più test vuoto). Da usare quando si aggiunge o modifica una tabella.
allowed-tools: Write
argument-hint: "<nome-tabella>"
---

# Scaffold della migrazione per `$ARGUMENTS`

Se `$ARGUMENTS` è vuoto, fermati e chiedi il nome della tabella: senza
non si può procedere. (`argument-hint` nel frontmatter lo ricorda già a
chi invoca la skill, ma il controllo resta utile.)

Crea due file:

1. `migrations/<timestamp>_$ARGUMENTS.py` con le funzioni `upgrade()` e
   `downgrade()` vuote e un docstring che descrive la tabella.
2. `migrations/tests/test_<timestamp>_$ARGUMENTS.py` con un test che
   verifica che `downgrade()` annulli `upgrade()`.

Questa skill ha `allowed-tools: Write`. Secondo la guida d'esame
(Task Statement 3.2) questo limita la skill alla creazione di file: niente
Bash, quindi niente migrazioni lanciate per errore sul database, e nessuna
modifica di file esistenti.

Nota (04/11/2026): nella documentazione attuale di Claude Code
`allowed-tools` **pre-approva** i tool elencati, cioè li fa girare senza
conferma; non toglie gli altri. Per escludere davvero Bash ed Edit serve
`disallowed-tools`.
