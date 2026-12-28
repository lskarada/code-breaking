# Catalogue #11478 — Gen. José Ceballos (Guadalajara) to Minister of War Ignacio Mejía (9 April 1876)

- **Status:** **5-Gate Certified Archival Clear-Draft Resolution & Key Recovery** (`PASS — 0 FATAL`, `29/29` numeric tokens mapped, `0` unmapped, `0` contradictions).
- **Honest Attribution:** This is an **archival clear-draft alignment and key recovery**, not a blind ciphertext-only break. Credit for locating the clear draft (`AHSEDENA XI/481.4/10831, p. 1042`) belongs to `research/hunt_2026-12-23/mexico/attach.json` as cited in `catalogue.json`.
- **Prior Art Clearance:** Live `OPEN_CHALLENGE` with `0` target/PR/issue collisions for `#11478` (`targets_tree = 2,586`, `2026-12-28T08:36:32Z`, `gate0_11478_recheck.json`; `academic_literature = OPEN_CLEAR` across OpenAlex/Crossref/Zenodo in `gate0_11478_full_lit_fresh.json`).
- **Archive & Shelfmarks (SHA-256 verified in `SHA256SUMS.txt`):**
  - Ciphertext: AHSEDENA, Fondo Operaciones Militares, `exp. XI/481.4/10846`, PDF pp. 37–39 (`https://memoricamexico.gob.mx/proveedores/direccion_general_de_archivo_e_historia/objetos/SEDENA_AH_XI_481_4_10846.pdf#page=37`)
  - Clear Draft & Correspondence: AHSEDENA, `exp. XI/481.4/10831`, PDF pp. 1036–1037, 1042–1043 (`https://memoricamexico.gob.mx/proveedores/direccion_general_de_archivo_e_historia/objetos/SEDENA_AH_XI_481_4_10831.pdf#page=1042`)
- **Recovered Key (`0` contradictions across 16 raw / 12 deduped equality constraints):**
  - 13-letter irregular numeric substitution (`[3, 25]`): `3=d, 6=c, 8=a, 10=i, 13=m, 15=e, 17=p, 19=o, 20=l, 21=r, 23=t, 24=s, 25=u`
  - 6 cover words: `Ysla=Situacion`, `Alpez=Tepic`, `polacos=revolucionarios`, `agua=Jalisco`, `Luna=Guarnicion`, `holanda=que`
  - Transmission anomalies diagnosed: stray telegraphist `y` in `c [y] omplicada`, exact 4-token dittography `24.15.21.10` (`seri`) in `miseri[seri]a`, truncated second leaf `De-` (`Demanda pronto y eficaz remedio.`), and Ceballos's 15 April admission (`p1043`) that he used the wrong key on 9 April.
- **5-Gate Statistical Certification (`gates_1_to_3.json`, `GATE5_ARBITER.md`):**
  - Exact analytical probability under a random injective key over 26 letters: **`p = 1.544 × 10⁻¹⁷`** (`1.257 × 10⁻¹³` dedup25 Spanish i.i.d. pattern bound).
  - Gate 1A (`n = 500` random injective keys): Spanish 4-gram dedup25 **`Z = 5.643`** (`500/500`), exact letter match **`Z = 15.634`** (`500/500`).
  - Gate 1B (`n = 500` shuffled ciphertext): dedup25 4-gram **`Z = 5.464`**, exact match **`Z = 14.766`** (`500/500`).
  - Gate 1C (Spanish lexicon triples): **`0` native false-positive triples** in `39,467,190,648` triples (`1` unique zero-contradiction triple with `complicada` appended, **`Z = 10.372`**, `500/500`).
  - Gate 3 (6-language control): Dedup25 ranks **Spanish `#1/6`** (`-1.8877` vs Italian `-2.0210`).
  - Gate 5 (Isolated Blind Arbiter): **`PASS — 0 FATAL`**.

## Quick Verification
```bash
python3 repro.py
python3 verify_stats.py
```

## Files in This Bundle
- `DECODED.md` — Full diplomatic reading, chronology, key table, and transmission diagnosis.
- `SUMMARY.md` — Complete statistical & archival verification summary.
- `transcripts.json` & `key.json` — Machine-readable verbatim transcriptions and recovered key.
- `repro.py` & `verify_stats.py` — Standalone deterministic replay and `n = 500` certification verifier.
- `gates_1_to_3.json`, `GATE5_ARBITER.md`, `gate0_11478_full_lit_fresh.json`, `gate0_11478_recheck.json`, & `SHA256SUMS.txt` — Raw receipts and scan provenance hashes.
