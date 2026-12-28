# Gate-5 Isolated Blind Arbiter Audit — Catalogue #11478 (Ceballos 1876)

- **Arbiter:** Isolated fresh `research` subagent (`311c85ee-331d-41b4-81c4-94b8b9d167a5`), audited directly against primary scans (`p037_Im0.jpg`–`p1043_Im0.jpg`), `SHA256SUMS.txt` (`9/9 OK`), `repro.py`, `key.json`, `transcripts.json`, `verify_stats.py`, `gates_1_to_3.json`, `DECODED.md`, `SUMMARY.md`, and `DOWNSTREAM_SUBMISSION.md`.
- **Verdict:** **`PASS — 0 FATAL`** (`2 FIXABLE`, `1 MEDIATOR`, `3 NITPICK` — all `FIXABLE` and `MEDIATOR` notes and key `NITPICK`s resolved immediately after audit).

## Direct Verification Findings
- **Primary Scans & Checksums:** `shasum -a 256 -c scans/SHA256SUMS.txt` passed `9/9 OK` (2 PDFs + 7 JPEGs). All `29` numeric tokens, `6` cover words, `De-` truncation, clear draft (`p1042`), and Mejía/Ceballos 11–15 April correspondence (`p038–p039`, `p1036–p1037`, `p1043`) verified directly on primary images.
- **Honest Framing:** Confirmed 100% transparent framing as **Archival Clear-Draft Alignment & Key Recovery** (explicitly NOT a blind ciphertext-only break) with explicit credit to `research/hunt_2026-12-23/mexico/attach.json`.
- **Deterministic Replay & Statistics:** `repro.py` exits `0` (`29/29` numeric + `6/6` cover words, `0` unmapped, `0` contradictions, preserving raw artifacts verbatim). In-memory replay of `verify_stats.py` matched `gates_1_to_3.json` identically (`Exact match: True`).

## Disposition of Tagged Findings
1. **`FIXABLE #1` (Gate 1C Target-Word Injection) — RESOLVED:** `SUMMARY.md` and `DOWNSTREAM_SUBMISSION.md` now explicitly disclose `0` native false-positive triples across `39,467,190,648` native Gutenberg Spanish triples (`complicada` from `p. 1042` appended to `pool10` → `1 / 39,483,540,180`).
2. **`FIXABLE #2` (Full-Lit Gate-0 & Issue Prefix) — RESOLVED:** Added fresh full-literature Gate-0 receipt `gate0_11478_full_lit_fresh.json` (`2026-12-28T05:15:19Z`, `OPEN_CHALLENGE`, `academic_literature = OPEN_CLEAR`, `0` real collisions for `#11478`) and updated `Proposed Issue Title` to `Solution: catalogue 11478 — ... (archival clear-draft resolution ... & 13-letter numeric key recovery)`.
3. **`MEDIATOR #1` (Dedup vs Raw Dittography Bound) — RESOLVED:** Explicitly noted `dedup25` (`1.257e-13`) as the primary non-dittography-inflated i.i.d. bound.
4. **`NITPICK #1–#3` — RESOLVED / LOGGED:** Fixed `8.314e-18 -> 8.006e-18` in `verify_stats.py` docstring, added Gate 3 `raw29` caveat to `DOWNSTREAM_SUBMISSION.md`, and logged minor diplomatic line-break/signature notes on `p038`/`p039` (`telegra- / ma`, Ceballos signature block).
