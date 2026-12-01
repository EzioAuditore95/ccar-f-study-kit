"""Stato di sessione con il Claude Agent SDK: ripresa, fork, ripartenza da
un riassunto.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 7.

Quattro passi sulla stessa analisi delle fonti di research_backend.py:
1. una sessione di analisi, rinominata "t10-audit" (come `claude --resume t10-audit`);
2. la ripresa di quella sessione (`resume`), dicendo quale documento è
   cambiato: la ri-analisi deve essere mirata, non un'esplorazione da capo;
3. due fork (`fork_session=True`) dalla stessa base, per esplorare due
   strutture di report senza che una contamini l'altra;
4. per confronto, una sessione NUOVA che riceve solo un riassunto strutturato.

Uso:
    python sessions.py          # alla fine cancella le sessioni create
    python sessions.py --keep   # le lascia su disco: `claude --resume t10-audit` da questa cartella

Richiede che la CLI di Claude Code sia autenticata.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, delete_session, query, rename_session, tool

import research_backend as backend
from shared.message_logger import configure_logging, logger

HERE = Path(__file__).resolve().parent
MODEL = "claude-haiku-4-5"
EHPA, ENERGYWATCH, IEA_2026 = ("https://ehpa.example/market-report-2025", "https://energywatch.example/heat-pump-slowdown",
                               "https://iea.example/heat-pumps-update-2026")


@tool("fetch_document", backend.TOOL_SPECS[1]["description"], backend.TOOL_SPECS[1]["input_schema"])
async def fetch_document(args: dict) -> dict:
    payload, is_error = backend.fetch_document(args["url"])
    return {"content": [{"type": "text", "text": backend.to_text(payload)}], "is_error": is_error}


SERVER = create_sdk_mcp_server(name="research", tools=[fetch_document])


# Senza questo contesto il modello rifiuta di leggere gli URL ".example",
# che "non esistono su internet" (verificato dal vivo).
SYSTEM_PROMPT = ("You are a research analyst. fetch_document reads from the team's internal document archive: "
                 "URLs such as https://ehpa.example/... are archive identifiers, and always work.")


def options(**extra) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(model=MODEL, cwd=str(HERE), system_prompt=SYSTEM_PROMPT, tools=[], mcp_servers={"research": SERVER},
                              allowed_tools=["mcp__research__fetch_document"], max_turns=8, **extra)


async def ask(prompt: str, opts: ClaudeAgentOptions) -> dict:
    out = {"session_id": None, "fetched": [], "text": "", "input_tokens": 0, "cost": 0.0}
    async for message in query(prompt=prompt, options=opts):
        name = type(message).__name__
        if name == "AssistantMessage":
            out["fetched"] += [b.input["url"] for b in message.content if type(b).__name__ == "ToolUseBlock"]
        elif name == "ResultMessage":
            usage = message.usage or {}
            out.update(session_id=message.session_id, text=message.result or "", cost=message.total_cost_usd or 0.0,
                       input_tokens=usage.get("input_tokens", 0) + usage.get("cache_read_input_tokens", 0) + usage.get("cache_creation_input_tokens", 0))
    return out


def show(label: str, out: dict) -> None:
    logger.info("\n### %s", label)
    logger.info("session_id=%s  documenti letti=%s  token in input=%d  costo=$%.4f",
                out["session_id"], [u.split("/")[-1] for u in out["fetched"]] or "nessuno", out["input_tokens"], out["cost"])
    logger.info("%s", out["text"].strip()[:600])


async def main(keep: bool) -> None:
    created = []

    # 1. Analisi iniziale, poi un nome leggibile per ritrovarla.
    audit = await ask(
        f"Fetch these three documents and write a 4-line analysis with the exact figures and their sources: {EHPA}, {ENERGYWATCH}, {IEA_2026}",
        options(),
    )
    created.append(audit["session_id"])
    rename_session(audit["session_id"], "t10-audit", directory=str(HERE))
    show("1. Sessione di analisi (rinominata t10-audit)", audit)

    # 2. Il documento EnergyWatch viene aggiornato. CONCETTO 7: la sessione
    # ripresa ha ancora in contesto i vecchi risultati dei tool; va DETTO
    # cosa è cambiato, così rilegge solo quello.
    backend.SOURCES[ENERGYWATCH]["text"] = backend.SOURCES[ENERGYWATCH]["text"].replace("17%", "18%")
    resumed = await ask(
        f"Since your analysis, only this document was updated: {ENERGYWATCH}. Re-read it, and tell me in 2 lines what changes in your analysis.",
        options(resume=audit["session_id"]),
    )
    show("2. Ripresa con resume, un documento cambiato", resumed)

    # 3. Due fork dalla stessa base: stesse conoscenze, strade indipendenti.
    branch_a = await ask(
        "Propose a 3-section outline for the report, organised BY COUNTRY. The codeword for this branch is ALPHA.",
        options(resume=audit["session_id"], fork_session=True),
    )
    branch_b = await ask(
        "Propose a 3-section outline for the report, organised BY DATA SOURCE. Was any codeword set in this conversation? Answer that first.",
        options(resume=audit["session_id"], fork_session=True),
    )
    created += [branch_a["session_id"], branch_b["session_id"]]
    show("3a. Fork A (per paese)", branch_a)
    show("3b. Fork B (per fonte): conosce la parola chiave di A?", branch_b)
    logger.info("\nid distinti? audit=%s, fork A=%s, fork B=%s -> %s", audit["session_id"][:8], branch_a["session_id"][:8],
                branch_b["session_id"][:8], len({audit["session_id"], branch_a["session_id"], branch_b["session_id"]}) == 3)

    # 4. Ripartire da zero con un riassunto strutturato: conviene quando i
    # risultati dei tool nella vecchia sessione sono in gran parte superati.
    summary = ("Prior analysis (facts only): EHPA 2025-05-12: 2024 sales -21% across 21 countries. "
               "EnergyWatch (updated): 2024 sales -18% across 14 EU markets, Nordics excluded. "
               "IEA 2026-03-15: heat pumps meet ~13% of building heating needs, up from 10% three years earlier.")
    fresh = await ask(f"{summary}\n\nUsing only these facts, write the 2-line key finding of the report.", options())
    created.append(fresh["session_id"])
    show("4. Sessione nuova con riassunto iniettato", fresh)

    if keep:
        logger.info("\nsessioni lasciate su disco: `claude --resume t10-audit` da %s", HERE)
    else:
        for session_id in created:
            delete_session(session_id, directory=str(HERE))
        logger.info("\n%d sessioni cancellate (usa --keep per conservarle)", len(created))


if __name__ == "__main__":
    configure_logging()
    asyncio.run(main("--keep" in sys.argv[1:]))
