# Catalogue #6278 — Chicherin to Litvinov, Dispatch No. 361 (20 February 1920, `ROSSIA 4870`)

Opening installment of Georgy Chicherin's 20 February 1920 Copenhagen radiogram series relaying the Comintern Executive's (IKKI) open letter to the German USPD (*"Сообщите французам: [Исполнительный?] комитет Коминтерна посылает ответ германским независимым..."*), preserved in a single Kraków cursive radio intercept (CAW-WBH `I.301.8.653`, part 3, PDF p. 8).

## Key Result
- **Cipher:** `ROSSIA` single columnar transposition, complete **`29 × 30 = 870`** rectangle matching spoken indicator `4870` (`4 ≡ 4 mod 20` → `W29`; `870 = 29 × 30`).
- **Key (`W29`, frozen — 0 parameters fitted to `#6278`):** `[16, 17, 24, 28, 9, 11, 14, 19, 21, 0, 4, 10, 20, 2, 6, 12, 26, 1, 3, 5, 13, 25, 22, 18, 23, 15, 8, 27, 7]` (shared with `#6277`, `#6607`, `#9477`, `#9488`, `#9496`, `#9497`, `#9502`, `#9505`).
- **Status:** **Read in part** (single Kraków witness with two radio fadeout columns `k=1`/`col 17` and `k=10`/`col 4`, `786/870 = 90.3%` known cells, `44` verified Russian anchor phrases spanning rows `0..29`).
- **Statistical Controls (`repro.py --check --controls`):**
  - Strict-masked (`728/870`, 0 malformed tokens aligned): **`Z = +10.26 σ`** (`0/2000` random keys), **`Z = +10.53 σ`** (`0/500` shuffled CTs).
  - Edition (`786/870`): **`Z = +11.64 σ`** (`0/2000` random keys), **`Z = +12.86 σ`** (`0/500` shuffled CTs), **`0/351` non-empty column swaps beating `W29`** on mean 4-gram score.

## Reproduction
```bash
python3 repro.py --check --controls
```

## Files
- `transcription.txt` — Verbatim 165-token transcription of CAW-WBH `I.301.8.653/3` p. 8 with full metadata and SHA-256.
- `key.json` / `key.tsv` — Frozen `ROSSIA W29` key and exact slot alignment ledger.
- `repro.py` — Deterministic round-trip verifier, 44-anchor offset checker, and null/swap control suite.
- `DECODED.md` — Unedited 29×30 decryption grid, annotated Russian reading, English translation, and historical context.
- `cert_metrics.json` — Machine-readable statistical verification metrics.
- `gate0_6278.json` — Live Gate-0 prior-art clearance receipt.
