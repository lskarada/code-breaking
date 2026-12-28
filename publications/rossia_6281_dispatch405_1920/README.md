# Catalogue #6281 — Chicherin to Litvinov, Dispatch No. 405 (25 February 1920, `ROSSIA 72980`)

Verified complete decipherment of CAW-WBH `I.301.8.653`, part 3, PDF pp. 22–23 (`ROSSIA 72980`, `28 × 35 = 980` cells), using pre-existing frozen `ROSSIA` 28-column order `K28` (also independently recovered `28/28` blind from ciphertext alone).

## Files
- `transcription.txt` — Verbatim transcription of all 197 typed boxes on PDF pp. 22–23 plus header, footer, and orthographic/alignment notes.
- `key.json` / `key.tsv` — Exact 28-column readout order (`K28`) and provenance.
- `repro.py` — Deterministic replay, round-trip verification, word counts, and null controls (`--check --controls`).
- `DECODED.md` — Raw 28×35 mechanical grid (zero post-editing), bracketed Russian reading, English translation, archival/prior-art notes, and statistical certification.
- `cert_metrics.json` — Machine-readable verification metrics.
- `gate0_6281.json` — Live Gate-0 prior-art clearance receipt (`OPEN_CHALLENGE`, 0 collisions).

## Reproduction
```bash
python3 publications/rossia_6281_dispatch405_1920/repro.py --check
```
