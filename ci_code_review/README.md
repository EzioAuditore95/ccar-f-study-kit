# ci_code_review

Review automatica di una pull request con Claude Code in modalità CI
(`claude -p` con `--output-format json --json-schema`). La PR d'esempio
(`sample_pr/`) ha problemi piantati apposta, quindi ogni architettura di
review si può misurare in modo oggettivo.

Concetti: [CONCETTI.md](CONCETTI.md) (Task Statement 3.6, 4.1, 4.6).

## Requisiti

- CLI `claude` nel PATH e autenticata (in CI: `ANTHROPIC_API_KEY` come
  segreto della pipeline).
- Python 3.10+, nessuna dipendenza esterna: lo script lancia la CLI come
  sottoprocesso.

## Esecuzione

```bash
cd ci_code_review

python test_scoring.py          # offline: 5 test della misura

python review_pr.py baseline    # una passata, prompt vago          (~$0.05)
python review_pr.py multipass   # 4 passate per file + integrazione (~$0.15-0.25)
python review_pr.py rerun       # commit 2 con i finding precedenti (~$0.30, rifà anche il multipass)
python review_pr.py             # tutti e tre in sequenza
```

Per salvare l'output: `mkdir -p logs && python review_pr.py | tee logs/$(date +%Y%m%d_%H%M%S).log`.

`sample_pr/` non viene mai modificato: la baseline e il commit 2 lavorano su
copie temporanee.

`ci_workflow_example.yml` mostra come si monterebbe in GitHub Actions (non
è attivo).
