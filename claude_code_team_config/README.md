# claude_code_team_config

Un mini-monorepo configurato per un team (`demo_repo/`): gerarchia di
CLAUDE.md con `@import`, regole per path in `.claude/rules/`, command e
skill di progetto, server MCP in `.mcp.json`. Più due script: uno che
descrive la configurazione offline, uno che la verifica dal vivo.

Concetti: [CONCETTI.md](CONCETTI.md) (Domain 3 della guida d'esame, più 2.4
e 5.4).

## Setup

```bash
pip install -r requirements.txt
```

`verify_live.py` usa il Claude Agent SDK, che riusa la sessione della CLI
`claude` già autenticata: non serve `ANTHROPIC_API_KEY`.

## Esecuzione

```bash
cd claude_code_team_config

# Offline, nessuna chiamata a Claude
python inspect_config.py                 # cosa si applica a ciascun file d'esempio
python inspect_config.py infra/main.tf   # un file specifico
python test_inspect_config.py            # 8 test sulle regole di caricamento

# Dal vivo, con l'Agent SDK (circa $0.30 in tutto con haiku)
python verify_live.py config   # previsione offline vs contesto reale
python verify_live.py skill    # skill in fork vs esplorazione diretta
python verify_live.py plan     # plan mode vs esecuzione diretta
python verify_live.py mcp      # server MCP, token presente e assente
```

I log finiscono in `logs/`. `verify_live.py plan` non modifica `demo_repo/`:
l'esecuzione diretta lavora su una copia temporanea. Il plan mode salva il
proprio piano in `~/.claude/plans/`, come fa Claude Code normalmente.

## Provarlo anche in modo interattivo

```bash
cd claude_code_team_config/demo_repo
claude
```

Nella sessione:

- `/memory` mostra i file di memoria caricati;
- `/review packages/payments` lancia il command del team (trova il `float`
  lasciato apposta in `refunds.py`);
- `/analyze-deps payments` lancia la skill in fork.

All'avvio Claude Code chiede se approvare i server di `.mcp.json`. Il
server `github` richiede `GITHUB_TOKEN`, e `tickets` usa `TICKETS_API_TOKEN`
(senza, `get_ticket` risponde con un errore strutturato `permission`).
