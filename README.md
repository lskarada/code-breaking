# CodeBreaker · Historical correspondence

**Lance Skarada** · [Credit dashboard](https://lskarada.github.io/code-breaking/credits.html) · [Publication index](publications/README.md) · [CypherSolver profile](https://cyphersolver.com/people/lskarada.html)

<!-- credit-record:start -->

**#23 of 271** on CypherSolver · **156,350 points** · Snapshot 2026-12-28 UTC

**5 full** · **6 partial** · 1 decoded (text not read) · 2 independent checks · 1 reuse credit

| Historical record | Credit |
| --- | --- |
| [Serapio Aguirre, Piedras Negras, to Venustiano Carranza, typed letter with three cipher passages, 15 February 1915](https://cyphersolver.com/people/lskarada.html) | Full |
| [Lourenço Marques telegraph service to Lisbon, 18 January 1917](https://cyphersolver.com/lmarques1917.html) | Full |
| [The duke of Sessa (?) to Philip II, Naples, 14 April 1575](https://cyphersolver.com/naples1575.html) | Full |
| [Civil governor of Évora to the Minister of the Interior, 12 August 1927](https://cyphersolver.com/paias1927.html) | Full |
| [Brief of Pius IV on Navarre, 17 July 1561, in a Spanish cipher copy](https://cyphersolver.com/pius1561.html) | Full |
| [Estremoz to Cavalry 1 at Elvas, about October 1918](https://cyphersolver.com/estremoz1918.html) | Partial |
| [Manuel García Vigil to Álvaro Obregón, 9 October 1920](https://cyphersolver.com/garciavigil1920.html) | Partial |
| [Moscow (PTG) to Krassin at Yourieff (Tartu), dispatch 1545, 12 December 1919, in Russian&#58; the Narova crossing and Krassin&#39;s recall (catalogue 8529)](https://cyphersolver.com/people/lskarada.html) | Partial |
| [A letter on Mantua and Guastalla, about 1685](https://cyphersolver.com/mantua1685.html) | Partial |
| [Party contacts in the garrisons of Finland, 1907](https://cyphersolver.com/psrfinland1907.html) | Partial |
| [The Spartak radiograms, January 1920](https://cyphersolver.com/spartak1920.html) | Partial |
| [Moscow (PTG) to OXE, dispatch 1540, 11 December 1919, in Russian&#58; Red Army operational news (catalogue 8528)](https://cyphersolver.com/people/lskarada.html) | Text not read |

<!-- credit-record:end -->

[![Daily credit check](https://github.com/lskarada/code-breaking/actions/workflows/credits.yml/badge.svg)](https://github.com/lskarada/code-breaking/actions/workflows/credits.yml)

The dashboard tracks public attribution. The [publication index](publications/README.md) distinguishes the archive editions, independent checks and research study. A credited reading does not establish historical priority.

## CodeBreaker v2 · Recorded benchmarks

The following figures describe earlier runs. The daily credit check only verifies the public record.

Zero-dependency **C++20 parallel-tempering cryptanalysis engine** (**42.15M evals/s** on Apple Silicon, `max_err = 6.8e-13`, ASan/UBSan clean, **26/26 stress suite passing with 0% false positives**) + stdlib-only **Python anti-hallucination verification harness** for historical ciphers (Renaissance homophonic, CV-syllabaries, nomenclators with nulls/codewords, Vigenère/Beaufort/Della Porta/Autokey polyalphabetic, columnar transposition, Playfair, WWII *Doppelkasten*, compound super-encipherments, and 29-rune *Gematria Primus*).

---

## Showcase 1: Independent 100% Blind Replication of a 1515 Medici War Cipher (`#2393`)

![Blind C++20 Replication of 1515 Medici Marignano-Eve Dispatch](docs/assets/hero_marignano1515.png)

* **Interactive Side-by-Side Manuscript Viewer (Live):** [lskarada.github.io/code-breaking](https://lskarada.github.io/code-breaking/) *(source: [docs/index.html](docs/index.html))*
* **Full Diplomatic Edition & Audit Report:** [results/marignano1515_report.md](results/marignano1515_report.md)
* **Document:** `Archivio di Stato di Firenze, Mediceo avanti il Principato, filza CXXXVII, doc. 666 (cc. 674r–674 bis v)` (Catalogue `#2393`) — Francesco Pandolfini (Vercelli, **6 & 8 September 1515**, five days before the Battle of Marignano) → *Otto di Pratica*, copied directly for **Lorenzo de' Medici, Duke of Urbino** and routed via courier *"il Diavolaccio"*.
* **Prior-Art Record & Independent Blind Benchmark:** `#2393` was previously decrypted on [`dbourdeau/cyphersolver`](https://github.com/dbourdeau/cyphersolver/tree/main/targets/pandolfini1515) in November 2026 — first key-assisted by **WAINUT (`PR #504`, 13 Nov 2026)** using **Brice Dudout's** `pandolfini1514` key v6 (from `ASF MAP LXXII` `#2389`), and then independently ciphertext-only by **George Lasry (`PR #986`, 25/30 Nov 2026**, [`cyphersolver.com/solve/2393.html`](https://cyphersolver.com/solve/2393.html)). *(This Florentine embassy cipher family also appears in Gabbrielli's 19th-century key no. 120, `DECODE R5807` / `acciaiuoli1513`.)* Because `targets/pandolfini1515/` was integrated without a generated site page, `#2393` still appeared as `open` in `catalogue.json`; **we transcribed and solved all 49 cipher lines (`1,949` raw glyphs → `2,975` CV tokens) 100% blind from the ASF scans alone** — zero keys, zero pins, zero cribs, zero prior-solution lookup — and caught the live repository collision prior to any external submission. Comparing directly against George Lasry's gold-standard CTTS solution provides an exact, leak-free ground-truth benchmark for CodeBreaker v2:

| Solution / Benchmark on `#2393` | External Key Used? | Unmodified Exact Key Output | Notes |
|---|:---:|---:|---|
| WAINUT ([PR #504](https://github.com/dbourdeau/cyphersolver/pull/504), 13 Nov 2026) | Yes (Dudout key v6) | `592 / 771` (`76.8%`) | `94.6%` with 137 marked repairs; `read in part` |
| **CodeBreaker v2 (ours, blind C++20)** | **No (100% blind)** | **`711 / 769` (`92.46%`)** | **`728 / 769` (`94.67%`) incl. 17 1-char slips (`word_audit.py`)** |
| George Lasry ([PR #986](https://github.com/dbourdeau/cyphersolver/pull/986), 25/30 Nov 2026) | No (blind CTTS) | `770 / 785` (`98.1%`) | Human-verified CTTS workflow (`+5.6%` above our automated pass) |

* **What CodeBreaker v2 Recovered Blind:** All 5 reverse-order vowel superscripts (`^5=A, ^4=E, ^3=I, ^2=O, ^1=U`), all 15 CV consonant bases (including 2-char `S=QU` and flat-base `Z=B` vs sweeping `2=C`), bare vowels (`3=A, φ=E, w=I, 2=O, p=U`), pre-`R` prefixes (`Ω=T, L=P, f=F, Z=B`), Latinate `0=C` (`-CT-`), universal double-consonant geminator (`#`), logogram `D=CHE`, and five dotted numeric nomenclators (`.2.` Pope Leo X, `.4.` Francis I, `.15.` Venetians, `.20.` Swiss, `.22.` mercenaries `[?]`).

### Strict `1.00×` Matched-Budget Statistical Audit (`results/marignano1515_summary.json`)

Every null replicate executes the **exact same MCMC budget** as the real solve (`16 × 4 × 150k = 9.60M` steps for homophonic & language controls; `16 × 4 × 80k = 5.12M` steps for syllabary) and shuffles **whole atomic `BASE^SUP` glyphs** *before* CV expansion:

| Verification Gate (Zero Pins, Zero Keys, Strict `1.00×` Parity) | Real `spc` | Baseline (`50` nulls / perms) | Z-Score | Empirical *p* | LL Gain | IT Word Cov | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| **Full 4-Folio Blind `homophonic` (`50` item-level nulls)** | `-2.2466` | `-2.7038` (max `-2.6762`) | **44.87** | **0.0196** (`1/51`) | **+1,896 b** | **65.1%** | **CONFIRMED_CRACK** |
| **Full 4-Folio Blind `syllabary` (`50` item-level nulls)** | **`-2.1806`** | `-2.5963` (max `-2.5759`) | **46.44** | **0.0196** (`1/51`) | **+1,981 b** | **62.3%** | **CONFIRMED_CRACK** |
| **Zero-Refit LOO: 6 Sept (`F1+F2`) → 8 Sept (`F3+F4`)** | `-2.2982` / `-2.1447` | `-3.8831` / `-3.6675` (50 perms) | **5.81 / 6.22** | **0.0196** | **+2,092 / +2,302 b** | 59.7% / 59.9% | **CONFIRMED** |
| **Zero-Refit LOO: 8 Sept (`F3+F4`) → 6 Sept (`F1+F2`)** | `-2.2977` / `-2.1769` | `-3.7902` / `-3.3181` (50 perms) | **8.07 / 5.58** | **0.0196** | **+4,270 / +3,383 b** | 61.0% / 59.2% | **CONFIRMED** |
| **Zero-Refit LOO: `F1` → `F2` / `F3` / `F4` individually** | `-2.20` to `-2.35` | 50 partition-preserving perms | **4.96 – 6.41** | **0.0196** (6/6) | **+852 to +1,848 b** | 56.1% – 62.1% | **6/6 CONFIRMED** |
| **4-Language Blind Control (`it_uv` vs `fr`, `la_uv`, `en`)** | **`-2.2466`** vs `-2.44/-2.52/-2.78` | 15 item-level nulls each (`1.00×`) | **67.42** vs `16.2/15.0/14.4` | **0.0625** (`1/16`) | **+1,894 b** (`>+1,061 b` margin) | **65.1%** | **IT DOMINANT** |

*Primary scans courtesy of the Italian Ministry of Culture (`MiC — Archivio di Stato di Firenze`, non-commercial scholarly reproduction): [ASF MAP filza 137, doc. 666](https://archiviodistatofirenze.cultura.gov.it/map/ricerca/ricerca-su-filza/?f=137&d=666&c=) ([c. 674r](https://archiviodistatofirenze.cultura.gov.it/map/riproduzione/?id=133979) · [c. 674v](https://archiviodistatofirenze.cultura.gov.it/map/riproduzione/?id=133980) · [c. 674 bis r](https://archiviodistatofirenze.cultura.gov.it/map/riproduzione/?id=133981) · [c. 674 bis v](https://archiviodistatofirenze.cultura.gov.it/map/riproduzione/?id=133982)).*

---

## Showcase 2: 51.78-Billion-Evaluation Cicada 3301 *Liber Primus* Exhaustion Study (`engine/lp/`)

* **Full Report & Logs:** [results/liber_primus/FINAL_REPORT.md](results/liber_primus/FINAL_REPORT.md) · [forensic_profile.md](results/liber_primus/forensic_profile.md) · [already_tried_audit.md](results/liber_primus/already_tried_audit.md) · [experiment_log.md](results/liber_primus/experiment_log.md)
* **Native C++20 29-Rune Engine:** [`engine/lp/`](engine/lp/) (`make lp` → `build/codebreaker_lp`, `build/codebreaker_lp_s5`)
* **Verdict: Clean Exhaustion (`0 / 56` unsolved LP2 pages cracked; `0` false positives across `51,780,831,893` evaluations in `~33 minutes` on Apple Silicon).**

| Phase / Stream | Coverage & Hypothesis Space | Evals (Real / Total incl. Nulls) | Result |
|---|---|---:|---|
| **Phase 0: Blind LP1 Sanity Gate** | Exact Viterbi DP plaintext-side `F`-interrupt (`P00`, `P01–02 DIVINITY`, `P03` magic square, `P04–07 Atbash+3`, `P12–13 FIRFUMFERENFE`, `P71 φ(p)=p-1`) + synthetic Hill/Drift/IoC tests | 100% blind pass | **PASS** (Release + ASan/UBSan) |
| **Phase 1: LP2 Forensic Profile** | All 56 unsolved LP2 pages (`12,956` runes, `2,928` words, 11 sections) | — | Confirmed **~5.2× adjacent doublet deficit** (`86/12,955 = 0.664%`, **`Z = -17.37`, $p < 10^{-60}$**) + word-length shift (`Mean WL = 4.425` vs solved LP1 `4.007`) |
| **Stream 1: Running-Key Corpora** | 58 thematic & solved-LP streams (`22.96M` runes across 24 public-domain classics + LP PT/CT/primes) × Cicada-29 & No-Digraph-29 models × Sub/Add/Beaufort × fwd/rev × exact PT-DP `F`-skip | `26.22B` / `43.70B` | **Ruled out** (`wh <= 0.09`) |
| **Stream 2: 2-Layer Compound** | `15,065` keywords, exhaustive `707,281` degree-2 LFSRs/Fibonacci/Lucas, 7 prime/totient streams, autokeys, rail-fence, columnar, word transpositions, all 29 PT-DP interrupts | `109.1M` / `1.20B` | **Ruled out** (`wh <= 0.08`) |
| **Stream 3: Joint PT-MCMC** | Polyalphabetic `P = 2..60` + all 29 interrupt runes + clause/line/page resets in both 29-rune models | `631.6M` / `3.79B` | **Ruled out** (`wh <= 0.16`) |
| **Stream 4: Contrarian Sweeps** | Exhaustive `682,080` invertible 2×2 Hill matrices mod 29, `24,389` quadratic Trithemius, `707,281` Markov autokeys, 4,000 Playfair-29 grids, Base-28 diff streams, SHA-512 & prime weights | `62.0M` / `682.4M` | **Ruled out** (`wh <= 0.08`) |
| **Stream 5 + Phase-3 Audits** | Language-agnostic **IoC Universal Layer-Peel** (rules out `Monoalphabetic(P)+K`, `ANY Transposition(P)+K`, `ANY Non-English(P)+K`), Unconstrained Drift-DP, high-period `P=110..150`, Base-60, and `n_nulls = 50` + zero-refit cross-half audits | `420.9M` / `2.41B` | **All 4 sub-threshold flags cleanly rejected** |

---

## Showcase 3: Anti-Hallucination Methodology & Honest Error Log (`results/ADVERSARIAL_AUDIT.md`)

Classical cryptanalysis benchmarks are notoriously vulnerable to subtle statistical and prior-art traps. We document our own caught failures transparently in [results/ADVERSARIAL_AUDIT.md](results/ADVERSARIAL_AUDIT.md):
1. **Why wrong-language 4-gram models still hit `Z = 14.4–16.2` on shuffled nulls:** Atomic glyph shuffling destroys real syllable-to-syllable mutual information, so even French, Latin, and English beat shuffled nulls by `+627–833 bits` while producing gibberish — requiring strict `1.00×` compute parity, multi-language margin checks (`+1,061` to `+1,267` bits), and zero-refit cross-folio transfer.
2. **Caught data-leakage bug (`#2030` Jähring 1792):** Our first Della Porta sweep inflated coverage by scoring against a dictionary that overlapped the plaintext; re-auditing blind with `n_nulls = 30` exposed and fixed the harness.
3. **Caught prior-art traps & fail-closed live Gate 0 (`python/codebreaker/prior_art_gate.py`):** Archived offline prints (Boyd 1907, Bernhart 1956, Doglio 1967, Kustod förlag) and unpaged repository integrations (`dbourdeau/cyphersolver` `targets/pandolfini1515/`) proved that cached `"open"` catalogue flags cannot be trusted. `prior_art_gate.py` now enforces a fail-closed live check across the full Git Trees API (`1,508+` folders, immune to GitHub's 1,000-entry `/contents/` truncation), all PRs/issues (`state: all`), live `cyphersolver.com/solve/<id>.html`, and offline-print metadata before any target can be claimed as novel.

---

## Architecture

* **Native C++20 Core Engine (`engine/`)** — Zero third-party dependencies, compiled with `-O3 -mcpu=native -flto -pthread`:
  * **Arbitrary Token Engine (`uint16_t`)** — Handles `DECODE`-style numeric nomenclators, visual glyph streams, CV-superscript decompositions, and explicit lacuna/gap sentinels (`-1`) without cross-gap n-gram hallucination.
  * **L2-Cache-Resident Interpolated 4-Gram Models (`.ngm`)** — Precomputed conditional log-probabilities $\log P(c_4 \mid c_1 c_2 c_3)$ with adaptive Witten-Bell backoff, plus `--fold-uv` for 15th/16th-century Italian/Latin (`it_uv_26.ngm`, `la_uv_26.ngm`).
  * **Exact Incremental Delta Scoring + Unigram Jeffreys Regularizer** — Timestamp-deduplicated $O(\text{occ})$ delta scoring + $O(A)$ lookup-table Jeffreys divergence regularizer (`max_err = 6.8e-13` across 100k random moves).
  * **Multi-Family Solvers** — `mono`, `homophonic` (with regularized `NULL` absorption + soft OCR repair moves), **`syllabary`** (variable-length 1–3 char syllables with MDL expansion calibration + frequency-biased top-16 swaps + 120-pair greedy polish), `polyalpha` (Vigenère, Beaufort, Variant Beaufort, **reciprocal Della Porta**, Autokey, and gap-reset phase handling), `transposition`, `double_transposition`, `playfair`, `doppelkasten`, and `compound`.
  * **29-Rune *Gematria Primus* Solver (`engine/lp/`)** — Dedicated C++20 multi-stream engine (`codebreaker_lp.cpp`, `stream5_anomaly.cpp`) with exact Viterbi DP plaintext-side interrupts, 64-bit FNV word-hash scoring, and language-agnostic IoC layer-peel detection.
* **Autonomous Python Outer Loop (`python/codebreaker/`)** — Stdlib-only Python 3: Profiler & Router (`profiler.py`), Rosetta-Stone EM Syllabary Aligner (`syllabary.py`), Superscript & Parity Tokenizers (`tokenizer.py`), 6-Language Anti-Hallucination Verifier (`verifier.py`), and Pre-Flight Auditor (`campaign.py`).

---

## Quickstart & Reproduction

Run `uv run --offline --no-cache python -B tests/test_marignano_attribution.py` to check the Marignano edition’s credits, archive links, and four local scans offline.

```bash
# 1. Build C++20 core release engine + ASan/UBSan binary + Liber Primus 29-rune engine + starter models
make all
make lp

# 2. Run 100k-move delta-parity self-tests + full 26/26 stress suite + throughput benchmark
make selftest
python3 tests/test_stress.py
make bench

# 3. Fetch public-domain Gutenberg corpora & build U=V 16th-c. Italian/Latin 4-gram models
PYTHONPATH=python python3 -m codebreaker.fetch_corpora
PYTHONPATH=python python3 python/cli.py build-model \
  --corpus models/corpora/gutenberg/it.txt --lang it --alpha 26 --fold-uv --out models/it_uv_26.ngm
PYTHONPATH=python python3 python/cli.py build-model \
  --corpus models/corpora/gutenberg/la.txt --lang la --alpha 26 --fold-uv --out models/la_uv_26.ngm

# 4. Reproduce the strict 1.00x matched-budget 50-null + 10/10 LOO + 4-language audit on #2393
python3 repro/marignano1515/audit_2393_final.py

# 5. Verify exact deterministic key replay & word-read percentage (711/769 = 92.46% exact; 728/769 = 94.67% readable)
python3 repro/marignano1515/word_audit.py
```

---

## Verified Benchmarks & Stress Suite (`tests/test_stress.py` — 26/26 Passed)

* **Throughput (`make bench`, Apple Silicon `arm64`, 18 threads):** **42.15 M evals/s** (`Homophonic-500`, 11.48× scaling), **16.53 M evals/s** (`Large-Nomenclator-2000`, 12.39× scaling).
* **Exact Delta Parity (Release + ASan/UBSan):** 100,000 random moves → `max_err = 6.8e-13`; Playfair / *Doppelkasten* 625-digraph bijection round-trip passed; multi-threaded determinism passed.
* **Stress Suite (`26 / 26 PASSED`):** Mono (`1.000`), Hard Homophonic (`0.996`), Tier-2 Nomenclator (`0.993` LCS), Noisy OCR Repair (`0.962 → 0.995`), Vigenère / Beaufort / Della Porta / Gap-Reset Porta / Autokey (`1.000` all 5), Columnar Transposition (`1.000`), Playfair & WWII *Doppelkasten* (`1.000`), Compound (`0.956`), 5-Language Auto-Detection (`5/5`, `1.000`), Native C++ Syllabary (`0.997` LCS, `6/6` exact syllables), Parallel EM Syllabary (`1.000`, `28/28`), and **0% false positives** on all adversarial negative controls (Random Noise, Shuffled Homophonic, Shuffled Syllabary, Voynich-Like Slot Grammar).
* **Real-World Calibration (`tests/calibrate_real.py`):** Cracked **6/6** real historical ciphers (`burr1808`, `geleen1633`, `portales1836`, `morier1808`, `delcarretto1576`, `bazin1573`) 100% blind.
