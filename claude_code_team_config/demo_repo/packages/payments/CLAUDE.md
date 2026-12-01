# Package `payments`

Marker di verifica: STD-PAYMENTS

CLAUDE.md **di directory**: si aggiunge a quello di root quando Claude
lavora su file dentro `packages/payments/`. Contiene solo ciò che è
specifico di questo package.

Il team pagamenti importa esplicitamente i due standard che lo
riguardano, e nessun altro:

@../../docs/standards/pci.md
@../../docs/standards/money.md

## Convenzioni del package

- I rimborsi passano sempre da `api/refunds.py::issue_refund`: nessun
  altro modulo scrive sulla tabella `refunds`.
- Ogni errore restituito alle API ha un `error_category` esplicito.
