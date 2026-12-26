# Catalogue #11732 — Lourenço Marques Telegraph Service to Lisbon (18 January 1917)

- **Status:** **FULL CRACK (5-Gate Certified)** — **18/18 groups (`100.0%`)** decoded verbatim as sent across both independent archival witnesses (`PT/MPR/AAJA/CX235/0110` and `0112–0113`), zero corrections and zero holes.
- **Prior Art Clearance:** Live Gate 0 **`VERDICT: CLEAR`** (`safe_for_first_ever_claim: true`, `OPEN_CHALLENGE`, `academic_literature: OPEN_CLEAR`, checked `2026-12-26T18:12:43Z`; see `gate0_11732_clear.json`).
- **Archive & Shelfmarks:** Museu da Presidência da República (Lisbon), Arquivo António José de Almeida, `PT/MPR/AAJA/CX235/0110` (Record `169057`) plus second copy `PT/MPR/AAJA/CX235/0112` (Record `169059`, cable `N.º 97`, `39` words, `18 Jan 1917 16:35`) and `PT/MPR/AAJA/CX235/0113` (Record `169060`). All 4 scans inspected in full.
- **Codebook & Key Rule:** *Diccionario Cryptographico especialmente coordenado para a correspondencia official* (Lisbon, 1890; `https://books.google.com/books?id=zNuWr_gIfCoC`). Rule: `printed_page = (int(group) // 100) - 19`, `line = int(group) % 100`.
- **5-Gate Statistical Certification (`cert_metrics.json`):**
  - `n = 500` matched nulls (uniform OCR parser across all 22,704 parsed entries of the 1890 book):
    - Independent cross-telegram anchor hits (against 763 entries from 12 prior 1903–1935 Portuguese cipher targets): **`6/18`** vs. null `0.60 ± 0.73` (`max = 4`), **`Z = +7.43`**, **`500/500`**, `p <= 0.0020`.
    - Post-`importancia` currency/number structure (`Cento`, `Setenta e sete`, `Escudo`, `Setenta e quatro` = `177$74` escudos): **`4/4`** vs. null `0.02 ± 0.14` (`max = 1`), **`Z = +28.43`**, **`500/500`**, `p <= 0.0020`.
    - Composite non-circular score: **`34.0`** vs. null `-0.42 ± 3.01` (`max = 10.0`), **`Z = +11.44`**, **`500/500`**, `p <= 0.0020`; `0/18` stray syllable hits.
  - Chronological split-half zero-refit check (`9` vs. `9` groups): `H1 = 4/9` anchors, `H2 = 2/9` anchors + `4/4` currency/number hits.
  - Deterministic standalone verifier: `python3 repro.py --check` (`0` unmapped tokens, `18/18` rule checks pass, `4/4` primary scan SHA-256 pass).

## Files in This Bundle
- `transcription.txt` — Verbatim transcription cross-verified across both archival witnesses (`0110/0113` and `0112`).
- `key.tsv` — All 18 code groups with eye-verified 1890 printed page, line, and entry.
- `repro.py` — Standalone zero-dependency deterministic decoder and integrity checker.
- `DECODED.md` — Raw key output, Portuguese reading, English translation, and historical/calendar verification (`19 Jan 1917` Friday → `Segunda-feira` 22 Jan 1917).
- `cert_metrics.json` & `gate0_11732_clear.json` — Raw 5-Gate statistical receipt and live Gate-0 clearance receipt.
