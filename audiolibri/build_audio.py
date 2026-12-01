"""Trasforma i copioni (copioni/*.md) in episodi audio (audio/*.mp4).

Pipeline, tutta locale (nessun servizio esterno):
  copione .md -> testo parlato (via il markdown, applica lessico.json)
  -> `say` (sintesi vocale di macOS) -> .aiff
  -> `afconvert` (AAC mono 48 kbps) -> .mp4 solo audio (servito accanto alla
  pagina dell'artifact, che riproduce .mp4)

Rigenera solo i copioni cambiati (hash in audio/.hashes.json, che include
anche voce, velocità e lessico). Scrive audio/manifest.json con titolo e
durata di ogni episodio, letto dalla sezione #audio del blueprint.

Uso:
  python3 audiolibri/build_audio.py                 # tutti gli episodi cambiati
  python3 audiolibri/build_audio.py --only 03       # solo l'episodio 03
  python3 audiolibri/build_audio.py --voice Alice --rate 175 --force
  python3 audiolibri/build_audio.py --dump 03       # stampa il testo che verrà letto
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COPIONI = HERE / "copioni"
AUDIO = HERE / "audio"
LESSICO = HERE / "lessico.json"
HASHES = AUDIO / ".hashes.json"
MANIFEST = AUDIO / "manifest.json"

DEFAULT_VOICE = "Alice"
DEFAULT_RATE = 175
BITRATE = 48000
MAX_BYTES = 15 * 1024 * 1024   # limite per file binario pubblicato sull'artifact


def load_rules():
    data = json.loads(LESSICO.read_text(encoding="utf-8"))
    return [(re.compile(p), r) for p, r in data["regole"]]


def to_speech(md: str, rules) -> str:
    """Dal copione markdown al testo per `say`, preservando i marcatori [[...]]."""
    md = re.sub(r"<!--[\s\S]*?-->", "", md)
    out = []
    for line in md.splitlines():
        line = line.rstrip()
        if not line.strip():
            out.append("")
            continue
        heading = re.match(r"^#{1,6}\s+(.*)$", line)
        if heading:
            # un titolo diventa una frase staccata, con pause attorno
            out.append(f"[[slnc 600]] {heading.group(1).rstrip('.')}. [[slnc 600]]")
            continue
        line = re.sub(r"^\s*[-*]\s+", "", line)          # elenchi puntati
        line = re.sub(r"^\s*(\d+)\.\s+", r"\1: ", line)   # elenchi numerati
        line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
        line = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"\1", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)  # link markdown
        out.append(line)
    text = "\n".join(out)

    # il lessico non deve toccare i comandi [[slnc N]]: li proteggo
    marks = []
    def keep(m):
        marks.append(m.group(0))
        return f"\x00{len(marks) - 1}\x00"
    text = re.sub(r"\[\[[^\]]+\]\]", keep, text)
    for pat, rep in rules:
        text = pat.sub(rep, text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: marks[int(m.group(1))], text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip() + "\n"


def title_of(md: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", md, re.M)
    return m.group(1).strip() if m else fallback


def duration_s(path: Path) -> float:
    out = subprocess.run(["afinfo", str(path)], capture_output=True, text=True).stdout
    m = re.search(r"estimated duration:\s*([\d.]+)", out)
    return round(float(m.group(1)), 1) if m else 0.0


def synth(text: str, dest: Path, voice: str, rate: int):
    with tempfile.TemporaryDirectory() as tmp:
        txt = Path(tmp) / "in.txt"
        aiff = Path(tmp) / "out.aiff"
        txt.write_text(text, encoding="utf-8")
        subprocess.run(["say", "-v", voice, "-r", str(rate), "-f", str(txt), "-o", str(aiff)], check=True)
        subprocess.run(["afconvert", "-f", "mp4f", "-d", "aac", "-b", str(BITRATE), "-c", "1",
                        str(aiff), str(dest)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--rate", type=int, default=DEFAULT_RATE)
    ap.add_argument("--only", help="numero episodio (es. 03), anche più separati da virgola")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dump", help="stampa il testo parlato di un episodio e termina")
    args = ap.parse_args()

    rules = load_rules()
    scripts = sorted(COPIONI.glob("[0-9][0-9]-*.md"))

    if args.dump:
        for p in scripts:
            if p.name.startswith(args.dump + "-"):
                sys.stdout.write(to_speech(p.read_text(encoding="utf-8"), rules))
                return
        raise SystemExit(f"episodio {args.dump} non trovato")

    only = set(args.only.split(",")) if args.only else None
    AUDIO.mkdir(exist_ok=True)
    hashes = json.loads(HASHES.read_text()) if HASHES.exists() else {}
    lexicon_hash = hashlib.sha256(LESSICO.read_bytes()).hexdigest()[:12]

    # episodi il cui copione non esiste più (es. quiz rinumerati): via audio e cache
    stems = {p.stem for p in scripts}
    for old in list(AUDIO.glob("*.m4a")) + list(AUDIO.glob("*.mp4")):
        if old.suffix == ".m4a" or old.stem not in stems:
            old.unlink()
            hashes.pop(old.stem + ".md", None)
            print(f"rimosso {old.name}")

    manifest, built, skipped = [], 0, 0
    for p in scripts:
        num, slug = p.stem.split("-", 1)
        md = p.read_text(encoding="utf-8")
        dest = AUDIO / f"{p.stem}.mp4"
        key = hashlib.sha256(f"{md}|{args.voice}|{args.rate}|{lexicon_hash}".encode()).hexdigest()
        wanted = only is None or num in only
        if wanted and (args.force or hashes.get(p.name) != key or not dest.exists()):
            print(f"sintesi {p.name} ...", flush=True)
            synth(to_speech(md, rules), dest, args.voice, args.rate)
            hashes[p.name] = key
            built += 1
        else:
            skipped += 1
        if dest.exists():
            size = dest.stat().st_size
            if size > MAX_BYTES:
                print(f"ATTENZIONE: {dest.name} supera 15 MB ({size / 1e6:.1f} MB)")
            manifest.append({"num": num, "file": dest.name, "title": title_of(md, slug),
                             "seconds": duration_s(dest), "bytes": size})

    HASHES.write_text(json.dumps(hashes, indent=1), encoding="utf-8")
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(e["seconds"] for e in manifest)
    print(f"generati {built}, invariati {skipped}; {len(manifest)} episodi, "
          f"{total / 60:.0f} minuti, {sum(e['bytes'] for e in manifest) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
