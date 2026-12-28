# CEHM-Carso `090 XXI.27.2889.1` — Serapio Aguirre to Venustiano Carranza (15 February 1915)

Uncatalogued Constitutionalist cipher letter discovered during the CEHM Fondo XXI sweep, cracked blind from its 62-letter ciphertext, and certified (`500/500` matched nulls, `50/50` equal-budget blind SA, Spanish `#1/6`, live Gate-0 `CLEAR`).

## Quick Verification

```bash
python3 publications/aguirre_1915_cehm2889/repro.py --check
```

## Summary

- **Document:** CEHM-Carso, Fondo XXI, `090 XXI.27.2889.1` (Record `7413`), Piedras Negras, Coah. → Veracruz, 15 February 1915 (`2/2` pages audited; `.0003.jpg` returns HTTP `404`; viewer `totalPages = 2`; zero contemporary gloss).
- **Cipher:** Pure 13-pair fixed-point-free reciprocal involution (`a↔s, b↔w, c↔m, d↔p, e↔u, f↔z, g↔r, h↔v, i↔q, j↔x, k↔o, l↔t, n↔y`; `6` bidirectional pairs, `6` unidirectional pairs fixed by reciprocity, `1` closure pair `f↔z` unattested in CT). Randomized 13-pair family matching `targets/carranza1915` (`lunes`/`miercoles`), attested 3 months earlier.
- **Deterministic Replay (`62/62` letters mapped, `0` unmapped, `60/62 = 96.77%` exact raw letters):**
  - `Asylks Pśhqts` → **`Santoa Dávila`** *(editorial: **Santos Dávila** — final `s` unenciphered; acute accent on `ś` maps verbatim to `á`)*
  - `puameqpspka n xersypk s ts wsgsxs wkggsmvka` → **`descuidados y jugando a la baraja borrachos`** *(37/37 exact, 0 errors)*
  - `ut tkmk Mkhkyut` → **`el loco Covonel`** *(editorial: **el loco Coronel** — QWERTY-adjacent `h` for `g`)*
- **Certification (raw unedited 62-char replay, `models/es_26.ngm`):**
  - `n=500` random 13-pair involutions: **`Z = +6.400`, `500/500`** (`words Z = +9.909`, `500/500`)
  - `n=500` random 26-letter permutations: **`Z = +6.687`, `500/500`** (`words Z = +10.257`, `500/500`)
  - `n=500` shuffled ciphertexts under `K`: **`Z = +7.679`, `500/500`**
  - `n=50` equal-budget blind SA anti-hallucination: **`Z = +6.510`, `50/50`** (exact 62/62 raw recovery)
  - 6-language control: **Spanish `#1/6`** (`-2.27202` vs `#2` Italian `-2.99139`)
- **Gate-0 Live Prior Art:** `CLEAR` (`gate0_aguirre_1915.json`, `2026-12-28T12:59:27Z`, `targets_tree = 2,590`, `academic_literature = OPEN_CLEAR`).

## Bundle Contents

| File | Description |
|---|---|
| `transcription.txt` | Full verbatim diplomatic transcription of both pages (`2/2`) with SHA-256 checksums |
| `key.json` | Structured 13-pair reciprocal key with per-pair attestation & CT counts |
| `key.tsv` | Tab-separated 26-letter key table |
| `repro.py` | Zero-dependency deterministic replay & `--check` verifier |
| `DECODED.md` | Full archival audit, paleographic proof, Spanish/English text, key lineage, and certification |
| `cert_metrics.json` | Machine-readable `n=500` null, `n=50` blind-SA, 6-language, and combinatorial metrics |
| `gate0_aguirre_1915.json` | Live fail-closed Gate-0 clearance receipt (`CLEAR`, `exit 0`) |
