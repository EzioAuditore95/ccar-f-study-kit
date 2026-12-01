---
paths:
  - "packages/*/api/**/*.py"
---

# Convenzioni per gli handler delle API

Marker di verifica: RULE-API

Si applica agli handler di tutti i package (`packages/*/api/`), ma non ai
loro test né all'infrastruttura.

- Gli handler sono funzioni `async def`.
- Ogni handler valida l'input prima di toccare il database.
- Gli errori si restituiscono come dizionario con `error_category` e
  `message`, non come eccezioni che escono dall'handler.
