# Summary — Ceballos (9 April 1876) `#11478` Archival Resolution & Key Recovery

## Verdict: **5-GATE CERTIFIED ARCHIVAL CLEAR-DRAFT RESOLUTION & KEY RECOVERY (`PASS — 0 FATAL`, `0` CONTRADICTIONS; `p = 1.54 × 10⁻¹⁷`)**

> **Honest Epistemic Disclosure:** This is an **Archival Clear-Draft Alignment & Key Recovery**, NOT a blind ciphertext-only crack. Lane A's four-paradigm blind attack (`results/wave9a/ceballos_11478/REPORT.md`) previously proved `#11478` (`29` numeric tokens + `6` cover words) is unsolvable blind due to Shannon unicity obstruction. The clear draft (`AHSEDENA XI/481.4/10831, p. 1042`) was previously located by `research/hunt_2026-12-23/mexico/attach.json` (cited in `data/cyphersolver/catalogue.json` `folio_note`). Here we download `exp. 10831` (`1,178` pp.), verify all primary scans (`p037`–`p039`, `p1036`–`p1037`, `p1042`–`p1043`), recover the exact 13-letter numeric cipher key + 6 cover words with `0` contradictions, diagnose all three transmission anomalies, and statistically certify the key alignment.

| Metric | Value |
|---|---|
| **Catalogue Target** | `#11478` (`imp=4`) — Gen. José Ceballos (Guadalajara) → Minister of War Ignacio Mejía (Mexico City), 9 April 1876 |
| **Ciphertext Source** | `AHSEDENA XI/481.4/10846, PDF pp. 37–39` (`SHA-256: 28dba66a5a2d36ea466abc87b739a84f790c783c637d60168d3808030f85f56c`) |
| **Clear-Draft Source** | `AHSEDENA XI/481.4/10831, PDF p. 1042` (plus `pp. 1036–1037, 1043`; `SHA-256: 86deea7c0bc499b571a6b03e334dd2c30cd082cc6711a686bf32b2d3d080666d`) |
| **Cipher Family** | Hybrid Nomenclator: 6 cover words (`Ysla=Situacion`, `Alpez=Tepic`, `polacos=revolucionarios`, `agua=Jalisco`, `Luna=Guarnicion`, `holanda=que`) + irregular monoalphabetic numeric substitution (`[3, 25]`) |
| **Recovered Numeric Key (`13` letters)** | `3=d, 6=c, 8=a, 10=i, 13=m, 15=e, 17=p, 19=o, 20=l, 21=r, 23=t, 24=s, 25=u` (`0` contradictions across all `29` raw / `25` deduped tokens) |
| **Deterministic Replay (`repro.py`)** | `29/29` numeric tokens mapped (`0` unmapped): `c [y] omplicada`, `espiritu`, `miseri[seri]a` (exact 4-token dittography `24.15.21.10 = seri`) + `6/6` cover words; truncated `De-` completed as `Demanda pronto y eficaz remedio.` |
| **Constraint Inventory** | `16` total equality constraints (`8` cross-word edges across `7` shared letters `{a,e,i,m,p,r,s}`, `4` within-word repeats, `4` consecutive dittography repeats) — **`0` contradictions** |
| **Exact Analytical Proof** | Random injective key over 26 letters: **`p = 1.544 × 10⁻¹⁷`** (`27` letters: **`8.006 × 10⁻¹⁸`**); Spanish i.i.d. pattern isomorphism upper bound: **`1.257 × 10⁻¹³`** (dedup 25 — primary non-dittography-inflated bound) / **`1.437 × 10⁻¹⁷`** (raw 29, treating the 4-token dittography as independent draws) |
| **Gate 1A (`n=500` random injective keys)** | Spanish 4-gram dedup25: **`Z = 5.643`** (`500/500`), raw29: **`Z = 5.311`** (`500/500`); exact letter match: **`Z = 15.634`** dedup25 / **`Z = 15.277`** raw29 (`500/500`) |
| **Gate 1B (`n=500` shuffled ciphertext)** | Spanish 4-gram dedup25: **`Z = 5.464`** (`500/500`), raw29: **`Z = 4.547`** (`500/500`); exact letter match: **`Z = 14.766`** dedup25 / **`Z = 17.027`** raw29 (`500/500`) |
| **Gate 1C (Spanish Lexicon Triples)** | **`0` native false-positive triples** across all `39,467,190,648` native Gutenberg Spanish `(10, 8, 7)` triples (`"complicada"` is absent from the 2.17 MB Gutenberg corpus; appending `"complicada"` from `p. 1042` yields `pool10 = 2,415` and **`1` unique zero-contradiction triple** out of `39,483,540,180`); vs `n=500` random Spanish triples: **`Z = 10.372`** (`500/500`) |
| **Gate 3 (6-Language Control)** | Dedup25 (`complicada espiritu miseria`): **Spanish `#1/6`** (`-1.8877` nats/char) over Italian (`-2.0210`), Latin (`-2.0447`), English (`-2.2442`), French (`-2.2944`), German (`-3.4602`). *(On unedited raw29 with `miseriseria` dittography, Latin `-2.0489` and Italian `-2.0510` tie Spanish `-2.0545` within `0.006` nats/char.)* |
| **Gate 5 (Isolated Blind Arbiter)** | **`PASS — 0 FATAL`** (`GATE5_ARBITER.md`; all 2 `FIXABLE`, 1 `MEDIATOR`, and 3 `NITPICK` items resolved) |
| **Live Gate-0 Prior-Art Status** | Fresh full-literature audit (`gate0_11478_full_lit_fresh.json`, `2026-12-28T05:15:19Z`, `targets_tree = 2,582`): `cyphersolver.com/solve/11478.html` = **`OPEN_CHALLENGE`**; `academic_literature` = **`OPEN_CLEAR`** (`0` OpenAlex/Crossref/Zenodo hits, `0` errors); **`0` real target/PR/issue collisions for `#11478`** (the script's broad keyword hits on `Ceballos`/`10846`/`10831` are strictly other telegrams: `ceballos1873`, `#11474`–`#11477`, `#11482`–`#11484`, `#12189`, `#12191`, and `#4381` 1873 Lozada campaign). **Ready for user review (NOT submitted).** |

## Launch Kit Contents (`results/wave9a/LAUNCH_ceballos_11478/`)

- `DECODED.md` — Full archival edition, chronology (`p037`–`p039` + `p1036`–`p1037` + `p1042`–`p1043`), key table, marginalia audit (`109 70`), and explanation of Mejía's failure
- `SUMMARY.md` — This verification summary
- `transcripts.json` — Verbatim transcriptions of all 7 primary pages with token-level alignment
- `key.json` — 13-letter numeric key, 6 cover words, key algebra audit, and transmission anomalies
- `repro.py` — Standalone zero-dependency deterministic replay (`29/29` numeric tokens, `0` unmapped)
- `verify_stats.py` — Standalone analytical + `n=500` statistical certification script
- `gates_1_to_3.json` — Exact statistical verification receipt
- `DOWNSTREAM_SUBMISSION.md` — Staged local draft for `dbourdeau/cyphersolver` framed transparently as a Catalogue Resolution / Archival Clear-Draft Alignment & Key Recovery
- `scans/` — Extracted primary page JPEGs (`p037`, `p038`, `p039`, `p1036`, `p1037`, `p1042`, `p1043`) and `SHA256SUMS.txt`
