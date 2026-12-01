# structured_extraction_pipeline

Estrazione strutturata da documenti non strutturati: schema JSON con enum
`other` e campi nullable, validazione semantica con Pydantic, retry con
feedback, revisione umana, misure per segmento. Più l'elaborazione in batch
con la Message Batches API.

Concetti: [CONCETTI.md](CONCETTI.md) (Task Statement 4.2, 4.3, 4.4, 4.5,
5.5).

## Setup

```bash
pip install -r requirements.txt
```

## Esecuzione

```bash
cd structured_extraction_pipeline

# Offline, nessuna chiamata a Claude
python test_extraction_core.py      # 13 test: schema, validazione, retry, misure
python test_raw_versions.py         # 5 test: tool forzato, batch
python batch_raw_api.py --simulate  # ciclo di vita completo del batch, con un client finto

# Agent SDK: riusa la sessione della CLI `claude`, non serve la API key
python extract.py                   # 8 documenti con few-shot (~$0.20 con haiku)
python extract.py --no-few-shot     # confronto senza esempi

# API grezza: richiede ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=<la tua chiave>
python extract_raw_api.py
python batch_raw_api.py             # batch vero: fino a 24 ore, 50% di costo
```

I log e i risultati completi (`results_*.json`) finiscono in `logs/`.
