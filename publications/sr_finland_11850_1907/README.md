# Catalogue #11850 — 15 December 1907 Socialist Revolutionary Party Cipher Strip (`ЕЛИЗАВЕТА`)

Complete, 100% deterministic decipherment of **Catalogue #11850** (*Enciphered strip in seven sections, 15 December 1907 · Socialist Revolutionary Party*, IISG Amsterdam `ARCH01038`, inv. `743`, images `111–113`).

## Cipher & Key
- **System:** 9-row non-wrapping shifted-alphabet (Vigenère) fraction table (`numerator / denominator`).
- **Keyword:** **`ЕЛИЗАВЕТА`** (`1=Е, 2=Л, 3=И, 4=З, 5=А, 6=В, 7=Е, 8=Т [unused], 9=А`).
- **Alphabet (28 letters):** `абвгдежзиклмнопрстуфхцчшщыюя` (`й→и`, `ѣ→е`, `і→и`, `э→е`, `ъ/ь` dropped).
- **Formula:** `plain = ALPHABET[ALPHABET.index(KEYWORD[r - 1]) + c - 1]` (`0` wraps, `0` unmapped across all `402` fractions).
- **Exact Row-Ceiling Proof:** Five of eight active rows hit their exact non-wrapping ceiling `28 - idx(KEYWORD[r-1])` (`R1=23, R2=18, R3=20, R4=21, R6=26`; `0/8` hits on 29–32 letter alphabets).

## Verification
Run standalone zero-dependency verification:
```bash
python3 repro.py --check
```
- **Tokens:** `402` total (`127` distinct), `0` unmapped, `0` out-of-bounds wraps.
- **Statistical Controls (`cert_metrics.json`, zero-leakage general Russian 4-gram LM):**
  - `n = 200` random 9-letter keywords: **`Z = +12.99 σ`**, `0/200` beat real (`p < 0.005`).
  - `n = 200` random 28-letter alphabet permutations: **`Z = +16.03 σ`**, `0/200` beat real (`p < 0.005`).

## Primary Scan Provenance (IISG Amsterdam `ARCH01038.743`)
- Handle: https://hdl.handle.net/10622/ARCH01038.743
- `image 111` (recto, `299,360` B, IIIF `53FAD58D-B24E-4A78-AD83-066A326290B8`): SHA-256 `b1561ff17ae9960d43b118e76b3c287011d2ac2dc916d0011f9560aa21a9a2da`
- `image 112` (90° rotated duplicate of `image 111`, `311,377` B, IIIF `BBC136F3-C2BD-40C2-9FED-60FF1E91E809`): SHA-256 `711bb21bf5dd4a482f54a3d0a0d90b9a94f8032144ad64b3526321315e08e35c`
- `image 113` (verso, `339,964` B, IIIF `1CC4A181-910C-475A-8F94-C06D76E29511`): SHA-256 `461ff328289ce7792945f72a0d51e55f8528c77ec888d71cb25bceac0aa8acb9`

## Files
- `transcription.txt` — verbatim eye-verified transcription of all 402 fractions and clear text on images 111–113.
- `key.json` / `key.tsv` — complete 9×28 cipher table and observed fraction counts.
- `repro.py` — standalone zero-dependency decoder & `--check` verifier.
- `DECODED.md` — full raw mechanical decrypt, Russian reading, English translation, and historical identification.
- `cert_metrics.json` — null-distribution statistics, alphabet ablation, and scan SHA-256 provenance.
- `gate0_11850.json` — live prior-art clearance receipt.
- `DOWNSTREAM_SUBMISSION.md` — submission template for `dbourdeau/cyphersolver`.
