---
description: Review delle modifiche con la checklist del team
argument-hint: "[path o package da rivedere]"
allowed-tools: Read, Grep, Glob, Bash(git diff:*), Bash(git status:*)
---

Rivedi le modifiche in `$ARGUMENTS` (se vuoto: tutto l'output di
`git diff HEAD`) seguendo la checklist del team.

Segnala **solo** questi problemi, uno per riga, con file e riga:

1. **Bug**: il codice non fa ciò che il nome o il docstring dichiarano.
2. **Sicurezza**: segreti nel codice, dati di carta nei log, input non
   validato che arriva al database.
3. **Importi**: uso di `float` per valori monetari.
4. **Test mancanti**: comportamento modificato senza un test che lo copra.

Non segnalare questioni di stile o di formattazione: le gestisce il
linter. Se non trovi problemi di queste quattro categorie, scrivi
"Nessun problema dalla checklist".
