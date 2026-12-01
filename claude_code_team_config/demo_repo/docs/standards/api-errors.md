# Standard sugli errori delle API

Marker di verifica: STD-API-ERRORS

- Ogni errore ha un `error_category`: `validation`, `not_found`,
  `permission` o `transient`.
- Solo gli errori `transient` sono ritentabili (`is_retryable: true`).
