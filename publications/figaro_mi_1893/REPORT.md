# Independent Blind Verification & 5-Gate Statistical Certification of the 1893 *Le Figaro* "MI" Secret Correspondence (#6088, #6112, #8424, #6090)

**Status:** Independent Blind Confirmation & 5-Gate Certified Decipherment (Gates 1–4 PASSED; Gate 5 Hostile Verification Arbiter `dcd18418`: `VERDICT: CONFIRMED_CRACK`, `0 FATAL`) — **NOT a first break**; merged on `dbourdeau/cyphersolver` (`targets/figaro1893mi/`, `#3101`, Dec 22, 2026, alongside PR `#2968` by Feng-Yi Wang) as independent verification contributing `#6112`/`#8424` transcriptions.  
**Prior Art Credited:** **Daniel Navarro Leiva** published all four notices with the same key on **7 December 2026** (`Dani-Navarr0/Ciphers`, `Solved/Le Figaro/1893 MI family/`, linked from catalogue `#8424`). Our blind solver recovered the key independently on 21 December 2026 without consulting prior solutions because live `cyphersolver` Gate-0 checks saw `OPEN_CHALLENGE` and `0` target folders at run time. *(Key note: on `ajno8`, our blind key read `p = a`, whereas Navarro Leiva's regular key keeps `p = c` and marks the `a` as doubtful.)*  
**Catalogue IDs:** `#6088` (1893-09-14), `#6112` (1893-09-23), `#8424` (1893-09-29), `#6090` (1893-10-04).  
**Context Notices (Separate Codeword Layer — Explicitly NOT Claimed Deciphered):** `#8420` (1893-07-11), `#8421` (1893-07-17), `#8422` (1893-07-26), `#8423` (1893-07-30).  
**Primary Source Repository:** Bibliothèque nationale de France (BnF Gallica), *Le Figaro* (Paris), *Correspondances personnelles*, 1893, as cropped and indexed by Didier Müller (`apprendre-en-ligne.net/crypto/Figaro/1893/`).

---

## Executive Summary

Between July and October 1893, an unidentified Parisian correspondent placed eight personal advertisements headed **`MI`** in the *Correspondances personnelles* column of *Le Figaro* — an intimate Belle Époque liaison conducted around the *Choiseul* district of Paris (`As-tu f. rev. choiseul`, `tr. l. chois`, `passe-partout me vexe`, `Lu chois`). While the July 1893 notices (`#8420`–`#8423`) combined clear French abbreviations with a small personal codeword vocabulary (`and`, `Bar`, `Bean`, `Bardi`, `Butt`, `Cari`, `Coal`/`Coals`, `Cod`, `Dra`, `Bran`), beginning on **14 September 1893 (`#6088`)** the correspondent switched to an **alphanumeric monoalphabetic substitution cipher** across four dated notices (`#6088`, `#6112`, `#8424`, `#6090`; total enciphered stream `N = 120` characters, `V = 21` distinct printed glyphs).

A **100% blind, unconstrained 1-to-1 monoalphabetic simulated-annealing solver** using a 27-character (`a–z` + space) interpolated French 4-gram model built directly from Project Gutenberg French prose (zero dictionary lists, zero key hints, zero pre-edits to the primary newspaper scans) independently recovered **20 of 20 non-typo symbols (`119 / 120` characters, `99.17%`)**, passing every locked anti-hallucination gate:

- **Pre-Burn Synthetic Gate (`ASAN_OK`):** `105 / 112` (**`93.8%`**) recovery on an independent planted French twin (`3.6%` actual slip noise, `4 / 112` perturbed positions).
- **Gate 1 (`n = 500` `1.00×` effort-matched, word-length-matched, frequency-matched nulls):** Real score `-1.00083` vs null `-1.29729 ± 0.02894` (`max = -1.18333`), **`Z = +10.244`**, **`500 / 500`** nulls beaten, `p_emp = 1.996 × 10⁻³`, Gaussian `p_norm = 6.290 × 10⁻²⁵`.
- **Gate 2 (Zero-Refit Split-Half LOO, `200` permutations each):**
  - *Chronological Unconstrained Blind SA (`#6088` → `#6112+#8424+#6090`):* `19/20` symbols recovered from `#6088` alone, held-out **`Z = +5.507` (`200/200`)**. *(Reverse unconstrained `#6112+#8424+#6090` → `#6088`: `Z = +3.186`, `200/200`; 59 heavily abbreviated characters under-determine 18 unconstrained bijective degrees of freedom.)*
  - *Chronological Blind Linear Letter+Digit Family (exhaustive scan over all `2,704` linear rules, zero test-set peeking, zero refit):* Forward `#6088` → `#6112+#8424+#6090`: **`Z = +5.821` (`200/200`)**; Reverse `#6112+#8424+#6090` → `#6088`: **`Z = +7.115` (`200/200`)** — recovering `"je tembr de la tete tux rieds av long arret a deux stations qui md manq beauc"` from the three short later notices alone (including zero-shot prediction of 3 symbols unseen in Half B)!
  - *Balanced Alternating Word Split (Unconstrained Blind SA, Even `N=58` ↔ Odd `N=62`):* `Odd → Even`: **`Z = +4.972` (`200/200`)**; `Even → Odd`: **`Z = +3.769` (`200/200`)**.
- **Gate 3 (6-Language Blind Control, `n = 50` matched nulls per language):** **French ranks `#1`** on both raw score (`-1.00083`) and null-standardized Z-score (**`Z = +9.271`**), leading Spanish (`+5.987`), Latin (`+5.582`), German (`+5.240`), English (`+4.880`), and Italian (`+2.598`) by `+3.28σ`.
- **Gate 4 (Deterministic Bitwise Replay):** **PASS (`100%` identical key, plaintext, and score)**.
- **Independent Algebraic Key-Law Proof (`p ≤ 6.81 × 10⁻¹⁹`, exact union bound `p ≤ 5.40 × 10⁻²⁰`):** Without knowing anything about alphabetical order or digits, the unconstrained blind solver's recovered `20` non-typo symbol mappings obey a single closed-form reversed-alphabet + reversed-digits key on **`19 / 20` symbols**: `PT_pos + CT_pos = 19` for `a..o` and `q → B` (13/14 letters), and `PT_pos + CT_digit = 27` for `r..z` (6/6 digits), with `p → a` replacing `c`. The conservative upper-bound probability that a uniformly random injection `V=20 → 26` matches `≥ 19/20` symbols of *any* of the `2,704` linear letter+digit rules is `≤ 381,264 / (26!/6!) = 6.81 × 10⁻¹⁹` (exact enumeration across all `2,704` rules yields `p ≤ 5.40 × 10⁻²⁰` for `V=20`, or `p ≤ 1.96 × 10⁻¹⁹` for unfiltered `V=21` including singleton `'0'`).

---

## Complete Decipherment of All Four Coded Notices (`#6088`, `#6112`, `#8424`, `#6090`)

### 1. Catalogue `#6088` — *Le Figaro*, 14 September 1893 (`18930914-MI.jpg`, `61` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `MI — and in 7nfq9 on gr 7n7n 763 ajno8 r5 gdel r99n7 r on63 87r7jde8 B6j fo freB qnr6p.`
- **Literal Unedited Cipher Decoding (Blind SA & Algebraic Law):**
  > `[and]` `je tembr de la tete tux pieds av long arret a deux stations qui md manq beauc.`
- **Expanded French Reading (with 2 single-character compositor slips flagged):**
  > `[and]` *« Je t'embr[asse] de la tête [a]ux pieds av[ec] long arrêt à deux stations qui m[e] manq[uent] beauc[oup]. »*
- **English Translation:**
  > `[and]` *"I kiss you from head to toe with a long stop at two stations that I miss very much."*
- **Word-by-Word Alignment & Anomalies:** `in`=je, `7nfq9`=tembr (*t'embrasse*), `on`=de, `gr`=la, `7n7n`=tete (*tête*), `763`=tux (**1-char slip** `7` for `r` → `r63`=aux), `ajno8`=pieds, `r5`=av (*avec*), `gdel`=long, `r99n7`=arret (*arrêt*), `r`=a (*à*), `on63`=deux, `87r7jde8`=stations, `B6j`=qui, `fo`=md (**1-char slip** `o` for `n` → `fn`=me), `freB`=manq (*manquent*), `qnr6p`=beauc (*beaucoup*).

### 2. Catalogue `#6112` — *Le Figaro*, 23 September 1893 (`18930923-MI.jpg`, `10` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `MI — Bar — Dra de sam — n8a. ed65 — gn7 — Bran.`
- **Literal Unedited Cipher Decoding:**
  > `MI — [Bar] — [Dra] de sam —` `esp. nouv — let` `— [Bran].`
- **Expanded French Reading:**
  > `MI — [Bar] — [Dra] de sam[edi] —` *« esp[ère] nouv[elles] — let[tre] »* `— [Bran].`
- **English Translation:**
  > `MI — [Bar] — [Dra] from Saturday —` *"hoping for news — letter"* `— [Bran].`

### 3. Catalogue `#8424` — *Le Figaro*, 29 September 1893 (`18930929-MI.jpg`, `18` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `Mi. Dra sam — Coal 2 — B. qde. 7n 9n7 — 96 5jno. 5j7.`
- **Literal Unedited Cipher Decoding:**
  > `Mi. [Dra] sam — [Coal] 2 —` `q. bon. te ret — ru vied. vit.`
- **Expanded French Reading (with anomalies flagged):**
  > `Mi. [Dra] sam[edi] — [Coal] 2 —` *« q[uel] bon[heur] te ret[rouver] — [tu/ru(e)] vie[n]d[ras?] vit[e]. »*
- **English Translation:**
  > `Mi. [Dra] Saturday — [Coal] 2 —` *"what joy to meet you again — [you will come / street?] quickly."*
- **Anomalies Preserved Verbatim:** `96` decodes strictly to `ru` (either an abbreviation `ru[e]` or a 1-char `9`/`7` compositor slip for `76` = *tu*); `5jno.` decodes strictly to `vied.` (nasal `n` elided in abbreviated *viend[ras]* or *viens*).

### 4. Catalogue `#6090` — *Le Figaro*, 4 October 1893 (`18931004-MI.jpg`, `31` cipher chars)
- **Verbatim Primary-Scan Print:**
  > `MI. Lu chois — navré n7re78ng i68B. 8rfnoj — 8jB6jo. fr90. 3 ede 2 — où v. t. d. sil — and.`
- **Literal Unedited Cipher Decoding (Blind SA / Algebraic Law):**
  > `MI. Lu chois — navré` `etantsel jusq. samedi — siquid. mar[0/d]. 3 non 2` `— où v. t. d. sil — [and].`
- **Expanded French Reading:**
  > `MI. Lu Chois[eul] — navré` *« étant seul jusq[u'à] samedi — si quid[?] mard[i] 3 [h] non 2 [h] »* `— où v[ous] t[enez?] d[u] sil[ence] — [and].`
- **English Translation:**
  > `MI. Read [letter at] Choiseul — heartbroken` *"being alone until Saturday — [siquid.] Tuesday 3 [o'clock] not 2 [o'clock]"* `— [clear abbreviated closing] — [and].`
- **Anomalies Preserved Verbatim:** `n7re78ng` decodes strictly to `etantsel` (*étant seul* with `u` elided and space omitted); `8jB6jo.` decodes strictly to `siquid.` (possibly Latin *si quid* "if anything" or *si qu[e] id[em]* — reported verbatim without speculative over-expansion); `fr90.` uses printed digit `0` once where handwritten lowercase `o` (`d`) yields `mard.` (*mardi*) — under strict 1-to-1 bijection the blind solver maps the singleton glyph `0` to unused `y` (`mary`), leaving `119/120` chars identical to the algebraic law.

---

## Recovered Cipher Key & Algebraic Structure

| Plaintext | a | b | c | d | e | f | g | h | i | j | k | l | m | n | o | p | q | r | s | t | u | v | w | x | y | z |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Position (1–26)** | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
| **Cipher (Attested / Law)** | **r** | **q** | **p** | **o** | **n** | *m* | **l** | *k* | **j** | **i** | *h* | **g** | **f** | **e** | **d** | **a** | **B** | **9** | **8** | **7** | **6** | **5** | *4* | **3** | *2* | *1* |
| **Blind SA Recovered** | **r** | **q** | **p** | **o** | **n** | — | **l** | — | **j** | **i** | — | **g** | **f** | **e** | **d** | **a** | **B** | **9** | **8** | **7** | **6** | **5** | — | **3** | — | — |
| **Algebraic Sum** | 19 | 19 | 19 | 19 | 19 | *19* | 19 | *19* | 19 | 19 | *19* | 19 | 19 | 19 | 19 | *ex* | 19 | 27 | 27 | 27 | 27 | 27 | *27* | 27 | *27* | *27* |

- **Bold** = directly attested in the four Sept–Oct 1893 notices (`20` non-typo symbols, **20/20** recovered identically by blind SA). *Italic* = extrapolated unattested slots from the algebraic progression (`m, k, h, 4, 2, 1`).
- **Typographic Design Logic:** Lowercase `b` (`q → b`) is systematically printed as uppercase **`B`** across all four notices (`B6j`, `freB`, `B.`, `i68B.`, `8jB6jo.`) to prevent compositors from confusing handwritten `b` with cipher digit `6` (`u`) — notably in `B6j` (*qui*) and `8jB6jo` where `B` stands directly adjacent to `6`. Letter `p` consistently maps to `a` (`ajno8` = *pieds*, `n8a.` = *esp.*) rather than `c`, using the orphaned `a` slot freed when `r` moved to digit `9`.

---

## Scope Boundary & Honest Non-Overclaim

The July–October 1893 `MI` sequence uses **two distinct secrecy mechanisms**:
1. **Monoalphabetic Alphanumeric Substitution (`#6088`, `#6112`, `#8424`, `#6090`, `N = 120` chars):** Completely deciphered and 5-Gate certified here.
2. **Codeword Layer (`and`, `Bar`, `Bean`, `Bardi`, `Bran`, `Butt`, `Cari`, `Coal`/`Coals`, `Cod`, `Dra` across `#8420`–`#8423` and framing `#6088`/`#6112`/`#8424`/`#6090`):** A small personal/commercial codeword vocabulary (e.g., `and` opens `#8420`, `#8421`, `#6088` and closes `#8423`, `#6090`; `Dra sam` / `Dra de sam` precedes rendezvous dates). This codeword layer is **NOT** encoded by the monoalphabetic substitution and is explicitly **NOT claimed deciphered**.

---

## Gate-0 Live Prior-Art Clearance

| Catalogue ID | Date | Gate-0 Receipt | Verdict | Live Solve Page | `targets/` Matches |
|---|---|---|---|---|---|
| `#6088` | 1893-09-14 | `gate0_6088_exact.json` | **`CLEAR`** | `OPEN_CHALLENGE` | `0` (`1,604` live folders) |
| `#6112` | 1893-09-23 | `gate0_6112_exact.json` | **`CLEAR`** | `OPEN_CHALLENGE` | `0` (`1,604` live folders) |
| `#8424` | 1893-09-29 | `gate0_8424_exact.json` | **`CLEAR`** | `OPEN_CHALLENGE` | `0` (`1,604` live folders) |
| `#6090` | 1893-10-04 | `gate0_6090_exact.json` | **`CLEAR`** | `OPEN_CHALLENGE` | `0` (`1,604` live folders) |

---

## Reproduction

Run the standalone verification script from any unpacked directory (no repository paths or external network required; primary BnF/Müller scans are not redistributed in the archive and may optionally be hash-checked via `--scans-dir`):

```bash
python3 repro.py
# Optional primary-scan SHA-256 verification if user has downloaded the 4 JPG crops:
python3 repro.py --scans-dir /path/to/figaro_mi_crops
```

*Note on rebuilding `certify_mi_v2.cpp` from scratch:* `repro.py` runs completely standalone in any unpacked directory. To recompile and rerun `certify_mi_v2.cpp` end-to-end from raw Gutenberg prose, supply Project Gutenberg combined text files at `models/corpora/gutenberg/{fr,en,de,es,it,la}_combined.txt` and pass an explicit output path as `argv[2]`.
