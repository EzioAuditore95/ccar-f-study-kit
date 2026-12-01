# support_agent_escalation

Agente di supporto clienti con tool MCP custom, hook `PreToolUse` e
`PostToolUse`, errori strutturati ed escalation con handoff. È lo scenario 1
e il Preparation Exercise 1 della guida d'esame.

Concetti: [CONCETTI.md](CONCETTI.md) (Task Statement 1.4, 1.5, 2.1, 2.2,
2.3, 5.2).

## Setup

```bash
pip install -r requirements.txt
```

## Esecuzione

```bash
cd support_agent_escalation

# Offline, nessuna chiamata a Claude
python test_support_backend.py   # 10 test: policy, errori, date
python test_agent_raw_api.py     # 5 test: ciclo raw con un client finto

# Agent SDK: riusa la sessione della CLI `claude`, non serve la API key
python agent.py                     # 7 scenari (~$0.30 con haiku)
python agent.py threshold late      # solo alcuni
python agent.py --without-hooks     # stesse regole, ma solo nel prompt

# API grezza: richiede ANTHROPIC_API_KEY
export ANTHROPIC_API_KEY=<la tua chiave>
python agent_raw_api.py
```

Scenari: `damaged`, `threshold`, `ambiguous`, `human`, `multi`,
`policy_gap`, `late` (vedi la tabella in CONCETTI.md). I log finiscono in
`logs/`.
