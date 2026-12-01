# research_pipeline_provenance

Sistema di ricerca multi-agente: un coordinator delega a ricercatori in
parallelo e poi a un sintetizzatore. Mostra passaggio esplicito del
contesto, errori strutturati con risultati parziali, riduzione dell'output
dei tool e provenienza delle fonti (conflitti, dati nel tempo, buchi di
copertura). Più una demo delle sessioni: ripresa, fork e ripartenza da un
riassunto.

Concetti: [CONCETTI.md](CONCETTI.md) (Task Statement 1.3, 1.7, 5.1, 5.3,
5.6).

## Setup

```bash
pip install -r requirements.txt
```

## Esecuzione

```bash
cd research_pipeline_provenance

# Offline, nessuna chiamata a Claude
python test_research_backend.py    # 7 test: fonti, timeout, taglio, verifica del report
python test_research_raw_api.py    # 4 test: orchestrazione raw con un client finto
python test_sessions_raw_api.py    # 2 test: ripresa e fork come file

# Agent SDK: riusa la sessione della CLI `claude`, non serve la API key
python research.py                 # pipeline completa (~$0.30, ~90 s)
python sessions.py                 # ripresa e fork (~$0.05); --keep per conservare le sessioni

# API grezza: richiede ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=<la tua chiave>
python research_raw_api.py
python sessions_raw_api.py         # salva le sessioni in sessions/
```

I log finiscono in `logs/`. `sessions.py` cancella alla fine le sessioni che
crea. Con `--keep` restano, e si riprendono con `claude --resume t10-audit`
da questa cartella.
