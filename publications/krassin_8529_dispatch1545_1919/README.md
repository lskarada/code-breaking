# Catalogue #8529 — Dispatch 1545 to Krassin at Yourieff (Tartu), Series 25 (12 December 1919)

Complete blind ciphertext-only decryption of Soviet diplomatic radiogram **Dispatch 1545** (`PTG → ELN`, `reval pour yourieff delegation russe krassine`, `MIR 11441`, `441 = 21 × 21` exact square) from **CAW–WBH `I.301.8.665`, part 1, PDF pp. 99–100**.

## Key Result
- **Cipher:** Soviet December 1919 `MIR` single columnar transposition (`W = 21`, `H = 21`, `N = 441` exact square) on transliterated Russian.
- **Brand-new blind-recovered key (`MIR` key #11):**
  `[18, 2, 7, 11, 4, 8, 13, 15, 19, 5, 16, 6, 10, 0, 9, 20, 14, 17, 3, 12, 1]`
- **Statistical certification:** `Z = +13.81 σ` (`0 / 2,000` random 21-column orders), `Z = +15.01 σ` (`0 / 500` matched shuffled ciphertexts), `0 / 210` pairwise column swaps beating the key (`-2.9280` vs best swap `-3.0811`).
- **Content:** 63 / 63 content words read (34 / 63 = 54.0% verbatim intact, 0 unread) — Moscow instructions to Krassin at Tartu on the Narova River boundary, local strategic operations against Estonian–Yudenich forces, and Lenin's insistence on Krassin's immediate return.

## Reproduce
```bash
python3 repro.py --check
python3 repro.py --check --controls
```

## Files
- `transcription.txt` — Verbatim Hughes-tape transcription from `I_301_8_665_1.pdf` pp. 99–100
- `key.json` — Exact 21-column `MIR` key #11, alignment edits, and primary PDF SHA-256
- `repro.py` — Standalone deterministic decryption, round-trip, word audit, and null controls
- `cert_metrics.json` — Verified certification statistics
- `DECODED.md` — Raw mechanical grid, strict-bracketed Russian reading, English translation, and historical context
- `gate0_8529.json` — Live Gate-0 prior-art clearance receipt (`OPEN_CHALLENGE`, `0` real collisions)
