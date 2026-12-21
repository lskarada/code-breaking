# Forensic Refutation of Authentic Enigma Encryption in Heinrich Himmler's 10 Jan 1945 "KR-Blitz" (#6206), the Sept 29–30, 1941 "Ultimate Enigma Challenge" (#6229–#6231 + QTXMA), and Batch C `*3` Intercepts

**Publication Target:** `publications/enigma_refutations_6206_sept41/`
**Status:** Standalone Reproducible Forensic Study (v2 — Gate-5 Remediated)
**Non-Claim Statement:** This study does **not** claim to decipher hidden plaintext for any of the twelve wartime texts analyzed. Its scientific claim is strictly a **forensic refutation of authentic Wehrmacht/Kriegsmarine/Abwehr Enigma machine encryption ($H_0$)** backed by primary wartime scan verification, exact combinatorial probabilities, and `400,000` authentic Enigma Monte Carlo encryptions (`100,000` each across Enigma I, M3, M4, and Abwehr Enigma G-312 with QWERTZ entry wheel).

---

## Executive Summary

Three celebrated sets of "unsolved WWII Enigma messages" fail basic machine-randomness invariants when evaluated strictly on their enciphered ciphertext fields and cross-checked against primary archival scans:

1. **Heinrich Himmler's 10 January 1945 "KR-Blitz" (`#6206`, Feldafing `Enigma-Himmler.jpg`):**
   - **Strict Ciphertext-Only Discipline:** Under authentic Wehrmacht Enigma procedure ($H_0$), the 3-letter Grundstellung (`HIQ`) and 5-letter Kenngruppe (`HITLU`) are unenciphered operator fields prone to alphabetical *cillies* and are **strictly excluded** from our primary Enigma null test (matching the same field discipline applied in Study 2).
   - **Primary Test (`body_92`, 92 enciphered body characters, 91 transitions):** The canonical Feldafing scan exhibits **`13 / 91` ascending `+1` alphabetical steps** (`QR`, `AB`, `QR`, `RS`, `KL`, `LM`, `EF`, `AB`, `BC`, `PQ`, `QR`, `TU`, `UV`; exact binomial $p = 3.107 \times 10^{-5}$, `10 / 400,000` MC exceedances) and **`J = 0`** across all 92 body letters ($P(J=0) = (25/26)^{92} = 0.02710$). Jointly, exact conditional probability is **$p_{\text{exact}} = 8.001 \times 10^{-7}$** (`0 / 400,000` MC across Enigma I, M3, M4, and Abwehr G-312).
   - **Secondary Strictly Within-Field Enciphered Test (`enc_95`: 3 enciphered indicator letters `RST` + 92 body letters, `93` within-field transitions, zero cross-field bridge):** `15 / 93` ascending `+1` steps ($p = 1.677 \times 10^{-6}$, **`0 / 400,000`** even on `+1` alone; max simulated `= 13 / 13 / 14 / 14` across all four models; jointly with `J = 0`: $p_{\text{exact}} = 3.803 \times 10^{-8}$, `0 / 400,000`).
   - **Sensitivity Across All Historical Readings (`body_92` + `J=0`):** The refutation holds across the 2023 thesis reading (`13/91`, `0 / 400,000`), disputed header/kenngruppe (`HIQRSG`/`HITLN`, `11/91`, `p_exact = 1.423e-5`, `6 / 400,000`), 2019 Cipherbrain/Schmeh blog reading (`10/91`, `p_exact = 5.229e-5`, `16 / 400,000`), and hypothetical `J`-injection (`13/91`, `p = 3.107e-5`, `10 / 400,000`; `0 / 400,000` on `enc_95`). Only a rigged worst-case adversarial override (`variant_adversarial_antigap`, overriding unambiguously macron-barred `ū` and tall-loop `l` to drop `body_92` to `6/91`, zero invented transitions) weakens `+1` alone to $p = 0.121$ (`p_exact = 3.23e-3` with `J=0`), demonstrating transparently that the refutation rests on scan-faithful body readings rather than unenciphered Spruchkopf pooling. Unenciphered `HIQ` and `HITLU` add 2 qualitative corroborating `+1` steps (`HI`, `HI`) outside the statistical test.

2. **Sept 29–30, 1941 "Ultimate Enigma Challenge" (`#6229 BYQMZ`, `#6230 FKQLZ`, `#6231 XFEDT`, plus same-net companion `QTXMA`):**
   - **Prior Attribution:** Frode Weierud's CryptoCellar (`g-army-messages.html`) previously flagged qualitative doubt over whether `BYQMZ`/`FKQLZ`/`XFEDT` were Enigma (*"We are not quite sure if these messages are Enigma messages or if they are messages enciphered with another machine or system"*). Our contribution provides the first primary-scan-verified quantitative refutation and isolates the exact phase-locked mechanism.
   - **Primary-Scan Finding:** Stripping all 6-letter headers (`MGSTPL`, `RTASDP`, `LMODSV`, `LDPWRX`) and 5-letter Kenngruppen (`BYQMZ`, `FKQLZ`, `XFEDT`, `QTXMA`), the four bodies show a massive **within-5-letter-group repeat deficit**: `BYQMZ` (`4 / 326`, honoring the single blank box `HIF-Y`), `FKQLZ` (`2 / 210`), `XFEDT` (`0 / 190`!), and `QTXMA` (`2 / 310`).
   - **Exact Combinatorial & Monte Carlo Proof:**
     - Trio (`#6229–#6231`): `6 / 726` repeats — exact block-convolution **$p = 2.436 \times 10^{-7}$** (binomial $4.388 \times 10^{-7}$), **`0 / 400,000` MC**.
     - Quad (`+ QTXMA`): `8 / 1,036` repeats (`0.772%` vs. `3.846%` uniform/Enigma) — exact block-convolution **$p = 2.405 \times 10^{-10}$** (binomial $5.840 \times 10^{-10}$), **`0 / 400,000` MC** (minimum simulated across `400,000` trials: `15 / 17 / 18 / 17`; Enigma I mean `39.85 ± 6.20`).
   - **Model-Free `0 mod 5` Phase-Lock Diagnostic:** Partitioning all lag `1..4` letter pairs across the Quad by whether both positions fall in the same 5-letter transmission group gives **`8 / 1,039` (`0.770%`) same-group** vs. **`37 / 1,017` (`3.638%`) cross-group** — a `4.7×` step function locked strictly to the `0 mod 5` printed group boundary (sliding 5-char window: offset `0 = 0.77%` vs. offsets `1..4 = 2.05%, 2.14%, 2.41%, 2.01%`). An authentic Enigma machine is completely blind to post-encryption 5-letter grouping; this proves either human/clerical block-by-block generation (avoiding repeated letters inside each 5-letter group) or a 5-letter-block-structured non-Enigma system.

3. **Sept 29–30, 1941 Batch C `*3` Pool (7 messages: `CSBTR`, `FTBCO`, `SSRAC`, `BCSSF`, `AOKAX`, `YDFZS`, `SDPLM`):**
   - None of the 7 wartime forms carries a 6-letter Enigma indicator. Across all `N = 577` ciphertext letters (`568` contiguous adjacent pairs, explicitly preserving the 2 blank grid boxes `OL-ED` and `IPG-Z` on `29091941-004-out-grey.pdf`), the letter **`J` occurs `0` times** ($p = (25/26)^{577} = 1.485 \times 10^{-10}$, **`0 / 400,000` MC**) and adjacent alphabetical steps `|c[i+1] - c[i]| == 1` occur **`93 / 568` times** ($p = 6.545 \times 10^{-13}$, **`0 / 400,000` MC**; Enigma I mean `41.98 ± 6.24`, max simulated `71 / 74 / 70 / 72`). Literal human alphabetical runs (`SRQPO`, `GKLMN`, `DRSTOP`, `UDCEF GHLMC`, `LMNNO`, `EDCBZ`, `DEFYT GHIZL`, `OPQRN`, `BCDHI`) confirm non-Enigma dummy/padding traffic.

---

## Gate-0 Live Prior-Art Transparency

All four catalogued targets were checked live against `dbourdeau/cyphersolver` (`targets/` full Git Tree, all PRs, all Issues, and `cyphersolver.com/solve/<id>.html`) and their exact JSON receipts are bundled in this kit:

| Catalogue ID | Historical Target | Solve Page State | `targets/` Matches | Raw Receipt Verdict | Audit Note |
|---|---|---|---|---|---|
| `#6206` | Himmler 10 Jan 1945 "KR-Blitz" | `OPEN_CHALLENGE` | `[]` | `BLOCKED_PRIOR_ART` | Three unrelated numeric substring collisions (`PR #1539`, `PR #2077`, `Issue #1938` — 1893 James J. Hill Slater-code cables matching `"6206"`). Zero prior `#6206` Enigma solutions. |
| `#6229` | Sept 30, 1941 `BYQMZ` | `OPEN_CHALLENGE` | `[]` | `CLEAR` | Zero collisions. |
| `#6230` | Sept 30, 1941 `FKQLZ` | `OPEN_CHALLENGE` | `[]` | `BLOCKED_PRIOR_ART` | Single unrelated collision (`Issue #2184` mentioning `"6230"` in another context). Zero prior `#6230` solutions. |
| `#6231` | Sept 30, 1941 `XFEDT` | `OPEN_CHALLENGE` | `[]` | `CLEAR` | Zero collisions. |

---

## Simulator Verification & Cryptographic Models

`mc_enigma_refutations.cpp` implements four historically authentic Enigma models and passes deterministic startup self-tests (`SELF_TEST_PASS`) before executing `100,000` trials per model (`400,000` total) on realistic 1941–1945 Wehrmacht German military plaintext (`913` chars; because the plaintext sample contains no `'J'`, Enigma's no-self-encryption property raises simulated `P(ct='J')` slightly from `0.0399` on full German to `1/25 = 0.0400`, a ~1% anti-conservative MC effect for `J=0`, whereas the analytical uniform benchmark `(25/26)^92` is +14.8% conservative; exact Markov DP p-values accounting for sequential overlap confirm all binomial tail bounds: `body_92` `3.101e-5` / `7.933e-7`, `enc_95` `1.673e-6` / `3.757e-8`, `Batch C *3` `7.234e-13`):

1. **Enigma I (Heer/Luftwaffe):** Rotors `I–V`, `UKW-B`/`UKW-C`, 10 random plugboard pairs, exact double-stepping. Self-tested verbatim against the Operation Barbarossa 1941 historical test vector (`UKW-B`, `II-IV-V`, Ring `02-21-12`, Pos `BLA`, 10 steckers).
2. **Enigma M3 (Kriegsmarine):** Rotors `I–VIII` (including double-notched `VI–VIII` at `Z`/`M`), `UKW-B`/`UKW-C`, 10 plugboard pairs.
3. **Enigma M4 (U-Boat):** `Beta`/`Gamma` + Thin `UKW-B`/`UKW-C` + Rotors `I–VIII`, 10 plugboard pairs. Self-tested verbatim against the U-264 (1942) historical test vector (`Beta-II-IV-I`, `UKW-B-Thin`, Ring `AAAV`, Pos `VJNA`).
4. **Abwehr Enigma G-312:** Authentic Crypto Museum / Bletchley Park G-312 wirings (`RG_I = DMTWSILRUYQNKFEJCAZBPGXOHV`, `RG_II = HQZGPJTMOBLNCIFDYAWVEUSRKX`, `RG_III = UQNTLSZFMREHDPXKIBVYGJCWOA`, rotatable `UKW_G312 = RULQMZJSYGOCETKWDAHNBXPVIF`), authentic `QWERTZ` entry wheel (`ETW = QWERTZUIOASDFGHJKPYXCVBNML`), gear-driven multi-notch stepping, 0 steckers. Self-tested for zero-fixed-point involution and exact reciprocity.

---

## Study 1: Heinrich Himmler's "KR-Blitz" (`#6206`) — Full Variant Table

![Plate 1: Himmler #6206 Ciphertext-Only Refutation](plate1_himmler_6206.png)

Null model (`400,000` trials): `body_92` `+1` mean `= 3.37 ± 1.80` (`max_sim = 13 / 13 / 14 / 14`); `enc_95` (`93` within-field steps) `+1` mean `= 3.45 ± 1.82` (`max_sim = 13 / 13 / 14 / 14`).

| Reading Variant | `body_92` `+1` | `body_92` `p(+1)` | `body_92` MC (`+1`) | `body_92` `p_exact(+1, J=0)` | `body_92` MC (`+1 & J=0`) | `enc_95` `+1` (93 within-field) | `enc_95` MC (`+1`) | `enc_95` MC (`+1 & J=0`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`canonical_scan` (Primary Feldafing)** | **13 / 91** | **3.107e-5** | **10 / 400k** | **8.001e-7** | **0 / 400k** | **15 / 93** | **0 / 400k** | **0 / 400k** |
| `variant_2023_thesis_alt` | 13 / 91 | 3.107e-5 | 10 / 400k | 8.001e-7 | 0 / 400k | 15 / 93 | 0 / 400k | 0 / 400k |
| `variant_hiqrst_g_and_hitln` (`RSG`) | 11 / 91 | 5.472e-4 | 224 / 400k | 1.423e-5 | 6 / 400k | 12 / 93 | 57 / 400k | 2 / 400k |
| `variant_2019_schmeh_blog` | 10 / 91 | 2.000e-3 | 752 / 400k | 5.229e-5 | 16 / 400k | 12 / 93 | 57 / 400k | 2 / 400k |
| `variant_with_hypothetical_J` (`J=1`) | 13 / 91 | 3.107e-5 | 10 / 400k | 3.107e-5 | 10 / 400k | 15 / 93 | 0 / 400k | 0 / 400k |
| `variant_adversarial_antigap` (rigged floor) | 6 / 91 | 1.213e-1 | 48,889 / 400k | 3.230e-3 | 1,090 / 400k | 7 / 93 | 22,938 / 400k | 466 / 400k |

*Note on `variant_adversarial_antigap`:* Explicitly flips 7 handwritten body strokes (`l->i` in `LI`/`KL`, `e->c` in `EF`, `q->g` in `NQ`/`PQ`, `u->n` in `OWUPQ`/`RTUVS`, plus `MUWLG`/`BSWYE`/`NWORU`) with zero cross-field concatenation and zero invented `+1` transitions, cleanly showing the sensitivity floor if unmistakable strokes (macron-barred `ū`, tall-loop `l`) are adversarially overridden.

---

## Study 2: Sept 29–30, 1941 "Ultimate Enigma Challenge" (`#6229–#6231` + `QTXMA`)

![Plate 2: Sept 29-30 Refractory Repeat Deficit](plate2_sept41_refractory.png)

All four wartime forms were visually audited letter-for-letter from primary archival scans (`byqmz_p01.jpg`, `30091941-011-out-grey.pdf` [`323 kHz`], `30091941-012-out-grey.pdf` [`716 kHz`], and `grey_29091941-006_p01.jpg` [`QTXMA`, sharing the `323 kHz` frequency with `FKQLZ`]):

| Message | Primary Scan | Body Letters | Within-5 Repeats / Pairs | Repeat Rate | Lag 1..4 Repeats / Pairs |
|---|---|---:|---:|---:|---:|
| `BYQMZ` (`#6229`) | `byqmz_p01.jpg` (`HIF-Y` blank) | 166 | 4 / 326 | 1.23% | 22 / 650 |
| `FKQLZ` (`#6230`) | `30091941-011-out-grey.pdf` (`323 kHz`) | 107 | 2 / 210 | 0.95% | 6 / 418 |
| `XFEDT` (`#6231`) | `30091941-012-out-grey.pdf` (`716 kHz`) | 97 | **0 / 190** | **0.00%** | 2 / 378 ($p = 4.74 \times 10^{-5}$) |
| `QTXMA` (Sept 29) | `grey_29091941-006_p01.jpg` (`323 kHz`) | 155 | 2 / 310 | 0.65% | 15 / 610 |
| **Trio (`#6229–#6231`)** | 72 five-blocks + 1 four-block | **370** | **6 / 726** | **0.83%** | Exact conv $p = 2.436 \times 10^{-7}$ (`0 / 400k` MC) |
| **Quad (`+ QTXMA`)** | 103 five-blocks + 1 four-block | **525** | **8 / 1,036** | **0.77%** | Exact conv $p = 2.405 \times 10^{-10}$ (`0 / 400k` MC) |

- **Model-Free Lag 1..4 Split:** Same-5-group = **`8 / 1,039` (`0.770%`)** vs. Cross-5-group = **`37 / 1,017` (`3.638%`)** (total `2,056` pairs = `650 + 418 + 378 + 610`; same-5-group includes the 3 extra intra-group pairs in the trailing 2-letter groups of `FKQLZ` [`RK`] and `XFEDT` [`AU`] plus `BYQMZ`'s single trailing letter `Y`, hence `1,039` vs. `1,036` across the 103 complete 5-blocks + 1 four-block).
- **Sliding 5-Char Phase Shift (`Quad`):** Offset `0`: `8/1,036 (0.77%)` | Offset `1`: `21/1,026 (2.05%)` | Offset `2`: `22/1,026 (2.14%)` | Offset `3`: `24/996 (2.41%)` | Offset `4`: `20/996 (2.01%)`.

---

## Study 3: Sept 29–30, 1941 Batch C `*3` Pool (7 Messages, `N = 577`)

![Plate 3: Batch C *3 Human Dummy Traffic](plate3_batchc_star3.png)

- **Observed:** `7` messages (`CSBTR`, `FTBCO`, `SSRAC`, `BCSSF` [with 2 blank grid boxes `OL-ED`, `IPG-Z` preserved], `AOKAX`, `YDFZS`, `SDPLM`), `N = 577` letters, `568` contiguous adjacent pairs, **`J = 0`** ($p = 1.485 \times 10^{-10}$), **`adj1 = 93 / 568`** ($p = 6.545 \times 10^{-13}$), `adj1_no_j = 97`, `diff+1 = 62`.
- **Monte Carlo (`400,000` trials):** `0 / 400,000` on `J = 0`, `0 / 400,000` on `adj1 >= 93` (Enigma I mean `41.98 ± 6.24`, model maxima `71 / 74 / 70 / 72`), `0 / 400,000` combined.

---

## Reproducibility

Every statistic, p-value, histogram, and Gate-0 receipt in this report is verified offline in `< 1 s` from the standalone archive:

```bash
python3 repro.py
# Optional: verify SHA-256 checksums of external archival scans (never bundled for copyright hygiene)
python3 repro.py --scan-dir /path/to/wartime_scans/
# Optional: re-run all 400,000 C++20 Enigma Monte Carlo trials from scratch (~5 s on 6 threads)
clang++ -O3 -std=c++20 -pthread mc_enigma_refutations.cpp -o mc_enigma_refutations
./mc_enigma_refutations --trials 100000 --threads 6 --out mc_100k_results.json
```
