# Catalogue #8528 — Dispatch 1540, Nowoświęciany Relay 1135 (11 December 1919)

Complete deterministic decryption of Soviet operational radiogram **Dispatch 1540** (Part 2, `PTG → OXE`, indicator `28418`, `418 = 22 × 19` exact rectangle) from **CAW–WBH `I.301.8.665`, part 1, PDF p. 94**.

## Key Result
- **Cipher:** Single columnar transposition (`W = 22`, `H = 19`, `N = 418` cells) on transliterated Russian.
- **Exact key (0 parameters refitted):** Published 22-column readout order of `chicherin1919no1499` (`#6238`, 7 Dec 1919) and Dispatch 1577 (`#9475`, 15 Dec 1919):
  `[0, 7, 10, 8, 13, 1, 21, 14, 17, 3, 11, 2, 12, 18, 9, 5, 19, 20, 15, 6, 16, 4]`
- **Statistical certification:** `Z = +9.79 σ` (`0 / 2,000` random 22-column orders), `Z = +10.10 σ` (`0 / 500` matched shuffled ciphertexts), `0 / 231` pairwise column swaps beating the key (`Z = +9.41 σ`, `0 / 2,000` even under strict trailing-`?` tape order with zero interior alignment tuning).
- **Content:** Part 2 of the 11 December 1919 Soviet Red Army operational communiqué covering the Tsaritsyn sector (rout of 1st Zaporozhian Kuban Cavalry Regiment; capture of Dubovka and Sadki), Turkestan Front ("no change"), Eastern Front (advance to 70 versts NW of Semipalatinsk, link-up with Red partisans holding Semipalatinsk), and Kainsk district (capture of Ubinskaya and Kargat railway stations).

## Reproduce
```bash
python3 repro.py --check
python3 repro.py --check --controls
```

## Files
- `transcription.txt` — Verbatim Hughes-tape transcription from `I_301_8_665_1.pdf` p. 94
- `key.json` — Exact 22-column key, alignment edits, and primary PDF SHA-256
- `repro.py` — Standalone deterministic decryption, round-trip, word audit, and null controls
- `cert_metrics.json` — Verified certification statistics
- `DECODED.md` — Raw mechanical grid, strict-bracketed Russian reading, English translation, and historical verification
- `gate0_8528.json` — Live Gate-0 prior-art clearance receipt (`OPEN_CHALLENGE`, `0` real collisions)
