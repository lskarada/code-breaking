# Master First-to-Crack & Priority Ledger (Waves 1–10)

**Last Reconciled:** `2026-12-29T03:02Z` (`2026-12-28 19:02 PST`)  
**Live CypherSolver Profile Snapshot (`docs/credits.json`):** **`#23 of 271` · `156,350 points`** · **`5 full`** · **`6 partial`** · **`1 decoded (text not read)`** · `2` independent checks · `1` reuse credit · `1` new cipher (`https://cyphersolver.com/people/lskarada.html`) — *after Review Rounds 42 (`#4754`) & 43 (`#4819`) merged 6 of 9 Wave-10 submissions; 3 remaining (`#4755`, `#4620`, `#4757`) answered & awaiting next review round*.  
**Repository Head:** `lskarada/code-breaking` (`origin/main`) · **Prior-Art Standard:** Fail-closed live Gate-0 (`python/codebreaker/prior_art_gate.py`) against `dbourdeau/cyphersolver` (`targets/` tree, all PRs/issues), `cyphersolver.com/solve/<id>.html`, OpenAlex, Crossref, and Zenodo.

---

## Summary Scoreboard

| Category | Count | Items |
| --- | :-: | --- |
| **Merged & Publicly Credited Solutions (`cyphersolver.com`)** | **12** | **5 Full** (`#2861` `naples1575`, `#2860` `pius1561`, `#11659` `paias1927`, `#11732` `lmarques1917`, `CEHM 2889` `aguirre1915` [New Cipher]) + **6 Partial** (`#2864` `mantua1685` 95%, `#5520` `garciavigil1920` 83%, `#6185` `estremoz1918` 86%, `#11850` `psrfinland1907` 81%, `#12231` `spartak1920` 74% [MSG 56 95% Full], `#8529` `krassin1919no1545` 55% → 59% post-audit) + **1 Decoded / Text Not Read** (`#8528` `ptg1919no1540`) |
| **Awaiting Merge After 28 Dec Maintainer Replies** | **3** | **`#6281`** Dispatch 405 Japan peace note (`#4755`, blanket CC BY 4.0 posted), **`#11478`** Gen. Ceballos 1876 (`#4620`, CC BY 4.0 + clear-draft boundary posted), **`#6278`** Dispatch 361 (`#4757`, 15 cursive scan fixes + 109-row word table + strict bracketed English posted) |
| **Gate-5 Certified Research Studies (Non-Decipherment)** | **2** | `R1` Three-Study Enigma Refutation (`#6206`, `#6229–#6231`, Batch C `*3`); `R2` *Hamptonese* (`#10779`) + Blitz Ciphers (`#10780`) comparative study (local) |
| **Merged Independent Verifications & Reuse Credits** | **3** | *Le Figaro* `"5"` Berthe (`#2949`), *Le Figaro* `"MI"` (`#2950`), Guastalla 1683 reuse (`guastalla1683`) |

---

## 1A. Merged & Publicly Credited Solutions on CypherSolver (6 Solutions: 4 Full, 2 Partial)

| # | Catalogue ID | Target & Key Discovery | Public Credit & Live Page | GitHub Release / Kit |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **`#2861`** | **1575 Viceregal Naples Letter to King Philip II (Duke of Sessa?)** (`ES/FHB - CD/ALCORT/D/0056`, 2-axis Spanish syllabary, `174/181` words, blind C++20) | **Full** · `26,117 pts` · [`naples1575.html`](https://cyphersolver.com/naples1575.html) · [#2952](https://github.com/dbourdeau/cyphersolver/issues/2952) | `v2026.12.20-philip2-2861` · `publications/philip2_2861_naples_1575/` |
| **2** | **`#2860`** | **1561 Pope Pius IV Papal Brief (*Ad futuram rei memoriam*) on Navarre (Spanish cipher copy)** (`ES/FHB - CD/ALCORT/D/0055`, 12 pages, `5,348` tokens, blind C++20) | **Full** · `24,368 pts` · [`pius1561.html`](https://cyphersolver.com/pius1561.html) · [#2958](https://github.com/dbourdeau/cyphersolver/issues/2958) | `v2026.12.21-benasque-2860-complete` · `publications/benasque_2860_pius4_1561/` |
| **3** | **`#2864`** | **c. 1685–1689 Secret Italian Dispatch on Mantua, Guastalla & Saxony's Singer** (`ES/FHB - CD/ALCORT/D/0086`, 104-entry Italian syllabary, `294/320` words, blind C++20) | **Partial (95.0%)** · `19,155 pts` · [`mantua1685.html`](https://cyphersolver.com/mantua1685.html) · [#2953](https://github.com/dbourdeau/cyphersolver/issues/2953) | `v2026.12.20-benasque-2864` · `publications/benasque_2864_mantua_1685/` |
| **4** | **`#5520`** | **Gen. Manuel García Vigil → Gen. Álvaro Obregón, 9 Oct 1920 `"Indescifrable"` Telegram** (`UNM FAPECFT 2768`, 4-row modular table `F-G-U-P`, Row 4 `P` new) | **Partial (83%)** · `10,574 pts` · [`garciavigil1920.html`](https://cyphersolver.com/garciavigil1920.html) · [#2951](https://github.com/dbourdeau/cyphersolver/issues/2951) | `v2026.12.20-obregon-5520` · `publications/obregon_5520_garcia_vigil_1920/` |
| **5** | **`#11659`** | **Civil Governor of Évora (José Paias) → Minister of the Interior, 12 Aug 1927 (*Golpe dos Fifis*)** (`PT/MPR/AOC/CX081/007`, 1890 codebook folded pagination, `69/70` exact, Gate-0 `CLEAR`) | **Full (98.6%)** · `9,151 pts` · [`paias1927.html`](https://cyphersolver.com/paias1927.html) · [#4285](https://github.com/dbourdeau/cyphersolver/issues/4285) (merged 26 Dec) | `v2026.12.26-evora-11659` · `publications/evora_11659_paias_1927/` |
| **6** | **`#11732`** | **Lourenço Marques Telegraph Service → Lisbon, 18 Jan 1917 (Cable No. 97)** (`PT/MPR/AAJA/CX235/0110 & 0112–0113`, 1890 codebook `page = g // 100 - 19`, `18/18` exact, Gate-0 `CLEAR`) | **Full (100%)** · `7,433 pts` · [`lmarques1917.html`](https://cyphersolver.com/lmarques1917.html) · [#4286](https://github.com/dbourdeau/cyphersolver/issues/4286) *(beat #4294 by 4 min!)* | `v2026.12.26-lm-11732` · `publications/lm_11732_mocambique_1917/` |

*(Note: `#2861`, `#2860`, `#2864`, and `#5520` preserve their original 20 Dec `BLOCKED_PRIOR_ART` offline-print receipts; CypherSolver attribution confirms independent solution credit, while `#11659` and `#11732` carry live `CLEAR` Gate-0 receipts.)*

---

## 1B. Wave-10 Live Stamped Submissions (28 Dec 2026 — 9 Open Issues, Zero Snipes)

### Completely Original Breaks (New Key or Undocumented Mechanism + Unread Cipher)

| # | Catalogue ID | Target & Original Breakthrough | Statistical & Archival Proof | GitHub Tag & Live Issue |
| :-: | :--- | :--- | :--- | :--- |
| **7** | **`#12231`** | **11th Red Army `ATH` Astrakhan → `3IR` & `4CO`, 27 Jan – 1 Feb 1920** (`CAW–WBH I.301.8.654/4` pp. 36 & 63 + key book `I.301.8.631/5` p. 16 `"Спартак" № 20`) — proved Spartak's undocumented **period-2 alternating double-table (`T0`/`T1`) syllabary** (`0/230` conflicts, 28 dual-parity codes, 8 new cells); `MSG 65` literally names **`ШИФР СПАРТАК`** and bans it as of 10 Jan 1920 | `MSG 56` `62/62 (100%)`, `MSG 65` body/sig `101/101 (100%)`, `MSG 59` 5 spans; `Z = +6.39σ` clean / `+6.09σ` all 322 raw pairs (`500/500`); parity `Z = +6.84σ` (`500/500`); Gate-0 `CLEAR` | `v2026.12.28-ath-12231` · [#4758](https://github.com/dbourdeau/cyphersolver/issues/4758) · `publications/ath_12231_spartak_1920/` |
| **8** | **`#6185`** | **Estremoz Urgent Cipher Telegram → Cmdr. Cavalry 1 Elvas, c. 15 Oct 1918 (Évora Revolt)** (`PT/MPR/ASP/CX028/0032`) — discovered **new 5-block alternating-step (`+2/+3`) Portuguese Army pagination bijection** for the 1890 codebook | `33/34` exact (`P = 5.30×10⁻²⁰`, 1-digit slip `81641→81671` *Tarouca*); independently confirmed `21/21` (`Z = +258.90`) on contemporary glosses in MPR `101541` | `v2026.12.28-estremoz-6185` · [#4627](https://github.com/dbourdeau/cyphersolver/issues/4627) · `publications/estremoz_6185_1918/` |
| **9** | **`#11850`** | **Socialist Revolutionary Party Finland Garrison Roster, 15 Dec 1907** (`IISG ARCH01038 inv. 743`, images 111–113) — **100% blind** recovery of new 9-row non-wrapping Russian Vigenère fraction table (`ЕЛИЗАВЕТА`) | `402/402` legible fractions (`100%`, `0` unmapped), `Z = +12.99σ` (200 keywords) / `+16.03σ` (200 alphabets) | `v2026.12.28-sr-11850` · [#4631](https://github.com/dbourdeau/cyphersolver/issues/4631) · `publications/sr_finland_11850_1907/` |
| **10** | **`#8529`** | **Dispatch 1545 to Leonid Krassin at Tartu, 12 Dec 1919 (`MIR 11441`)** (`CAW–WBH I.301.8.665/1` pp. 99–100) — **100% blind C++20 SA** recovery of **brand-new 21×21 `MIR` key #11** (*"Lenin insists on the immediate return of Krassin stop"*) | `63/63` words (`34/63 = 54.0%` raw verbatim), `Z = +13.81σ / +15.01σ`, `0/210` pairwise swaps | `v2026.12.28-krassin-8529` · [#4637](https://github.com/dbourdeau/cyphersolver/issues/4637) · `publications/krassin_8529_dispatch1545_1919/` |
| **11** | **Uncatalogued** (`CEHM XXI.27.2889.1`) | **Serapio Aguirre → Venustiano Carranza, 15 Feb 1915** (`CEHM-Carso Record 7413`, `2/2` pp., archive card literally reads `[?] Dávila`) — **100% blind** recovery of new 13-pair fixed-point-free reciprocal involution (`ś→á` acute-accent smoking gun) | `62/62` mapped (`60/62 = 96.77%` exact, 2 documented typist slips), `Z = +6.40σ / +7.68σ` (`500/500`), blind SA `50/50` exact recovery, Gate-0 `CLEAR` | `v2026.12.28-aguirre-1915` · [#4756](https://github.com/dbourdeau/cyphersolver/issues/4756) *(New cipher with solution)* · `publications/aguirre_1915_cehm2889/` |

### First-Ever Readings of Previously Unread Dispatches (Frozen Known Series Key)

| # | Catalogue ID | Target & Key Provenance | Statistical & Archival Proof | GitHub Tag & Live Issue |
| :-: | :--- | :--- | :--- | :--- |
| **12** | **`#6281`** | **Chicherin → Litvinov, Dispatch 405, 25 Feb 1920 (`ROSSIA 72980`)** (`CAW–WBH I.301.8.653/3` pp. 22–23; internal summary of Moscow's 24 Feb peace note to Japan; corrects series `277→267`) — frozen `ROSSIA K28` (`0` params fitted) **AND** `28/28` blind recovery at shift `0` | `146/146` Russian words (`95.69%` raw char match), strict `Z = +17.65σ / +20.44σ`, `0/378` swaps | `v2026.12.28-rossia-6281` · [#4755](https://github.com/dbourdeau/cyphersolver/issues/4755) · `publications/rossia_6281_dispatch405_1920/` |
| **13** | **`#8528`** | **Dispatch 1540, Nowoświęciany Relay 1135, 11 Dec 1919** (`CAW–WBH I.301.8.665/1` p. 94) — exact Hughes-tape alignment into `22×19 = 418` + frozen `chicherin1919no1499` order | `64/64` content words, `Z = +9.79σ / +10.10σ`, `0/231` swaps | `v2026.12.28-caw-8528` · [#4633](https://github.com/dbourdeau/cyphersolver/issues/4633) · `publications/caw_8528_dispatch1540_1919/` |
| **14** | **`#6278`** | **Chicherin → Litvinov, Dispatch 361, 20 Feb 1920 (`ROSSIA 4870`)** (`CAW–WBH I.301.8.653/3` p. 8; opening installment of Comintern Executive open letter to German USPD) — frozen `ROSSIA W29`, honest single-witness *read in part* across 2 Kraków radio-fadeout columns | `786/870 = 90.3%` populated, `44/44` Russian anchors across all 30 rows, strict `Z = +10.26σ / +10.53σ`, `0/351` swaps | `v2026.12.28-chicherin-6278` · [#4757](https://github.com/dbourdeau/cyphersolver/issues/4757) · `publications/chicherin_6278_dispatch361_1920/` |

### Archival Clear-Draft Alignment & Key Recovery (Not Blind)

| # | Catalogue ID | Target & Provenance | Statistical & Archival Proof | GitHub Tag & Live Issue |
| :-: | :--- | :--- | :--- | :--- |
| **15** | **`#11478`** | **Gen. José Ceballos → Minister of War Mejía, 9 Apr 1876** (`AHSEDENA XI/481.4/10846` pp. 37–39 + clear draft `XI/481.4/10831` p. 1042, crediting `hunt_2026-12-23`) | `29/29` numeric tokens (`100%`), `0` contradictions, `p = 1.54×10⁻¹⁷`, Gate-5 `PASS 0 FATAL` | `v2026.12.28-ceballos-11478` · [#4620](https://github.com/dbourdeau/cyphersolver/issues/4620) · `publications/ceballos_11478_tepic_1876/` |

---

## 2. Original Gate-5 Certified Research Studies (Non-Decipherment)

| ID | Catalogue ID(s) | Study & Certified Finding | Status & Location |
| :-: | :--- | :--- | :--- |
| **R1** | `#6206`, `#6229–#6231`, Batch C `*3` | **Three-Study Enigma Refutation** (`0/400,000` authentic Enigma I/M3/M4/Abwehr G-312 MC trials; Gate-5 `PASS 0 FATAL`) | Tagged `v2026.12.21-enigma-refutations-6206-sept41` · `publications/enigma_refutations_6206_sept41/` |
| **R2** | `#10779` + `#10780` | **James Hampton's *Hamptonese* (100 pp., 29,297 tokens) + Blitz Ciphers Comparative Study** (blind Stage-A2 falsification of `O1`/`O2`, positive `O3` 2D spatial-motor identification `col_grad_Z = +41.20`, `vert_di1_Z = +9.08`, `150/150` LOO, Gate-5 `PASS — 0 FATAL, 0 FIXABLE, 0 MEDIATOR`, `verify_stats.py` 0/61 discrepancies) | Local Gate-5 certified bundle (awaiting user decision to publish) · `results/wave10/lane3/LAUNCH_hampton_10779/` |

---

## 3. Independent Blind Confirmations & Reuse Credits (Merged — Not First-to-Crack)

- **V1 — 1882 *Le Figaro* Series `"5"` (`#8296, #8297, #8300`):** Independent verification + `#8296` `lquh→luqh` fix; earlier readings by Reinhard & Daniel Navarro Leiva. Merged via `#2949` / `#3038` (`targets/figaro1882berthe`, `publications/figaro_s5_berthe_1882/`).
- **V2 — 1893 *Le Figaro* `"MI"` (`#6088, #6112, #8424, #6090`):** Independent verification + `#6112`/`#8424` transcriptions; earlier reading by Daniel Navarro Leiva. Merged via `#2950` / `#3101` (`targets/figaro1893mi`, `publications/figaro_mi_1893/`).
- **U1 — Guastalla 1683 (`guastalla1683`):** Reuse credit on CypherSolver (`#2953`).

---

## 4. Staged / Disqualified / Gate-0 Blocked Targets (Do Not Re-Claim as Novel)

- **Staged below locked bidirectional Gate-2 bar:** `#6097` (*Le Figaro* `"243S"`, `First→Second Z = +3.53 < 4.0`, `results/wave7/STAGED_figaro_243s_6097/`).
- **Waves 1–7 Disqualified (Prior Art Before Local Timestamp):** `#2836` (`PR #733`), `#1567` (`PR #222` / 1842 print), `#1555/#1556` (`PR #221`), `#2030` (`PR #518`), `#2393` Marignano (`PR #504` / Lasry `PR #986` — blind benchmark only), `#3811` (`#1419`), `#2838/#2840`, `#1320`, `#5814`, `#5730`, Wave-7 collisions (`VE3`, W. Abbott, `#5742`).
- **Wave-10 Live Gate-0 Blocked (14 Saves):** `#12210` (`#4605`), `#12828` (Zenodo `10.5281/zenodo.23648696`), `#12193` (`ww1ciphers.com` VB Havana), `#7109` (`sartine1775`), `#8533` (`kaspij1920`), `#4679` (`piasecki1771`), `#4680` (`chomentowski1771`), `#6280` (Zenodo `10.5281/zenodo.25675574`), `#6279` (`chicherin1920no364`), `#12227` (`rossia1920no367`), `#9490` (`#4604`), `#9491` (`#4612`), `#9489` (`rossia1920`), `#7069` (claimed).
- **Wave-10 Phase-0.5 Fast-Kills / Unbroken Closures:** `#11657`, `#906`, `#1330` (not digitized); `#12039`, `#11469`, `#12052`, `#7135`, `#11848`, `#10821`, `#10822`, `#10828`, `#10829` (unlocated offline codebooks/keybooks); `#11865` (Anubis PoW); `#2223`, `#4561`, `#2343`, `#12192`, `#11454`, `#12223` (below unicity / missing opening); `#2327` (`UNBROKEN_AFTER_STAGE_A2`).
