# Audiolibri di studio

Serie audio in italiano generata dal blueprint (`../blueprint-agentico.html`), per
studiare lontano dallo schermo. Tutto in locale: sintesi vocale di macOS (`say`)
e conversione in AAC con `afconvert`. Nessun testo viene inviato fuori.

| Episodi | Contenuto | Origine |
|---|---|---|
| 00–02 | introduzione, briefing d'esame, anatomia dei distrattori | copioni scritti a mano |
| 03–16 | un episodio per concetto `#c01`–`#c14` | copioni scritti a mano |
| 17 | i sei scenari ufficiali | copione scritto a mano |
| 18–36 | quiz audio per task (152 item; i task con più di 10 item in più parti) | generati da `build_quiz.py` |
| 37 | ripasso flash: i 12 casi dell'esercizio sui distrattori di `#esame` | generato da `build_quiz.py` (numero in coda per non rinumerare i quiz; nel player sta con il briefing) |

## File

- `copioni/NN-slug.md`: testo da leggere. I marcatori `[[slnc 800]]` sono pause in
  millisecondi, interpretate da `say`. I copioni dal 18 in poi si rigenerano, non vanno
  modificati a mano.
- `lessico.json`: regole di pronuncia (regex → testo) applicate solo all'audio:
  termini inglesi, nomi di file, flag, simboli del codice.
- `audio/`: gli `.mp4` solo audio (AAC mono a 48 kbps), `manifest.json` (titolo e durata) e
  `.hashes.json` (cache). **Gli `.mp4` non sono nel repository git** (circa 130 MB): sono
  gli asset della GitHub Release `audio-v1`, insieme allo zip per l'ascolto offline.
  Il blueprint prova prima `audio/<file>.mp4` (se lo pubblichi insieme agli audio, per
  esempio come Artifact) e, se il file non c'è, li carica dalla Release.
- `offline/`: generata da `export_offline.py` (cartella con playlist `.m3u` e zip). Ignorata
  da git, lo zip è nella Release.

## Scaricare gli audio

Per ascoltarli dal blueprint non serve fare nulla. Per averli in locale (telefono, auto):
scarica `CCAR-F.audio.zip` dalla pagina *Releases* del repository, oppure

```bash
gh release download audio-v1 --dir audiolibri/audio --pattern '*.mp4'
```

La rigenerazione (`build_audio.py`) richiede macOS: usa `say` e `afconvert`.

## Comandi

```bash
python3 audiolibri/build_quiz.py              # copioni dei quiz dalla quiz-bank del blueprint
python3 audiolibri/build_audio.py             # sintetizza solo i copioni cambiati
python3 audiolibri/build_audio.py --only 03   # un solo episodio
python3 audiolibri/build_audio.py --dump 03   # mostra il testo esatto che verrà letto
python3 audiolibri/build_audio.py --voice "Federica (Premium)" --force   # cambia la voce
python3 audiolibri/inject_blueprint.py        # aggiorna la sezione #audio del blueprint
python3 audiolibri/inject_blueprint.py --release-base URL   # se pubblichi gli audio in un'altra Release
```

`build_quiz.py` legge solo i `sets` della banca: gli item inediti (`holdout_b64`)
non finiscono mai in audio. L'ordine delle opzioni riproduce `seed()`/`ordered()`
del renderer, quindi le lettere A–D coincidono con la pagina.

## Voce

La voce predefinita è Alice, l'unica voce italiana di qualità installata di
serie. Una voce migliore (Siri o Premium) si scarica da Impostazioni di Sistema →
Accessibilità → Contenuti vocali → Voce di sistema → Gestisci voci → Italiano;
poi `say -v '?' | grep it_IT` ne mostra il nome da passare a `--voice`.

## Ascolto offline

`python3 audiolibri/export_offline.py` crea `offline/CCAR-F audio/`. Dentro ci sono:

- gli episodi in `.m4a`, con il numero davanti al titolo per tenere l'ordine;
- una playlist `.m3u`;
- `offline/CCAR-F audio.zip`.

Tutta la cartella si rigenera da `audio/`, quindi non va modificata a mano.

- **App Musica sul Mac**: le tracce stanno nella playlist "CCAR-F audio". Per
  reimportarle, trascina in Musica la cartella `offline/CCAR-F audio`.
- **iPhone, via Musica**: collega l'iPhone, poi nel Finder seleziona il dispositivo,
  apri Musica, scegli Sincronizza e spunta la playlist "CCAR-F audio".
- **iPhone, via AirDrop**: manda lo `.zip` all'iPhone, aprilo in File (si
  decomprime da solo) e tocca un episodio. File riproduce un episodio alla volta.

Dopo un aggiornamento: `build_audio.py`, poi `export_offline.py`, poi reimporta solo
gli episodi cambiati.

## Dopo un aggiornamento del blueprint

1. Concetto nuovo o esteso → scrivere o aggiornare il copione corrispondente.
2. Nuovi item → `build_quiz.py`.
3. `build_audio.py` rigenera solo ciò che è cambiato.
4. `inject_blueprint.py`, poi ripubblicare il blueprint con i soli `.mp4`
   cambiati nel parametro `files` (`"audio/NN-slug.mp4": "audiolibri/audio/NN-slug.mp4"`):
   i file non nominati restano serviti. Massimo 64 MB per chiamata.
