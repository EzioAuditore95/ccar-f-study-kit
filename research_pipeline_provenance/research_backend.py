"""Backend finto del sistema di ricerca, condiviso da research.py (SDK) e
research_raw_api.py.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Perché un modulo condiviso (eccezione motivata, come negli altri task
recenti): il corpus delle fonti, i tool, i prompt dei tre ruoli e il
controllo del report finale devono essere IDENTICI nelle due versioni.
Cambia solo chi orchestra la delega: il motore dell'SDK (AgentDefinition e
tool Agent) o il nostro codice (cicli annidati con l'API grezza).

Nessuna dipendenza da claude_agent_sdk o anthropic: si testa offline
(test_research_backend.py).
"""

import json
import re

TOPIC = "The state of heat pump adoption in Europe"
SUBTOPICS = ["sales trend in 2024", "share of building heating", "installation costs", "policy incentives"]

# ---------------------------------------------------------------- corpus
# Le fonti sono costruite per esercitare tre casi della guida (5.6):
# - due statistiche DIVERSE sullo stesso periodo (vendite 2024: -21% contro
#   -17%), con una ragione metodologica (21 paesi contro 14): conflitto vero;
# - due valori diversi in ANNI diversi (10% nel 2023, 13% nel 2026): non è
#   un conflitto, è un'evoluzione nel tempo;
# - una ricerca che va in timeout con un solo risultato parziale.
SOURCES = {
    "https://ehpa.example/market-report-2025": {
        "title": "European Heat Pump Market Report 2025", "publisher": "European Heat Pump Association",
        "publication_date": "2025-05-12", "topics": ["sales"],
        "text": ("Heat pump sales across the 21 European countries we track fell 21% in 2024 compared with 2023. "
                 "The decline was steepest in Germany and Italy, where subsidy schemes were revised."),
    },
    "https://energywatch.example/heat-pump-slowdown": {
        "title": "Heat pump slowdown: what the 2024 numbers say", "publisher": "EnergyWatch",
        "publication_date": "2025-06-03", "topics": ["sales"],
        "text": ("Our tracking of 14 EU markets shows heat pump sales dropped 17% in 2024. "
                 "Nordic markets, which we do not cover, are excluded from this figure."),
    },
    "https://iea.example/heat-pumps-outlook-2023": {
        "title": "The Future of Heat Pumps", "publisher": "International Energy Agency",
        "publication_date": "2023-11-20", "topics": ["share"],
        "text": "Heat pumps currently meet around 10% of building heating needs in Europe.",
    },
    "https://iea.example/heat-pumps-update-2026": {
        "title": "Heat Pumps Tracking Update", "publisher": "International Energy Agency",
        "publication_date": "2026-03-15", "topics": ["share"],
        "text": "Heat pumps now meet about 13% of building heating needs in Europe, up from 10% three years earlier.",
    },
    "https://consumer-energy.example/install-costs": {
        "title": "What a heat pump really costs", "publisher": "Consumer Energy Council",
        "publication_date": "2025-09-01", "topics": ["cost"],
        "text": "A typical air-to-water heat pump installation costs between 8,000 and 14,000 euros before incentives.",
    },
    "https://gse.example/conto-termico-summary": {
        "title": "Conto Termico: scheme summary", "publisher": "GSE (Italy)",
        "publication_date": "2025-02-10", "topics": ["policy"],
        "text": "Italy's Conto Termico scheme covers up to 65% of eligible heat pump costs for households.",
    },
}

KEYWORDS = {"sales": "sales", "share": "share", "heating needs": "share", "cost": "cost", "install": "cost",
            "incentive": "policy", "subsid": "policy", "policy": "policy", "grant": "policy"}

# Il motore di ricerca va in timeout sulle ricerche di policy: ogni volta,
# quindi ritentare non basta (CONCETTO 4).
TIMEOUT_TOPICS = {"policy"}

# Campi rumorosi che un vero motore di ricerca restituisce per ogni
# risultato. Servono solo a mostrare perché conviene ridurre l'output
# (CONCETTO 5): per la ricerca ne bastano quattro.
NOISE_FIELDS = {
    "crawl_id": "c-88213", "language": "en", "word_count": 1840, "reading_time_min": 7, "author_bio": "Energy analyst since 2011.",
    "seo_keywords": ["heat pump", "energy", "europe"], "related_links": ["https://example.org/a", "https://example.org/b"],
    "ad_slots": 3, "cookie_banner": True, "last_crawled": "2026-09-29T02:14:00Z", "page_rank": 0.62, "canonical": True,
}
RELEVANT_FIELDS = ("title", "url", "publication_date", "snippet")


def _topic_of(query: str) -> str | None:
    q = query.lower()
    return next((topic for key, topic in KEYWORDS.items() if key in q), None)


def _result(url: str) -> dict:
    source = SOURCES[url]
    return {"title": source["title"], "url": url, "publication_date": source["publication_date"],
            "snippet": source["text"][:120], "publisher": source["publisher"], **NOISE_FIELDS}


def web_search(query: str) -> tuple[dict, bool]:
    """Restituisce (payload, is_error). Output VERBOSO di proposito."""
    topic = _topic_of(query)
    urls = [u for u, s in SOURCES.items() if topic in s["topics"]] if topic else []
    if topic in TIMEOUT_TOPICS:
        # CONCETTO 4 (CONCETTI.md): errore strutturato con tutto ciò che
        # serve per decidere: tipo di guasto, query tentata, risultati
        # parziali già ottenuti, alternative possibili.
        return {
            "errorCategory": "transient", "isRetryable": True, "failure_type": "timeout",
            "attempted_query": query,
            "partial_results": [_result(urls[0])] if urls else [],
            "alternatives": ["search a single country's scheme by name", "use an official government source directly"],
            "message": "Search backend timed out after returning 1 of an estimated 12 results.",
        }, True
    # CONCETTO 4 (CONCETTI.md): nessun risultato è un risultato VALIDO, non
    # un errore d'accesso.
    return {"query": query, "results": [_result(u) for u in urls]}, False


def fetch_document(url: str) -> tuple[dict, bool]:
    source = SOURCES.get(url)
    if source is None:
        return {"errorCategory": "validation", "isRetryable": False, "message": f"Unknown URL {url}"}, True
    return {"url": url, "title": source["title"], "publisher": source["publisher"],
            "publication_date": source["publication_date"], "text": source["text"]}, False


def trim_search_results(payload: dict) -> dict:
    """CONCETTO 5 (CONCETTI.md): tiene solo i campi utili di ogni risultato,
    prima che finiscano nel contesto. Vale anche per i risultati parziali di
    un errore."""
    def trim(result: dict) -> dict:
        return {k: result[k] for k in RELEVANT_FIELDS if k in result}

    out = dict(payload)
    for key in ("results", "partial_results"):
        if key in out:
            out[key] = [trim(r) for r in out[key]]
    return out


TOOLS = {"web_search": web_search, "fetch_document": fetch_document}

TOOL_SPECS = [
    {
        "name": "web_search",
        "description": ("Search the web. Returns results with title, url, publication_date and a snippet. "
                        "Errors are JSON with failure_type, attempted_query and partial_results."),
        "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
    {
        "name": "fetch_document",
        "description": "Fetch the full text of a document by URL, with its publisher and publication date.",
        "input_schema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    },
]


def execute(name: str, tool_input: dict) -> tuple[dict, bool]:
    return TOOLS[name](**tool_input)


def to_text(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)


# ---------------------------------------------------------------- prompt
# CONCETTO 3 (CONCETTI.md): il subagente di ricerca restituisce dati
# strutturati, con la PROVENIENZA di ogni affermazione (fonte, estratto,
# data), non un testo discorsivo. Il limite di ricerche e la definizione di
# "partial" sono stati aggiunti dopo un'esecuzione reale in cui i
# ricercatori facevano fino a 15 ricerche e si dichiaravano tutti "partial".
RESEARCHER_PROMPT = """You research ONE subtopic and return structured findings. You have web_search and fetch_document.
Use at most 3 web_search calls, then fetch the relevant documents. For every claim, keep where it comes from.
If a search fails with isRetryable true, retry ONCE with a different query. If it still fails, stop and report the failure,
keeping any partial results.
status is "ok" when the documents you found answer the subtopic, "partial" only when a tool error prevented part of
the research, "failed" when errors prevented it entirely. Report only what the documents say.
When two documents give different values for the same measure, keep BOTH findings and list them in "conflicts".
Do not choose between them and do not explain the difference away: the coordinator decides.

Your final message must be ONLY this JSON, no prose. In "subtopic", copy the subtopic exactly as you received it.
{"subtopic": "...", "status": "ok" | "partial" | "failed",
 "findings": [{"claim": "...", "evidence_excerpt": "exact words from the document", "source_title": "...",
               "publisher": "...", "source_url": "...", "publication_date": "YYYY-MM-DD", "method_note": "scope or method, if stated"}],
 "conflicts": [{"measure": "...", "values": [{"value": "...", "publisher": "...", "publication_date": "YYYY-MM-DD",
                "period": "the period the value refers to", "method_note": "..."}]}],
 "error": null | {"failure_type": "...", "attempted_queries": ["..."], "partial_results_count": 0, "alternatives": ["..."]}}"""

# CONCETTO 6 (CONCETTI.md): la sintesi deve conservare le attribuzioni,
# distinguere ciò che è consolidato da ciò che è conteso, non leggere come
# conflitto una differenza nel tempo, e dichiarare i buchi di copertura.
# La sintesi in cima e le sezioni esplicite servono anche a contrastare
# l'effetto "lost in the middle" in chi leggerà il report.
# CONCETTO 6bis (CONCETTI.md): ogni contenuto nel formato adatto. I valori
# numerici a confronto vanno in tabella, il resto in prosa o in elenco.
SYNTHESIZER_PROMPT = """You write a research report from structured findings you receive in your task description.
You have no tools: use ONLY the findings you are given. Rules:
- Every factual sentence cites its source as [publisher, publication_date].
- When two sources give different values for the SAME period, do not pick one: report both, each with its source and method_note, in "Contested findings".
- When values differ because they refer to DIFFERENT dates, that is a change over time, not a conflict: put it in "Changes over time".
- Subtopics whose research failed or was partial go in "Coverage gaps", saying what was attempted.
- If the coordinator gives you a reconciliation for a conflict, follow it.
- Render each kind of content in its own format: in "Contested findings" and "Changes over time" put the values in a
  markdown table (value | period | source | date | method note), then one sentence of prose; narrative findings stay prose;
  coverage gaps are a bulleted list.

Report structure, in this order:
## Key findings summary   (3-5 bullets)
## Well-established findings
## Contested findings
## Changes over time
## Coverage gaps"""

COORDINATOR_PROMPT = f"""You coordinate a research report on: "{TOPIC}".
Subtopics: {", ".join(SUBTOPICS)}.

1. Delegate each subtopic to a "researcher" subagent. The subtopics are independent: launch ALL researcher calls in the SAME response, so they run in parallel.
2. Subagents do not see this conversation. Give each researcher its subtopic explicitly in the prompt, written exactly as listed above.
3. When all researchers are done, read the "conflicts" they reported and decide, for each one, how the report must treat it:
   "contested" when the values refer to the same period, "change_over_time" when they refer to different periods.
   Write your decisions as a block that starts with "RECONCILIATION:", one line per conflict with the measure, the decision and why.
4. Delegate to ONE "synthesizer" subagent. Its prompt must contain your RECONCILIATION block and the COMPLETE JSON returned by every researcher, including failures and partial results: the synthesizer sees nothing else.
5. Do not search yourself. When the synthesizer returns, reply with its report unchanged."""


# ---------------------------------------------------------------- verifica del report
def check_report(report: str) -> dict[str, bool]:
    """CONCETTO 6 (CONCETTI.md): controlli DETERMINISTICI sul report finale,
    come scoring.py negli altri task. Ognuno corrisponde a una regola della
    guida sulla provenienza (5.6) e sulla propagazione degli errori (5.3)."""
    text = report.lower()

    def section(title: str) -> str:
        match = re.search(rf"##\s*{title}(.*?)(?=\n##\s|\Z)", report, re.S | re.I)
        return match.group(1).lower() if match else ""

    contested = section("contested findings")
    over_time = section("changes over time")
    gaps = section("coverage gaps")
    return {
        "conflict_kept_with_both_values": "21%" in contested and "17%" in contested,
        "conflict_attributed_to_both_sources": ("heat pump association" in contested or "ehpa" in contested) and "energywatch" in contested,
        "temporal_change_not_called_conflict": "10%" in over_time and "13%" in over_time and "10%" not in contested,
        "coverage_gap_for_incentives": "incentive" in gaps or "policy" in gaps,
        "every_section_present": all(section(t) for t in ("key findings summary", "well-established findings",
                                                           "contested findings", "changes over time", "coverage gaps")),
        "citations_have_dates": len(re.findall(r"20\d\d-\d\d-\d\d", text)) >= 5,
        # CONCETTO 6bis: i valori a confronto sono in tabella, non in prosa.
        "numeric_values_in_tables": _has_table(contested) and _has_table(over_time),
    }


def _has_table(section_text: str) -> bool:
    rows = [line for line in section_text.splitlines() if line.strip().startswith("|")]
    return len(rows) >= 3  # intestazione, separatore, almeno una riga di dati
