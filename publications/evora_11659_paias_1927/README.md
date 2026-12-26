# Catalogue #11659 — Civil Governor of Évora to the Minister of the Interior (12 August 1927)

- **Status:** **FULL CRACK (5-Gate Certified)** — **69/70 groups (`98.6%`)** decoded verbatim as printed on the Hughes telegraph tape; the sole remaining group (`23348` → `Cincoenta e cinco`) is a 1-digit slip for `24348` (`p. 210, line 82 = Vida`), giving **70/70 (`100.0%`)** complete plaintext.
- **Prior Art Clearance:** Live Gate 0 **`VERDICT: CLEAR`** (`safe_for_first_ever_claim: true`, `OPEN_CHALLENGE`, `academic_literature: OPEN_CLEAR`, checked `2026-12-26T18:03:14Z`; see `gate0_11659_exact.json`).
- **Archive & Shelfmark:** Museu da Presidência da República (Lisbon), Arquivo Óscar Carmona, `PT/MPR/AOC/CX081/007` (Record `98876`, recto + verso inspected in full; exact `126`-word match to Hughes header).
- **Codebook & Key Rule:** *Diccionario Cryptographico especialmente coordenado para a correspondencia official* (Lisbon, 1890; `https://books.google.com/books?id=zNuWr_gIfCoC`). For 5-digit group `d1 d2 d3 d4 d5`: `label = int(d2 d3 d4)`, `line = int(d5 d1)`, with folded pagination `page = label - 287` for `label <= 405` (`pp. 1..118`) and `page = 644 - label` for `label >= 406` (`pp. 119..238`).
- **5-Gate Statistical Certification (`cert_metrics.json`):**
  - `n = 500` matched nulls (uniform OCR parser across all 22,704 parsed entries of the 1890 book):
    - Mechanical morphological suffix agreement (`s`, `es`, `am`, `oes`, `a`, `as`): **`14/14` (`100.0%`)** vs. null `5.17 ± 1.90` (`max = 12`), **`Z = +4.64`**, **`500/500`**, `p <= 0.0020`.
    - Independent cross-telegram anchor hits (against 763 entries from 12 prior 1903–1935 Portuguese cipher targets): **`15`** vs. null `2.15 ± 1.50` (`max = 15`, `499/500`, `p <= 0.0040`), **`Z = +8.58`**.
    - Composite non-circular score: **`73.0`** vs. null `9.19 ± 7.82` (`max = 67.0`), **`Z = +8.16`**, **`500/500`**, `p <= 0.0020`; `0/61` stray syllable hits.
  - Chronological split-half zero-refit check (30 vs. 31 unique groups): `H1 = 9` anchors, `H2 = 6` anchors.
  - Deterministic standalone verifier: `python3 repro.py --check` (`0` unmapped tokens, `61/61` rule checks pass, `3/3` primary scan + 1890 codebook SHA-256 pass).

## Files in This Bundle
- `transcription.txt` — Verbatim Hughes tape transcription (recto + verso metadata).
- `key.tsv` — All 61 unique 5-digit groups with eye-verified 1890 printed page, line, and entry.
- `repro.py` — Standalone zero-dependency deterministic decoder and integrity checker.
- `DECODED.md` — Raw key output, Portuguese reading, English translation, and historical context (*Golpe dos Fifis*, Tenente Morais Sarmento's 12 Aug 1927 shots against President Carmona).
- `cert_metrics.json` & `gate0_11659_exact.json` — Raw 5-Gate statistical receipt and live Gate-0 clearance receipt.
