"""Verifica DAL VIVO, con il Claude Agent SDK, la configurazione di
demo_repo/ che inspect_config.py descrive offline.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Quattro verifiche, ognuna lanciabile da sola:
    python verify_live.py config   # CONCETTI 1-3: cosa arriva nel contesto
    python verify_live.py skill    # CONCETTO 5: skill in fork vs esplorazione diretta
    python verify_live.py plan     # CONCETTO 9: plan mode vs esecuzione diretta
    python verify_live.py mcp      # CONCETTI 7-8: server MCP, token dall'ambiente
    python verify_live.py context  # CONCETTO 11: scratchpad, /compact, riassunto fra fasi
    python verify_live.py scopes   # CONCETTI 1, 4, 6: chi riceve command, skill e CLAUDE.md
    python verify_live.py          # tutte e sei

Perché l'SDK e non la CLI interattiva: con query() si può leggere lo stream
dei messaggi e confrontare in codice ciò che Claude Code ha caricato con ciò
che inspect_config.py prevede. `setting_sources=["project"]` fa leggere
all'SDK solo i file di progetto (CLAUDE.md, .claude/, .mcp.json), senza le
impostazioni personali di chi lancia lo script. Senza l'opzione l'SDK carica
tutte le sorgenti (utente, progetto, locale), come la CLI; con
`setting_sources=[]` non ne carica nessuna. (Correzione del 04/11/2026: una
versione precedente diceva che senza l'opzione non si carica niente.)

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
Niente gemello _raw_api: l'oggetto del task è la configurazione di Claude
Code, che con l'API grezza non esiste (vedi CONCETTI.md, in cima).
"""

import asyncio
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, query

from inspect_config import MARKER, REPO, sources_for
from shared.message_logger import configure_logging, logger

MODEL = "claude-haiku-4-5"

# Il preset "claude_code" è il system prompt di Claude Code. CLAUDE.md e le
# regole arrivano perché setting_sources include "project".
PRESET = {"type": "preset", "preset": "claude_code"}


def base_options(**overrides) -> ClaudeAgentOptions:
    options = dict(
        cwd=str(REPO),
        setting_sources=["project"],
        model=MODEL,
        system_prompt=PRESET,
        # .mcp.json contiene anche il server "github", che si avvia con npx
        # e scaricherebbe un pacchetto a ogni esecuzione. Le verifiche che
        # non riguardano MCP lo escludono: strict_mcp_config fa usare SOLO i
        # server passati in mcp_servers (qui nessuno).
        strict_mcp_config=True,
        mcp_servers={},
    )
    options.update(overrides)
    return ClaudeAgentOptions(**options)


async def run_query(prompt: str, options: ClaudeAgentOptions) -> dict:
    """Esegue una query e riassume lo stream: tool usati nella sessione
    principale, testo finale, turni e costo."""
    summary = {"main_tool_calls": [], "tool_results": 0, "result": "", "num_turns": 0, "cost": 0.0}
    async for message in query(prompt=prompt, options=options):
        name = type(message).__name__
        if name == "AssistantMessage" and getattr(message, "parent_tool_use_id", None) is None:
            for block in message.content:
                if type(block).__name__ == "ToolUseBlock":
                    summary["main_tool_calls"].append(block.name)
        elif name == "UserMessage" and getattr(message, "parent_tool_use_id", None) is None:
            content = message.content if isinstance(message.content, list) else []
            summary["tool_results"] += sum(1 for b in content if type(b).__name__ == "ToolResultBlock")
        elif name == "ResultMessage":
            summary.update(result=message.result or "", num_turns=message.num_turns, cost=message.total_cost_usd or 0.0)
    return summary


# ---------------------------------------------------------------- 1. config
MARKER_PROMPT = (
    "Use the Read tool on {target}. Then, WITHOUT reading any other file, list every marker token "
    "matching STD-XXX or RULE-XXX that appears in your system instructions, CLAUDE.md memory or "
    "system reminders (do not count the content of the file you read). "
    "Reply only with a comma-separated list, or NONE."
)

CONFIG_TARGETS = ["packages/payments/api/refunds.py", "packages/catalog/tests/test_products.py", "infra/main.tf"]


async def verify_config() -> None:
    logger.info("\n### 1. Cosa arriva nel contesto (CONCETTI 1-3)")
    for target in CONFIG_TARGETS:
        # CONCETTO 1-3 (CONCETTI.md): previsione offline vs osservazione reale.
        expected = {m for src in sources_for(target) for m in src.markers}
        options = base_options(tools=["Read"], allowed_tools=["Read"], max_turns=4)
        out = await run_query(MARKER_PROMPT.format(target=target), options)
        observed = set(MARKER.findall(out["result"]))
        verdict = "OK, coincide" if observed == expected else f"DIVERSO (mancano {sorted(expected - observed)}, in più {sorted(observed - expected)})"
        logger.info("%-42s atteso=%s", target, sorted(expected))
        logger.info("%-42s osservato=%s -> %s", "", sorted(observed), verdict)

    # CONCETTO 1 (CONCETTI.md): diagnosi di un problema di gerarchia. Se la
    # sessione non legge le impostazioni di progetto, NESSUNO standard del
    # team arriva: è ciò che vede un collega quando le istruzioni stanno in
    # un livello che lui non riceve.
    options = base_options(setting_sources=[], tools=["Read"], allowed_tools=["Read"], max_turns=4)
    out = await run_query(MARKER_PROMPT.format(target=CONFIG_TARGETS[0]), options)
    logger.info("%-42s setting_sources=[] -> osservato=%s", CONFIG_TARGETS[0], sorted(set(MARKER.findall(out["result"]))) or "nessun marker")


# ---------------------------------------------------------------- 2. skill
async def verify_skill() -> None:
    logger.info("\n### 2. Skill in fork vs esplorazione nella sessione principale (CONCETTO 5)")
    tools = ["Read", "Grep", "Glob", "Skill"]
    # CONCETTO 5 (CONCETTI.md): la skill ha `context: fork`. L'esplorazione
    # avviene in un sub-agente: alla sessione principale arriva solo il
    # riepilogo.
    forked = await run_query("/analyze-deps payments", base_options(tools=tools, allowed_tools=tools, max_turns=10))
    # Stessa esplorazione chiesta direttamente, senza skill: ogni Glob, Grep e
    # Read finisce nel contesto della sessione principale.
    direct_prompt = (
        "Map the internal dependencies of packages/payments/: list its Python modules with Glob, find every "
        "import with Grep, read the modules if needed, then summarise dependencies towards other packages."
    )
    direct = await run_query(direct_prompt, base_options(tools=tools[:3], allowed_tools=tools[:3], max_turns=10))
    for label, out in (("skill /analyze-deps (fork)", forked), ("esplorazione diretta", direct)):
        logger.info(
            "%-28s tool_result nel contesto principale=%d, tool chiamati=%s, costo=$%.4f",
            label, out["tool_results"], out["main_tool_calls"] or "-", out["cost"],
        )
    logger.info("riepilogo della skill: %s", forked["result"][:300].replace("\n", " "))


# ---------------------------------------------------------------- 3. plan
def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        digest.update(str(path.relative_to(root)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]


async def verify_plan() -> None:
    logger.info("\n### 3. Plan mode vs esecuzione diretta (CONCETTO 9)")
    # CONCETTO 9 (CONCETTI.md): una modifica su più file con una decisione di
    # design (dove mettere il tipo condiviso) -> plan mode. Il repository
    # non deve cambiare: il plan mode esplora e propone, non modifica.
    before = tree_hash(REPO)
    plan = await run_query(
        "Migrate every API handler in all packages to return a shared ErrorResponse dataclass instead of plain dicts for errors.",
        base_options(permission_mode="plan", max_turns=15),
    )
    after = tree_hash(REPO)
    logger.info("plan mode: tool chiamati=%s", plan["main_tool_calls"])
    logger.info("plan mode: demo_repo invariato? %s (hash %s -> %s)", before == after, before, after)
    logger.info("plan mode: piano proposto: %s", plan["result"][:400].replace("\n", " "))

    # CONCETTO 9 (CONCETTI.md): una correzione su un file, con la causa già
    # nota -> esecuzione diretta. Si lavora su una COPIA temporanea, per non
    # sporcare demo_repo/ a ogni esecuzione.
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "demo_repo"
        shutil.copytree(REPO, copy)
        original = (copy / "packages/payments/api/refunds.py").read_text()
        direct = await run_query(
            "In packages/payments/api/refunds.py the amount is converted with float(). Replace it with Decimal, nothing else.",
            base_options(cwd=str(copy), tools=["Read", "Edit"], allowed_tools=["Read", "Edit"], permission_mode="acceptEdits", max_turns=6),
        )
        changed = (copy / "packages/payments/api/refunds.py").read_text()
        diff = [line for line in changed.splitlines() if line not in original.splitlines()]
        logger.info("esecuzione diretta: tool chiamati=%s, righe cambiate=%s", direct["main_tool_calls"], diff)


# ---------------------------------------------------------------- 4. mcp
def tickets_server_config() -> dict:
    """Il server "tickets" così com'è in .mcp.json, con una sola modifica:
    `command` diventa l'interprete che sta eseguendo questo script, così il
    server trova il pacchetto `mcp` anche se "python" nel PATH è un altro."""
    server = json.loads((REPO / ".mcp.json").read_text())["mcpServers"]["tickets"]
    return {**server, "command": sys.executable, "args": [str(REPO / "tools/tickets_mcp_server.py")]}


async def verify_mcp() -> None:
    logger.info("\n### 4. Server MCP di progetto, token dall'ambiente (CONCETTI 7-8)")
    prompt = (
        "First read the MCP resource tickets://open to see which tickets exist. "
        "Then call get_ticket for the first payments ticket, and report exactly what the tool returned."
    )
    # Le risorse MCP si leggono con due tool built-in di Claude Code: vanno
    # abilitati esplicitamente, come i tool MCP veri e propri.
    resource_tools = ["ListMcpResourcesTool", "ReadMcpResourceTool"]
    tools = ["mcp__tickets__get_ticket", *resource_tools]
    # CONCETTO 7 (CONCETTI.md): .mcp.json scrive "${TICKETS_API_TOKEN}", non il
    # token. Il valore arriva dall'ambiente di chi lancia Claude Code: qui lo
    # simuliamo con l'opzione `env`, una volta presente e una volta assente.
    for label, env in (("token presente", {"TICKETS_API_TOKEN": "demo-token"}), ("token assente", {"TICKETS_API_TOKEN": ""})):
        options = base_options(mcp_servers={"tickets": tickets_server_config()}, env=env, tools=resource_tools, allowed_tools=tools, max_turns=6)
        out = await run_query(prompt, options)
        logger.info("%s: tool chiamati=%s", label, out["main_tool_calls"])
        logger.info("%s: risposta=%s", label, out["result"][:600].replace("\n", " "))


# ---------------------------------------------------------------- 5. contesto
EXPLORE_PROMPT = (
    "Explore packages/payments/ with Glob, Grep and Read: its modules, the functions they define, what they import, "
    "and how money amounts are handled. Then write your key findings to notes/scratchpad.md: exact file paths, "
    "function names and types, one line each. Specific names only, no generic descriptions."
)
QUESTION = "Which function handles refunds in packages/payments, in which file, and what type does it use for the amount?"


def messages_tokens(usage: dict) -> int:
    return sum(c["tokens"] for c in usage["categories"] if "message" in c["name"].lower())


async def ask_in_session(client: ClaudeSDKClient, prompt: str) -> dict:
    out = {"tools": [], "result": "", "cost": 0.0}
    await client.query(prompt)
    async for message in client.receive_response():
        name = type(message).__name__
        if name == "AssistantMessage":
            out["tools"] += [b.name for b in message.content if type(b).__name__ == "ToolUseBlock"]
        elif name == "ResultMessage":
            out.update(result=message.result or "", cost=message.total_cost_usd or 0.0)
    return out


async def verify_context() -> None:
    logger.info("\n### 5. Contesto su codebase grandi: scratchpad, /compact, riassunto fra fasi (CONCETTO 11)")
    tools = ["Read", "Grep", "Glob", "Write"]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "demo_repo"
        shutil.copytree(REPO, work)
        options = base_options(cwd=str(work), tools=tools, allowed_tools=tools, max_turns=16)
        # Fase 1, una sola sessione aperta: esplorazione, scratchpad, /compact.
        async with ClaudeSDKClient(options=options) as client:
            explore = await ask_in_session(client, EXPLORE_PROMPT)
            before = await client.get_context_usage()
            # CONCETTO 11 (CONCETTI.md): /compact è un comando come gli altri,
            # e nell'SDK si manda come prompt. Riassume la storia della sessione.
            await ask_in_session(client, "/compact")
            after = await client.get_context_usage()
            # Dopo la compattazione i dettagli dell'esplorazione sono riassunti:
            # lo scratchpad su disco li conserva per esteso.
            answer = await ask_in_session(client, QUESTION + " Check notes/scratchpad.md before searching the code again.")
        scratchpad = (work / "notes/scratchpad.md").read_text() if (work / "notes/scratchpad.md").exists() else ""
        logger.info("fase 1, esplorazione: tool=%s", explore["tools"])
        logger.info("scratchpad scritto (%d righe):\n%s", len(scratchpad.splitlines()), scratchpad[:900])
        logger.info("contesto prima di /compact: %d token totali, %d nei messaggi", before["totalTokens"], messages_tokens(before))
        logger.info("contesto dopo /compact:     %d token totali, %d nei messaggi", after["totalTokens"], messages_tokens(after))
        logger.info("domanda dopo /compact: tool=%s, risposta=%s", answer["tools"] or "-", answer["result"][:300].replace("\n", " "))

        # Fase 2: sessioni NUOVE. Con il riassunto della fase 1 nel contesto
        # iniziale, oppure senza, a parità di domanda.
        read_only = base_options(cwd=str(work), tools=tools[:3], allowed_tools=tools[:3], max_turns=10)
        with_summary = await run_query(f"Findings from the previous exploration phase:\n{scratchpad}\n\n{QUESTION}", read_only)
        without = await run_query(QUESTION, read_only)
        for label, out in (("fase 2 con riassunto iniettato", with_summary), ("fase 2 senza riassunto", without)):
            logger.info("%-31s tool=%s, costo=$%.4f, risposta=%s", label, out["main_tool_calls"] or "-", out["cost"], out["result"][:200].replace("\n", " "))


# ---------------------------------------------------------------- 6. scope
USER_LEVEL = Path(__file__).resolve().parent / "user_level_examples"
DEMO_COMMANDS = {"review", "analyze-deps", "scaffold-migration", "review-strict", "standup"}


async def session_view(config_dir: Path | None, prompt: str) -> dict:
    """Una sessione con una cartella di configurazione utente data: quali
    command e skill vede, e quali file di memoria ha caricato.

    Con una cartella diversa da ~/.claude la CLI non trova le credenziali e
    risponde "Not logged in": l'elenco di command, skill e memoria arriva
    lo stesso, perché la CLI lo costruisce all'avvio, prima di chiamare il
    modello. Con config_dir=None si usa la sessione autenticata, limitata
    alle impostazioni di progetto."""
    if config_dir is None:
        options = base_options(tools=["Read"], allowed_tools=["Read"], max_turns=3)
    else:
        options = base_options(setting_sources=["user", "project"], env={"CLAUDE_CONFIG_DIR": str(config_dir)},
                               tools=["Read"], allowed_tools=["Read"], max_turns=3)
    view = {"commands": [], "skills": [], "memory": [], "tools": [], "result": ""}
    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for message in client.receive_response():
            if type(message).__name__ == "SystemMessage" and getattr(message, "subtype", "") == "init":
                view["commands"] = sorted(set(message.data.get("slash_commands", [])) & DEMO_COMMANDS)
                view["skills"] = sorted(set(message.data.get("skills", [])) & DEMO_COMMANDS)
            elif type(message).__name__ == "AssistantMessage":
                view["tools"] += [b.name for b in message.content if type(b).__name__ == "ToolUseBlock"]
            elif type(message).__name__ == "ResultMessage":
                view["result"] = message.result or ""
        # CONCETTO 1 (CONCETTI.md): get_context_usage() restituisce i file di
        # memoria caricati, gli stessi che mostra /memory in una sessione
        # interattiva.
        usage = await client.get_context_usage()
        view["memory"] = [(m["type"], str(Path(m["path"]).relative_to(REPO)) if str(m["path"]).startswith(str(REPO)) else m["path"])
                          for m in usage.get("memoryFiles", [])]
    return view


async def verify_scopes() -> None:
    logger.info("\n### 6. Chi riceve command, skill e CLAUDE.md (CONCETTI 1, 4, 6)")
    with tempfile.TemporaryDirectory() as tmp:
        # Due sviluppatori sullo stesso repository. CLAUDE_CONFIG_DIR sposta la
        # cartella ~/.claude: così il test non tocca quella vera.
        teammate = Path(tmp) / "teammate"
        teammate.mkdir()
        me = Path(tmp) / "me"
        (me / "skills").mkdir(parents=True)
        shutil.copytree(USER_LEVEL / "skills/review-strict", me / "skills/review-strict")
        shutil.copytree(USER_LEVEL / "commands", me / "commands")
        shutil.copy(USER_LEVEL / "CLAUDE.md", me / "CLAUDE.md")

        start = "Reply with OK."
        on_payments = "Use the Read tool on packages/payments/api/refunds.py, then reply with OK."
        for label, config_dir in (("collega (nessuna config personale)", teammate), ("io (skill e CLAUDE.md personali)", me)):
            view = await session_view(config_dir, start)
            logger.info("%-36s command=%s skill=%s", label, view["commands"], view["skills"])
            logger.info("%-36s memoria all'avvio=%s", "", view["memory"])
        # CONCETTO 1 (CONCETTI.md): il CLAUDE.md di una sottocartella non è
        # nella memoria all'avvio; si aggiunge quando Claude tocca un file lì.
        view = await session_view(None, on_payments + " Before OK, list every marker token matching STD-XXX or RULE-XXX in your instructions or system reminders.")
        logger.info("%-36s tool=%s, marker visti=%s", "file in packages/payments (autenticato)", view["tools"], sorted(set(MARKER.findall(view["result"]))))
        logger.info("%-36s memoria secondo get_context_usage=%s", "", view["memory"])


CHECKS = {"config": verify_config, "skill": verify_skill, "plan": verify_plan, "mcp": verify_mcp,
          "context": verify_context, "scopes": verify_scopes}


async def main(names: list[str]) -> None:
    for name in names:
        await CHECKS[name]()


if __name__ == "__main__":
    configure_logging()
    selected = sys.argv[1:] or list(CHECKS)
    unknown = [n for n in selected if n not in CHECKS]
    if unknown:
        sys.exit(f"Verifiche sconosciute: {unknown}. Disponibili: {list(CHECKS)}")
    asyncio.run(main(selected))
