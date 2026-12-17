# Liber Primus (Cicada 3301) — "Already Tried" Exclusion Audit (2014–2026)

This audit consolidates the verified prior cryptanalysis record across the Cicada Solvers Wiki (`uncovering-cicada.fandom.com`), canonical archives (`rtkd/iddqd`, `mortlach`, `cicadasolvers`), `r/cicada`, and automated open-source campaigns (notably `Dukotah/cicada3301` — >1.2B pre-registered decoder evaluations through 2025/2026) so our compute targets **genuinely under-explored** cipher spaces rather than repeating exhausted 2014–2024 attacks.

## 1. Ground-Truth Solved Pages (17 of 73 Content Pages)
Using the canonical `rtkd/iddqd` master transcription (`data/liber_primus/lp_master_rtkd.txt`, 73 content pages + trailing chapter mark `§`, 15,933 total runes across 29 Futhorc characters):

| Master Pages | LP Section | Runes | Verified Decryption Method | Notes |
|---|---|---:|---|---|
| `P00` | A Warning | 184 | Atbash (`28 - c mod 29`) | Line gematria prime sums |
| `P01–P02` | Welcome | 515 | Vigenère key `DIVINITY` + **plaintext-side `F`-interrupt skip** | All 11 plaintext `F`s stay `F` without advancing key; accidental `ct==F` (e.g., `WELCO[M]E`) still advances key |
| `P03` | Some Wisdom | 157 | Direct Gematria Primus plaintext | Contains 5×5 magic square summing to `1033` per row/col |
| `P04–P07` | Koan 1 | 778 | Atbash + Shift `+3` (`(31 - c) mod 29`) | Visually mirrored in book images; reading-order in `rtkd` |
| `P08–P11` | Loss of Divinity | 755 | Direct Gematria Primus plaintext | Includes numbered errors `1`, `2` |
| `P12–P13` | Koan 2 | 319 | Vigenère key `FIRFUMFERENFE` + **plaintext-side `F`-interrupt skip** | `CIRCUMFERENCE` with `C→F`; 2 plaintext `F` skips (`OF`, `CIRCUMFERENCE`) |
| `P14` | An Instruction | 89 | Direct Gematria Primus plaintext | Contains 5×5 numeric square (`3301` row sums) |
| `P71` (LP2 `56`) | An End | 85 | Euler totient `φ(p_k) = (p_k - 1) mod 29` + **plaintext-side `F`-interrupt skip** | 1 skip at rune 56 (`OF`); surrounds 128-hex-char SHA-512 hash |
| `P72` (LP2 `57`) | Parable | 95 | Direct Gematria Primus plaintext | Final known page ("instar tunneling to the surface") |

**Remaining unsolved corpus:** `P15–P70` (LP2 `00.jpg`–`55.jpg`), 56 pages spanning 9 `$`-delimited sections (`Crosses`, `Spirals`, `Branches`, `Mobius-Intro/Square`, `Mobius`, `Mayfly`, `Wing Tree`, `Cuneiform`, `Spiral Branches + Dead Tree`), ~12,956 runes plus the 4×4 numeric square on `P30` (LP2 `15`) and the 256 sexagesimal (base-60) 2-char tokens on `P64–P66` (LP2 `49–51`, known to represent a 2048-bit RSA/binary block; historically prone to `rtkd` case-sensitivity errata such as `3I` vs `3i`).

## 2. Exhausted / Dead-End Attack Classes (Do Not Waste Compute Repeating Naively)

| Category | What Prior Work Exhausted | Verdict & Why |
|---|---|---|
| **Monoalphabetic / Caesar / Atbash / Affine** | Exhaustive over all 29×28 affine maps, arbitrary 29-rune monoalphabetic substitutions, and reversed page reading orders across every LP2 page | **Ruled out.** Unsolved pages have flat unigram frequencies (IoC ≈ 0.0345 = 1/29) and Shannon entropy ≈ 4.85 bits (max `log2(29) = 4.858`). |
| **Standard Short-Period Vigenère / Beaufort / Variant** | Exhaustive key search (periods 1–30+, dictionary keywords, Cicada lore words, `F`-skip variants using `ct==F` or brute-force skip sets) | **Ruled out** for plain Vigenère without compound layers; periodic IoC stays flat near 0.0345. |
| **Pure Transposition (Columnar / Rail-Fence / Spiral / Route)** | Tested alone on LP2 pages | **Ruled out.** Transposition preserves unigram frequencies (cannot flatten English IoC ~0.068 down to 0.0345). |
| **Naive Running-Key Books (No-Skip / Greedy `ct==F`)** | Multi-GB sweeps of Gutenberg, Blake, Bible, *Mabinogion*, Nietzsche, Tao Te Ching, Wikipedia, and solved LP text without exact DP interrupt alignment | **Largely ruled out for no-skip**, *except* note key blind spots below (plaintext-side interrupt DP alignment + Atbash/affine pre/post + word-aligned running keys). |
| **Simple Mathematical Keystreams Alone** | Raw `p_k`, `p_k - 1`, `φ(n)`, Fibonacci, Lucas, primes+offset mod 29 tested directly on LP2 pages | **Ruled out alone** (without interrupt skips, prime-weight domain ops, or compound layers). |
| **Standard Block/Hash/Stego/Base-60 Brute Force** | EXIF/LSB/image stego, SHA-512/MD5 frame tests, naive book-cipher pointer lookups, pure Δ≠0 no-repeat inversion | **Null** across >1.2B evaluations (`Dukotah/cicada3301` ledger). |

## 3. Known Structural Anomaly & High-Leverage Niches Not Yet Closed Cleanly

1. **The ~5× Doublet Deficit (Primary Forensic Signal):** Community analyses (`Dukotah/cicada3301`) report that adjacent identical ciphertext runes (`C[i] == C[i-1]`) occur at only ~0.66–0.68% across LP2 instead of the uniform random `1/29 = 3.45%` baseline (~86 doublets vs ~447 expected — a massive statistical deviation). In Phase 1 we will independently measure this per page, per section, within-word vs across-word/line/page boundaries, per rune identity, and across lag `k = 1..150`.
2. **Exact Plaintext-Side Interrupt Decoding (DP/Viterbi Alignment):** As verified directly on `P01–P02`, `P12–P13`, and `P71`, Cicada's actual interrupt mechanism is **plaintext-side** (`if pt == R_int: emit R_int, do not advance key`), which causes greedy `ct==F` decoders to desync on every accidental `ct == F` (~3.45% of runes) and no-skip decoders to desync on the very first plaintext `F`! Coupling **exact Viterbi DP over interrupt count `s`** with a **29-rune 4-gram + exact `•`-word-boundary dictionary scorer** in native C++20 eliminates desync blind spots across running keys, autokeys, and compound mathematical streams.
3. **Under-Explored Structured Families Targeted in Phase 2:**
   - **Stream 1:** Exact DP interrupt-aligned running keys across Cicada-thematic corpora × all 29 interrupt runes × Atbash pre/post × forward/reverse × add/sub/affine mod 29 × char-aligned vs word-aligned (including Cicada's solved text & prime sums).
   - **Stream 2:** Systematic 2-layer compound ciphers (`Vigenère | Autokey-PT | Autokey-CT | Prime/Totient/Fibonacci/Lucas/LCG/LFSR | Key-reset-per-word/clause/line`) × (`Interrupt-skip | Atbash | Reversal | Columnar/Rail-Fence/Word-internal transposition | Doublet-suppressing/non-repeating keystream`).
   - **Stream 3:** Joint Parallel-Tempering MCMC over periodic/non-periodic polyalphabetic keys + interrupt rune + key-advance rule scored by 29-rune 4-gram + exact word-boundary likelihood.
   - **Stream 4:** Contrarian `<10%` structural mechanisms: **prime-weight arithmetic** (operating on primes `2..109` mod 29 rather than indices `0..28`), **29-rune Playfair / digraphic / 2-step & progressive/Trithemius ciphers**, **doublet-suppressing state machines / autokey-with-forbidden-repeat / base-28 differential ciphers** (specifically designed to *explain* the ~0.67% doublet deficit!), and **inter-page key chaining** from `P71` (`AN END`, totient) backward into `P70` (`LP2 55`) and forward from solved LP1 pages into `P15` (`LP2 00`).
   - **Stream 5:** Anomaly-driven deep follow-up on any sub-threshold structural signal uncovered in Phase 1 or Streams 1–4.
