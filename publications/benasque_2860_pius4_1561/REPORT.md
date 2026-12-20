# Decipherment of Pope Pius IV's 17 July 1561 Secret Papal Brief to King Philip II on Navarre (`ES/FHB - CD/ALCORT/D/0055`, Catalogue `#2860`)

- **Archive Witness:** Archivo de la Fundación Hospital de Benasque (DARA Aragón), Fondo Casa Alcort, Signatura `ES/FHB - CD/ALCORT/D/0055` (12-page PDF / 6 folded leaves; misdated in DARA & `cyphersolver` as *"undated 17th century, unknown correspondents, unknown language"*)
- **Historical Identification:** Contemporary encrypted copy of Pope Pius IV's **17 July 1561 Secret Papal Brief (*Ad futuram rei memoriam*)** to **King Philip II of Spain (*Philippi Hispaniarum Regis Catholici*)**, issued at **Rome, San Marco, under the Ring of the Fisherman (*sub annulo Piscatoris*)**, Year 2 of Pius IV's pontificate, countersigned by Secretary of Latin Briefs **Antonius Floribellus Lavellinus** (Antonio Fiordibello, Bishop of Lavello). Framed by a contemporary Spanish archival rubric (Folio 1r) and exterior Spanish endorsement (Folio 6v).
- **Certification Status:** **5-Gate Certified `CONFIRMED_CRACK`** (independent hostile Gate-5 visual/statistical audit: **0 `FATAL` flaws**; all 5 `FIXABLE` polish items repaired and re-verified).
- **Reproduction Script:** [`repro.py`](file:///Users/lskarada/Lance/Projects/Public/cryptography/results/wave6/LAUNCH_benasque_2860/repro.py) → `exit 0` ([`verify_stats_output.txt`](file:///Users/lskarada/Lance/Projects/Public/cryptography/results/wave6/LAUNCH_benasque_2860/verify_stats_output.txt)).

---

## 1. Historical Context & Significance

In **December 1560**, **Antoine de Bourbon, Duke of Vendôme** (*Antonius de Vendosme* / *Vandoma*, father of the future King Henry IV of France) and his wife **Jeanne d'Albret** (*Ioana eius uxor*), titular claimants to the Kingdom of Navarre, dispatched their envoy **Pierre d'Albret** (*Petrum de Albretis*, Bishop of Comminges) to Rome to render solemn papal obedience to the newly elected **Pope Pius IV** (elected 25 December 1559; crowned 6 January 1560).

When Pope Pius IV admitted Pierre d'Albret in the **full and public Consistory in the Hall of Kings (*in pleno et publico Consistorio in Aula Regum* — the Vatican's *Sala Regia*)** on **Saturday, 14 December 1560** (verified Julian calendar JDN `2291196` = Saturday), a protocol normally reserved for sovereign crowned monarchs, King Philip II's ambassador in Rome, **Francisco de Vargas**, lodged an immediate diplomatic crisis protest defending Spain's possession of Upper Navarre.

To resolve the crisis, Pope Pius IV issued this solemn brief on **17 July 1561**:
1. **Folios 1r–1v (`leaf_p01–p02`):** A 6-line Spanish archival summary rubric (*"Breve de Papa Pio Quarto..."*), followed by the Papal heading **`PIUS PAPA QUARTUS`** and opening **`AD FUTURAM REI MEMORIAM`**, recounting the mission of *Petrum de Albretis* on behalf of *Antonius de Vendosme* and *Ioana* and introducing the verbatim notarial protest instrument drafted on **Saturday, 14 December 1560** by **Alessandro Peregrino, Notary of the Apostolic Chamber** (*Alexandro Peregrino Camere Apostolice notario*).
2. **Folios 1v–4v (`leaf_p02–p08`):** The embedded 14 December 1560 notarial record of the public Consistory before the Cardinals in the *Aula Regum*.
3. **Folios 5r–5v (`leaf_p09–p10`):** The Pope's binding operative decree (*"Abundantioris cautele causa..."*) formally declaring, revoking, and annulling — *motu proprio, ex certa scientia, ac de Apostolice potestatis plenitudine* — any legal prejudice whatsoever (*neque de iure neque de facto, neque in petitorio neque in possessorio, neque in tenuta... neque directe neque indirecte, neque principaliter neque per consequentiam ullam*) to Philip II and his successors in the Kingdom of Navarre, dated **Rome, San Marco, 17 July 1561** and countersigned **`Antonius Floribellus Lavellinus`**.
4. **Folio 6v (`leaf_p12`):** Exterior Spanish archival endorsement: **`COPIA DEL BREVE DE [null/title?] PIO QUARTO SOBRE LO DE VANDOMA`**.

The Benasque House of Alcort archive (`FHB`, Aragon) holds this cipher copy immediately adjacent to our previously deciphered **1575 King Philip II letter (`ES/FHB - CD/ALCORT/D/0056`, `#2861`)**, demonstrating that the Alcort papers preserve genuine mid-16th-century Habsburg diplomatic ciphers — dating `#2860` to **1561**, nearly a century earlier than the archival catalogue's `"17th century"` estimate.

---

## 2. Live Gate-0 Prior-Art Receipt & Honesty Caveats

- **Live Receipts Checked:**
  - `results/wave6/preflight/prior_art_benasque_2860.json` (`2026-12-20T04:18:29Z`)
  - `results/wave6/preflight/prior_art_benasque_2860_clean.json` (`2026-12-20T05:43:40Z`, keywords: `"ALCORT/D/0055"`, `"Vandoma"`, `"Floribellus"`)
- **Checked Scope:** `dbourdeau/cyphersolver` full Git Tree (`1,571` targets, tree SHA `da943c2f133abcd784f9a644411d1181de65102a`), live PRs (`state: all`), live Issues (`state: all`), and live `https://cyphersolver.com/solve/2860.html`.
- **Exact Receipt Status:**
  - `targets_matches`: `0` (no solution folder exists in `dbourdeau/cyphersolver/targets/`).
  - `solve_page`: `OPEN_CHALLENGE` (`"Open help-solve-it challenge with no project target, claim, or prior proposal"`).
  - Automated fail-closed gate verdict: `BLOCKED_PRIOR_ART` (`safe_for_first_ever_claim: false`) strictly due to live GitHub keyword collisions:
    - **Prior Negative Cryptanalytic Note (Credited Upfront):** Brice Dudout (`dbourdeau/cyphersolver` **Issue `#779`** & **PR `#801`**), who established that the c. 1547–1553 Benasque key sheet `ES/FHB - CD/ALCORT/D/0042` does **not** decrypt `#2860` (nor `#2861`, `#2862`, `#2864`).
    - Unrelated numeric substring matches on `"2860"` (`PR #1542`, `Issues #1749, #2223, #2351`).
- **Scope of Novelty Claim & Offline Print-Archive Caveat (`OFFLINE_PRINT_CHECK_REQUIRED`):**
  - Our novelty claim is restricted strictly to **deciphering the previously unsolved and misdated Benasque cipher witness `ES/FHB - CD/ALCORT/D/0055` (`#2860`)** and recovering its 1561 numeric-base syllabary key system.
  - We do **not** claim that the underlying plain-Latin text of Pope Pius IV's 17 July 1561 brief is unpublished in physical Vatican (`AAV Arm. XLIV` / *Epistolae ad Principes*) or Simancas (`AGS Patronato Real` / *Estado Roma*) print calendars/collections (e.g., *CODOIN*, Serrano, Šusta, Raynaldus, Ruble); an offline print-archive verification is required before making any claim about the brief's broader editorial history.

---

## 3. Recovered 1561 Cipher System (`key_table_2860.json`)

The cipher is a **16th-century Spanish-Papal numeric-base CV syllabary** built on an ordered numeric consonant/vowel base alphabet (`0–22` plus alphabetic symbols `L`, `S`, `x`, `y`), **6 liquid-cluster bases**, **5 right-attached graphic vowel modifiers**, and an **over-crossed (`+`) null/cancellation convention**:

### 3.1 Single-Letter Bases
| Cipher Base | Plain | Cipher Base | Plain | Cipher Base | Plain | Cipher Base | Plain |
|---|---|---|---|---|---|---|---|
| `2` / `L` (init.) | **A** | `8` | **G** | `14` | **N** | `20` | **S** |
| `1` | **B** | `9` | **H** | `15` | **O** | `21` | **T** |
| `0` | **C** | `10` | **I** | `17` | **P** | `22` | **U / V** |
| `4` | **D** | `12` | **L** | `18` | **Q** (`QU` + vowel; `18'`=`QU`) | `x` | **X** |
| `S` | **E** | `13` | **M** | `19` | **R** | `y` | **Y** |
| `7` | **F** | | | | | | |

### 3.2 Liquid-Cluster Bases
| Cipher Base | Plain | Verified Ink Examples |
|---|---|---|
| `p` (lowercase descender) | **PR** | `p+ 10' 4- 0p 19+` (`PREIUDICARE`), `p- 136` (`PRIMO`), `p6 p- 15` (`PROPRIO`) |
| `P/` (slashed capital `P`) | **PL** | `P/+ 14- 21' 4- 14+` (`PLENITUDINE`), `P/+ 146` (`PLENO`) |
| `b` | **BR** | `b+ 22+` (`BREVE`), `L 12 b+ 21- 20` (`ALBRETIS`), `4+ 0+ 13 b- 20` (`DECEMBRIS`) |
| `C` | **CL** | `4+ Cp 19p` (`DECLARA`), `4+ Cp 19p 13' 20` (`DECLARAMUS`), `S C+ 20- S` (`ECLESIE`) |
| `t` | **TR** | `146 20 tp 13` (`NOSTRAM`), `17+ t' 13` (`PETRUM`), `146 20 t-` (`NOSTRI`) |
| `f` | **FL** | `f6 19- 1+ 12' 20` (`FLORIBELUS`) |

### 3.3 Five Right-Attached Graphic Vowel Modifiers
| Modifier | Vowel | Ink Appearance | Examples |
|---|---|---|---|
| `p` | **A** | Right-attached looped descender `p` | `17p`=`PA`, `0p`=`CA`, `19p`=`RA`, `21p`=`TA` |
| `+` | **E** | Right-attached cross `+` | `4+`=`DE`, `19+`=`RE`, `21+`=`TE`, `18+`=`QUE` |
| `-` | **I** | Right-attached short vertical `i`-minim / tick (`\|`/`┤`) | `4-`=`DI`, `0-`=`CI`, `12-`=`LI`, `17-`=`PI` |
| `6` | **O** | Right-attached loop `6` | `146`=`NO`, `136`=`MO`, `176`=`PO`, `106`=`IO` |
| `'` | **U** | Upper-right acute tick (apostrophe) | `20'`=`SU`, `21'`=`TU`, `10'`=`IU`, `1'`=`BU` |

### 3.4 Nulls, Numerals, and Special Conventions
- **Over-crossed Nulls (`[X^null]`):** Any base glyph or word with a `+` cross or crossed horizontal bar directly above it is a cipher null (*nula*) or scribal cancellation (e.g., `S [12^null] 21` = `ET`, `20+ [2^null] 19+ 14- 20- 136` = `SERENISIMO`, `17- 20 0p 216 [2^null] 19- 20` = `PISCATORIS`, `[46_13-_146_19+_8-^null]` cancelled `DOMINO REGI` on Folio 5r L09).
- **Plain Overlined Numerals:** Uncrossed horizontal bar above Arabic numerals marks literal day numbers: `{17}` (`DIE 17 IULII`, Folio 5v) and `{14}` (`DIE 14 DECEMBRIS`, Folio 1v).
- **Dotted Title Base:** `.4.` on Folio 3r (`leaf_p05.jpg`) = `.D.` (*Dominis D[ominis]*).

---

## 4. Five-Gate Anti-Hallucination Certification Summary

All blind statistical tests (Gates 1–4) were executed strictly on the **immutable pre-crack blind transcription** (`data/wave6/benasque_2860/corpus_p09_p10.txt`, `N_tokens = 806`, `N_words = 288`, `V_bases = 27`, SHA-256 `de51c6fb77ee77aa47d43bd1be454a1c3624498771687d12bb9587ffd38d1206`) with **zero hand-pinned letters** and **zero post-crack edits**. Every number below is verified verbatim by `repro.py` (`verify_stats_output.txt`):

| Gate | Test & Scope | Exact Measured Result | Threshold / Verdict |
|---|---|---|---|
| **Gate 1** | `1.00×` Matched Intact-Token Null Parity (`n_nulls = 500`, full 60-regime sweep per real & per null, `la_27.ngm`) | **Penalized `obj`:** real `-2.268886` vs null `-3.076187 ± 0.025394` (max `-2.994815`), **`Z_obj = +31.7915`**, `beats = 500/500` (`emp_p = 1/501 = 0.001996`, `log10(p_param) = -221.4`)<br>**Unpenalized `spc`:** real `-2.247286` vs null `-2.907339 ± 0.049351` (max `-2.712475`), **`Z_spc = +13.3747`**, `beats = 500/500`, Bonferroni `log10(p_param * 1500) = -37.2` | **PASS** (`Z >= 5.0`, `500/500`, Bonferroni `<< 1e-4`) |
| **Gate 2 (Primary)** | Zero-Refit Bidirectional Split-Half LOO (`144 / 144` words on immutable `corpus_p09_p10.txt`, `200` random key perms each) | `HalfA -> HalfB`: held-out `-2.2842` vs perm `-3.8684 ± 0.2067`, **`Z = +7.6661`** (`200/200`)<br>`HalfB -> HalfA`: held-out `-2.3417` vs perm `-4.0380 ± 0.2781`, **`Z = +6.0996`** (`200/200`) | **PASS** (`Z >= 4.0` both directions) |
| **Gate 2 (Secondary)** | Cross-Folio Transfer (`p09+p10` blind key -> ink-faithful Folio 1r `corpus_p01_unseen.txt`, `N_words = 130`, `N_tok = 427`; transcribed post-crack, reported transparently as secondary check) | real `-2.2114` vs perm `-4.0857 ± 0.2344`, **`Z = +7.9977`** (`200/200`) | **PASS** (corroborating cross-folio transfer) |
| **Gate 3** | 5-Language Blind Control (`n_nulls = 25` each, fresh seed `295001`) | **`la_27`**: `-2.2689` (`spc -2.2473`, `Z = +28.34`)<br>`fr_27`: `-2.7612` (`Z = +13.61`), `it_27`: `-2.7937` (`Z = +17.81`), `en_27`: `-2.7962` (`Z = +17.25`), `es_27`: `-3.1267` (`Z = +13.50`) | **PASS** (Latin beats every distractor by `+0.49` to `+0.86` nats/char) |
| **Gate 4** | Bitwise Deterministic Replay | `orig == rep1 == rep2 == -2.2688855710`, `exact_bitwise_match = TRUE` | **PASS** |
| **Gate 5** | Independent Hostile Visual & Statistical Arbiter (`2a9f3f8b`, inspecting all primary JPEGs + raw JSONs) | **0 `FATAL` flaws**; 5 `FIXABLE` diplomatic/framing items caught and repaired; Julian date 14 Dec 1560 = Saturday independently verified. *(Note: Codex `gpt-6.3-astra` declined cryptanalytic validation by policy; logged transparently.)* | **`CONFIRMED_CRACK`** |

---

## 5. Diplomatic Edition (Ink-Verified Ciphertext ↔ Decoded Plaintext)

Deterministic replay via `decode_2860.py`: **`87` lines, `1,496` cipher tokens (`856` syllables, `599` bases, `35` nulls, `6` literals, `0` unmapped tokens — `100.0%` coverage)**.

### 5.1 Folio 6v (`leaf_p12.jpg`) — Exterior Spanish Archival Endorsement
| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P12_ADDR01` | `06 17- 2 \| 4+ 12 \| b+ 22+` | `COPIA DEL BREVE` |
| `P12_ADDR02` | `4+ \| [14_7^null] [19^null] \| 17- 15 \| 18' 2 19 ~` | `DE  PIO QUAR~` *(note: over-crossed `14 7 19` obeys the null-cancellation rule; alternate uncertain reading as an abbreviated Spanish title contraction e.g. `Nro Sr` noted)* |
| `P12_ADDR03` | `216 \| 206 b+ \| 126 \| 4+ \| 22p 14 ~` | `TO SOBRE LO DE VAN~` |
| `P12_ADDR04` | `46 13p` | `DOMA` |

### 5.2 Folio 1r (`leaf_p01.jpg`) — Spanish Archival Rubric (`R01–R06`)
| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P01_R01` | `b+ 22+ \| 4+ \| 17p 17p \| 17- [14^null] 15 \| 18' 2 19 216 \| S 14 \| 18+ \| 4+ Cp 19p \| 146 \| [96^null] 9p ~` | `BREVE DE PAPA PIO QUARTO EN QUE DECLARA NO HA~` |
| `P01_R02` | `22+ 19 20+ \| 0p 22 20p 46 \| p+ 10' 4- 0- 15 \| 14- 14 8' 146 \| 2 \| 20' \| 13p 10+ 20 ~` | `VERSE CAUSADO PREIUDICIO NINGUNO A SU MAIES~` |
| `P01_R03` | `20 21p 4 \| S 14 \| S 12 \| 4+ 19+ 0 96 \| 18+ \| 21- S 14+ \| 2 12 \| 19+ y 146 \| 4+ \| 14p ~` | `STAD EN EL DERECHO QUE TIENE AL REYNO DE NA~` |
| `P01_R04` | `22p 19p \| 176 19 \| 9p 22+ 19 \| 2 4 13- 21- 46 \| 12p \| 15 1+ 4- S 14 0- 2 \| 4+ \| 22p 14 ~` | `VARA POR HAVER ADMITIDO LA OBEDIENCIA DE VAN~` |
| `P01_R05` | `46 13p \| 06 14 \| 21- 21' 126 \| 4+ \| 19+ y /. \| y \| S 14 \| 12p \| 20p 12p \| 4+ \| 126 20 \| 19+ ~` | `DOMA CON TITULO DE REY/. Y EN LA SALA DE LOS RE~` |
| `P01_R06` | `y+ 20 /.` | `YES/.` |

### 5.3 Folio 1r (`leaf_p01.jpg`) — Papal Heading & Latin Opening (`L01–L22`)
| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P01_HEAD` | `17- 22 20 \| 17p 17p \| 18' 2 19 21' 20` | **`PIUS PAPA QUARTUS`** |
| `P01_L01` | `L 4 \| 7' 21' 19p 13 \| 19+ 10 \| 13+ 136 19- 2 13 . \| 176 20 21 \| 146 20 tp 13` | `AD FUTURAM REI MEMORIAM. POST NOSTRAM` |
| `P01_L02` | `2 4 \| 2 176 20 216 12p 21' 20 \| 15 7- 0- 22 13 \| 2 20' 13 17 21- 15 14+ 13` | `AD APOSTOLATUS OFICIUM ASUMPTIONEM` |
| `P01_L03` | `p+ 21+ 19 \| 2 12- 15 20 \| p- 14 0- 17+ 20 \| 18- \| 2 4 \| p+ 20 21p 14 4p 13` | `PRETER ALIOS PRINCIPES QUI AD PRESTANDAM` |
| `P01_L04` | `10 12 126 19' 13 \| 146 13- 14+ \| 146 1- 20 \| S [12^null] 21 \| 20+ 4- \| 2 176 20 ~` | `ILLORUM NOMINE NOBIS ET SEDI APOS~` |
| `P01_L05` | `216 12- 0+ \| 15 1+ 4- S 14 0- 2 13 \| 15 19p 216 19+ 20 \| 20' 15 20 \| 4+` | `TOLICE OBEDIENCIAM ORATORES SUOS DE` |
| `P01_L06` | `136 19+ \| 13- 20+ 19' 14 21 : \| 146 1- 12- 20 \| 186 18+ \| 22- 19 \| L 14 216 ~` | `MORE MISERUNT: NOBILIS QUOQUE VIR ANTO~` |
| `P01_L07` | `[19p^null] 14- 22 20 \| 4+ \| 22+ 14 46 20 13+ \| S [12^null] 21 \| 146 1- 12- 20 \| 13' ~` | `NIUS DE VENDOSME ET NOBILIS MU~` |
| `P01_L08` | `12- S 19 \| 106 2 14p \| S 10' 20 \| 22 x6 19 \| 18- \| 20+ \| 19+ 8+ 20 \| 14p ~` | `LIER IOANA EIUS UXOR QUI SE REGES NA~` |
| `P01_L09` | `22p 19+ \| 2 17+ 12p 14 21 \| 13- 21+ 14 4' 13 \| S 10' 20 4+ 13 \| 15 7- ~` | `VARE APELANT MITENDUM EIUSDEM OFI~` |
| `P01_L10` | `0- 10 \| 7' 14 8+ 14 4- \| 0p [20++^null] 22 20p \| 4' x+ 19' 14 21 \| 2 4 \| [12^null]` | `CII FUNGENDI CAUSA DUXERUNT AD` |
| `P01_L11` | `146 20 \| 15 19p 216 19+ 13 \| 20' 22 13 \| 17+ t' 13 \| 4+ \| L 12 b+ 21- 20` | `NOS ORATOREM SUUM PETRUM DE ALBRETIS` |
| `P01_L12` | `18+ 13 \| 146 20 \| 2 4 \| 15 1+ 4- S 14 0- 2 13 \| S 15 19' 13 \| 146 13- 14+` | `QUEM NOS AD OBEDIENCIAM EORUM NOMINE` |
| `P01_L13` | `p+ 20 21p 14 4p 13 \| 10 21p \| 2 4 [2^null] 13- 21+ 14 4' 13 \| S 20+ \| p6 20 ~` | `PRESTANDAM ITA ADMITENDUM ESE PROS~` |
| `P01_L14` | `17+ x- 13' 20 \| 22 21 \| 14' 12p \| S x \| 17p 19 21+ \| 15 1 \| S 2 13` | `PEXIMUS UT NULA EX PARTE OB EAM` |
| `P01_L15` | `0p 22 20p 13 \| 13- 14' S 19+ 14 21 \| 10' 19p \| 2 176 20 216 12- 0+` | `CAUSAM MINUERENT IURA APOSTOLICE` |
| `P01_L16` | `20+ 4- 20 \| 14+ 18+ \| 0p 19- 20- 13- \| 10 14 \| [8^null] 0 9 19- 20 216` | `SEDIS NEQUE CARISIMI IN CHRISTO` |
| `P01_L17` | `7- 12- 10 \| 146 20 t- \| 17 9- 12- 17- \| 9- 20 17p 14- 2 19' 13 \| 19+ 8- 20` | `FILII NOSTRI PHILIPI HISPANIARUM REGIS` |
| `P01_L18` | `0p 216 12- 0- \| S 10' 20 18+ \| 20' 0+ 206 19' 13 , \| 10 14 \| 10 17 206` | `CATOLICI EIUSQUE SUCESORUM, IN IPSO` |
| `P01_L19` | `14p 22p 19+ \| 19+ 8 146 , \| 14+ 18+ \| S 2 \| {[...TO]} , \| 18- 0 18p 13` | `NAVARE REGNO, NEQUE EA [...TO], QUICQUAM` |
| `P01_L20` | `10' 19+ \| {[...]} \| 10 14 \| S 15 4+ 13 \| 19+ 8 146 , \| 22+ 12 \| 22 12p \| S 10' 20` | `IURE [...] IN EODEM REGNO, VEL ULA EIUS` |
| `P01_L21` | `17p 19 21+ \| {[SU...TUR?]} \| 2 1 \| 10 10 20 4+ 13 \| L 14 216 ~` | `PARTE [SU...TUR?] AB IISDEM ANTO~` |
| `P01_L22` | `14- 15 \| S 21 \| 106 2 14p \| 20+ \| p6 \| 19+ 8- 1' 20 \| 14p 22p 19+` | `NIO ET IOANA SE PRO REGIBUS NAVARE` |

### 5.4 Interior Anchor Excerpts (Folios 1v & 3r — `leaf_p02.jpg`, `leaf_p05.jpg`)
- **`P02_L01–L02`:** `GERENTIBUS/ ITAQUE DIE 14 DECEMBRIS PROXIME PRETERITI ANNI`
- **`P02_L13_14_ANCHOR`:** `ALEXANDRO PEREGRINO CAMERE APOSTOLICE NOTARIO`
- **`P02_L19_22_ANCHOR`:** `ANNO A CHRISTI NATALI MILESIMO QUINGENTESIMO SEXAGESIMO, INDICTIONE QUARTA, DIE VERO SABBATI DECIMA QUARTA MENSIS DECEMBRIS` *(Julian 14 Dec 1560 = Saturday)*
- **`P05_L14_17_ANCHOR`:** `DOMINIS .D. SANCTE ROMANE ECLESIE CARDINALIBUS IN PLENO ET PUBLICO CONSISTORIO IN AULA REGUM`

### 5.5 Folio 5r (`leaf_p09.jpg`) — Complete Operative Decree (`L01–L30`)
| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P09_L01` | `2 1' 14 4p 21- 15 19- 20 \| 0p 22 21+ 12+ \| 0p 22 20p , \| S 21 \| 22 21` | `ABUNDATIORIS CAUTELE CAUSA, ET UT` |
| `P09_L02` | `14- [10^null] 9- 12 \| 15 13 14- 146 \| 126 0- \| 0' 10' 20 18+ \| 4' 1- 21p 21- ~` | `NIHIL OMNINO LOCI CUIUSQUE DUBITATI~` |
| `P09_L03` | `15 14- \| 2 22 21 \| 0p 12' 13 14- S \| 19+ 12- 14 18p 21' 19 \| 17+ 19` | `ONI AUT CALUMNIE RELINQUATUR PER` |
| `P09_L04` | `9p 20 \| 12- 21+ 19p 20 \| 4+ Cp 19p 13' 20 \| S 21 \| 20 21p 21' 10 13' 20 ,` | `HAS LITERAS DECLARAMUS ET STATUIMUS,` |
| `P09_L05` | `146 20 \| 17+ 19 \| 9p 14 0 \| 15 1+ 4- S 14 [0-^null] [21^null] 21- 2 13` | `NOS PER HANC OBEDIENTIAM` |
| `P09_L06` | `p+ 20 21p 21p 13 \| 10 14 \| 2 22 12p \| 19+ 8' 13 \| [S^null] [21^null] [S^null]` | `PRESTATAM IN AULA REGUM` |
| `P09_L07` | `S 21 \| S 21- 2 13 \| 17+ 19 \| S x p+ 20- 15 14+ 13 \| 146 13- 14- 20` | `ET ETIAM PER EXPRESIONEM NOMINIS` |
| `P09_L08` | `19+ 8- 10 \| 146 12' 10 20+ \| [17^null] p+ 10' 4- 0p 19+ \| [17^null] p+ 7p 216` | `REGII NOLUISE PREIUDICARE PREFATO` |
| `P09_L09` | `[46_13-_146_19+_8-^null] \| 20+ [2^null] 19+ 14- 20- 136 \| [46_13-_146^null] \| 19+ ~` | `SERENISIMO RE~` |
| `P09_L10` | `8- \| 0p 216 12- 06 \| 17 9- 12- 176 \| S 21 \| S 10' 20 \| 20' 0 0+ 206 ~` | `GI CATOLICO PHILIPO ET EIUS SUCCESO~` |
| `P09_L11` | `19- [15^null] 1' 20 , \| 14+ 18+ \| 4+ 10' 19+ \| 14+ 18+ \| 4+ 7p 0 216 \| 14+ 18+` | `RIBUS, NEQUE DEIURE NEQUE DEFACTO NEQUE` |
| `P09_L12` | `10 14 \| 17+ 21- 216 19- 15 \| 14+ 18+ \| 10 14 \| 176 20+ 206 19- 15 \| 14+ ~` | `IN PETITORIO NEQUE IN POSESORIO NE~` |
| `P09_L13` | `18+ \| 10 14 \| 21+ 14' 21p \| 14+ 18+ \| 2 12- 15 \| 186 22- 20 \| 136 46 ,` | `QUE IN TENUTA NEQUE ALIO QUOVIS MODO,` |
| `P09_L14` | `14+ 18+ \| 4+ \| p+ 21+ 19- 216 , \| 14+ 18+ \| 10 14 \| p+ 20+ 14 21- \| 14+ 18+` | `NEQUE DE PRETERITO, NEQUE IN PRESENTI NEQUE` |
| `P09_L15` | `10 14 \| 7' 21' 196 , \| 186 4 \| 20- \| p+ 10' 4- 0p 21' 13 \| S 10 \| 186 186` | `IN FUTURO, QUOD SI PREIUDICATUM EI QUOQUO` |
| `P09_L16` | `136 46 \| 7' 10 20+ \| 06 14 21- 8+ 21 , \| 2 22 21 \| 20- 18p \| S x` | `MODO FUISE CONTIGET, AUT SIQUA EX` |
| `P09_L17` | `17p 19 21+ , \| S 10' 20 \| 10 13 13- 14' 21' 13 \| 2 22 21` | `PARTE, EIUS IMMINUTUM AUT` |
| `P09_L18` | `12p 1+ 7p 0 21' 13 \| 7' 20 21 , \| 19+ 226 0p 13' 20 \| 17+ 19 \| 9p 20` | `LABEFACTUM FUST, REVOCAMUS PER HAS` |
| `P09_L19` | `12- 21+ 19p 20 \| S 21 \| 10 19- 21p 13' 20 \| 15 13 14+ \| 10 12' 4` | `LITERAS ET IRITAMUS OMNE ILUD` |
| `P09_L20` | `p+ 10' 4- 0- 22 13 / \| 10 17 20' 13 18+ \| 19+ 8+ 13 \| 0p 216 ~` | `PREIUDICIUM/ IPSUMQUE REGEM CATO~` |
| `P09_L21` | `12- 0' 13 \| 10 14 \| p- 20 21- 14' 13 \| 20 21p 21' 13 \| 136 21' \| p6 ~` | `LICUM IN PRISTINUM STATUM MOTU PRO~` |
| `P09_L22` | `p- 15 \| S 21 \| S x \| 0+ 19 21p \| 20 0- S 14 [0-^null] 21- 2 \| 2 0 \| 4+` | `PRIO ET EX CERTA SCIENTIA AC DE` |
| `P09_L23` | `2 176 20 216 12- 0+ \| 176 21+ 20 21p 21- 20 \| P/+ 14- 21' 4- 14+` | `APOSTOLICE POTESTATIS PLENITUDINE` |
| `P09_L24` | `19+ 176 14- 13' 20 \| 2 0 \| 19+ 20 21- 21' 10 13' 20 . \| 146 12+ 14 ~` | `REPONIMUS AC RESTITUIMUS. NOLEN~` |
| `P09_L25` | `21+ 20 \| S x \| 9p 0 \| [2^null] \| 15 1+ 4- S 14 21- 2 \| 10 12- \| 20' 0 ~` | `TES EX HAC OBEDIENTIA ILI SUC~` |
| `P09_L26` | `0+ 206 19- 1' 20 22+ \| S 10' 20 \| p+ 10' 4- 0p [21^null] 21' 13 \| [20-^null]` | `CESORIBUSVE EIUS PREIUDICATUM` |
| `P09_L27` | `S 20+ \| 22 21 \| 2 12- 186 \| 136 46 \| p+ 10' 4- 0p 19- \| 176 20+ , \| 14+ ~` | `ESE UT ALIQUO MODO PREIUDICARI POSE, NE~` |
| `P09_L28` | `18+ \| 4- 19+ 0 21+ \| 14+ 18+ \| 10 14 4- 19+ 0 21+ , \| 14+ 18+` | `QUE DIRECTE NEQUE INDIRECTE, NEQUE` |
| `P09_L29` | `p- 14 0- 17p 12- 21+ 19 \| 14+ 18+ \| 17+ 19 \| 06 14 20+ 18+ 14 ~` | `PRINCIPALITER NEQUE PER CONSEQUEN~` |
| `P09_L30` | `21- 2 13 \| 22 12p 13 / \| 10 21p \| 22 21 \| 10 14 \| 14- 9- 126` | `TIAM ULAM/ ITA UT IN NIHILO` |

### 5.6 Folio 5v (`leaf_p10.jpg`) — Closing Clauses, Dating Clause & Signature (`L01–L19`)
| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P10_L01` | `17+ 19 \| S 2 13 \| 15 1+ 4- S 14 21- 2 13 \| 10' 20 \| 10 17 20- 20 \| L 14 ~` | `PER EAM OBEDIENTIAM IUS IPSIS AN~` |
| `P10_L02` | `216 14- 15 \| S 21 \| 106 2 14 14+ \| 10 14 \| 19+ 8 146 \| [146^null] 14p ~` | `TONIO ET IOANNE IN REGNO NA~` |
| `P10_L03` | `22p 19+ , \| 14+ 0 \| 19+ , \| 14+ 186 4 \| 2 4 \| 146 13+ 14 \| 19+ 8 14-` | `VARE, NEC RE, NEQUOD AD NOMEN REGNI` |
| `P10_L04` | `2 21- 14+ 21 , \| 22 12p 13 22+ \| 2 12- 2 13 \| 20+ 18+ 12p 13` | `ATINET, ULAMVE ALIAM SEQUELAM` |
| `P10_L05` | `2 0 18- 20- 21' 13 \| 22+ 12 \| 2 22 0 21' 13 \| 7' 10 20+` | `ACQUISITUM VEL AUCTUM FUISE` |
| `P10_L06` | `10 14 21+ 12- 8p 21' 19 , \| 14+ 18+ \| 4+ \| 20+ 19+ [2^null] 14- 20- ~` | `INTELIGATUR, NEQUE DE SERENISI~` |
| `P10_L07` | `13- \| 19+ 8- 20 \| 0p 216 12- 0- \| 18- 0 18p 13 \| 10' 19+ \| 4+ ~` | `MI REGIS CATOLICI QUICQUAM IURE DE~` |
| `P10_L08` | `tp [20^null] 0 21' 13 \| 10 19- 21' 13 \| S [12^null] 21 \| 10 14p 14+ \| 4+ ~` | `TRACTUM IRITUM ET INANE DE~` |
| `P10_L09` | `0+ 19 14+ 14 21+ 20 , \| 20- 186 4 \| 2 4 22+ 19 20' 20` | `CERNENTES, SIQUOD ADVERSUS` |
| `P10_L10` | `9p 14 0 \| 4+ Cp 19p 21- 15 14+ 13 \| S 21 \| 19+ 226 0p 21- ~` | `HANC DECLARATIONEM ET REVOCATI~` |
| `P10_L11` | `15 14+ 13 \| 146 20 tp 13 \| 2 \| 186 18p 13 \| 2 21+ 13 21p 19-` | `ONEM NOSTRAM A QUOQUAM ATEMTARI` |
| `P10_L12` | `22 14 18p 13 \| 06 14 21- [8+^null] 8+ 19- 21 \| 4p 21p \| 196 13+` | `UNQUAM CONTIGERIT DATA ROME` |
| `P10_L13` | `2 17' 4 \| 20p 14 21' 13 \| 13p 19 0' 13 \| 20' 1 \| L 14 14' 126` | `APUD SANTUM MARCUM SUB ANNULO` |
| `P10_L14` | `17- 20 0p 216 [2^null] 19- 20 \| 4- S \| {17} \| 10' 12- 10 \| 13- 12+ 20- ~` | `PISCATORIS DIE 17 IULII MILESI~` |
| `P10_L15` | `136 , \| 18- 14 8+ 14 21+ 20- 136 \| 20+ xp 8+ 20- 136 \| p- ~` | `MO, QUINGENTESIMO SEXAGESIMO PRI~` |
| `P10_L16` | `136 , \| 176 14 21- 7- 0p 21' 20 \| 146 20 t- , \| L 14 146 \| 20+ ~` | `MO, PONTIFICATUS NOSTRI, ANNO SE~` |
| `P10_L17` | `0' 14 46 /.` | `CUNDO/.` |
| `P10_L18` | `L 14 216 14- 22 20 \| f6 19- 1+ 12' 20` | **`ANTONIUS FLORIBELUS`** |
| `P10_L19` | `12p 22+ 12- [14^null] 14' 20 /.` | **`LAVELINUS/.`** |

---

## 6. Fluent English Translation

**Exterior Endorsement (Folio 6v):**
> *Copy of the Brief of Pope Pius IV concerning the affair of Vendôme.*

**Spanish Archival Rubric (Folio 1r):**
> *Brief of Pope Pius IV in which he declares that no prejudice whatsoever has been caused to His Majesty [Philip II] in the right that he holds to the Kingdom of Navarre by having admitted the obedience of Vendôme [Antoine de Bourbon] with the title of King and in the Hall of Kings [the Sala Regia].*

**Papal Brief Opening (Folio 1r):**
> **POPE PIUS IV**
> **For the perpetual remembrance of the matter.** After our elevation to the office of the Apostolate, besides other Princes who according to custom sent their ambassadors to render obedience to us and to the Apostolic See in their name, the noble man **Antoine de Vendôme** and the noble woman **Jeanne [d'Albret]**, his wife, who style themselves Kings of Navarre, also saw fit to send to us their ambassador **Pierre d'Albret** to perform that same office; whom we took care to admit to render obedience in their name in such a manner that in no respect on that account should the rights of the Apostolic See be diminished, nor those of our dearest son in Christ, **Philip, Catholic King of the Spains**, and of his successors, in the Kingdom of Navarre itself, nor in any part thereof ... by the same Antoine and Jeanne styling themselves Kings of Navarre. Accordingly, on the **14th day of December** of the year just past... *(embedded notarial protest instrument of Saturday, 14 December 1560, drafted by **Alessandro Peregrino**, Notary of the Apostolic Chamber, recording the declaration in the **full and public Consistory in the Hall of Kings** before the Cardinals).*

**Operative Revocation & Dating Clause (Folios 5r–5v):**
> For greater caution, and so that no room whatsoever may be left for anyone's doubt or calumny, by these letters we declare and decree that by this obedience rendered in the **Hall of Kings (*in Aula Regum*)** and even by the expression of the royal title, we did not intend to prejudice the aforesaid Most Serene Catholic King **Philip** and his successors—neither in law (*de iure*) nor in fact (*de facto*), neither in petitory (*in petitorio*) nor in possessory (*in possessorio*) proceedings, neither in tenure (*in tenuta*) nor in any other manner whatsoever, neither in the past nor in the present nor in the future. And if by any means it should happen that he has been prejudiced, or that his right has in any part been diminished or weakened, by these letters we revoke and annul all such prejudice, and **of our own motion (*motu proprio*), from certain knowledge (*ex certa scientia*), and from the fullness of Apostolic power (*de Apostolicae potestatis plenitudine*)**, we restore and reinstate the Catholic King himself to his former state—unwilling that by this obedience he or his successors should be prejudiced or be able to be prejudiced in any manner, neither directly nor indirectly, neither principally nor by any consequence whatsoever; so that in nothing through that obedience shall any right to the Kingdom of Navarre—whether in substance or in what pertains to the title of the Kingdom, or any other consequence—be understood to have been acquired or increased for the said **Antoine** and **Jeanne**, nor anything subtracted from the right of the Most Serene Catholic King, decreeing to be **null and void (*irritum et inane*)** whatever may ever happen to be attempted by anyone against this our declaration and revocation.
>
> **Given at Rome, at San Marco, under the Ring of the Fisherman, on the 17th day of July, in the year one thousand five hundred and sixty-one, in the second year of our Pontificate.**
>
> **Antonius Floribellus Lavellinus**

---

## 7. SHA-256 Provenance Chain

| Artifact | Size (bytes) | SHA-256 |
|---|---|---|
| Primary DARA PDF (`data/wave6/benasque_2860/FHB_CD_ALCORT_D_0055.pdf`) | `6,167,114` | `064f739ba56ef48e53f33eb345d89d7ce10a0578800ce7ae7e503aff932a29c2` |
| Immutable Pre-Crack Blind-Solver Corpus (`data/wave6/benasque_2860/corpus_p09_p10.txt`) | `4,289` | `de51c6fb77ee77aa47d43bd1be454a1c3624498771687d12bb9587ffd38d1206` |
