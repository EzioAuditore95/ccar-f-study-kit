---
paths:
  - "infra/**/*.tf"
---

# Convenzioni Terraform

Marker di verifica: RULE-TERRAFORM

Caricata solo quando si modificano file `.tf` sotto `infra/`: chi lavora
sul codice Python dei package non la riceve mai nel contesto.

- Ogni risorsa ha i tag `team`, `service` e `env`.
- Nessun valore sensibile nelle variabili di default.
- I nomi delle risorse sono in snake_case.
