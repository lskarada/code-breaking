# Independent Blind Verification & 5-Gate Statistical Certification of the 1882 *Le Figaro* Series "5" ("Ma Berthe chérie") Correspondence (#8296, #8297, #8300)

**Status:** Independent Blind Confirmation & 5-Gate Certified Decipherment (Gates 1–4 PASSED; Gate 5 Hostile Verification Arbiter `7a96881d`: `VERDICT: CONFIRMED_CRACK`, `0 FATAL`) — **NOT a first break**; merged on `dbourdeau/cyphersolver` (`targets/figaro1882berthe/`, `#3038`, Dec 22, 2026, alongside PR `#2969` by Feng-Yi Wang) as independent verification, with credit for correcting `#8296`'s catalogue misread (`lquh` → `luqh`, *amie*).  
**Prior Art Credited:** **Reinhard** (`aureleindicia/figaro-cryptogrammes`, `dechiffrements/CATALOGUE.md`, November 2026) and **Daniel Navarro Leiva** (`Dani-Navarr0/Ciphers`, `Solved/Le Figaro/1881-1882 Berthe family/`, 7 December 2026, including two earlier 1881 notices by the same writer) read all three notices earlier; catalogue entries `#8296`–`#8300` point to both. Our blind solver recovered the key independently on 21 December 2026 because live `cyphersolver` Gate-0 checks saw `OPEN_CHALLENGE` and `0` target folders at run time.  
**Catalogue IDs:** `#8296` (1882-06-01), `#8297` (1882-07-01), `#8300` (1882-12-24 — Christmas Eve 1882).  
**Primary Source Repository:** Bibliothèque nationale de France (BnF Gallica), *Le Figaro* (Paris), *Correspondances personnelles*, 1882, as cropped and indexed by Didier Müller (`apprendre-en-ligne.net/crypto/Figaro/1882/`).

---

## Executive Summary

Between June and Christmas Eve 1882, an anonymous Parisian lover published three fully enciphered French personal advertisements headed **`5`** in *Le Figaro* (`#8296`, `#8297`, `#8300`; total ciphertext `N = 153` pure alphabetic characters, `V = 20` distinct cipher letters, zero cleartext framing words).

A **100% blind, unconstrained 1-to-1 monoalphabetic simulated-annealing solver** using a 27-character (`a–z` + space) interpolated French 4-gram model built directly from Project Gutenberg French prose (zero dictionary lists, zero key hints, zero pre-edits to the primary newspaper scans) recovered **19 of 20 symbols (`150 / 153` characters, `98.04%`)** verbatim and cleanly passed every locked anti-hallucination gate — including **unconstrained bidirectional chronological split-half leave-one-out (`Z = +6.028` and `Z = +5.872`, `200/200` both ways!)**:

- **Pre-Burn Synthetic Gate (`ASAN_OK`):** `136 / 141` (**`96.5%`**) recovery on an independent planted French twin (`4 / 141 = 2.8%` perturbed slip positions).
- **Gate 1 (`n = 500` `1.00×` effort-matched, word-length-matched, frequency-matched nulls):** Real score `-0.81461` vs null `-1.30865 ± 0.02939` (`max = -1.21699`), **`Z = +16.807`**, **`500 / 500`** nulls beaten, `p_emp = 1.996 × 10⁻³`, Gaussian **`p_norm = 1.086 × 10⁻⁶³`**.
- **Gate 2 (Unconstrained Bidirectional Zero-Refit Chronological Split-Half LOO, `200` permutations each):**
  - *Forward (`Half A: #8296+#8297`, June–July 1882, `N=76` → `Half B: #8300`, Dec 24, 1882, `N=77`):* Frozen held-out score `-0.86390` vs perm `-1.97868 ± 0.18492`, **`Z = +6.028` (`200/200`)** — reading Christmas Eve 1882 cold from June–July alone!
  - *Reverse (`Half B: #8300`, Dec 24, 1882, `N=77` → `Half A: #8296+#8297`, June–July 1882, `N=76`):* Frozen held-out score `-0.76444` vs perm `-1.91994 ± 0.19678`, **`Z = +5.872` (`200/200`)** — reading June–July 1882 cold from Christmas Eve alone!
- **Gate 3 (6-Language Blind Control, `n = 50` matched nulls per language):** **French ranks `#1`** by a landslide on both raw score (`-0.81461`, `+0.229` ahead of #2 English) and null-standardized Z-score (**`Z = +18.162`**, `+4.56σ` over #2 English `+13.601`, German `+11.304`, Spanish `+8.209`, Italian `+7.841`, Latin `+7.615`).
- **Gate 4 (Deterministic Bitwise Replay):** **PASS (`100%` identical key, plaintext, and score)**.

---

## Complete Decipherment of All Three Notices (`#8296`, `#8297`, `#8300`)

### 1. Catalogue `#8296` — *Le Figaro*, 1 June 1882 (`18820601-5.jpg`, `37` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `5 viscysiq vld hncqch jlbqhd oclgf vhqgh luqh.`
- **Literal Unedited Cipher Decoding (Blind SA & Lexical Key — 100% identical):**
  > `pourquoi pas ecrire faties grand peine amie`
- **French Reading (1 transposition flagged):**
  > *« Pourquoi pas écrire ? Fa[i]tes grand peine, amie. »*
- **English Translation:**
  > *"Why not write? You cause [me] great pain, my friend/love."*
- **Primary-Scan Correction Note:** The catalogue `folio_note` / `seen.cipher` misread the final token as `lquh` (*"Seven letter groups with a final lquh"*); direct visual inspection of `18820601-5.jpg` confirms it is printed **`luqh`** (*amie*, "friend/beloved"), distinct from `lquh` (*aime*, "love") at the opening of `#8297`. Token `jlbqhd` is printed `j l b q h d` (*faties*), a single adjacent transposition (`b/q`) for *faites*.

### 2. Catalogue `#8297` — *Le Figaro*, 1 July 1882 (`18820701-5.jpg`, `39` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `5 lquh uiq sg vhs eh blquh hb fhdqch blgb bh klqdhc.`
- **Literal Blind 4-Gram SA Decoding (`k → v`):**
  > `aime moi un peu je taime et desire tant te vaiser`
- **Lexical French Reading (`k → b`):**
  > *« Aime-moi un peu, je t'aime et désire tant te baiser. »*
- **English Translation:**
  > *"Love me a little, I love you and desire so much to kiss you."*

### 3. Catalogue `#8300` — *Le Figaro*, 24 December 1882 (`18821224-5.jpg`, `77` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `5 bcqdbh flfqhs dq jciqf blquh yslgf uhuh bh fhdqch jixxhuhg bh klqdh vlcbisb ul khcbph nphcqh.`
- **Literal Blind 4-Gram SA Decoding (`k → v`):**
  > `triste dadieu si froid taime quand meme te desire follemen te vaise partout ma verthe cherie`
- **Lexical French Reading (`k → b`, 1 omitted final letter flagged):**
  > *« Triste d'adieu si froid, t'aime quand même, te désire follemen[t], te baise partout, ma Berthe chérie. »*
- **English Translation:**
  > *"Sad from such a cold farewell, love you all the same, desire you madly, kiss you everywhere, my darling Berthe."*
- **Anomaly Preserved Verbatim:** `jixxhuhg` (the opening word of Line 2, immediately preceding `bh` = *te*) decodes literally to `follemen` (final `b` = `t` omitted in `jixxhuhg[b] bh` → *follemen[t] te*, a double-`b`/`t` haplography across the word boundary).

---

## Recovered Cipher Key & Transparent `k` Disambiguation

| Cipher Symbol | l | k | n | f | h | j | o | p | q | e | x | u | g | i | v | y | c | d | b | s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Plaintext (Lexical)** | **a** | **b** | **c** | **d** | **e** | **f** | **g** | **h** | **i** | **j** | **l** | **m** | **n** | **o** | **p** | **q** | **r** | **s** | **t** | **u** |
| **Plaintext (Blind 4-Gram SA)** | **a** | *(v)* | **c** | **d** | **e** | **f** | **g** | **h** | **i** | **j** | **l** | **m** | **n** | **o** | **p** | **q** | **r** | **s** | **t** | **u** |
| **Exact Occurrences (`N=153`)** | 14 | 3 | 2 | 7 | 31 | 3 | 1 | 2 | 18 | 1 | 2 | 9 | 6 | 6 | 5 | 2 | 12 | 8 | 14 | 7 |

- **Transparent `k → v` vs `k → b` Accounting:** Cipher symbol `k` occurs only `3` times across all 153 characters (`klqdhc`, `klqdh`, `khcbph`). Under the purely character-level 4-gram Gutenberg LM (which uses zero lexicon), `k → v` (`-0.81461`) marginally edges out `k → b` (`-0.82213`, `Δ = -0.00752`) because `_va`/`_ve` prefixes outnumber `_ba`/`_be` in literary prose, yielding three French non-words (`vaiser`, `vaise`, `verthe`). Lexically in French, `k → b` is uniquely determined across all three occurrences: **`baiser`** (kiss), **`baise`** (kiss), and the 19th-century French given name **`Berthe`** (*ma Berthe chérie*). All statistical gates (`Z = +16.807`, Gate 2 `+6.028`/`+5.872`, Gate 3 `+18.162`) are computed strictly on the unedited blind solver without overriding `k`.
- **Unattested Plaintext Letters:** `k, v, w, x, y, z` do not occur in the three 1882 notices. (Note: the catalogue also notes earlier 1881 notices using the same key — including an October 1881 clipping headed *Berami* containing `lquh` and `nphcqh`, *aime* and *chérie* — which Daniel Navarro Leiva included in his 7 December 2026 `1881-1882 Berthe family` decipherment alongside Reinhard's November 2026 reading.)

---

## Gate-0 Live Prior-Art Clearance

| Catalogue ID | Date | Gate-0 Receipt | Live Solve Page | `targets/` Matches | Audit Summary |
|---|---|---|---|---|---|
| `#8296` | 1882-06-01 | `gate0_8296_exact.json` | `OPEN_CHALLENGE` | `0` (`1,604` live folders) | **`VERDICT: CLEAR`** (`0` PRs, `0` issues) |
| `#8297` | 1882-07-01 | `gate0_8297_exact.json` | `OPEN_CHALLENGE` | `0` (`1,604` live folders) | **`VERDICT: CLEAR`** (`0` PRs, `0` issues) |
| `#8300` | 1882-12-24 | `gate0_8300_exact.json` | `OPEN_CHALLENGE` | `0` (`1,604` live folders) | `0` targets, `0` issues; `1` false numeric PR (`#2780 kopp1920no480`, catalogue `#6863`) |

---

## Reproduction

Run the standalone verification script from any unpacked directory (no repository paths or redistributed scans required):

```bash
python3 repro.py
# Optional primary-scan SHA-256 verification if user has downloaded the 3 JPG crops:
python3 repro.py --scans-dir /path/to/figaro_s5_crops
```

*Note on rebuilding `certify_s5.cpp` from scratch:* `repro.py` runs completely standalone in any unpacked directory. To recompile and rerun `certify_s5.cpp` end-to-end from raw prose, supply Project Gutenberg combined text files at `models/corpora/gutenberg/{fr,en,de,es,it,la}_combined.txt` and pass an explicit output path as `argv[2]`.
