# Package `catalog`

Marker di verifica: STD-CATALOG

CLAUDE.md **di directory** del catalogo prodotti. Il catalogo non tratta
dati di pagamento: per questo **non** importa `pci.md`, che resterebbe
solo contesto inutile. Importa invece lo standard sugli errori delle API:

@../../docs/standards/api-errors.md

## Convenzioni del package

- Gli SKU sono stringhe maiuscole nel formato `CAT-0000`.
- Le letture dal catalogo sono idempotenti e cacheable.
