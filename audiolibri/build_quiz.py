"""Genera i copioni dei quiz audio dalla banca item del blueprint.

Legge il JSON <script id="quiz-bank"> di blueprint-agentico.html e scrive un
copione per ogni `set` (un set = un task) in copioni/NN-quiz-<task>.md.

Regole:
- usa SOLO `sets`: `holdout_b64` contiene gli item inediti dell'esame
  simulato e non deve mai finire in audio (perderebbe il suo valore di prova)
- l'ordine delle opzioni è lo stesso della pagina: porting di seed() (FNV-1a)
  e ordered() (LCG) del renderer, con lettere A-D posizionali come nella UI
- per ogni item: domanda, opzioni, pausa per rispondere, soluzione e il
  perché di ogni opzione

Uso: python3 audiolibri/build_quiz.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINT = ROOT / "blueprint-agentico.html"
OUT = Path(__file__).resolve().parent / "copioni"
FIRST_NUMBER = 18          # gli episodi 00-17 sono scritti a mano
LETTERS = "ABCDEFGH"
THINK_PAUSE_MS = 6000      # tempo per rispondere a voce, a mente
SHORT_PAUSE_MS = 700
MAX_ITEMS = 10           # oltre, il quiz si spezza in parti (durata e limite 15 MB per asset)


def load_bank():
    html = BLUEPRINT.read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="quiz-bank">([\s\S]*?)</script>', html)
    if not m:
        raise SystemExit("quiz-bank non trovato nel blueprint")
    return json.loads(m.group(1))


def seed(s: str) -> int:
    """Porting di seed() del renderer: FNV-1a a 32 bit su unità UTF-16."""
    h = 2166136261
    data = s.encode("utf-16-le")
    for i in range(0, len(data), 2):
        h ^= data[i] | (data[i + 1] << 8)
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def ordered(item: dict) -> list:
    """Porting di ordered(): Fisher-Yates guidato da un LCG inizializzato su seed(id)."""
    arr = list(item["opts"])
    s = seed(item["id"])
    for i in range(len(arr) - 1, 0, -1):
        s = (s * 1664525 + 1013904223) & 0xFFFFFFFF
        j = s % (i + 1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr


def spoken(text: str) -> str:
    """Toglie il markdown inline (backtick, grassetti) lasciando il testo."""
    text = text.replace("`", "")
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"\1", text)
    return text.strip()


def strip_verdict(rationale: str) -> str:
    """Il razionale a volte inizia già con 'Corretta.': in audio lo dice il copione."""
    return re.sub(r"^(Corretta|Sbagliata|No)\.\s*", "", rationale.strip())


def item_script(n: int, item: dict, domains: dict) -> str:
    opts = ordered(item)
    letters = {o[0]: LETTERS[i] for i, o in enumerate(opts)}
    correct = [letters[k] for k in item["answer"]]
    dom = item["domain"]
    dom_label = "fondamenti tecnici" if dom == "-" else f"task statement {dom}"

    lines = [f"## Domanda {n}", ""]
    lines.append(f"Domanda {n}, {dom_label}.")
    if item["type"] == "multi":
        lines.append("Attenzione: le risposte corrette sono due.")
    lines.append(f"[[slnc {SHORT_PAUSE_MS}]]")
    lines.append(spoken(item["stem"]))
    lines.append(f"[[slnc {SHORT_PAUSE_MS}]]")
    for i, o in enumerate(opts):
        lines.append(f"Risposta {LETTERS[i]}. {spoken(o[1])}")
        lines.append(f"[[slnc {SHORT_PAUSE_MS // 2}]]")
    lines.append("Pensaci.")
    lines.append(f"[[slnc {THINK_PAUSE_MS}]]")
    if len(correct) == 1:
        lines.append(f"La risposta corretta è la {correct[0]}.")
    else:
        lines.append(f"Le risposte corrette sono la {correct[0]} e la {correct[1]}.")
    lines.append(f"[[slnc {SHORT_PAUSE_MS // 2}]]")
    for i, o in enumerate(opts):
        verdict = "corretta" if o[0] in item["answer"] else "sbagliata"
        lines.append(f"La {LETTERS[i]} è {verdict}. {spoken(strip_verdict(o[2]))}")
        lines.append(f"[[slnc {SHORT_PAUSE_MS // 2}]]")
    lines.append(f"[[slnc {SHORT_PAUSE_MS * 2}]]")
    lines.append("")
    return "\n".join(lines)


def slug(task: str) -> str:
    return task.replace("_", "-")


FAMILIES = {
    "prompt": "prompt al posto di una garanzia",
    "over": "sovra-ingegnerizzazione",
    "other": "risolve un altro problema",
    "nonex": "feature inesistente, o fraintesa",
    "signal": "sopprime il segnale",
}


def drill_script(number: int) -> Path:
    """Ripasso flash delle cinque famiglie: i 12 casi dell'esercizio del briefing (#esame)."""
    html = BLUEPRINT.read_text(encoding="utf-8")
    m = re.search(r"var D = (\[.*?\]);\n", html)
    if not m:
        raise SystemExit("dati dell'esercizio sui distrattori non trovati nel blueprint")
    cases = json.loads(m.group(1))
    names = list(FAMILIES.values())
    body = [
        "# Ripasso flash: dai un nome al distrattore",
        "",
        "<!-- generato da build_quiz.py dall'esercizio di #esame: non modificare a mano. -->",
        "",
        f"Dodici risposte sbagliate prese dagli item di studio, ciascuna con il suo scenario in una riga. "
        f"Per ognuna, prova a dire a quale famiglia appartiene prima di sentire la soluzione.",
        f"[[slnc {SHORT_PAUSE_MS}]]",
        "Le cinque famiglie sono: " + "; ".join(f"{i}, {n}" for i, n in enumerate(names, 1)) + ".",
        f"[[slnc {SHORT_PAUSE_MS * 2}]]",
        "",
    ]
    for n, c in enumerate(cases, 1):
        ctx = re.sub(r"<[^>]+>", "", c["ctx"])
        body += [
            f"## Caso {n}",
            "",
            f"Caso {n}. {spoken(ctx)}",
            f"[[slnc {SHORT_PAUSE_MS}]]",
            f"La risposta proposta: {spoken(c['opt'])}",
            "Quale famiglia?",
            f"[[slnc {THINK_PAUSE_MS - 1000}]]",
            f"È la famiglia: {FAMILIES[c['f']]}. {spoken(re.sub(r'<[^>]+>', '', c['why']))}",
            f"[[slnc {SHORT_PAUSE_MS * 2}]]",
            "",
        ]
    body.append("Fine del ripasso. Le famiglie che hai confuso sono quelle da cercare nei razionali dei quiz.")
    path = OUT / f"{number:02d}-ripasso-distrattori.md"
    path.write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"{path.name}: {len(cases)} casi")
    return path


def main():
    bank = load_bank()
    domains = bank.get("domains", {})
    OUT.mkdir(exist_ok=True)
    for old in list(OUT.glob("*-quiz-*.md")) + list(OUT.glob("*-ripasso-distrattori.md")):
        old.unlink()

    total, number = 0, FIRST_NUMBER
    for s in bank["sets"]:
        task = s["task"]
        items = s["items"]
        chunks = [items[i:i + MAX_ITEMS] for i in range(0, len(items), MAX_ITEMS)]
        # parti bilanciate: 28 item -> 10/9/9 invece di 10/10/8
        if len(chunks) > 1:
            size = -(-len(items) // len(chunks))
            chunks = [items[i:i + size] for i in range(0, len(items), size)]
        first = 1
        for part, chunk in enumerate(chunks, 1):
            suffix = f" ({part} di {len(chunks)})" if len(chunks) > 1 else ""
            last = first + len(chunk) - 1
            body = [
                f"# Quiz: {task}{suffix}",
                "",
                f"<!-- generato da build_quiz.py: non modificare a mano. anchor: {s['anchor']} -->",
                "",
                f"Quiz audio sul task {task.replace('_', ' ')}"
                + (f", parte {part} di {len(chunks)}: domande da {first} a {last}." if len(chunks) > 1
                   else f". {len(chunk)} domande."),
                f"[[slnc {SHORT_PAUSE_MS}]]",
                spoken(s.get("scenario", "")) if part == 1 else "",
                f"[[slnc {SHORT_PAUSE_MS}]]",
                ("Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. "
                 "Se ti serve più tempo, metti in pausa il lettore.") if part == 1 else "",
                f"[[slnc {SHORT_PAUSE_MS * 2}]]",
                "",
            ]
            for n, item in enumerate(chunk, first):
                body.append(item_script(n, item, domains))
            body.append(f"Fine della parte {part} del quiz su {task.replace('_', ' ')}." if len(chunks) > 1
                        else f"Fine del quiz su {task.replace('_', ' ')}.")
            tag = f"-{part}" if len(chunks) > 1 else ""
            path = OUT / f"{number:02d}-quiz-{slug(task)}{tag}.md"
            path.write_text("\n".join(body) + "\n", encoding="utf-8")
            print(f"{path.name}: item {first}-{last}")
            number += 1
            first = last + 1
        total += len(items)
    print(f"totale: {total} item in {number - FIRST_NUMBER} copioni (holdout escluso)")
    drill_script(number)   # dopo i quiz, per non rinumerarli


if __name__ == "__main__":
    main()
