"""Inserisce (o aggiorna) la sezione #audio nel blueprint.

Legge audio/manifest.json (scritto da build_audio.py) e scrive nel
blueprint, fra i marcatori <!-- audio:start --> e <!-- audio:end -->:
  - la sezione #audio con il player raggruppato per parte della serie
  - lo script che aggiunge le pill "▶ ascolta" a #esame, #cNN, #scenari e ai
    blocchi quiz, e le spunte "ascoltato" in localStorage
Aggiunge anche la voce "Ascolta" alla navigazione, se manca.

Uso: python3 audiolibri/inject_blueprint.py [--release-base URL]

Gli .mp4 non sono nel repository git: stanno negli asset di una GitHub
Release. La pagina prova prima audio/<file> (dove sono serviti, se il
blueprint è pubblicato insieme agli audio, es. come Artifact) e, se il file
non c'è (GitHub Pages, clone locale), ripiega su <release-base>/<file>.
"""

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLUEPRINT = HERE.parent / "blueprint-agentico.html"
MANIFEST = HERE / "audio" / "manifest.json"
SERVED_DIR = "audio/"   # gli .mp4 sono pubblicati come file accanto alla pagina
# ripiego quando audio/ non è servito: gli asset della GitHub Release
RELEASE_BASE = "https://github.com/EzioAuditore95/ccar-f-study-kit/releases/download/audio-v1/"

START, END = "<!-- audio:start -->", "<!-- audio:end -->"
NAV_ITEM = '<li><a href="#audio"><span class="n">▸</span>Ascolta</a></li>'


def target(num: int, slug: str):
    """A quale sezione del blueprint si collega ogni episodio."""
    if num in (1, 2) or "distrattori" in slug:
        return "esame"
    if 3 <= num <= 16:
        return f"c{num - 2:02d}"
    if num == 17:
        return "scenari"
    if num >= 18:
        return "quiz"  # i quiz usano il campo "q" (id del blocco quiz)
    return None


def group(num: int, slug: str = "") -> str:
    if num <= 2 or "distrattori" in slug:
        return "Introduzione ed esame"
    if num <= 16:
        return "Concetti trasversali"
    if num == 17:
        return "Scenari ufficiali"
    return "Quiz audio"


def build_episodes():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    eps = []
    for e in manifest:
        num = int(e["num"])
        slug = e["file"][3:-4]
        ep = {"n": e["num"], "t": e["title"], "s": round(e["seconds"]),
              "u": SERVED_DIR + e["file"], "g": group(num, slug), "to": target(num, slug)}
        if "-quiz-" in e["file"]:
            # quiz: il blocco renderizzato ha id quiz-<anchor senza task->
            src = (HERE / "copioni" / e["file"].replace(".mp4", ".md")).read_text(encoding="utf-8")
            m = re.search(r"anchor: (\S+)", src)
            ep["q"] = "quiz-" + m.group(1).replace("task-", "") if m else None
        eps.append(ep)
    return eps


SECTION = """<!-- audio:start -->
      <section id="audio" style="padding-top:36px; scroll-margin-top:20px;">
        <h2 class="concept-title" style="font-size:1.35rem;">Ascolta: la serie audio</h2>
        <p style="color:var(--ink-soft); max-width:68ch;">Il dossier riscritto per l'ascolto, da studiare lontano dallo schermo: briefing d'esame, i quattordici concetti, i sei scenari e tutti i 152 item di studio letti con pausa per rispondere e razionale di ogni opzione. Le lettere A–D dei quiz sono le stesse della pagina. Gli item inediti dell'esame simulato non ci sono, di proposito. Voce sintetica locale (macOS), generata da <code>audiolibri/</code>.</p>
        <div class="headline-stat">
          <span class="num" id="audio-progress">0 / 0</span>
          <span class="txt" id="audio-total">episodi ascoltati. Le spunte restano solo in questo browser.</span>
        </div>
        <div id="audio-list"></div>
      </section>
<style>
  .au-group{ margin:20px 0 0; }
  .au-group > h4{ margin:0 0 8px; font-family:"IBM Plex Mono"; font-size:.7rem; letter-spacing:.08em; text-transform:uppercase; color:var(--ink-faint); font-weight:500; }
  .au-list{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:6px; }
  .au-row{ display:grid; grid-template-columns:auto 1fr; gap:6px 14px; padding:10px 12px; border:1px solid var(--line); border-radius:3px; background:var(--surface); align-items:center; scroll-margin-top:20px; }
  .au-row.done{ opacity:.6; }
  .au-row.done .au-title{ text-decoration:line-through; }
  .au-row.flash{ border-color:var(--accent); box-shadow:0 0 0 2px var(--accent-soft); }
  .au-when{ display:flex; align-items:center; gap:8px; font-family:"IBM Plex Mono"; font-size:.76rem; cursor:pointer; }
  .au-check{ accent-color:var(--steel); width:15px; height:15px; margin:0; }
  .au-num{ color:var(--accent); font-weight:600; min-width:1.8em; }
  .au-head{ display:flex; gap:10px; align-items:baseline; flex-wrap:wrap; min-width:0; }
  .au-title{ font-weight:600; font-size:.92rem; color:var(--ink); }
  .au-dur{ font-family:"IBM Plex Mono"; font-size:.72rem; color:var(--ink-faint); }
  .au-link{ font-family:"IBM Plex Mono"; font-size:.68rem; margin-left:auto; }
  .au-row audio{ grid-column:1 / -1; width:100%; height:34px; }
  .pill--listen{ background:var(--accent-soft); color:var(--accent); border-color:transparent; text-decoration:none; cursor:pointer; }
  .pill--listen:hover{ filter:brightness(0.94); }
  .quizset-head .pill--listen{ display:inline-block; margin-top:8px; }
</style>
<script type="application/json" id="audio-eps">__EPS__</script>
<script>
(function(){
  var EPS = JSON.parse(document.getElementById('audio-eps').textContent);
  var RELEASE = __RELEASE__; /* ripiego: asset della GitHub Release */
  var KEY = 'ccarf-audio-v1', done = {};
  try { done = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { done = {}; }
  var root = document.getElementById('audio-list'); if (!root) return;
  function el(t, c, x){ var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function dur(s){ var m = Math.floor(s / 60), r = s % 60; return m + '′' + (r < 10 ? '0' : '') + r + '″'; }
  var groups = {}, order = [], total = 0;
  EPS.forEach(function(ep){
    total += ep.s;
    if (!groups[ep.g]) { groups[ep.g] = []; order.push(ep.g); }
    groups[ep.g].push(ep);
  });
  order.forEach(function(g){
    var box = el('div', 'au-group'); box.appendChild(el('h4', null, g));
    var ol = el('ol', 'au-list');
    groups[g].forEach(function(ep){
      var li = el('li', 'au-row'); li.id = 'ep-' + ep.n;
      var lab = el('label', 'au-when');
      var cb = document.createElement('input'); cb.type = 'checkbox'; cb.className = 'au-check';
      cb.setAttribute('aria-label', 'Ascoltato: ' + ep.t); cb.dataset.ep = ep.n;
      lab.appendChild(cb); lab.appendChild(el('span', 'au-num', ep.n));
      var head = el('div', 'au-head');
      head.appendChild(el('span', 'au-title', ep.t));
      head.appendChild(el('span', 'au-dur', dur(ep.s)));
      var href = ep.q ? '#' + ep.q : (ep.to ? '#' + ep.to : null);
      if (href) { var a = el('a', 'au-link', 'leggi ↗'); a.href = href; head.appendChild(a); }
      var au = document.createElement('audio'); au.controls = true; au.preload = 'none'; au.src = ep.u;
      au.addEventListener('error', function(){
        /* audio/ non servito accanto alla pagina: si passa alla Release, una volta sola */
        if (RELEASE && au.dataset.fallback !== '1') {
          au.dataset.fallback = '1'; au.src = RELEASE + ep.u.split('/').pop(); au.load();
        }
      });
      au.addEventListener('ended', function(){ done[ep.n] = 1; save(); paint(); });
      li.appendChild(lab); li.appendChild(head); li.appendChild(au);
      ol.appendChild(li);
      cb.addEventListener('change', function(){ if (cb.checked) done[ep.n] = 1; else delete done[ep.n]; save(); paint(); });
    });
    box.appendChild(ol); root.appendChild(box);
  });
  function save(){ try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (e) {} }
  function paint(){
    var n = 0;
    root.querySelectorAll('input[data-ep]').forEach(function(b){
      var on = !!done[b.dataset.ep]; b.checked = on; if (on) n++;
      b.closest('.au-row').classList.toggle('done', on);
    });
    document.getElementById('audio-progress').textContent = n + ' / ' + EPS.length;
  }
  document.getElementById('audio-total').textContent = 'episodi ascoltati, ' + Math.round(total / 3600 * 10) / 10 + ' ore in tutto. Le spunte restano solo in questo browser.';
  paint();

  /* pill "▶ ascolta" accanto a sezioni e blocchi quiz */
  function pill(ep){
    var a = el('a', 'pill pill--listen', '▶ ascolta ' + ep.n + ' · ' + dur(ep.s));
    a.href = '#ep-' + ep.n;
    a.addEventListener('click', function(){
      var row = document.getElementById('ep-' + ep.n); if (!row) return;
      row.classList.add('flash'); setTimeout(function(){ row.classList.remove('flash'); }, 1800);
    });
    return a;
  }
  EPS.forEach(function(ep){
    if (ep.q || !ep.to || ep.to === 'quiz') return;
    var sec = document.getElementById(ep.to); if (!sec) return;
    var brow = sec.querySelector('.eyebrow');
    if (brow) brow.appendChild(pill(ep));
    else { var h = sec.querySelector('h2'); if (h) { var w = el('div', 'eyebrow'); w.appendChild(pill(ep)); h.parentNode.insertBefore(w, h); } }
  });
  function quizPills(){
    var left = 0;
    EPS.forEach(function(ep){
      if (!ep.q) return;
      var box = document.getElementById(ep.q);
      if (!box) { left++; return; }
      var head = box.querySelector('.quizset-head');
      if (head && !head.querySelector('.pill--listen')) head.appendChild(pill(ep));
    });
    return left;
  }
  if (quizPills()) setTimeout(quizPills, 400);
})();
</script>
<!-- audio:end -->"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--release-base", default=RELEASE_BASE,
                    help="URL degli asset della Release ('' per disattivare il ripiego)")
    args = ap.parse_args()
    eps = build_episodes()
    html = BLUEPRINT.read_text(encoding="utf-8")
    data = json.dumps(eps, ensure_ascii=False).replace("</", "<\\/")
    release = args.release_base
    if release and not release.endswith("/"):
        release += "/"
    block = SECTION.replace("__EPS__", data).replace("__RELEASE__", json.dumps(release))

    if START in html:
        html = re.sub(re.escape(START) + r"[\s\S]*?" + re.escape(END), lambda m: block, html)
    else:
        anchor = '      <footer class="closing">'
        if anchor not in html:
            raise SystemExit("punto di inserimento non trovato")
        html = html.replace(anchor, block + "\n\n" + anchor, 1)

    piano = '<li><a href="#piano"><span class="n">▸</span>Piano di studio</a></li>'
    if NAV_ITEM not in html:
        html = html.replace(piano, piano + "\n            " + NAV_ITEM, 1)

    BLUEPRINT.write_text(html, encoding="utf-8")
    print(f"sezione #audio: {len(eps)} episodi, {sum(e['s'] for e in eps) / 3600:.1f} ore")


if __name__ == "__main__":
    main()
