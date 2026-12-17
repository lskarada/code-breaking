# Cicada 3301 (*Liber Primus*) Autonomous Cryptanalysis — Final Report

**Verdict: CLEAN EXHAUSTION (0 / 56 unsolved pages cracked; 0 candidates passed Phase-3 gates).**  
Across Phases 0–3 we built and ASan/UBSan-verified a native C++20 29-rune *Gematria Primus* engine (`build/codebreaker_lp` & `build/codebreaker_lp_s5`) on 16 Apple Silicon threads, blindly recovered 100% of all known solved encrypted *Liber Primus* pages, profiled all 56 unsolved LP2 pages (`12,956` runes, `2,928` words), and executed **`27,444,596,381`** real-target evaluations (**`51,780,831,893`** total evaluations including matched structure-preserving null calibrations) across Streams 1–5. Every candidate landed in random noise or failed Phase-3 (`n_nulls = 50` + zero-refit cross-half transfer).

---

## 1. Phase 0 — Ground-Truth Corpus & Blind Calibration Gate

- **Canonical Corpus:** `data/liber_primus/lp_master_rtkd.txt` (`rtkd/iddqd` master transcription: 73 content pages, `15,933` runes over the exact 29 Futhorc codepoints `U+16A0..U+16E1`, preserving `-`, `.`, `/`, `&`, `$`, `%` delimiters; 17 solved pages = `2,977` runes; 56 unsolved LP2 pages `00–55` = `12,956` runes, with `P65`/LP2 `50` being pure base-60).
- **Prior-Art Audit:** Written to [`already_tried_audit.md`](already_tried_audit.md).
- **Critical Mechanical Verification (Plaintext-Side `F`-Interrupt):** Direct alignment of `P01–P02` (`DIVINITY`), `P12–P13` (`FIRFUMFERENFE`), and `P71` (`φ(p) = p-1`) confirmed that Cicada's interrupt operates **plaintext-side** (`if pt == F: emit F unencrypted without advancing key; accidental ct == F still advances key`). We implemented an exact **Viterbi DP plaintext-interrupt decoder** in both Python (`engine/lp/gematria.py`) and C++20 (`engine/lp/lp_core.hpp`).
- **Mandatory Sanity Gates (100% PASS in Python, C++20 `-O3`, and C++20 ASan/UBSan):**
  - `P03` (*Some Wisdom*): All 5 magic-square rows verified to sum to `1033` under Gematria primes `2..109`.
  - `P00` (*A Warning*): Blindly recovered Atbash (`a=28, b=28`), plus synthetic reversed Atbash (`rev=True`).
  - `P04–P07` (*Koan 1*): Blindly recovered Atbash `+3` (`a=28, b=2`).
  - `P01–P02` (*Welcome*): Blindly recovered `P=8`, key `DIUINITY`, all 11 plaintext `F`-skips (`wh = 0.98`).
  - `P12–P13` (*Koan 2*): Blindly recovered `P=13`, key `FIRFUMFERENFE`, both plaintext `F`-skips (`wh = 0.89`).
  - `P71` (*An End*, LP2 `56`): Blindly recovered `φ(p) = p-1`, `off=0`, 1 plaintext `F`-skip at rune 56 (`wh = 0.92`).
  - Synthetic C++20 self-tests: 5,000-move delta-parity exact to `<1e-6`; synthetic Vigenère + PT `W`-interrupt; synthetic Running-Key + PT `F`-interrupt; synthetic 2×2 Hill mod 29 (`[[3,5],[7,11]]`); Stream 5 IoC Universal Layer-Peel (`Monoalphabetic(P)+Totient` nailed at `IoC = 0.06643, Z = +49.46`); Stream 5 Drift-DP doublet-rejection decoder (`9` hidden key-skips recovered at `wh = 0.96`).

---

## 2. Phase 1 — Forensic Profile of All 56 Unsolved LP2 Pages (11 Sections)

Full per-page and per-section tables are archived in [`forensic_profile.md`](forensic_profile.md) and [`forensic_profile.json`](forensic_profile.json).

### Aggregate LP2 Statistics (`12,956` runes, `2,928` words)
- **Unigram flatness:** `IoC = 0.03448` (uniform `1/29 = 0.03448`), Shannon entropy `4.8565 bits` (max `4.8580`), $\chi^2_{28} = 26.36$.
- **Boundary flatness:** 1-rune words (`n = 99`) span all 29 runes uniformly ($\chi^2_{28} = 18.46$); word-start `IoC = 0.03443`, line-start `0.03759`, clause-start `0.03720`, page-start `0.03502` (ruling out fixed-key resets at word boundaries).

### Two Verified Structural Anomalies
1. **The ~5.2× Adjacent Doublet Deficit (`Z = -17.37`, $p < 10^{-60}$):**
   - Observed: **`86 / 12,955 = 0.664%`** adjacent identical runes (`C[i] == C[i-1]`) vs uniform `3.448%` (`446.7` expected) and solved LP1 encrypted pages (`2.38%–3.11%`).
   - **Boundary & position invariance:** Within-word `0.628%` (`63/10,028`), across-word `0.786%` (`23/2,927`), across-line `0.675%` (`4/593`), across-page `0/54`. Modulo checks `i mod m` (`m = 2..29`) are flat globally, page-locally, and section-locally (`m=2`: `49/37`, `z=+0.48`). All 29 runes participate uniformly (`AE:7, X:6, W:6, G:5, ...`).
   - **First differences `(C[i] - C[i-1]) mod 29`:** Only `d = 0` is suppressed (`86`); all 28 non-zero differences `d = 1..28` are flat (`404..510`, mean `459.6`, $\sigma = 21.1$). All 11 unsolved sections exhibit the deficit (`0.00%–1.08%`), with `13/55` pages having `0` doublets (matching Poisson $\lambda \approx 1.66 \implies 10.5$ expected).
2. **The Word-Length Shift (`Len-2` drop & `+0.42` mean-length rise):**
   - Solved LP1 (29-rune digraph English): Mean WL `4.007`, Len-2 `24.2%`, Len-3 `23.7%` (Gutenberg 29-rune: Mean WL `4.147`, Len-2 `25.0%`).
   - Unsolved LP2 (`2,928` words): Mean WL **`4.425`**, Len-2 **`15.9%`**, Len-3 **`24.8%`** (`L1` vs solved LP1 = `0.1844`).
   - Plain 26-letter non-digraph English (`THE` = 3 runes instead of `TH-E` = 2): Mean WL **`4.408`**, Len-2 `19.9%`, Len-3 `21.5%` (`L1` vs LP2 = **`0.1112`** — far closer than Latin `0.516`, Italian `0.373`, Spanish `0.347`, French `0.344`, German `0.222`, or digraph LP1 `0.184`).
   - **Response:** We built and swept **both** `lp29_cicada.ngm` (29-rune digraph English, 11.15M tokens, 50,972-word dict) and `lp29_nodigraph.ngm` (non-digraph 29-rune English, 11.91M tokens, 51,674-word dict), plus language-agnostic **IoC Universal Layer-Peel** in Stream 5.

### Unsolved Section Summary (Ranked by Phase-1 Exploitability)
| Rank | Section | LP2 Pages | Runes | Words | Mean WL | IoC | Best Per (`Z`) | Doublets (`Rate`, `Z`) |
|---:|---|---|---:|---:|---:|---:|---|---|
| 1 | `LP2_S09_SPIRAL_BR` | `40–48` | 2,408 | 542 | 4.44 | 0.03463 | `p=110` (+3.0) | 16 (0.66%, -7.5) |
| 2 | `LP2_S03_BRANCHES` | `08–14` | 1,729 | 385 | 4.49 | 0.03446 | `p=149` (+3.3) | 9 (0.52%, -6.7) |
| 3 | `LP2_S05_MOBIUS` | `16–22` | 1,744 | 404 | 4.32 | 0.03451 | `p=150` (+2.7) | 10 (0.57%, -6.6) |
| 4 | `LP2_S02_SPIRALS` | `03–07` | 1,145 | 259 | 4.42 | 0.03463 | `p=123` (+2.3) | 6 (0.52%, -5.4) |
| 5 | `LP2_S08_CUNEIFORM` | `34–39` | 1,466 | 327 | 4.48 | 0.03447 | `p=135` (+2.4) | 10 (0.68%, -5.8) |
| 6 | `LP2_S04_MOBIUS_SQ` | `15` | 159 | 37 | 4.30 | 0.03598 | `p=39` (+2.9) | 0 (0.00%, -2.4) |
| 7 | `LP2_S07_WING_TREE` | `27–33` | 1,647 | 382 | 4.31 | 0.03431 | `p=148` (+2.2) | 15 (0.91%, -5.6) |
| 8 | `LP2_S11_DEAD_TREE` | `52–55` | 750 | 167 | 4.49 | 0.03413 | `p=131` (+2.5) | 4 (0.53%, -4.4) |
| 9 | `LP2_S06_MAYFLY` | `23–26` | 1,021 | 227 | 4.50 | 0.03427 | `p=132` (+2.2) | 11 (1.08%, -4.2) |
| 10 | `LP2_S01_CROSSES` | `00–02` | 729 | 160 | 4.56 | 0.03408 | `p=123` (+1.9) | 4 (0.55%, -4.3) |
| 11 | `LP2_S10_RSA_RUNES` | `49–51` | 158 | 38 | 4.16 | 0.03402 | `p=43` (+1.3) | 1 (0.64%, -1.9) |

---

## 3. Phase 2 — Ruled-Out Hypothesis Spaces (Streams 1–5)

All models (`2.93 MB` L2-resident 4-gram tables + `1.57 MB` 64-bit word hash tables) and sweep checkpoints are stored in `data/liber_primus/models/` and `results/liber_primus/state.json`. Total new disk footprint: **`~73 MB`** (cap: 400 MB); zero Marignano 1515 files modified.

| Stream & Model | Targets Covered | Parameter Space Mathematically Tested & Ruled Out | Real-Target Evals | Total Evals (incl. Nulls) | Wall Time | Best Word-Hit | Verdict |
|---|---|---|---:|---:|---:|---:|---|
| **Stream 1 (`cicada`)** | All 11 sections + `LP2 55` | **58 running-key streams (`22.96M` runes):** Blake (3 works), *Mabinogion*, Nietzsche (2), Plato (2), Emerson (2), *Dao De Jing*, *KJV Bible*, *Gateless Gate*, *Dhammapada*, *Kybalion*, *Art of War*, Marcus Aurelius, *Beowulf*, *Poetic Edda*, Poe, Gibran, Carroll, Dante, Milton, Montaigne, Bacon, Cicada solved LP (PT, raw CT, rune primes, word prime sums) × Cicada-29 & No-Digraph encodings × fwd/rev CT × fwd/rev key × Atbash pre/post × Sub/Add/Beaufort × char-aligned + word-start + word-to-word × all 29 CT-skips + exact PT-DP `F`-interrupt | `17,481,316,992` | `34,962,633,984` | `934.2s` | `0.09` | **Ruled out** |
| **Stream 1 (`nodigraph`)** | Top 5 + `Crosses` | Same 58 streams (`22.96M` runes) scored against non-digraph 29-rune English model | `8,739,592,692` | `8,739,592,692` | `225.4s` | `0.03` | **Ruled out** |
| **Stream 2 (`cicada` + `nodig`)** | All 11 sections + `LP2 00`, `LP2 55` | 2-layer compound classical: `15,065` keywords (Vigenère, Beaufort, Autokey-PT/CT, clause/word reset, word-internal reversal, columnar 2..10 + Vig, exact PT-DP `F`-skip) + exhaustive `707,281` degree-2 LFSRs/Fibonacci/Lucas + 7 math streams (`totient_p`, `primes`, `p+1`, `p-2`, `gaps`, `cumsum`, `φ(n)`) × offsets `0..500`, strides `1..3`, affine `(a,b)`, all 29 PT-DP interrupts, rail-fence `2..10`, word transpositions, resets + exhaustive 1- & 2-rune Autokey-PT/CT primers (`n_nulls = 10`) | `109,149,300` | `1,200,642,300` | `24.2s` | `0.08` | **Ruled out** |
| **Stream 3 (`cicada` + `nodig`)** | All 11 sections | Joint Parallel-Tempering MCMC (`6` replicas, delta-scored 4-gram + word-boundary dict): `P = 2..36, 39, 43, 53, 56, 60` (`cicada`, `max_len=700`) and `P = 2..28` (`nodigraph`) × Vigenère, Beaufort, CT-skip `F`, exact PT-DP across **all 29 interrupt runes** (`P <= 16`), clause-reset, line-reset, page-reset (`n_nulls = 5`) | `631,633,285` | `3,789,799,710` | `652.7s` | `0.16` | **Ruled out** |
| **Stream 4 (`cicada` + `nodig`)** | All 11 sections + `LP2 00`, `LP2 55` | Contrarian sweeps: Gematria prime-weight arithmetic (`P[k] mod 29`, `P[k]-1`, multiplicative inverses, prime autokeys, cumulative & previous-word prime sums) + **exhaustive all `682,080` invertible 2×2 Hill matrices mod 29** (both phases) + **exhaustive `24,389` quadratic Trithemius keys** (continuous/word/clause reset) + **exhaustive `707,281` 4-param Markov state-chained autokeys** + `4,000` keyed 5×6 Playfair-29 grids + Base-28 first-difference `D[i]=(C[i]-C[i-1]) mod 29` (affine + PT-MCMC) + embedded `P03`/`P14`/`P30` magic squares, `P71` SHA-512 nibbles/bytes, & extended forward/backward Totient chains (`off=0..2000`) (`n_nulls = 10`) | `62,039,545` | `682,434,995` | `55.4s` | `0.08` | **Ruled out** |
| **Stream 5 (5A–5D)** | All 11 sections + all 55 unsolved pages | **5A-1/2/3 IoC Universal Layer-Peel** (detects `Monoalphabetic(P)+K`, **ANY `Transposition(P)+K`**, and **ANY Non-English `(P)+K`**) across all 58 running keys (`412.7M` evals, `0` hits `IoC > 0.0435`), math/keywords/`707k` LFSR-2 (`4.27M` evals), and all `55×73` inter-page self-keying pairs (`250k` evals); **5B Unconstrained Drift-DP** (doublet-rejection key-skips & multi-interrupts across math, 400 keywords, & core thematic texts, `1.33M` evals); **5C Forensic high-period PT-MCMC (`P=110..150`) & progressive-key Vigenère** (`2.02M` evals); **5D Base-60 (`LP2 49–51`) keystreams & Non-English Gutenberg (`LA/DE/FR/IT/ES`) RK IoC** (`300k` evals) | `420,864,567` | `420,864,567` | `17.5s` | `0.14` | **Ruled out** |
| **Phase-3 `n_nulls = 50` Audits** | All 3 flagged / top-Z sweeps | Full 50-null structure-preserving calibration on flagged Stream 2, Stream 4, and top-Z Stream 3 candidates | — | `1,984,863,645` | `96.0s` | `0.11` | **All rejected** |
| **GRAND TOTAL** | **All 56 unsolved pages** | **Complete Streams 1–5 + Phase-3 Calibration** | **`27,444,596,381`** | **`51,780,831,893`** | **`~33 min`** | **`0.16`** | **Clean Exhaustion** |

---

## 4. Phase 3 — Anti-Hallucination Verification Audit (`n_nulls = 50` + Zero-Refit Transfer)

Every single sub-threshold flag from Streams 1–5 was audited against locked Phase-3 gates (`Gate 1`: unmistakable English matching `•` word dots, `wh >= 0.65`; `Gate 2`: matched-budget `n_nulls = 50` structure-preserving shuffles with `p <= 0.0196` and clean separation above `null_max`; `Gate 3`: zero-refit cross-half transfer):

| Candidate Audited | Stream / Model | Fit Score (`4g` / `wh`) | `n_nulls = 50` Calibration (`mean ± std`, `max`, `Z`, `p`) | Zero-Refit Held-Out Transfer | Locked Verdict |
|---|---|---|---:|---|---|
| `LP2_S07_WING_TREE` (`prime_cumsum off=64`) | Stream 2 / `nodig` | `-7.1130` (`wh=0.01`) | `-7.2801 ± 0.0811`, max `-7.1111`, `Z=+2.06`, `p=0.0392` | N/A (beaten by null) | **REJECTED** (Fail G1, G2) |
| `LP2_S11_DEAD_TREE` (`diff1 P=16 WTACHWGROEHGBNGCJ`) | Stream 4 / `nodig` | `-6.0108` (`wh=0.00`) | `-6.3205 ± 0.1046`, max `-6.1178`, `Z=+2.96`, `p=0.01961` | Held-out runes `320–750`: **`4g = -8.8519`** | **REJECTED** (Fail G1, G2, G3) |
| `LP2_S04_MOBIUS_SQ` (`P=60 PT-DP F`) | Stream 3 / `cicada` | `-2.6467` (`wh=0.11`) | `-2.7208 ± 0.0623`, max `-2.6016`, `Z=+1.19`, `p=0.1373` | N/A (beaten by null) | **REJECTED** (Fail G1, G2) |
| `LP2_S11_DEAD_TREE` (`MACEDONIA` IoC peel) | Stream 5A-2 / IoC | `IoC=0.03808` (`Z=+6.96` of 4.27M) | Bonferroni $p \approx 1.0$ | Held-out runes `500–750`: **`IoC = 0.03489 (Z=+0.40)`** | **REJECTED** (Fail G1, G3) |

*(For reference, true solved Liber Primus prose scores `4g ∈ [-2.05, -1.72]`, `wh ∈ [0.89, 0.98]`, and `IoC ≈ 0.061–0.066`.)*

---

## 5. Technical Assessment: Why Deeper Blind Brute Force on *Liber Primus* LP2 Has Near-Zero Marginal EV

1. **OTP-Class Indistinguishability + Unexplained Soft Doublet Filter:** Our `51.78B` evaluations corroborate and extend the community consensus (`Dukotah/cicada3301` >1.2B ledger): aside from the boundary-invariant `0.664%` doublet deficit (`Z = -17.37`, `d=1..28` flat) and the word-length shift (`Mean WL = 4.425`), LP2 exhibits zero periodic, linear, digraphic, autokey, running-key, transposition-layered, monoalphabetic-layered, or inter-page statistical leakage.
2. **Even Non-English & Compound Transposition Layers Are Closed for Known Keys:** Stream 5A's IoC Universal Layer-Peel (`417M` evaluations across 58 running keys, 15,065 keywords, 707k LFSR-2s, math streams, and all `55×73` page pairs) proves that *no* key in those families peels off an outer stream layer to expose *any* natural language (English, Latin, Welsh, Old English, German, French) or *any* transposition or monoalphabetic substitution.
3. **Likely Remaining Hypothesis Space for LP2:** Either (a) a **true cryptographic CSPRNG / keyed hash / stream cipher** (e.g., keyed by an undiscovered external clue, offline passphrase, or private key from the 2014 onion/RSA layer on LP2 `49–51`), (b) a **non-public / bespoke book or private pad**, or (c) a **rejection-sampled synthetic/decoy padding scheme** producing the uniform ~81% soft doublet suppression. None of these yield cleanly to blind ciphertext-only search without a new external key break.
4. **Only Condition to Revisit LP2:** If a new external Cicada clue/keytext surfaces or if one specifically pursues the side-problem of **LP2 `49–51` base-60 transcription verification** against the original high-res `49.jpg–51.jpg` scans (outside blind runic cryptanalysis).

---

## Reproducible Assets Created
- Corpus & Models (`~64 MB`, generated locally into gitignored `data/liber_primus/`): `data/liber_primus/lp_master_rtkd.txt`, `data/liber_primus/solved_plaintext.txt`, `data/liber_primus/corpora/` (24 public-domain texts), `data/liber_primus/models/` (`lp29_cicada.ngm`, `lp29_nodigraph.ngm`, `lp29_dict_*.bin`, `lp_targets.bin`, `keywords_29.bin`, `running_keys.bin`).
- Code (`engine/lp/`): [`gematria.py`](../../engine/lp/gematria.py), [`profiler.py`](../../engine/lp/profiler.py), [`build_lp_models.py`](../../engine/lp/build_lp_models.py), [`fetch_thematic.py`](../../engine/lp/fetch_thematic.py), [`lp_core.hpp`](../../engine/lp/lp_core.hpp), [`stream_solvers.hpp`](../../engine/lp/stream_solvers.hpp), [`codebreaker_lp.cpp`](../../engine/lp/codebreaker_lp.cpp), [`stream5_anomaly.cpp`](../../engine/lp/stream5_anomaly.cpp), [`run_campaign.py`](../../engine/lp/run_campaign.py), [`phase3_verify.py`](../../engine/lp/phase3_verify.py) (built via `make lp` into `build/codebreaker_lp` and `build/codebreaker_lp_s5`).
- Results & Logs (`results/liber_primus/`): [`FINAL_REPORT.md`](FINAL_REPORT.md), [`forensic_profile.md`](forensic_profile.md), [`already_tried_audit.md`](already_tried_audit.md), [`experiment_log.md`](experiment_log.md), [`forensic_profile.json`](forensic_profile.json), and [`state.json`](state.json).
