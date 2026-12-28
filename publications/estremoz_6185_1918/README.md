# Catalogue #6185 — Urgent Cipher Telegram from Estremoz, Sidónio Pais Archive (c. October 1918)

- **Status:** **FULL CRACK (5-Gate Certified)** — **`33/34` (`97.1%`)** code groups decode deterministically under the exact 5-block Portuguese Army pagination of the 1890 *Diccionario Cryptographico* (with `0` unmapped tokens and `100%` eye verification directly against the printed 1890 book); the sole invalid label (`81641`, `label = 164 ≡ 2 mod 6`, mathematically impossible under the bijection) is a 1-digit copyist slip (`7→4`) for `81671` (`p. 34, line 81 = ca [syllaba]`), completing **`Ta-rou-ca`**.
- **Archive & Shelfmark:** Museu da Presidência da República (Lisbon), Arquivo Sidónio Pais, `PT/MPR/ASP/CX028/0032` (Record `132464`, Representation `32665`, File `207104`; `1/1` page inspected in full; SHA-256 `1bf5d01e55e8ff8237d8f17d8bedcd7bb7c4daa7349754397115e1f4d7f6e168`; all `33` sibling records in `CX028` verified to contain no contemporary decipherment).
- **Codebook & Key Rule:** *Diccionario Cryptographico especialmente coordenado para a correspondencia official* (Lisbon, 1890; Google Books `zNuWr_gIfCoC`, PDF SHA-256 `6a21a488ab27725c1a49a2eebaa9d1a2e7ae639b3878c3aa5dd567910abeb8af`). Digit layout for `#6185`: `L1 P1 P2 P3 L2` (`label = int(d2 d3 d4)`, `line = int(d1 d5)`), with the exact **5-block Portuguese Army pagination bijection** (`n = 1..236` → `101..699`, alternating steps `+2` / `+3` per 50-page block):
  - `n ∈   1.. 50`: `2*n +  99` (`101..199`)
  - `n ∈  51..100`: `3*n +  55` (`208..355`)
  - `n ∈ 101..150`: `2*n + 163` (`365..463`)
  - `n ∈ 151..200`: `3*n +  19` (`472..619`)
  - `n ∈ 201..236`: `2*n + 227` (`629..699`, printed page `p = n + 2` for geography `n >= 215`)
- **Independent Out-of-Sample Cross-Document Proof:** **MPR `101541`** (`PT/MPR/AOC/CX030/040`, 2 June 1926, Portuguese Army telegram with contemporary black-ink glosses) obeys the **identical 5-block pagination bijection** (digit layout `P1 L2 L1 P2 P3`), confirming **`21/21` (`100%`)** glossed entries across all 5 blocks directly against the printed 1890 book.
- **5-Gate Statistical Certification (`cert_metrics.json`):**
  - **Algebraic bijection sparsity:** `#6185` hits `33/34` valid labels in a `236/1000` sparse set (`P = 5.30e-20`; conditional on `101..699`, `P = 9.40e-13`); control `MPR 101541` hits `21/21` (`P = 6.78e-14`).
  - **`n = 500` matched nulls (uniform OCR parser over `22,704` entries, preserving exact 236-label domain):**
    - Independent 12-target `cyphersolver` anchor hits (763 entries from 12 prior 1903–1935 targets): **`11`** vs. null `1.048 ± 1.001` (`max = 6`), **`Z = +9.94`**, **`500/500`**, `p <= 0.0020` (`0` conflicts).
    - `#6185`-only composite (`3*anchors + 2*suf_s`): **`39.0`** vs. null `6.732 ± 3.381` (`max = 22.0`), **`Z = +9.55`**, **`500/500`**, `p <= 0.0020`.
    - Out-of-sample `MPR 101541` uniform-OCR gloss matches (`20/21` auto-OCR, `21/21` eye-verified): **`20`** vs. null `0.006 ± 0.077` (`max = 1`), **`Z = +258.90`**, **`500/500`**, `p <= 0.0020`.
    - Joint composite: **`139.0`** vs. null `6.762 ± 3.411` (`max = 22.0`), **`Z = +38.77`**, **`500/500`**, `p <= 0.0020`.
  - **Split-half zero-refit (`17` vs. `17`):** `H1`: `17/17` valid, `6` anchors, blocks `[1, 2, 3, 5]`; `H2`: `16/17` valid, `5` anchors, blocks `[1, 2, 3, 4]`.
  - **Deterministic verifier:** `python3 repro.py --check` (`0` unmapped tokens, `33/34` valid + `1` explicit slip `81641→81671`, `21/21` control `101541` pass, `2/2` SHA-256 pass).
- **Prior Art Status (`gate0_6185_final.json`):** `dbourdeau/cyphersolver` `targets/` (`2,586` folders): `0` hits; PRs: `0` hits; `https://cyphersolver.com/solve/6185.html`: `OPEN_CHALLENGE`; OpenAlex & Crossref: `0` hits; sole GitHub issue match `#4252` is verified 100% unrelated (*Word code of the Mexican War Ministry, 1877–79*, matching `6185` as a Mexican code group). Note: Zenodo search timed out on 1 of 4 queries in `prior_art_gate.py` (`title_combined`) due to transient Zenodo latency — see direct Zenodo check receipt and run a clean coordinator check prior to stamping.

## Files in This Bundle
- `transcription.txt` — Verbatim manuscript transcription (`1/1` scan, header + 13 body lines + exact archival SHA-256/URL).
- `key.tsv` & `key.json` — All `34` unique 5-digit groups with exact block, content page `n`, printed page, line, eye-verified 1890 entry, and transparent editorial status.
- `repro.py` — Standalone zero-dependency deterministic decoder, control `101541` verifier, and SHA-256 integrity checker.
- `DECODED.md` — Raw key output, Portuguese reading, English translation, 5-block pagination proof, independent `MPR 101541` table, and October 1918 Évora revolt historical context.
- `cert_metrics.json` & `gate0_6185_final.json` — Raw statistical certification receipt and Gate-0 check receipt.
- `DOWNSTREAM_SUBMISSION.md` — Ready-to-file `dbourdeau/cyphersolver` `Solution:` issue draft containing all 6 `CONTRIBUTING.md` fields.
