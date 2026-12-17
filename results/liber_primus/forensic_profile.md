# Liber Primus — Phase 1 Forensic Profile & Section Prioritization

**Corpus:** Canonical `rtkd/iddqd` master transcription (`73` content pages, `15,933` total runes; `17` solved pages = `2,977` runes; `56` unsolved LP2 pages `00–55` = `12,956` runes across `2,928` `•`-delimited words; `P65`/LP2 `50` has 0 runes / pure base-60).

## 1. Aggregate Forensic Summary (All Unsolved LP2 Runes vs. References)

| Metric | 29-Rune Gutenberg English | Solved LP Plaintext | **Unsolved LP2 Aggregate (`12,956` runes)** | Uniform 1/29 Expected |
|---|---:|---:|---:|---:|
| Index of Coincidence (IoC) | `0.06099` | — | **`0.03448`** | `0.03448` |
| Shannon Entropy (bits) | — | — | **`4.8565`** | `4.8580` |
| Unigram $\chi^2$ (`df=28`) | — | — | **`26.36`** | `28.0 ± 7.5` |
| Overall Adjacent Doublet Rate | `0.02862` | — | **`0.00664` (`86/12955`, Z=`-17.37`)** | `0.03448` |
| Within-Word Doublet Rate | — | — | **`0.00628` (`63/10028`)** | `0.03448` |
| Across-Word Doublet Rate | — | — | **`0.00786` (`23/2927`)** | `0.03448` |
| Across-Line Doublet Rate | — | — | **`0.00675` (`4/593`)** | `0.03448` |
| Across-Page Doublet Rate | — | — | **`0.00000` (`0/54`)** | `0.03448` |
| First-Diff IoC `(C[i]-C[i-1])%29` | — | — | **`0.03532`** (non-zero $\chi^2$=`41.4`) | `0.03448` |
| First-Sum IoC `(C[i]+C[i-1])%29` | — | — | **`0.03447`** | `0.03448` |
| Prime-Diff IoC `(P[i]-P[i-1])%29` | — | — | **`0.03491`** | `0.03448` |
| Mean Word Length (runes) | `4.147` | `4.007` | **`4.425`** | — |
| Word Prime-Sum Primality Rate | — | `0.1696` | **`0.2114`** | — |

### Key Forensic Finding #1 — Dissecting the Doublet Deficit

- **Magnitude:** `86` adjacent equal runes out of `12955` pairs (`0.664%`, ratio `0.193×` vs uniform `3.448%`, **`Z = -17.37`**, $p < 10^-60$).

- **Boundary invariance:** Within-word doublet rate = `0.628%` (`63/10028`); across-word doublet rate = `0.786%` (`23/2927`); across-line = `0.675%` (`4/593`); across-page = `0.000%` (`0/54`).

- **Non-zero first differences `(C[i]-C[i-1]) mod 29` for `d=1..28`:** $\chi^2 = 41.38$ (`df=27`, expected `27.0 ± 7.3`), showing that **only `d=0` is suppressed**, while all 28 non-zero transitions remain flat!

- **Top lag-k autocorrelation anomalies (`k=1..150`):** `k=1`: 0.66% (Z=-17.37), `k=99`: 3.98% (Z=+3.32), `k=11`: 2.98% (Z=-2.91), `k=76`: 3.04% (Z=-2.52), `k=82`: 3.05% (Z=-2.46), `k=114`: 3.08% (Z=-2.31), `k=47`: 3.77% (Z=+2.02), `k=91`: 3.77% (Z=+2.00).

- **Doublet identity breakdown (top runes):** `AE`:7, `X`:6, `W`:6, `G`:5, `TH`:4, `J`:4, `N`:4, `OE`:4, `F`:4, `O`:4, `E`:4, `EA`:3.

## 2. Section-by-Section Forensic Table (Solved Calibration + All 11 Unsolved Sections)

| Section | Pages (LP2) | Runes | Words | Mean WL | WL L1 vs LP | IoC | $\chi^2_{28}$ | Best Per (`IoC`, `Z`) | Dbl (`Rate`, `Ratio`, `Z`) | In-W / X-W Dbl | Diff IoC | Exploit Score |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| `LP1_S0_WARNING` (SOLVED) | P00-P00 (LP1) | 184 | 45 | 4.09 | 0.414 | 0.06403 | 184.8 | `p=52` (0.1026, Z=+5.7) | 5 (2.73%, 0.79×, Z=-0.5) | 2.88% / 2.27% | 0.03891 | **46.31** |
| `LP1_S1_WELCOME` (SOLVED) | P01-P02 (LP1) | 515 | 124 | 4.15 | 0.278 | 0.04049 | 117.5 | `p=117` (0.0539, Z=+3.1) | 16 (3.11%, 0.90×, Z=-0.4) | 3.07% / 3.25% | 0.03443 | **20.52** |
| `LP1_S2_WISDOM` (SOLVED) | P03-P03 (LP1) | 157 | 31 | 5.07 | 0.690 | 0.05251 | 109.5 | `p=29` (0.0816, Z=+4.8) | 7 (4.49%, 1.30×, Z=+0.7) | 1.59% / 16.67% | 0.03490 | **27.07** |
| `LP1_S3_KOAN1` (SOLVED) | P04-P07 (LP1) | 778 | 210 | 3.71 | 0.260 | 0.06563 | 729.8 | `p=112` (0.0858, Z=+13.5) | 14 (1.80%, 0.52×, Z=-2.5) | 1.58% / 2.39% | 0.04342 | **135.31** |
| `LP1_S4_LOSS_DIVINITY` (SOLVED) | P08-P11 (LP1) | 755 | 182 | 4.15 | 0.235 | 0.06122 | 612.5 | `p=134` (0.0848, Z=+11.5) | 18 (2.39%, 0.69×, Z=-1.6) | 2.62% / 1.66% | 0.03915 | **112.27** |
| `LP1_S5_KOAN2` (SOLVED) | P12-P13 (LP1) | 319 | 88 | 3.62 | 0.368 | 0.03898 | 69.5 | `p=104` (0.0914, Z=+5.7) | 9 (2.83%, 0.82×, Z=-0.6) | 3.03% / 2.30% | 0.03502 | **17.11** |
| `LP1_S6_INSTRUCTION` (SOLVED) | P14-P14 (LP1) | 89 | 18 | 4.94 | 0.600 | 0.05746 | 86.6 | `p=28` (0.2143, Z=+9.7) | 3 (3.41%, 0.99×, Z=-0.0) | 2.82% / 5.88% | 0.04284 | **36.57** |
| `LP2_S01_CROSSES` | P15-P17 (00-02) | 729 | 160 | 4.56 | 0.255 | 0.03408 | 19.6 | `p=123` (0.0425, Z=+1.9) | 4 (0.55%, 0.16×, Z=-4.3) | 0.35% / 1.26% | 0.03538 | **6.71** |
| `LP2_S02_SPIRALS` | P18-P22 (03-07) | 1145 | 259 | 4.42 | 0.222 | 0.03463 | 33.0 | `p=123` (0.0406, Z=+2.3) | 6 (0.52%, 0.15×, Z=-5.4) | 0.45% / 0.78% | 0.03570 | **8.93** |
| `LP2_S03_BRANCHES` | P23-P29 (08-14) | 1729 | 385 | 4.49 | 0.204 | 0.03446 | 26.9 | `p=149` (0.0407, Z=+3.3) | 9 (0.52%, 0.15×, Z=-6.7) | 0.52% / 0.52% | 0.03545 | **10.46** |
| `LP2_S04_MOBIUS_SQ` | P30-P30 (15-15) | 159 | 37 | 4.30 | 0.455 | 0.03598 | 34.9 | `p=39` (0.0684, Z=+2.9) | 0 (0.00%, 0.00×, Z=-2.4) | 0.00% / 0.00% | 0.03709 | **8.35** |
| `LP2_S05_MOBIUS` | P31-P37 (16-22) | 1744 | 404 | 4.32 | 0.197 | 0.03451 | 29.4 | `p=150` (0.0397, Z=+2.7) | 10 (0.57%, 0.17×, Z=-6.6) | 0.75% / 0.00% | 0.03537 | **9.81** |
| `LP2_S06_MAYFLY` | P38-P41 (23-26) | 1021 | 227 | 4.50 | 0.248 | 0.03427 | 21.8 | `p=132` (0.0413, Z=+2.2) | 11 (1.08%, 0.31×, Z=-4.2) | 1.13% / 0.89% | 0.03476 | **6.80** |
| `LP2_S07_WING_TREE` | P42-P48 (27-33) | 1647 | 382 | 4.31 | 0.206 | 0.03431 | 19.6 | `p=148` (0.0390, Z=+2.2) | 15 (0.91%, 0.26×, Z=-5.6) | 0.79% / 1.31% | 0.03548 | **8.31** |
| `LP2_S08_CUNEIFORM` | P49-P54 (34-39) | 1466 | 327 | 4.48 | 0.251 | 0.03447 | 27.6 | `p=135` (0.0395, Z=+2.4) | 10 (0.68%, 0.20×, Z=-5.8) | 0.53% / 1.23% | 0.03538 | **8.39** |
| `LP2_S09_SPIRAL_BR` | P55-P63 (40-48) | 2408 | 542 | 4.44 | 0.230 | 0.03463 | 38.5 | `p=110` (0.0379, Z=+3.0) | 16 (0.66%, 0.19×, Z=-7.5) | 0.64% / 0.74% | 0.03532 | **12.04** |
| `LP2_S10_RSA_RUNES` | P64-P66 (49-51) | 158 | 38 | 4.16 | 0.437 | 0.03402 | 25.9 | `p=43` (0.0504, Z=+1.3) | 1 (0.64%, 0.18×, Z=-1.9) | 0.83% / 0.00% | 0.03422 | **4.04** |
| `LP2_S11_DEAD_TREE` | P67-P70 (52-55) | 750 | 167 | 4.49 | 0.263 | 0.03413 | 20.2 | `p=131` (0.0453, Z=+2.5) | 4 (0.53%, 0.15×, Z=-4.4) | 0.34% / 1.21% | 0.03585 | **7.68** |
| `LP2_S12_AN_END` (SOLVED) | P71-P71 (56-56) | 85 | 25 | 3.40 | 0.291 | 0.03249 | 23.1 | `p=20` (0.0550, Z=+1.3) | 2 (2.38%, 0.69×, Z=-0.5) | 1.67% / 4.17% | 0.03041 | **3.28** |
| `LP2_S13_PARABLE` (SOLVED) | P72-P72 (57-57) | 95 | 20 | 4.75 | 0.389 | 0.06271 | 105.0 | `p=30` (0.1167, Z=+4.6) | 1 (1.06%, 0.31×, Z=-1.3) | 1.33% / 0.00% | 0.03775 | **33.10** |

## 3. Prioritized Unsolved Sections for Phase 2 Sweeps

1. **`LP2_S09_SPIRAL_BR`** (Spiral Branches (40-48), `2408` runes, `542` words) — Exploit=`12.04`, IoC=`0.03463`, Best Per=`110` (Z=`+2.99`), Doublets=`16` (`0.66%`, Z=`-7.5`), WL L1 vs solved LP=`0.230`.
2. **`LP2_S03_BRANCHES`** (Branches (LP2 08-14), `1729` runes, `385` words) — Exploit=`10.46`, IoC=`0.03446`, Best Per=`149` (Z=`+3.26`), Doublets=`9` (`0.52%`, Z=`-6.7`), WL L1 vs solved LP=`0.204`.
3. **`LP2_S05_MOBIUS`** (Mobius (LP2 16-22), `1744` runes, `404` words) — Exploit=`9.81`, IoC=`0.03451`, Best Per=`150` (Z=`+2.74`), Doublets=`10` (`0.57%`, Z=`-6.6`), WL L1 vs solved LP=`0.197`.
4. **`LP2_S02_SPIRALS`** (Spirals (LP2 03-07), `1145` runes, `259` words) — Exploit=`8.93`, IoC=`0.03463`, Best Per=`123` (Z=`+2.30`), Doublets=`6` (`0.52%`, Z=`-5.4`), WL L1 vs solved LP=`0.222`.
5. **`LP2_S08_CUNEIFORM`** (Cuneiform (LP2 34-39), `1466` runes, `327` words) — Exploit=`8.39`, IoC=`0.03447`, Best Per=`135` (Z=`+2.35`), Doublets=`10` (`0.68%`, Z=`-5.8`), WL L1 vs solved LP=`0.251`.
6. **`LP2_S04_MOBIUS_SQ`** (Mobius Sq (LP2 15), `159` runes, `37` words) — Exploit=`8.35`, IoC=`0.03598`, Best Per=`39` (Z=`+2.91`), Doublets=`0` (`0.00%`, Z=`-2.4`), WL L1 vs solved LP=`0.455`.
7. **`LP2_S07_WING_TREE`** (Wing Tree (LP2 27-33), `1647` runes, `382` words) — Exploit=`8.31`, IoC=`0.03431`, Best Per=`148` (Z=`+2.24`), Doublets=`15` (`0.91%`, Z=`-5.6`), WL L1 vs solved LP=`0.206`.
8. **`LP2_S11_DEAD_TREE`** (Dead Tree (LP2 52-55), `750` runes, `167` words) — Exploit=`7.68`, IoC=`0.03413`, Best Per=`131` (Z=`+2.49`), Doublets=`4` (`0.53%`, Z=`-4.4`), WL L1 vs solved LP=`0.263`.
9. **`LP2_S06_MAYFLY`** (Mayfly (LP2 23-26), `1021` runes, `227` words) — Exploit=`6.80`, IoC=`0.03427`, Best Per=`132` (Z=`+2.19`), Doublets=`11` (`1.08%`, Z=`-4.2`), WL L1 vs solved LP=`0.248`.
10. **`LP2_S01_CROSSES`** (Crosses (LP2 00-02), `729` runes, `160` words) — Exploit=`6.71`, IoC=`0.03408`, Best Per=`123` (Z=`+1.87`), Doublets=`4` (`0.55%`, Z=`-4.3`), WL L1 vs solved LP=`0.255`.
11. **`LP2_S10_RSA_RUNES`** (Base60+Runes (LP2 49-51), `158` runes, `38` words) — Exploit=`4.04`, IoC=`0.03402`, Best Per=`43` (Z=`+1.27`), Doublets=`1` (`0.64%`, Z=`-1.9`), WL L1 vs solved LP=`0.437`.

## 4. Notable Individual Page Outliers (All 56 Unsolved Pages)

- **Pages with ZERO doublets (`0`):** `13/55` pages: LP2 `05` (263r), LP2 `07` (208r), LP2 `13` (272r), LP2 `14` (137r), LP2 `15` (159r), LP2 `17` (273r), LP2 `28` (269r), LP2 `31` (269r), LP2 `37` (228r), LP2 `38` (228r), LP2 `40` (231r), LP2 `49` (66r), LP2 `53` (179r).

- **Highest doublet-rate unsolved pages:** LP2 `27` (5/233=2.15%, LP2_S07_WING_TREE), LP2 `24` (5/269=1.86%, LP2_S06_MAYFLY), LP2 `19` (5/270=1.85%, LP2_S05_MOBIUS), LP2 `32` (2/120=1.67%, LP2_S07_WING_TREE), LP2 `44` (4/272=1.47%, LP2_S09_SPIRAL_BR), LP2 `29` (4/276=1.45%, LP2_S07_WING_TREE), LP2 `03` (3/216=1.39%, LP2_S02_SPIRALS), LP2 `55` (1/75=1.33%, LP2_S11_DEAD_TREE).

- **Highest overall IoC unsolved pages:** LP2 `55` (IoC=0.03789, $\chi^2$=35.4, 76r), LP2 `36` (IoC=0.03599, $\chi^2$=38.4, 238r), LP2 `43` (IoC=0.03599, $\chi^2$=39.9, 274r), LP2 `15` (IoC=0.03598, $\chi^2$=34.9, 159r), LP2 `07` (IoC=0.03595, $\chi^2$=36.8, 208r), LP2 `22` (IoC=0.03582, $\chi^2$=33.0, 131r), LP2 `39` (IoC=0.03577, $\chi^2$=36.9, 240r), LP2 `02` (IoC=0.03562, $\chi^2$=34.6, 201r).

- **Highest periodic IoC Z-score pages:** LP2 `52` (p=56, IoC=0.0649, Z=+3.67), LP2 `18` (p=53, IoC=0.0641, Z=+3.66), LP2 `26` (p=34, IoC=0.0560, Z=+3.54), LP2 `02` (p=60, IoC=0.0722, Z=+3.18), LP2 `07` (p=43, IoC=0.0628, Z=+3.10), LP2 `09` (p=60, IoC=0.0600, Z=+3.01), LP2 `27` (p=43, IoC=0.0581, Z=+2.96), LP2 `15` (p=39, IoC=0.0684, Z=+2.91).


## 5. Word-Length Histogram Comparison (Runes per Word, 1..14+)

| Word Len | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 29-Rune Gutenberg EN | 3.1% | 25.0% | 22.8% | 15.4% | 9.1% | 7.9% | 6.3% | 4.0% | 3.3% | 1.7% | 0.9% | 0.4% | 0.1% | 0.0% |
| Solved LP Prose | 3.9% | 24.2% | 23.7% | 17.8% | 7.5% | 8.7% | 6.3% | 3.4% | 2.0% | 1.2% | 0.5% | 0.3% | 0.3% | 0.1% |
| Unsolved LP2 Aggregate | 3.4% | 15.9% | 24.8% | 17.6% | 10.9% | 8.6% | 7.3% | 5.4% | 2.6% | 1.7% | 1.0% | 0.6% | 0.1% | 0.1% |

## 6. Supplemental Phase 1 Diagnostics (Word-Length Shift, Doublet Invariance & Boundary IoCs)

- **Word-Length Shift Anomaly (2-Rune Drop & Mean Length Rise):**
  - Solved LP1 prose (`29`-rune digraph English): Mean WL = `4.007`, Len-2 = `24.2%`, Len-3 = `23.7%` (Gutenberg 29-rune English: Mean WL = `4.147`, Len-2 = `25.0%`, Len-3 = `22.8%`).
  - Unsolved LP2 aggregate (`2,928` words): Mean WL = **`4.425`**, Len-2 = **`15.9%`**, Len-3 = **`24.8%`** (`L1` vs LP1 = `0.1844`).
  - Plain 26-letter English (without digraph contraction such as `TH→ᚦ`, `ING→ᛝ`): Mean WL = **`4.408`**, Len-2 = `19.9%`, Len-3 = `21.5%` (**`L1` vs LP2 = `0.1112`**, far closer than Latin `0.516`, Italian `0.373`, Spanish `0.347`, French `0.344`, German `0.222`, or digraph LP1 `0.184`).
  - **Modeling consequence:** Phase 2 builds and scores against **both** canonical 29-rune Cicada digraph English (`lp29_cicada`) **and** non-digraph/mixed 29-rune English (`lp29_nodigraph`) so a change in digraph contraction convention cannot blind our scorer.
- **Doublet Position Invariance:** Across all 86 doublets (`0.664%`, `Z = -17.37`), modulo tests `i mod m` (`m = 2..29`) are flat globally, page-locally, and section-locally (`m=2` counts `49/37`, `z=+0.48`), ruling out simple fixed-phase Playfair or periodic doublet suppression. First-difference distribution `d = (C[i]-C[i-1]) mod 29` has `d=0: 86` and `d=1..28` uniform (`mean 459.6, range 404..510`).
- **Boundary Uniformity:** 1-rune words (`n=99`) span all 29 runes uniformly ($\chi^2 = 18.46$); word-start IoC = `0.03443`, line-start IoC = `0.03759`, clause-start IoC = `0.03720`, page-start IoC = `0.03502`. This rules out fixed-key reset per word, though key-reset per clause/line/page with varying seeds or rolling state remains testable.
