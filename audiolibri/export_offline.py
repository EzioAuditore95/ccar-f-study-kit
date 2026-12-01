"""Prepara la serie per l'ascolto offline (telefono, app Musica, chiavetta).

Copia gli episodi di audio/ in offline/CCAR-F audio/ con nomi leggibili
("03 - Il ciclo agentico e stop_reason.m4a": il numero tiene l'ordine anche
senza tag), scrive una playlist .m3u e uno .zip unico da passare con AirDrop.
Il contenuto è identico agli .mp4 pubblicati: cambia solo l'estensione,
.m4a, che iPhone e Musica riconoscono come audio.

Uso:
  python3 audiolibri/build_audio.py      # prima, se i copioni sono cambiati
  python3 audiolibri/export_offline.py
"""

import json
import re
import shutil
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
OUT = HERE / "offline"
NAME = "CCAR-F audio"


def safe(title: str) -> str:
    title = title.replace(":", " -").replace("/", "-")
    return re.sub(r"\s+", " ", re.sub(r'[\\?*"<>|]', "", title)).strip()


def main():
    manifest = json.loads((AUDIO / "manifest.json").read_text(encoding="utf-8"))
    folder = OUT / NAME
    if OUT.exists():
        shutil.rmtree(OUT)
    folder.mkdir(parents=True)

    m3u = ["#EXTM3U", f"#PLAYLIST:{NAME}"]
    for e in manifest:
        name = f"{e['num']} - {safe(e['title'])}.m4a"
        shutil.copy2(AUDIO / e["file"], folder / name)
        m3u += [f"#EXTINF:{round(e['seconds'])},{e['num']} - {e['title']}", name]
    (folder / f"{NAME}.m3u").write_text("\n".join(m3u) + "\n", encoding="utf-8")

    zpath = OUT / f"{NAME}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:   # l'AAC è già compresso
        for f in sorted(folder.iterdir()):
            z.write(f, f"{NAME}/{f.name}")
    total = sum(e["seconds"] for e in manifest) / 60
    print(f"{len(manifest)} episodi, {total:.0f} minuti -> {folder}")
    print(f"zip: {zpath} ({zpath.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
