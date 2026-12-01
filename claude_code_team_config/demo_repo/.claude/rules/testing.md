---
paths:
  - "**/tests/**/*.py"
  - "**/test_*.py"
---

# Convenzioni sui test

Marker di verifica: RULE-TESTING

Questa regola ha un frontmatter `paths`: Claude Code la carica solo quando
si lavora su file di test, **ovunque** si trovino nel monorepo. È il motivo
per cui non sta in un CLAUDE.md di directory: i test sono sparsi in tutti i
package, e servirebbe una copia per cartella.

- Un file di test per modulo: `tests/test_<modulo>.py`.
- Nomi dei test nella forma `test_<comportamento>_<condizione>`.
- Niente chiamate di rete: i client esterni si sostituiscono con fake.
- Gli importi nei test si scrivono con `Decimal("12.50")`, mai con float.
