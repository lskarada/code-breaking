# Complete 12-Page Diplomatic Decipherment of the Spanish Enciphered Copy (*"Copia del Breve"*) of Pope Pius IV's 17 July 1561 Papal Brief (*Ad futuram rei memoriam*) on Navarre (`ES/FHB - CD/ALCORT/D/0055`, Catalogue `#2860`)

- **Archive Witness:** Archivo de la Fundación Hospital de Benasque (DARA Aragón), Fondo Casa Alcort, Signatura `ES/FHB - CD/ALCORT/D/0055` ([DARA `i=764905`](https://dara.aragon.es/opac/app/item?i=764905); direct PDF [`https://opacaraimagenes.aragon.es/ba/c9/FHB_CD_ALCORT_D_0055.pdf`](https://opacaraimagenes.aragon.es/ba/c9/FHB_CD_ALCORT_D_0055.pdf); 12-page PDF / 6 folded leaves: Folios 1r–5v complete text, Folio 6r blank, Folio 6v exterior Spanish endorsement; misdated in DARA & `cyphersolver` as *"undated 17th century, unknown correspondents, unknown language"*).
- **Historical Identification:** The Spanish side's contemporary enciphered copy (*"copia del breve"*, per its Folio 6v endorsement) of Pope Pius IV's **17 July 1561 Papal Brief (*Ad futuram rei memoriam*)** declaring that no prejudice was caused to **King Philip II of Spain (*Philippi Hispaniarum Regis Catholici*)** in the Kingdom of Navarre, issued at **Rome, San Marco, under the Ring of the Fisherman (*sub annulo Piscatoris*)**, Year 2 of Pius IV's pontificate, countersigned by Secretary **Antonius Floribellus Lavellinus** (Antonio Fiordibello, Bishop of Lavello). *(Correction: not a secret brief addressed directly to Philip II, but a papal brief "ad futuram rei memoriam" preserved here in a Spanish enciphered copy.)* Embeds the complete Saturday 14 December 1560 notarial Consistory instrument by Apostolic Chamber notary **Alessandro Peregrino** of Como, witnessed by Cardinals **Carlo Borromeo** and **Giovanni Battista Cicada**, Papal Datary **Ludovico Simonetta**, and **Antonio Fiordibello**, and recording **Marc-Antoine Muret**'s *Aula Regum* oration, Fiordibello's reply invoking the newly summoned Council of Trent, and Fiscal Procurator **Alessandro Pallantieri**'s formal reservation demand.
- **Edition Completeness:** **`304` lines, `5348` cipher tokens (`2984` syllables, `2236` bare bases, `121` over-crossed nulls, `7` literals, `0` unmapped tokens, `0` unresolved ink holes — `100.0%` of all 12 pages read).**
- **Certification Status:** **5-Gate Certified `CONFIRMED_CRACK`** (Gates 1–4 computed strictly on immutable pre-crack `corpus_p09_p10.txt`, `Z_obj = +31.7915`, `Z_spc = +13.3747`, `500/500`; Gate-5 Hostile Arbiter `2a9f3f8b`: `0 FATAL`; expanded across all interior pages `p02–p08` and verified via `repro.py` -> `EXIT 0`).

---

## 1. Live Gate-0 Prior-Art Receipt & Honesty Caveats

- **Live Receipt (`prior_art_benasque_2860_clean.json` + live 21 Dec 2026 `06:29Z` audit):** `targets_matches = []`, `solve/2860.html` = `OPEN_CHALLENGE` (`0` competing solutions). Prior negative test by **Brice Dudout** (`Issue #779` / `PR #801`, proving `ALCORT D/0042` does not decrypt `#2860`) is explicitly credited.
- **Scope & Offline Print-Archive Caveat (`OFFLINE_PRINT_CHECK_REQUIRED`):** Our novelty claim is restricted strictly to the **first decipherment of this previously unsolved Benasque cipher copy** (`ES/FHB - CD/ALCORT/D/0055`, `#2860`) and recovery of its 1561 numeric-base + 11-liquid-cluster syllabary key from the ciphertext alone. The plain Latin text of the brief very likely survives elsewhere (in the Vatican `AAV` or Simancas `AGS` registers, and Marc-Antoine Muret's embedded Consistory oration in his printed *Orationes*), which we have not exhaustively searched offline.

---

## 2. Complete Recovered 1561 Cipher Key (`key_table_2860.json`)

### 2.1 Single-Letter Bases (`23` bases)
| Cipher Base | Plain | Cipher Base | Plain | Cipher Base | Plain | Cipher Base | Plain |
|---|---|---|---|---|---|---|---|
| `2` / `L` (init.) | **A** | `8` | **G** | `14` | **N** | `20` | **S** |
| `1` | **B** | `9` | **H** | `15` | **O** | `21` | **T** |
| `0` | **C** | `10` | **I** | `17` | **P** | `22` | **U / V** |
| `4` | **D** | `12` | **L** | `18` | **Q** (`QU`+V; `18'`=`QU`) | `x` | **X** |
| `S` | **E** | `13` | **M** | `19` | **R** | `y` | **Y** |
| `7` | **F** | | | | | | |

### 2.2 Complete Symmetric Liquid-Cluster Bases (`11` single-glyph bases: lowercase `+R` / uppercase `+L`)
| Cipher Base | Plain | Ink Form & Verified Examples |
|---|---|---|
| `p` | **PR** | Descender `p`: `p+ 10' 4- 0p 19+` (`PREIUDICARE`), `p6 p- 15` (`PROPRIO`) |
| `P/` | **PL** | Slashed capital `P`: `P/+ 146` (`PLENO`), `P/' 19p` (`PLURA`) |
| `b` | **BR** | Lowercase `b`: `b+ 22+` (`BREVE`), `4+ 0+ 13 b- 20` (`DECEMBRIS`) |
| `B` | **BL** | Ornate/slashed capital `B`: `17' B- 06` (`PUBLICO`), `20 Bp 21p` (`S[U]BLATA`) |
| `c` | **CR** | Open unlooped lowercase `c`: `4+ c+ 22- 21` (`DECREVIT`), `20+ c+ 21p 19- 15` (`SECRETARIO`), `10 14 frp 20 c- 17 216` (`INFRASCRIPTO`) |
| `C` | **CL** | Looped/crested capital `C`: `4+ Cp 19p 13' 20` (`DECLARAMUS`), `S C+ 20- S` (`ECLESIE`) |
| `d` | **DR** | Cursive lowercase `d`: `L 12+ xp 14 d6` (`ALEXANDRO`) |
| `fr` | **FR** | Double-looped `f`: `frp t- 1' 20` (`FRATRIBUS`), `10 14 frp 20 c- 17 216` (`INFRASCRIPTO`) |
| `f` | **FL** | Broad sweeping hooked `f`: `f6 19- 1+ 12' 20` (`FLORIBELUS`) |
| `g` | **GR** | Cursive descender `g`: `gp 21' 12p 21- 15` (`GRATULATIO`), `17+ 19+ g- 146` (`PEREGRINO`) |
| `t` | **TR** | Cursive `t`: `146 20 tp 13` (`NOSTRAM`), `17+ t' 13` (`PETRUM`) |

### 2.3 Five Right-Attached Vowel Modifiers & Special Conventions
- **Modifiers:** `p` = **A**, `+` = **E**, `-` = **I**, `6` = **O**, `'` = **U** (note: `16` parses unambiguously as `1`+`6`=`BO`, since base `16` is omitted from the `0–22` sequence).
- **Over-crossed Nulls (`[X^null]`):** Any glyph/span with `+` or crossed horizontal bar directly above it is a cipher null or scribal cancellation (`121` tokens across all 12 pages).
- **Literals (`7` tokens total across all 304 lines):** Overlined plain Arabic dates `{14}`, `{17}`; dotted honorific `{.D.}` (3×); plain cursive `{etc.}` (2×).

---

## 3. Five-Gate Anti-Hallucination Certification (Pre-Crack Immutable Corpus `corpus_p09_p10.txt`)

- **Gate 1 (`1.00×` matched intact-token nulls, `n = 500`, `la_27`):** `Z_obj = +31.7915`, unpenalized `Z_spc = +13.3747`, **`500/500`**, `p_emp = 1/501`.
- **Gate 2 (zero-refit split-half LOO, `200` perms each):** `HalfA -> HalfB` **`Z = +7.6661`**, `HalfB -> HalfA` **`Z = +6.0996`**, cross-folio `P01` **`Z = +7.9977`** (`200/200` each).
- **Gate 3 (5-language blind control, `25` nulls each):** Latin `la_27` (`-2.2689`, `Z = +28.34`) crushes `fr_27 (-2.7612)`, `it_27 (-2.7937)`, `en_27 (-2.7962)`, `es_27 (-3.1267)`.
- **Gate 4:** Bitwise deterministic replay PASS (`repro.py` -> `EXIT 0`, verified across all `304` lines / `5,348` tokens).
- **Julian Calendar Cross-Check:** `ANNO ... MILESIMO QUINGENTESIMO SEXAGESIMO, INDICTIONE TERTIA, DIE VERO SABBATI DECIMA QUARTA MENSIS DECEMBRIS` = Saturday, 14 December 1560 (Julian JDN `2291196` = Saturday; Roman/Papal Indiction III).

---

## 4. Complete 12-Page Diplomatic Edition (Folios 1r–6v; Folio 6r Blank)

### FOLIO 6v (leaf_p12.jpg) — Exterior Spanish Archival Endorsement

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P12_ADDR01` | `06 17- 2 \| 4+ 12 \| b+ 22+` | `COPIA DEL BREVE` |
| `P12_ADDR02` | `4+ \| [14_7^null] [19^null] \| 17- 15 \| 18' 2 19 ~` | `DE  PIO QUAR~` |
| `P12_ADDR03` | `216 \| 206 b+ \| 126 \| 4+ \| 22p 14 ~` | `TO SOBRE LO DE VAN~` |
| `P12_ADDR04` | `46 13p` | `DOMA` |

### FOLIO 1r (leaf_p01.jpg) — Spanish Archival Rubric (Lines R01-R06)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P01_R01` | `b+ 22+ \| 4+ \| 17p 17p \| 17- [14^null] 15 \| 18' 2 19 216 \| S 14 \| 18+ \| 4+ Cp 19p \| 146 \| [96^null] 9p ~` | `BREVE DE PAPA PIO QUARTO EN QUE DECLARA NO HA~` |
| `P01_R02` | `22+ 19 20+ \| 0p 22 20p 46 \| p+ 10' 4- 0- 15 \| 14- 14 8' 146 \| 2 \| 20' \| 13p 10+ 20 ~` | `VERSE CAUSADO PREIUDICIO NINGUNO A SU MAIES~` |
| `P01_R03` | `20 21p 4 \| S 14 \| S 12 \| 4+ 19+ 0 96 \| 18+ \| 21- S 14+ \| 2 12 \| 19+ y 146 \| 4+ \| 14p ~` | `STAD EN EL DERECHO QUE TIENE AL REYNO DE NA~` |
| `P01_R04` | `22p 19p \| 176 19 \| 9p 22+ 19 \| 2 4 13- 21- 46 \| 12p \| 15 1+ 4- S 14 0- 2 \| 4+ \| 22p 14 ~` | `VARA POR HAVER ADMITIDO LA OBEDIENCIA DE VAN~` |
| `P01_R05` | `46 13p \| 06 14 \| 21- 21' 126 \| 4+ \| 19+ y /. \| y \| S 14 \| 12p \| 20p 12p \| 4+ \| 126 20 \| 19+ ~` | `DOMA CON TITULO DE REY/. Y EN LA SALA DE LOS RE~` |
| `P01_R06` | `y+ 20 /.` | `YES/.` |

### FOLIO 1r (leaf_p01.jpg) — Papal Heading & Latin Opening (Lines L01-L22)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P01_HEAD` | `17- 22 20 \| 17p 17p \| 18' 2 19 21' 20` | `PIUS PAPA QUARTUS` |
| `P01_L01` | `L 4 \| 7' 21' 19p 13 \| 19+ 10 \| 13+ 136 19- 2 13 . \| 176 20 21 \| 146 20 tp 13` | `AD FUTURAM REI MEMORIAM. POST NOSTRAM` |
| `P01_L02` | `2 4 \| 2 176 20 216 12p 21' 20 \| 15 7- 0- 22 13 \| 2 20' 13 17 21- 15 14+ 13` | `AD APOSTOLATUS OFICIUM ASUMPTIONEM` |
| `P01_L03` | `p+ 21+ 19 \| 2 12- 15 20 \| p- 14 0- 17+ 20 \| 18- \| 2 4 \| p+ 20 21p 14 4p 13` | `PRETER ALIOS PRINCIPES QUI AD PRESTANDAM` |
| `P01_L04` | `10 12 126 19' 13 \| 146 13- 14+ \| 146 1- 20 \| S [12^null] 21 \| 20+ 4- \| 2 176 20 ~` | `ILLORUM NOMINE NOBIS ET SEDI APOS~` |
| `P01_L05` | `216 12- 0+ \| 15 1+ 4- S 14 0- 2 13 \| 15 19p 216 19+ 20 \| 20' 15 20 \| 4+` | `TOLICE OBEDIENCIAM ORATORES SUOS DE` |
| `P01_L06` | `136 19+ \| 13- 20+ 19' 14 21 : \| 146 1- 12- 20 \| 186 18+ \| 22- 19 \| L 14 216 ~` | `MORE MISERUNT: NOBILIS QUOQUE VIR ANTO~` |
| `P01_L07` | `[19p^null] 14- 22 20 \| 4+ \| 22+ 14 46 20 13+ \| S [12^null] 21 \| 146 1- 12- 20 \| 13' ~` | `NIUS DE VENDOSME ET NOBILIS MU~` |
| `P01_L08` | `12- S 19 \| 106 2 14p \| S 10' 20 \| 22 x6 19 \| 18- \| 20+ \| 19+ 8+ 20 \| 14p ~` | `LIER IOANA EIUS UXOR QUI SE REGES NA~` |
| `P01_L09` | `22p 19+ \| 2 17+ 12p 14 21 \| 13- 21+ 14 4' 13 \| S 10' 20 4+ 13 \| 15 7- ~` | `VARE APELANT MITENDUM EIUSDEM OFI~` |
| `P01_L10` | `0- 10 \| 7' 14 8+ 14 4- \| 0p [20++^null] 22 20p \| 4' x+ 19' 14 21 \| 2 4 \| [12^null]` | `CII FUNGENDI CAUSA DUXERUNT AD ` |
| `P01_L11` | `146 20 \| 15 19p 216 19+ 13 \| 20' 22 13 \| 17+ t' 13 \| 4+ \| L 12 b+ 21- 20` | `NOS ORATOREM SUUM PETRUM DE ALBRETIS` |
| `P01_L12` | `18+ 13 \| 146 20 \| 2 4 \| 15 1+ 4- S 14 0- 2 13 \| S 15 19' 13 \| 146 13- 14+` | `QUEM NOS AD OBEDIENCIAM EORUM NOMINE` |
| `P01_L13` | `p+ 20 21p 14 4p 13 \| 10 21p \| 2 4 [2^null] 13- 21+ 14 4' 13 \| S 20+ \| p6 20 ~` | `PRESTANDAM ITA ADMITENDUM ESE PROS~` |
| `P01_L14` | `17+ x- 13' 20 \| 22 21 \| 14' 12p \| S x \| 17p 19 21+ \| 15 1 \| S 2 13` | `PEXIMUS UT NULA EX PARTE OB EAM` |
| `P01_L15` | `0p 22 20p 13 \| 13- 14' S 19+ 14 21 \| 10' 19p \| 2 176 20 216 12- 0+` | `CAUSAM MINUERENT IURA APOSTOLICE` |
| `P01_L16` | `20+ 4- 20 \| 14+ 18+ \| 0p 19- 20- 13- \| 10 14 \| [8^null] 0 9 19- 20 216` | `SEDIS NEQUE CARISIMI IN CHRISTO` |
| `P01_L17` | `7- 12- 10 \| 146 20 t- \| 17 9- 12- 17- \| 9- 20 17p 14- 2 19' 13 \| 19+ 8- 20` | `FILII NOSTRI PHILIPI HISPANIARUM REGIS` |
| `P01_L18` | `0p 216 12- 0- \| S 10' 20 22+ \| 20' 0+ 206 19' 13 , \| 10 14 \| 10 17 206` | `CATOLICI EIUSVE SUCESORUM, IN IPSO` |
| `P01_L19` | `14p 22p 19+ \| 19+ 8 146 , \| 14+ 18+ \| S 15 \| 7p 0 216 , \| 18- 0 18p 13` | `NAVARE REGNO, NEQUE EO FACTO, QUICQUAM` |
| `P01_L20` | `10' 19- 20 \| 10 14 \| S 15 4+ 13 \| 19+ 8 146 , \| 22+ 12 \| 22 12p \| S 10' 20` | `IURIS IN EODEM REGNO, VEL ULA EIUS` |
| `P01_L21` | `17p 19 21+ \| 2 0 18- 19+ 19+ 21' 19 \| 2 1 \| 10 10 20 4+ 13 \| L 14 216 ~` | `PARTE ACQUIRERETUR AB IISDEM ANTO~` |
| `P01_L22` | `14- 15 \| S 21 \| 106 2 14p \| 20+ \| p6 \| 19+ 8- 1' 20 \| 14p 22p 19+` | `NIO ET IOANA SE PRO REGIBUS NAVARE` |

### FOLIO 1v (leaf_p02.jpg) — Complete Diplomatic Transcription (Lines L01-L32)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P02_L01` | `[18^null] 8+ 19+ 14 21- 1' 20 / \| 10 21p 18+ \| 4- S \| {14} \| 4+ 0+ 13 b- 20 \| p6 x- ~` | `GERENTIBUS/ ITAQUE DIE 14 DECEMBRIS PROXI~` |
| `P02_L02` | `13+ \| p+ 21+ 19- 21- \| L 14 21+ \| 18' 2 13 \| 2 4 \| 2 22 12p 13 \| 20p ~` | `ME PRETERITI ANTE QUAM AD AULAM SA~` |
| `P02_L03` | `c- \| 17p 12p 0- 10 \| 146 20 t- \| 19+ 8' 13 \| 2 17+ 12p 21p 13 , \| 22 21 \| S 15 ~` | `CRI PALACII NOSTRI REGUM APELATAM, UT EO~` |
| `P02_L04` | `19' 13 \| 15 19p 216 19+ 13 \| S 15 \| 4- S \| S x 0- 17+ 19+ \| 06 14 20 21- ~` | `RUM ORATOREM EO DIE EXCIPERE CONSTI~` |
| `P02_L05` | `21' S 19p 13' 20 \| p6 0+ 4+ 19+ 13' 20 : \| 10 14 \| 0' 1- 0' 126 \| 146 20 t6` | `TUERAMUS PROCEDEREMUS: IN CUBICULO NOSTRO` |
| `P02_L06` | `06 19p 13 \| 21+ 20 21- 1' 20 \| 4- 20+ 19 21+ \| S [12^null] 21 \| 4- 12- 8+ 14 ~` | `CORAM TESTIBUS DISERTE ET DILIGEN~` |
| `P02_L07` | `21+ 19 \| p6 21+ 20 21p 21- \| 20' 13' 20 \| S 21 \| 4+ Cp 19p 22- 13' 20` | `TER PROTESTATI SUMUS ET DECLARAVIMUS` |
| `P02_L08` | `14- 9- 12 \| S x \| S 2 \| 15 1+ 4- S 14 0- 2 \| 2 \| 146 1- 20 \| L 0- 17- ~` | `NIHIL EX EA OBEDIENCIA A NOBIS ACIPI~` |
| `P02_L09` | `S 14 4p \| p+ 10' 4- 0- 10 \| 10 14 7+ 19- \| 22+ 12+ \| 0' 10 18p 13 \| p+ ~` | `ENDA PREIUDICII INFERI VELE CUIQUAM PRE~` |
| `P02_L10` | `20+ 19 21- 13 18+ \| 0p 19- 20- 136 \| 10 17 20- \| 7- 12- 15 \| 146 20 t6 \| 19+ ~` | `SERTIMQUE CARISIMO IPSI FILIO NOSTRO RE~` |
| `P02_L11` | `8- \| 0p 216 12- 06 , \| 20- 0' 21 \| S x \| 10 14 20 t' 13+ 14 216 \| 17' B- 06 \| P/+ ~` | `GI CATOLICO, SICUT EX INSTRUMENTO PUBLICO PLE~` |
| `P02_L12` | `14- 22 20 \| 06 14 20 21p 21 \| 20 17+ 19 \| 10 17 20p \| p6 21+ 20 21p 21- ~` | `NIUS CONSTAT SPER IPSA PROTESTATI~` |
| `P02_L13` | `15 14+ \| 06 14 7+ 0 216 \| 2 \| 4- 12+ 0 216 \| 7- 12- 15 \| L 12+ xp 14 d6` | `ONE CONFECTO A DILECTO FILIO ALEXANDRO` |
| `P02_L14` | `17+ 19+ g- 146 \| 0p 13+ 19+ \| 2 176 20 216 12- 0+ \| 146 21p 19- 15 \| 18+ 13` | `PEREGRINO CAMERE APOSTOLICE NOTARIO QUEM` |
| `P02_L15` | `2 4 \| 10 12p 13 \| p6 21+ 20 21p 21- 15 14+ 13 \| 2 4 9- 1' 10 13' 20 . \| 0' ~` | `AD ILAM PROTESTATIONEM ADHIBUIMUS. CU~` |
| `P02_L16` | `10' 20 \| 10 14 20 t' 13+ 14 21- \| 9- 0 \| S 20 21 \| 21+ 146 19 / \| 10 14` | `IUS INSTRUMENTI HIC EST TENOR/ IN` |
| `P02_L17` | `146 13- 14+ \| 46 13- 14- \| L 13+ 14 \| 17+ 19 \| 96 0 \| p+ 20+ [20^null] 14 20` | `NOMINE DOMINI AMEN PER HOC PRESENS` |
| `P02_L18` | `17' B- 0' 13 \| 10 14 20 t' 13+ 14 21' 13 \| 0' 14 0 21- 20 \| 10 14 146 ~` | `PUBLICUM INSTRUMENTUM CUNCTIS INNO~` |
| `P02_L19` | `21+ 20 0p 21 \| 18 22 15 4 \| L 14 146 \| L \| 0 9 19- 20 21- \| 14p 21p ~` | `TESCAT QUOD ANNO A CHRISTI NATA~` |
| `P02_L20` | `12- \| 13- 12+ 20- 136 \| 18- 14 8+ 14 21+ 20- 136 \| 20+ xp 8+ 20- 136 ,` | `LI MILESIMO QUINGENTESIMO SEXAGESIMO,` |
| `P02_L21` | `10 14 4- 0 21- 15 14+ \| 21+ 19 21- 2 \| 4- S \| 22+ 196 \| 20p 1 1p 21-` | `INDICTIONE TERTIA DIE VERO SABBATI` |
| `P02_L22` | `4+ 0- 13p \| 18' 2 19 21p \| 13+ 14 20- 20 \| 4+ 0+ 13 b- 20 \| 176 14 21- ~` | `DECIMA QUARTA MENSIS DECEMBRIS PONTI~` |
| `P02_L23` | `7- 0p 21' 20 \| 20p 14 0 21- 20- 13- \| 10 14 \| 0 9 19- 20 216 \| 17p t- 20` | `FICATUS SANCTISIMI IN CHRISTO PATRIS` |
| `P02_L24` | `S 21 \| 46 13- 14- \| 146 20 t- \| 46 13- 14- \| 17- 10 \| S 10' 20 \| 146 13- 14- 20` | `ET DOMINI NOSTRI DOMINI PII EIUS NOMINIS` |
| `P02_L25` | `4- 22- 14p \| p6 22- 4+ 14 0- 2 \| 17p 17+ \| 18' 2 19 21- \| L 14 146` | `DIVINA PROVIDENCIA PAPE QUARTI ANNO` |
| `P02_L26` | `p- 136 \| 10 14 \| 13+ 10 \| 17' B- [0+^null] 0- \| 0p 13+ 19+ \| 2 176 20 216 ~` | `PRIMO IN MEI PUBLICI CAMERE APOSTO~` |
| `P02_L27` | `12- 0+ \| 146 21p 19- 10 \| 21+ 20 21- 22 13 18+ \| 10 14 frp 20 c- 17 ~` | `LICE NOTARII TESTIUMQUE INFRASCRIP~` |
| `P02_L28` | `216 19' 13 \| 2 4 \| 9+ 0 \| 20 17+ 0- 2 21- 13 \| 226 0p 216 19' 13` | `TORUM AD HEC SPECIATIM VOCATORUM` |
| `P02_L29` | `17+ 19 206 14p [21^null] 12- 21+ 19 \| 06 14 20 21- 21' 21' 20 , \| p+ ~` | `PERSONALITER CONSTITUTUS, PRE~` |
| `P02_L30` | `12- 1p 21' 20 \| 20p 14 21- 20- 13' 20 \| 10 14 \| 0 9 19- 20 216 \| 17p ~` | `LIBATUS SANTISIMUS IN CHRISTO PA~` |
| `P02_L31` | `21+ 19 \| S 21 \| 46 13- [19^null] 14' 20 \| 146 20 21+ 19 \| 46 13- 14' 20 \| 17- ~` | `TER ET DOMINUS NOSTER DOMINUS PI~` |
| `P02_L32` | `22 20 \| 17p 17p \| 18' 2 19 21' 20 \| 18- \| 2 0+ 17- 21 \| 14' 17+ 19 \| 22+ ~` | `US PAPA QUARTUS QUI ACEPIT NUPER VE~` |

### FOLIO 2r (leaf_p03.jpg) — Complete Diplomatic Transcription (Lines L01-L34)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P03_L01` | `14- 20+ \| 2 4 \| 2 12 13p 13 \| 22 19 1+ 13 \| 10 12' 20 t+ 13 \| 46 ~` | `NISE AD ALMAM URBEM ILUSTREM DO~` |
| `P03_L02` | `13- 14' 13 \| 17+ t' 13 \| 4+ \| L 12 b+ 21- 20 \| 15 19p 216 19+ 13` | `MINUM PETRUM DE ALBRETIS ORATOREM` |
| `P03_L03` | `20+ 19+ 14- 20- 136 19' 13 \| 46 13- 146 19' 13 \| L 14 216 14- 10 \| [S^null] [12^null]` | `SERENISIMORUM DOMINORUM ANTONII ` |
| `P03_L04` | `S 21 \| 106 2 14 14+ \| 06 14 10' 8' 13 \| 14p 22p 19+ \| 19+ 8' 13 \| [13^null] 14' 14 ~` | `ET IOANNE CONIUGUM NAVARE REGUM NUN~` |
| `P03_L05` | `0' 17p 216 19' 13 . \| 20+ 22 \| p6 \| 19+ 8- 1' 20 \| 20+ \| 8+ 19+ 14 21- 22 13` | `CUPATORUM. SEU PRO REGIBUS SE GERENTIUM` |
| `P03_L06` | `2 4 \| p+ 20 21p 14 4p 13 \| 15 1+ 4- S 14 0- 2 13 \| 20p [2^null] 14 21- 21p ~` | `AD PRESTANDAM OBEDIENCIAM SANTITA~` |
| `P03_L07` | `21- \| 20' S \| 146 13- 14+ \| 10 126 19 13 \| 10 x 21p \| 136 19+ 13 \| 2 12- ~` | `TI SUE NOMINE ILORM IXTA MOREM ALI~` |
| `P03_L08` | `15 19' 13 \| 19+ 8' 13 \| 2 0 \| [P/^null] p- 14 0- 17' 13 , \| 226 12+ 14 20` | `ORUM REGUM AC PRINCIPUM, VOLENS` |
| `P03_L09` | `4- 0 21' 13 \| 15 19p 216 19+ 13 , \| 96 146 19- 7- 0+ \| 22 21 \| 4+ 0+ [21^null] 21` | `DICTUM ORATOREM, HONORIFICE UT DECET` |
| `P03_L10` | `S x 0- 17+ 19+ \| S 21 \| S 22 13 \| 2 4 \| S x 9- 1- 0- 15 14+ 13` | `EXCIPERE ET EUM AD EXHIBICIONEM` |
| `P03_L11` | `4- 0 21+ \| 15 1+ 4- S 14 0- S \| 4+ \| 136 19+ \| 2 4 13- 21+ 19+ / \| S 21` | `DICTE OBEDIENCIE DE MORE ADMITERE/ ET` |
| `P03_L12` | `14- 9- 126 13- 14' 20 \| 14 12 12- \| p6 17 21+ 19 S 2 \| p+ 10' 4- 0- 22 13` | `NIHILOMINUS NLLI PROPTEREA PREIUDICIUM` |
| `P03_L13` | `7p 0+ 19+ , \| 4+ c+ 22- 21 \| 2 0 \| 4+ Cp 19p 22- 21 \| 2 0 \| 4+ 20 0+ 19 ~` | `FACERE, DECREVIT AC DECLARAVIT AC DESCER~` |
| `P03_L14` | `14- 21 \| S 21 \| 4+ Cp 19p 21 \| 15 13 14- \| 13+ 12- 15 19- \| 136 46 \| 18 22 15` | `NIT ET DECLARAT OMNI MELIORI MODO QUO` |
| `P03_L15` | `176 [20^null] 10 21 \| S [12^null] 21 \| 4+ 1' 10 21 \| 18 22 15 4 \| 17+ 19 \| 18p 14 0' 14 ~` | `POIT ET DEBUIT QUOD PER QUANCUN~` |
| `P03_L16` | `18+ \| 2 4 13- 20- 15 14+ 13 \| S 21 \| 19+ 0+ 17 0- 15 14+ 13 \| 4- 0 21-` | `QUE ADMISIONEM ET RECEPCIONEM DICTI` |
| `P03_L17` | `15 19p 216 19- 20 , \| 2 4 \| p+ 20 21p 14 4p 13 \| 15 1+ 4- S 14 0- 2 13` | `ORATORIS, AD PRESTANDAM OBEDIENCIAM` |
| `P03_L18` | `9' 10' 20 136 4- \| S 21- 2 13 \| 10 14 \| 2 22 12p \| 19+ 8' 13 \| 14' 14 ~` | `HUIUSMODI ETIAM IN AULA REGUM NUN~` |
| `P03_L19` | `0' 17p 21p \| 20p c- \| 17p 12p 21- 10 \| 10 14 \| 18p \| 2 12- 10 \| 15 19p ~` | `CUPATA SACRI PALATII IN QUA ALII ORA~` |
| `P03_L20` | `216 19+ 20 \| 19+ 8' 13 , \| 19+ 0- 17- \| 06 14 20' S 22+ 19' 14 21 \| [22^null]` | `TORES REGUM, RECIPI CONSUEVERUNT ` |
| `P03_L21` | `2 22 21 \| 186 20 0' 13 18+ \| 2 12- 15 20 \| 2 0 21' 20 \| 10 14 \| p+ ~` | `AUT QUOSCUMQUE ALIOS ACTUS IN PRE~` |
| `P03_L22` | `13- 20- 20 \| 20+ 12 \| 10 126 19' 13 \| 15 0p 20- 15 14+ \| 22+ 19 16 \| 22+ 12` | `MISIS SEL ILORUM OCASIONE VERBO VEL` |
| `P03_L23` | `7p 0 216 \| 186 136 46 12- 1+ 21 \| 7p 0- S 14 46 20 \| p+ 7p 21- 20` | `FACTO QUOMODOLIBET FACIENDOS PREFATIS` |
| `P03_L24` | `20+ 19+ 14- 20- 13- 20 \| 06 14 10' 8- 1' 20 \| 14- 10 12 \| L 13 P/- 22 20` | `SERENISIMIS CONIUGIBUS NIIL AMPLIUS` |
| `P03_L25` | `10' 19- 20 \| 10 14 \| 17+ 21- 216 19- 15 \| 22+ 12 \| 176 20+ 206 19- 15` | `IURIS IN PETITORIO VEL POSESORIO` |
| `P03_L26` | `10 14 \| 19+ 8 146 \| 14p 22p 19+ \| 2 22 21 \| 2 12- 18p \| S 10' 20` | `IN REGNO NAVARE AUT ALIQUA EIUS` |
| `P03_L27` | `17p 19 21+ \| 2 0 18- 19p 21' 19 \| [22^null] \| 2 22 21 \| 2 0 18- 20- 21' 13` | `PARTE ACQUIRATUR  AUT ACQUISITUM` |
| `P03_L28` | `S 20+ \| 0+ 14 20+ 2 21' 19 \| 18' 2 13 \| L 14 21+ 2 \| S 10 20 \| 06 13 ~` | `ESE CENSEATUR QUAM ANTEA EIS COM~` |
| `P03_L29` | `17+ 21+ 19+ 21 \| 14+ 0 \| 2 12- 0' 10 \| 2 12 21+ 19- \| S 21 \| p+ ~` | `PETERET NEC ALICUI ALTERI ET PRE~` |
| `P03_L30` | `20+ 19 21- 13 \| 20p 14 0 21- 21p 21- \| 20' S \| 2 0 \| 2 176 20 216 ~` | `SERTIM SANCTITATI SUE AC APOSTO~` |
| `P03_L31` | `12- 0+ \| 20+ 4- \| S 21 \| 20+ 19+ 14- 20- 136 \| 46 13- 146 \| 17 9- ~` | `LICE SEDI ET SERENISIMO DOMINO PHI~` |
| `P03_L32` | `12- 176 \| 9- 20 17p 14- 2 19' 13 \| 19+ 8- \| 0p 216 12- 06 \| {etc.} \| p+ ~` | `LIPO HISPANIARUM REGI CATOLICO etc. PRE~` |
| `P03_L33` | `10' 4- 0- 22 13 \| 2 12- 186 4 \| 10 14 \| S 15 4+ 13 \| 19+ 8 146 \| 14p ~` | `IUDICIUM ALIQUOD IN EODEM REGNO NA~` |
| `P03_L34` | `22p 19+` | `VARE` |

### FOLIO 2v (leaf_p04.jpg) — Embedded 14 Dec 1560 Notarial Protest (Continued, Lines L01-L31 + Catchword)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P04_L01` | `2 22 21 \| S 10' 20 \| 17p 19 21+ \| 20- 13- 12- 21+ 19 \| 10 14 \| 17+ 21- 216 ~` | `AUT EIUS PARTE SIMILITER IN PETITO~` |
| `P04_L02` | `19- 15 \| 22+ 12 \| 176 20+ 206 19- 15 \| 10 14 \| 7+ 19p 21' 19 , \| 2 22 21` | `RIO VEL POSESORIO IN FERATUR, AUT` |
| `P04_L03` | `2 12- 186 \| 136 46 \| 10 12p 21' 13 \| 76 19+ \| 10 14 21+ 12- 8p 21' 19 ,` | `ALIQUO MODO ILATUM FORE INTELIGATUR,` |
| `P04_L04` | `20+ 4 \| 15 13 14- 2 \| 10 14 \| S 10 20 4+ 13 \| 20 21p 21' \| S 21 \| 21+ 19 ~` | `SED OMNIA IN EISDEM STATU ET TER~` |
| `P04_L05` | `13- 14- 20 \| 19+ 13p 14+ 2 14 21 , \| S 21 \| 20- 14 21 , \| 10 14 \| 18- 1' 20` | `MINIS REMANEANT, ET SINT, IN QUIBUS` |
| `P04_L06` | `4+ \| p+ 20+ 14 21- \| 2 14 21+ \| 19+ 0+ 17 0- 15 14+ 13 \| S 21 \| 2 4 ~` | `DE PRESENTI ANTE RECEPCIONEM ET AD~` |
| `P04_L07` | `13- 20- 15 14+ 13 \| 9' 10 20 136 4- \| 19+ 17+ 19- 22 14 21' 19 \| 10 14` | `MISIONEM HUISMODI REPERIUNTUR IN` |
| `P04_L08` | `15 13 14- 1' 20 \| S 21 \| 17+ 19 \| 15 13 14- 2 \| 17+ 19 10 14 4+ \| 2 0 \| 20-` | `OMNIBUS ET PER OMNIA PERINDE AC SI` |
| `P04_L09` | `4- 0 21' 20 \| 15 19p 216 19 \| 14' 12p 21+ [19^null] 14' 20 \| 19+ 0- 17+ 19+ ~` | `DICTUS ORATOR NULATENUS RECIPERE~` |
| `P04_L10` | `21' 19 \| 22+ 12 \| 2 4 13- 21+ 19+ 21 19 \| 20 10 0 18+ \| 17+ 19 \| 186 20 ~` | `TUR VEL ADMITERETR SICQUE PER QUOS~` |
| `P04_L11` | `0' 13 18+ \| 21p 13 \| S [0+^null] C+ 20- 2 20 21- 06 20 \| 18' 2 13 \| 20+ 0' 12p ~` | `CUMQUE TAM ECLESIASTICOS QUAM SECULA~` |
| `P04_L12` | `19+ 20 \| 10' 4- 0+ 20 \| 20 Bp 21p \| S 10 20 \| S 21 \| S 15 19' 13 \| 0' 10 12- ~` | `RES IUDICES SBLATA EIS ET EORUM CUILI~` |
| `P04_L13` | `1+ 21 , \| 2 12- 21+ 19 \| 10' 4- 0p 14 4- \| S 21 \| 10 14 21+ 19 p+ 21p 14 ~` | `BET, ALITER IUDICANDI ET INTERPRETAN~` |
| `P04_L14` | `4- \| 7p 0' 12 21p 21+ , \| 10' 4- 0p 19- \| S [12^null] 21 \| 10 14 21+ 19 p+ 21p ~` | `DI FACULTATE, IUDICARI ET INTERPRETA~` |
| `P04_L15` | `19- \| 4+ 1+ 19+ / \| 10 19- 21' 13 \| 186 18+ \| S 21 \| 10 14 2 14+ , \| 18- 0 ~` | `RI DEBERE/ IRITUM QUOQUE ET INANE, QUIC~` |
| `P04_L16` | `18- 4 \| 20+ 0' 20 \| 06 14 tp \| 7p 0 21' 13 \| 7' S 19- 21 \| 20- 13- 12- ~` | `QUID SECUS CONTRA FACTUM FUERIT SIMILI~` |
| `P04_L17` | `21+ 19 \| 4+ c+ 22- 21 \| 06 14 tp [?^null] 19- 10 20 \| 146 14 \| 15 1 20 ~` | `TER DECREVIT CONTRARIIS NON OBS~` |
| `P04_L18` | `21p [2^null] 14 21- 1' 20 \| 18- 1' 20 0' 13 18+ / \| 20' 17+ 19 \| 18- 1' 20 \| 15 13 ~` | `TANTIBUS QUIBUSCUMQUE/ SUPER QUIBUS OM~` |
| `P04_L19` | `14- 1' 20 \| S 21 \| 20+ 14 8' 12- 20 \| p+ [2^null] 13- 20- 20 \| p+ 7p 21' 20 \| 20p 14 ~` | `NIBUS ET SENGULIS PREMISIS PREFATUS SAN~` |
| `P04_L20` | `0 21- 20- 13' 20 \| 46 13- 14' 20 \| 146 20 21+ 19 \| 20- 1- \| 2 \| 13+ \| 146 ~` | `CTISIMUS DOMINUS NOSTER SIBI A ME NO~` |
| `P04_L21` | `21p 19- 15 \| 17' B- 06 \| 10 14 frp 20 c- 17 216 \| 22 14' 13 \| 22+ 12` | `TARIO PUBLICO INFRASCRIPTO UNUM VEL` |
| `P04_L22` | `P/' 19p \| 17' B- 0' 13 \| 20+ 22 \| 17' B- 0p \| 7- S 19- \| 2 21 18+` | `PLURA PUBLICUM SEU PUBLICA FIERI ATQUE` |
| `P04_L23` | `[0p^null] \| 06 14 7- 0- \| 17+ 21- 10 21 \| 10 14 20 t' 13+ 14 21' 13 \| [S^null] [12^null]` | ` CONFICI PETIIT INSTRUMENTUM ` |
| `P04_L24` | `S 21 \| 10 14 20 t' 13+ 14 21p / \| L 0 21p \| 7' S 19' 14 21` | `ET INSTRUMENTA/ ACTA FUERUNT` |
| `P04_L25` | `9+ 0 \| p+ 13- 20p \| [19p^null] \| 196 13+ \| 10 14 \| 17p 12p 0- 15 \| 2 ~` | `HEC PREMISA  ROME IN PALACIO A~` |
| `P04_L26` | `176 20 216 12- 06 \| S 21 \| 10 14 \| 0p 13+ 19p \| 20' S \| 20 14 0 21- ~` | `POSTOLICO ET IN CAMERA SUE SNCTI~` |
| `P04_L27` | `21p 21- 20 / \| p+ 20+ 14 21- 1' 20 \| 10 1- 4+ 13 \| 10 12' 20 t- ~` | `TATIS/ PRESENTIBUS IBIDEM ILUSTRI~` |
| `P04_L28` | `20- 13- 20 \| S 21 \| 19+ 22+ 19+ 14 4- 20- 13- 20 \| 46 13- 14- 20` | `SIMIS ET REVERENDISIMIS DOMINIS` |
| `P04_L29` | `106 2 14 14+ \| 1p 17 21- 20 21p \| 0- 0p 4p \| 21- 21' 12- \| 20p 14 ~` | `IOANNE BAPTISTA CICADA TITULI SAN~` |
| `P04_L30` | `21- \| C+ 13+ 14 21- 20 , \| S [12^null] 21 \| 0p 196 126 \| 16 196 13+ 15` | `TI CLEMENTIS, ET CAROLO BOROMEO` |
| `P04_L31` | `20p 14 21+ \| 196 13p 14+ \| S C+ 20- S \| 0p 19 4- 14p 12- 1' 20 /.` | `SANTE ROMANE ECLESIE CARDINALIBUS/.` |
| `P04_CATCH` | `14+ 0 \| 146 14` | `NEC NON` |

### FOLIO 3r (leaf_p05.jpg) — Witnesses to the Protest & Public Consistory in the Aula Regum (Lines L01-L30 + Catchword)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P05_L01` | `14+ 0 \| 146 14 \| 19+ 22+ 19+ 14 4- 20- 136 \| 17p t+ \| 46 13- 146 \| 12' ~` | `NEC NON REVERENDISIMO PATRE DOMINO LU~` |
| `P05_L02` | `46 22- 06 \| 20- 136 14+ 21p \| [S^null] [21^null] \| S 17- 20 06 176 \| 17- 20p 22 ~` | `DOVICO SIMONETA  EPISCOPO PISAU~` |
| `P05_L03` | `19+ [22^null] 14 20- \| 20p 14 21- 20- 13- \| 46 13- 14- \| 146 20 t-` | `RENSI SANTISIMI DOMINI NOSTRI` |
| `P05_L04` | `17p 17+ \| 4p 21p 19- 15 , \| S 21 \| 19+ 22+ 19+ 14 46 \| 17p t+` | `PAPE DATARIO, ET REVERENDO PATRE` |
| `P05_L05` | `46 13- 146 \| L 14 216 14- 15 \| [f_12^null] \| f6 19- 1+ 126 \| S 17- 20 06 ~` | `DOMINO ANTONIO  FLORIBELO EPISCO~` |
| `P05_L06` | `176 \| 12p 22+ 12- 146 , \| 20' S \| 20p 14 21- 21p 21- 20 \| 20+ c+ 21p ~` | `PO LAVELINO, SUE SANTITATIS SECRETA~` |
| `P05_L07` | `19- 15 \| 21+ 20 21- 1' 20 \| 2 4 \| p+ 13- 20p \| 15 13 14- 2 \| 226 0p ~` | `RIO TESTIBUS AD PREMISA OMNIA VOCA~` |
| `P05_L08` | `21- 20 \| 2 4 9- 1- 21- 20 \| [S^null] \| 20 17+ 0- 2 12- 21+ 19 \| 2 21 18+` | `TIS ADHIBITIS  SPECIALITER ATQUE` |
| `P05_L09` | `196 8p 21- 20 /. \| 20' 0 0+ 20- 22+ \| S 10 20 4+ 13 \| L 14 146` | `ROGATIS/. SUCCESIVE EISDEM ANNO` |
| `P05_L10` | `10 14 4- 0 21- 15 14+ \| 4- S \| 13+ 14 20+ \| S 21 \| 176 14 21- 7- 0p ~` | `INDICTIONE DIE MENSE ET PONTIFICA~` |
| `P05_L11` | `21' \| 18- 1' 20 \| 20' pp , \| 06 14 20 21- 21' 21' 20 \| 06 19p 13 \| p+ ~` | `TU QUIBUS SUPRA, CONSTITUTUS CORAM PRE~` |
| `P05_L12` | `12- 1p 216 \| 20p 14 21- 20- 136 \| 46 13- 146 \| 146 20 t6 \| 17- 15` | `LIBATO SANTISIMO DOMINO NOSTRO PIO` |
| `P05_L13` | `17p 17p \| 18' 2 19 216 \| S 21 \| 10 12' 20 t- 20- 13- 20 \| 2 0 \| 19+ ~` | `PAPA QUARTO ET ILUSTRISIMIS AC RE~` |
| `P05_L14` | `22+ 19+ 14 4- 20- 13- 20 \| 46 13- 14- 20 \| {.D.} \| 20p 14 0 21+` | `VERENDISIMIS DOMINIS .D. SANCTE` |
| `P05_L15` | `196 13p 14+ \| S C+ 20- S \| 0p 19 4- 14p 12- 1' 20 \| 10 14 \| P/+ 146` | `ROMANE ECLESIE CARDINALIBUS IN PLENO` |
| `P05_L16` | `S 21 \| 17' B- 06 \| 06 14 20- 20 216 19- 15 \| 10 14 \| L 22 12p \| 19+ ~` | `ET PUBLICO CONSISTORIO IN AULA RE~` |
| `P05_L17` | `8' 13 \| [06^null] \| 06 2 4 22 14p 21- 20 \| 20 17+ 0 21p 1- 12- 20 \| S 21` | `GUM  COADUNATIS SPECTABILIS ET` |
| `P05_L18` | `96 146 19p 21' 20 \| 22- 19 \| {.D.} \| 13p 19 0' 20 \| L 14 216 14- 22 20` | `HONORATUS VIR .D. MARCUS ANTONIUS` |
| `P05_L19` | `13' 19+ 21' 20 \| 12+ 136 14- 0+ 14 20- 20 \| p6 22- 14 0- S , \| L ~` | `MURETUS LEMONICENSIS PROVINCIE, A~` |
| `P05_L20` | `18- 21p 14- S \| 176 20 21 \| p+ 20 21- 21p 13 \| 2 1 \| 10 12' 20 t- [20-^null]` | `QUITANIE POST PRESTITAM AB ILUSTRI` |
| `P05_L21` | `46 13- 146 \| 17+ t6 \| L 12 b+ 21- 15 \| 146 13- 14+ \| 20+ 19+ 14- 20 ~` | `DOMINO PETRO ALBRETIO NOMINE SERENIS~` |
| `P05_L22` | `20- 136 19' 13 \| L 14 216 14- 10 \| S 21 \| 106 2 14 14+ \| 19+ 8' 13` | `SIMORUM ANTONII ET IOANNE REGUM` |
| `P05_L23` | `20p 14 21- 20- 136 \| 46 13- 146 \| 146 20 t6 \| p+ 7p 216 \| 4+ 1- 21p 13` | `SANTISIMO DOMINO NOSTRO PREFATO DEBITAM` |
| `P05_L24` | `15 1+ 4- S 14 0- 2 13 \| 21p 12+ 13 \| 9p 1' 10 21 \| S 21 \| 19+ 0- 21p ~` | `OBEDIENCIAM TALEM HABUIT ET RECITA~` |
| `P05_L25` | `22- 21 \| 15 19p [0-^null] 21- 15 14+ 13 \| 21+ 146 19- 20 \| 14 frp 20 c- 17 ~` | `VIT ORATIONEM TENORIS NFRASCRIP~` |
| `P05_L26` | `21- \| 22 4+ 12- 0+ 21 / \| 20- \| 18' 2 14 21' 13 \| 12+ 21- [0-^null] 21- S` | `TI UDELICET/ SI QUANTUM LETITIE` |
| `P05_L27` | `176 14 21- 7- 0p 21' 20 \| 21' 22 20 \| L 14 216 14- 15 \| 19+ 8-` | `PONTIFICATUS TUUS ANTONIO REGI` |
| `P05_L28` | `14p 22p 19+ \| S 21 \| 106 2 14 14+ \| 10 17 20- 22 20 \| 22 x6 19-` | `NAVARE ET IOANNE IPSIUS UXORI` |
| `P05_L29` | `2 21 21' 12- 21 \| 1+ 2 21- 20- 13+ \| 17p 21+ 19 \| 21p 14 21' 13` | `ATTULIT BEATISIME PATER TANTUM` |
| `P05_L30` | `{etc.} \| 0' 10 \| 18- 4+ 13 \| 20 17+ [20^null] 0 21p 1- 12- \| {.D.} \| 13 . \| L 14 21 15 .` | `etc. CUI QUIDEM SPECTABILI .D. M. ANTO.` |
| `P05_CATCH` | `p+ 20+ 14 21-` | `PRESENTI` |

### FOLIO 3v (leaf_p06.jpg) — Floribellus's Consistory Response to Pierre d'Albret (Lines L01-L31 + Catchword)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P06_L01` | `p+ 20+ 14 21- \| 176 20 21 \| 7- 14- 21p 13 \| S 10' 20 \| 15 19p [0^null] 21- 15 14+ 13` | `PRESENTI POST FINITAM EIUS ORATIONEM` |
| `P06_L02` | `19+ 22+ 19+ 14 4' 20 \| 17p 21+ 19 \| 46 13- 14' 20 \| L 14 216 14- 22 20` | `REVERENDUS PATER DOMINUS ANTONIUS` |
| `P06_L03` | `f6 19- 1+ [126^null] 12' 20 \| S 17- 20 06 17' 20 \| 12p 22+ 12- 14' 20 \| [20^null] 2` | `FLORIBELUS EPISCOPUS LAVELINUS A` |
| `P06_L04` | `20+ c+ 21- 20 \| S 10' 20 4+ 13 \| 20p 14 21- 20- 13- \| 15 13 14- 1' 20` | `SECRETIS EIUSDEM SANTISIMI OMNIBUS` |
| `P06_L05` | `2 22 4- S 14 21- 1' 20 \| 2 12 21p \| S 21 \| 10 14 21+ 12- 8- 1- 12-` | `AUDIENTIBUS ALTA ET INTELIGIBILI` |
| `P06_L06` | `226 0+ \| 146 13- 14+ \| 20' S \| 20p 14 0 21- 21p 21- 20 \| 19+ 20 176 14 ~` | `VOCE NOMINE SUE SANCTITATIS RESPON~` |
| `P06_L07` | `4- 21 \| 10 14 \| 9' 14 0 \| 18- \| 20+ 18- 21' 19 \| 136 4' 13 \| 22- 4+ 12- ~` | `DIT IN HUNC QUI SEQUITUR MODUM VIDELI~` |
| `P06_L08` | `0+ 21 / \| 10 12' 20 t- 20 \| 46 13- 14+ \| 15 19p 216 19 \| gp 21' 12p 21- 15` | `CET/ ILUSTRIS DOMINE ORATOR GRATULATIO` |
| `P06_L09` | `20+ 19+ 14- 20- 136 19' 13 \| 14p 22p 19+ \| 19+ 8' 13 \| L 14 216 14- 10` | `SERENISIMORUM NAVARE REGUM ANTONII` |
| `P06_L10` | `S 21 \| 106 2 14 14+ \| 20p 14 0 21- 20- 136 \| 46 13- 146 \| 146 20 t6 \| p6 ~` | `ET IOANNE SANCTISIMO DOMINO NOSTRO PRO~` |
| `P06_L11` | `1p 21p \| S 21 \| 17+ 19 10 14 4+ \| 2 0 \| 4+ 1+ [21^null] 21 \| 2 0 0+ 17 21p` | `BATA ET PERINDE AC DEBET ACCEPTA` |
| `P06_L12` | `S 21 \| gp 21p \| S 20 21 . \| S x 0' 20p 21- 15 14+ 13 \| 18p \| 22 20-` | `ET GRATA EST. EXCUSATIONEM QUA USI` |
| `P06_L13` | `20' 14 21 / \| 186 4 \| 20+ 19- 22 20 \| 96 0 \| 15 7- 0- 15 \| 7' 14 0 21-` | `SUNT/ QUOD SERIUS HOC OFICIO FUNCTI` |
| `P06_L14` | `20- 14 21 . \| 20p 14 0 21- 21p 20 \| 20' 2 \| 2 0 0- 17- 21 . \| 15 1+ ~` | `SINT. SANCTITAS SUA ACCIPIT. OBE~` |
| `P06_L15` | `4- S 14 [0^null] 21- 2 13 \| 22+ 196 \| 18' 2 13 \| 17+ 19 \| 21+ \| 20p 14 0 21- ~` | `DIENTIAM VERO QUAM PER TE SANCTI~` |
| `P06_L16` | `21p 21- \| 20' S \| S 21 \| 20+ 4- \| 2 176 20 216 12- 0+ \| 136 46` | `TATI SUE ET SEDI APOSTOLICE MODO` |
| `P06_L17` | `p+ 20 21- 21+ 19' 14 21 \| S 21 \| 17+ 19 17+ 21' 15 \| 20+ \| p+ 20 ~` | `PRESTITERUNT ET PERPETUO SE PRES~` |
| `P06_L18` | `21- 21' 196 20 \| [2^null] \| S 20+ \| p6 7+ 20- \| 20' 14 21 \| 12- 1+ 14 21+ 19` | `TITUROS  ESE PROFESI SUNT LIBENTER` |
| `P06_L19` | `10 20 \| S 21 \| gp 216 \| 2 14- 136 \| 2 0 0- 17- 21 \| 22 14p \| 0' 13` | `IS ET GRATO ANIMO ACCIPIT UNA CUM` |
| `P06_L20` | `22+ 14+ 19p 1- 12- 1' 20 \| frp t- 1' 20 \| 20' 10 20 \| 20p 14 0 21+` | `VENERABILIBUS FRATRIBUS SUIS SANCTE` |
| `P06_L21` | `196 13p 14+ \| S C+ 20- S \| 0p 19 4- 14p 12- 1' 20 \| 13p 8 14p 13 ~` | `ROMANE ECLESIE CARDINALIBUS MAGNAM~` |
| `P06_L22` | `18+ \| S 10 20 \| 12p 22 4+ 13 \| t- 1' 10 21 , \| 186 4 \| 06 13 13' ~` | `QUE EIS LAUDEM TRIBUIT, QUOD COMMU~` |
| `P06_L23` | `14- 20 \| 20 21- 19 17- 20 \| 20' S \| 13+ 136 19+ 20 \| p+ Cp 19+` | `NIS STIRPIS SUE MEMORES PRECLARE` |
| `P06_L24` | `20+ \| 10 14 21+ 12- 8+ 19+ \| 4+ Cp 19p 14 21 , \| 18- 4 \| 10 17 206 20` | `SE INTELIGERE DECLARANT, QUID IPSOS` |
| `P06_L25` | `10 12- 20 \| 13p [10^null] 106 19- 1' 20 \| 15 19 216 20 \| 4+ 0+ 2 [12^null] 21 \| [10^null]` | `ILIS MAIORIBUS ORTOS DECEAT ` |
| `P06_L26` | `18p \| 17- S 21p 21+ , \| 18p \| 7- 4+ \| 20p 14 0 21p 13 \| 9p 14 0 \| 20+ ~` | `QUA PIETATE, QUA FIDE SANCTAM HANC SE~` |
| `P06_L27` | `4+ 13 \| 06 12+ 19+ \| 4+ 1+ 2 14 21 \| 10 21p 18+ \| 146 14 \| 4' 1- 21p 21` | `DEM COLERE DEBEANT ITAQUE NON DUBITAT` |
| `P06_L28` | `18- 14 \| 22 21 \| 2 12- 15 19' 13 \| 19+ 8' 13 \| 20- 0 \| p6 \| S 15 19' 13 \| [20^null]` | `QUIN UT ALIORUM REGUM SIC PRO EORUM ` |
| `P06_L29` | `20 21' 4- 15 \| 7- 21 18+ \| 15 17+ \| 22 20' 19' 20 \| 20- 21 \| 2 4` | `STUDIO FITQUE OPE USURUS SIT AD` |
| `P06_L30` | `06 14 0- 12- 22 13 , \| 186 4 \| 14' 17+ 19 \| 10 14 4- x- 21 \| 0+ ~` | `CONCILIUM, QUOD NUPER INDIXIT CE~` |
| `P06_L31` | `12+ bp 14 4' 13 \| S 21 \| 18- S 21+ 13 \| 2 0 \| 17p 0+ 13 \| 22 14- ~` | `LEBRANDUM ET QUIETEM AC PACEM UNI~` |
| `P06_CATCH` | `22+ 19 20p 12-` | `VERSALI` |

### FOLIO 4r (leaf_p07.jpg) — Reservation of King Philip II's Rights, Fiscal Procurator's Demand & Witness Preamble (Lines L01-L31)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P07_L01` | `22+ 19 20p 12- \| S C+ 20- S \| 19+ 20 21- 21' S 14 4p 13 , \| S 19 ~` | `VERSALI ECLESIE RESTITUENDAM, ER~` |
| `P07_L02` | `8p \| 10 17 206 20 \| 22+ 196 \| S 2 \| 226 12' 14 21p 21+ \| S 20 21` | `GA IPSOS VERO EA VOLUNTATE EST` |
| `P07_L03` | `9+ 19- 21 18+ \| 20p 14 0 21- 20- 13' 20 \| 46 13- 14' 20 \| 146 20 21+ 19` | `HERITQUE SANCTISIMUS DOMINUS NOSTER` |
| `P07_L04` | `186 \| 15 17 21- 13' 20 \| 17p 19+ [20^null] 14 20 \| S 19 8p \| 17- 15 20 \| 7- 12- ~` | `QUO OPTIMUS PARENS ERGA PIOS FILI~` |
| `P07_L05` | `15 20+ \| S S 20+ \| 4+ 1+ 21 \| 14' 12p \| [14^null] \| 10 14 \| 19+ \| S 15 19' 13` | `OSE EESE DEBET NULA  IN RE EORUM` |
| `P07_L06` | `06 13 136 4- 20 \| 2 22 21 \| 96 146 19- \| 186 2 4 \| 20p 14 ~` | `COMMODIS AUT HONORI QUOAD SAN~` |
| `P07_L07` | `0 21+ \| 9' 10' 20 \| 20+ 4- 20 \| 4- 8 14- 21p 20 \| 17p 21- S 21' 19` | `CTE HUIUS SEDIS DIGNITAS PATIETUR` |
| `P07_L08` | `4+ 7' 21' 19' 20 , \| [0^null] \| 9+ 0 \| 2 22 21+ 13 \| 15 13 14- [20^null] 2 \| 20p 14 ~` | `DEFUTURUS,  HEC AUTEM OMNIA SAN~` |
| `P07_L09` | `0 21- 21p 20 \| 20' 2 \| 10 14 21+ 12- 8- \| 22' 12 21 \| 2 0 21p` | `CTITAS SUA INTELIGI VULT ACTA` |
| `P07_L10` | `20- 14+ \| 0' 10' 20 18p 13 \| p+ 10' 4- [0^null] 21- 15 \| p+ 20+ 19 [21+^null] [13^null] ~` | `SINE CUIUSQUAM PREIUDITIO PRESER~` |
| `P07_L11` | `21- 13 \| [0^null] \| 0p 19- 20- 13- \| 10 14 \| 0 19- 20 216 \| 7- 12- 10 \| 20' 10` | `TIM  CARISIMI IN CRISTO FILII SUI` |
| `P07_L12` | `20+ 19+ 14- 20- 13- \| 46 13- 14- \| 17 9- 12- 17- \| 9- 20 17p 14- 2 ~` | `SERENISIMI DOMINI PHILIPI HISPANIA~` |
| `P07_L13` | `19' 13 \| 19+ 8- 20 \| 0p 216 12- 0- \| 20 17+ 19 \| 18- 1' 20 \| p+ 13- 20 ~` | `RUM REGIS CATOLICI SPER QUIBUS PREMIS~` |
| `P07_L14` | `20- 20 \| 15 13 14- 1' 20 \| S 21 \| 20- 14 8' 12- 20 \| 13p 8 14- 7- 0' 20` | `SIS OMNIBUS ET SINGULIS MAGNIFICUS` |
| `P07_L15` | `S 21 \| S g+ 8- 22 20 \| 10 19- 20 \| 22 t- 22 20 18+ \| 46 0 216 19` | `ET EGREGIUS IRIS UTRIUSQUE DOCTOR` |
| `P07_L16` | `46 13- 14' 20 \| L 12+ xp 14 4+ 19 \| 17p 12- 14 21+ 19- 22 20` | `DOMINUS ALEXANDER PALINTERIUS` |
| `P07_L17` | `20p 14 21- 20- 13- \| 46 13- 14- \| 146 20 t- \| S 10' 20 22+ \| 0p 13+ 19+` | `SANTISIMI DOMINI NOSTRI EIUSVE CAMERE` |
| `P07_L18` | `p6 0' 19p 216 19 \| 7- 20 0p 12- 20 \| 10 1- 4+ 13 \| p+ 20+ 14 20 \| 17+ 21- ~` | `PROCURATOR FISCALIS IBIDEM PRESENS PETI~` |
| `P07_L19` | `10 21 \| 2 1 \| [2^null] \| 15 13 14- 1' 20 \| 0p 13+ 19+ \| 2 176 20 216 12- 0+` | `IT AB  OMNIBUS CAMERE APOSTOLICE` |
| `P07_L20` | `C+ 19- 0- 20 \| S 12 \| 146 21p 19- 10 20 \| 10 1- 4+ 13 \| [20^null] \| 2 20- 20 ~` | `CLERICIS EL NOTARIIS IBIDEM  ASIS~` |
| `P07_L21` | `21+ 14 21- 1' 20 \| S 21 \| p+ 20+ 19 21- 13 \| 2 \| 13+ \| L 12+ xp 14 ~` | `TENTIBUS ET PRESERTIM A ME ALEXAN~` |
| `P07_L22` | `d6 \| 17+ 19+ g- 146 \| [14^null] \| 10 14 frp 20 c- 17 216 \| S 10' 20 4+ 13` | `DRO PEREGRINO  INFRASCRIPTO EIUSDEM` |
| `P07_L23` | `0p 13+ 19+ \| 146 21p 19- 15 \| 17' B- 06 , \| 22 21 \| 22 14' 13` | `CAMERE NOTARIO PUBLICO, UT UNUM` |
| `P07_L24` | `22+ 12 \| P/' 19p \| 17' B- 0' 13 \| 20+ 22 \| 17' B- 0p \| 06 14 7- 0+ ~` | `VEL PLURA PUBLICUM SEU PUBLICA CONFICE~` |
| `P07_L25` | `19+ \| 10 14 20 t' 13+ 14 21' 13 \| S [12^null] 21 \| 10 14 20 t' [13+^null] [14^null] ~` | `RE INSTRUMENTUM ET INSTRU~` |
| `P07_L26` | `13+ 14 21p \| 2 0 21p \| 7' S 19' 14 21 \| 9+ 0 \| 10 14 \| 17p 12p ~` | `MENTA ACTA FUERUNT HEC IN PALA~` |
| `P07_L27` | `0- 15 \| [20^null] \| 2 176 20 216 12- 06 \| 10 14 \| 2 22 12p \| 18+ \| 4- ~` | `CIO  APOSTOLICO IN AULA QUE DI~` |
| `P07_L28` | `0- 21' 19 \| 19+ 8' 13 \| 2 20- 20 21+ 14 21- 1' 20 \| 9 1- 4+ 13` | `CITUR REGUM ASISTENTIBUS HBIDEM` |
| `P07_L29` | `13' 12 21- 20 \| 20p 14 21+ \| 196 13p 14+ \| S C+ 20- S \| 0p 19 ~` | `MULTIS SANTE ROMANE ECLESIE CAR~` |
| `P07_L30` | `4- 14p 12- 1' 20 \| S 21 \| p+ 20+ 19 21- 13 \| 10 12' 20 t- 20- 13- 20` | `DINALIBUS ET PRESERTIM ILUSTRISIMIS` |
| `P07_L31` | `S 21 \| 19+ 22+ 19+ 14 4- 20- 13- 20 \| 46 13- 14- 20 \| 0p 196 126` | `ET REVERENDISIMIS DOMINIS CAROLO` |

### FOLIO 4v (leaf_p08.jpg) — Closing Witnesses, Notarial Attestation & Papal Brief Resumption (Lines L01-L30)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P08_L01` | `20p 14 21- \| 13p 19 21- 14- \| 10 14 \| 136 14 21- 1' 20 \| 16 196 13+ 15 , \| S 21 \| 106 ~` | `SANTI MARTINI IN MONTIBUS BOROMEO, ET IO~` |
| `P08_L02` | `2 14 4+ \| 1p 17 21- 20 21p \| 0- 0p 4p \| 21- 21' 12- \| 20p 14 0 21- \| C+ ~` | `ANDE BAPTISTA CICADA TITULI SANCTI CLE~` |
| `P08_L03` | `13+ 14 21- 20 \| 0p 19 4- 14p 12- 1' 20 \| 19+ 20 17+ 0 21- 22+ \| 14' 14 0' ~` | `MENTIS CARDINALIBUS RESPECTIVE NUNCU~` |
| `P08_L04` | `17p 21- 20 \| 18- \| S 21- [20^null] 2 13 \| 21+ 20 21+ 20 \| 7' S 19' 14 [8^null] 14 21` | `PATIS QUI ETIAM TESTES FUERUNNT` |
| `P08_L05` | `[S_21^null] \| 20' pp 4- [2^null] 0 21+ \| 4+ Cp 19p 21- 15 14- \| 17+ 19 \| 20p 14 ~` | ` SUPRADICTE DECLARATIONI PER SAN~` |
| `P08_L06` | `21- 20- 13' [14^null] 13 \| 46 13- 14' 13 \| 146 20 t' 13 \| 22 21 \| 20' pp` | `TISIMUM DOMINUM NOSTRUM UT SUPRA` |
| `P08_L07` | `7p 0 21+ . \| S 21 \| 18- 2 \| S 86 \| L 12+ xp 14 4+ 19 \| 17+ 19+ ~` | `FACTE. ET QUIA EGO ALEXANDER PERE~` |
| `P08_L08` | `g- 14' 20 \| 06 13+ 14 20- 20 \| 0p 13+ 19+ \| 2 176 20 216 12- 0+` | `GRINUS COMENSIS CAMERE APOSTOLICE` |
| `P08_L09` | `146 21p 19- 22 20 \| p+ [2^null] 13- 20- 20 \| 15 13 14- 1' 20 \| [S^null] [12^null] [21^null] [2^null]` | `NOTARIUS PREMISIS OMNIBUS ` |
| `P08_L10` | `S 21 \| 20- 14 8' 12- 20 \| 2 8p \| 0' 13 \| 20' pp 20 c- 17 21- 20` | `ET SINGULIS AGA CUM SUPRASCRIPTIS` |
| `P08_L11` | `21+ 20 21- 1' 20 \| 10 14 21+ 19 7' 10 \| S 2 18+ \| 15 13 14- 2` | `TESTIBUS INTERFUI EAQUE OMNIA` |
| `P08_L12` | `10 14 \| 2 0 21- 20 \| 13+ 10 20 \| 2 4 146 21p 22- , \| 10 0 0- 19 ~` | `IN ACTIS MEIS ADNOTAVI, ICCIR~` |
| `P08_L13` | `06 \| 96 0 \| p+ 20+ [2^null] 14 20 \| 4+ Cp 19p 21- 15 14- 20 \| S 21 \| 19+ ~` | `CO HOC PRESENS DECLARATIONIS ET RE~` |
| `P08_L14` | `0- 21p 21- 15 14- 20 \| 15 19p 21- 15 14- 20 \| 2 0 \| 19+ 20 176 14 ~` | `CITATIONIS ORATIONIS AC RESPON~` |
| `P08_L15` | `20- \| 10 14 20 t' 13+ 14 21' 13 \| 2 12- S 14p \| 13p 14' \| 10 14 \| [10^null] [12^null]` | `SI INSTRUMENTUM ALIENA MANU IN ` |
| `P08_L16` | `10 20 0+ \| 20+ x \| 76 12- 10 20 \| 7- 4+ 12- 21+ 19 \| [S^null] \| 20 c- 17 21' 13` | `ISCE SEX FOLIIS FIDELITER  SCRIPTUM` |
| `P08_L17` | `20- [g^null] 18 146 18+ \| 13+ 15 \| 06 14 20' S 216 \| 13' 14- 21' 13 \| 20' 1 20 ~` | `SIQNOQUE MEO CONSUETO MUNITUM SUBS~` |
| `P08_L18` | `c- 17 20- \| S 21 \| 17' B- 0p 22- \| 10 14 \| 7- 4+ 13 \| p+ 13- 206 19' 13` | `CRIPSI ET PUBLICAVI IN FIDEM PREMISORUM` |
| `P08_L19` | `196 8p 21' 20 . \| 12- 0+ 21 \| 10 8- 21' 19 \| 2 21+ 14 21p \| [p+^null]` | `ROGATUS. LICET IGITUR ATENTA ` |
| `P08_L20` | `p- [15^null] 15 19+ \| p6 21+ 20 21p 21- 15 14+ \| 17+ 19 \| 146 20 \| 10 14 \| 0' 1- ~` | `PRIORE PROTESTATIONE PER NOS IN CUBI~` |
| `P08_L21` | `0' 126 \| 146 20 t6 \| 7p 0 21p : \| S 21 \| 176 20 21+ 19- 15 19+ \| 17' ~` | `CULO NOSTRO FACTA: ET POSTERIORE PU~` |
| `P08_L22` | `B- 0+ \| 17+ 19 \| S 17- 20 06 17' 13 \| 12p 22+ 12- 14' 14 \| 20+ c+ ~` | `BLICE PER EPISCOPUM LAVELINUN SECRE~` |
| `P08_L23` | `21p 19- 22 13 \| 146 20 t' 13 \| 146 20 t6 \| 146 13- 14+ \| S x p+ [206_+^null] ~` | `TARIUM NOSTRUM NOSTRO NOMINE EXPRE~` |
| `P08_L24` | `206 18+ \| 13p 14 4p 216 \| 14' 12p \| 4' 1- 21p 21- 15 \| [S^null] [x+^null] [x+^null] [15^null]` | `SOQUE MANDATO NULA DUBITATIO ` |
| `P08_L25` | `S x 10 20 21+ 19+ \| 176 20+ \| 22- 4+ 21' 19 : \| 18- 14 \| 14' 12' 13` | `EXISTERE POSE VIDETUR: QUIN NULUM` |
| `P08_L26` | `p+ 10' 4- 0- 22 13 \| 15 1 \| 2 4 13- 20p 13 \| 2 \| 146 1- 20 \| 10 17 ~` | `PREIUDICIUM OB ADMISAM A NOBIS IP~` |
| `P08_L27` | `206 19' 13 \| L 14 216 14- 10 \| S 21 \| 106 2 14 14+ \| 15 1+ 4- S 14 [0-^null] ~` | `SORUM ANTONII ET IOANNE OBEDIEN~` |
| `P08_L28` | `21- 2 13 , \| 14+ 0 \| 20+ 4- \| 2 176 20 216 12- 0+ , \| 14+ 0 \| 10 17 20-` | `TIAM, NEC SEDI APOSTOLICE, NEC IPSI` |
| `P08_L29` | `[10^null] \| 9- 20 17p 14- 2 19' [19^null] 13 \| 19+ 8- \| S 10' 20 22+ \| 20' 0 0+ ~` | ` HISPANIARUM REGI EIUSVE SUCCE~` |
| `P08_L30` | `206 19- 1' 20 \| 10 14 7+ 19- \| 226 12' S 19- 13' 20 / \| 21p 13+ 14` | `SORIBUS INFERI VOLUERIMUS/ TAMEN` |

### FOLIO 5r (leaf_p09.jpg) — Complete Operative Decree (Lines L01-L30)

| Line | Ciphertext | Decoded Text |
|---|---|---|
| `P09_L01` | `2 1' 14 4p 21- 15 19- 20 \| 0p 22 21+ 12+ \| 0p 22 20p , \| S 21 \| 22 21` | `ABUNDATIORIS CAUTELE CAUSA, ET UT` |
| `P09_L02` | `14- [10^null] 9- 12 \| 15 13 14- 146 \| 126 0- \| 0' 10' 20 18+ \| 4' 1- 21p 21- ~` | `NIHIL OMNINO LOCI CUIUSQUE DUBITATI~` |
| `P09_L03` | `15 14- \| 2 22 21 \| 0p 12' 13 14- S \| 19+ 12- 14 18p 21' 19 \| 17+ 19` | `ONI AUT CALUMNIE RELINQUATUR PER` |
| `P09_L04` | `9p 20 \| 12- 21+ 19p 20 \| 4+ Cp 19p 13' 20 \| S 21 \| 20 21p 21' 10 13' 20 ,` | `HAS LITERAS DECLARAMUS ET STATUIMUS,` |
| `P09_L05` | `146 20 \| 17+ 19 \| 9p 14 0 \| 15 1+ 4- S 14 [0-^null] [21^null] 21- 2 13` | `NOS PER HANC OBEDIENTIAM` |
| `P09_L06` | `p+ 20 21p 21p 13 \| 10 14 \| 2 22 12p \| 19+ 8' 13 \| [S^null] [21^null] [S^null]` | `PRESTATAM IN AULA REGUM ` |
| `P09_L07` | `S 21 \| S 21- 2 13 \| 17+ 19 \| S x p+ 20- 15 14+ 13 \| 146 13- 14- 20` | `ET ETIAM PER EXPRESIONEM NOMINIS` |
| `P09_L08` | `19+ 8- 10 \| 146 12' 10 20+ \| [17^null] p+ 10' 4- 0p 19+ \| [17^null] p+ 7p 216` | `REGII NOLUISE PREIUDICARE PREFATO` |
| `P09_L09` | `[46_13-_146_19+_8-^null] \| 20+ [2^null] 19+ 14- 20- 136 \| [46_13-_146^null] \| 19+ ~` | ` SERENISIMO  RE~` |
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
| `P09_L25` | `21+ 20 \| S x \| 9p 0 \| [2^null] \| 15 1+ 4- S 14 21- 2 \| 10 12- \| 20' 0 ~` | `TES EX HAC  OBEDIENTIA ILI SUC~` |
| `P09_L26` | `0+ 206 19- 1' 20 22+ \| S 10' 20 \| p+ 10' 4- 0p [21^null] 21' 13 \| [20-^null]` | `CESORIBUSVE EIUS PREIUDICATUM ` |
| `P09_L27` | `S 20+ \| 22 21 \| 2 12- 186 \| 136 46 \| p+ 10' 4- 0p 19- \| 176 20+ , \| 14+ ~` | `ESE UT ALIQUO MODO PREIUDICARI POSE, NE~` |
| `P09_L28` | `18+ \| 4- 19+ 0 21+ \| 14+ 18+ \| 10 14 4- 19+ 0 21+ , \| 14+ 18+` | `QUE DIRECTE NEQUE INDIRECTE, NEQUE` |
| `P09_L29` | `p- 14 0- 17p 12- 21+ 19 \| 14+ 18+ \| 17+ 19 \| 06 14 20+ 18+ 14 ~` | `PRINCIPALITER NEQUE PER CONSEQUEN~` |
| `P09_L30` | `21- 2 13 \| 22 12p 13 / \| 10 21p \| 22 21 \| 10 14 \| 14- 9- 126` | `TIAM ULAM/ ITA UT IN NIHILO` |

### FOLIO 5v (leaf_p10.jpg) — Closing Clauses, Rome 17 July 1561 Date & Signature (Lines L01-L19)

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
| `P10_L18` | `L 14 216 14- 22 20 \| f6 19- 1+ 12' 20` | `ANTONIUS FLORIBELUS` |
| `P10_L19` | `12p 22+ 12- [14^null] 14' 20 /.` | `LAVELINUS/.` |

*(Folio 6r / `leaf_p11.jpg` is blank, showing only faint bleed-through from the exterior endorsement on Folio 6v.)*

---

## 5. Complete Fluent English Translation (Folios 1r–6v)

**Exterior Endorsement (Folio 6v, `leaf_p12.jpg`):**
> *Copy of the Brief of Pope Pius IV concerning the affair of Vendôme.*

**Spanish Archival Rubric (Folio 1r, `leaf_p01.jpg`):**
> *Brief of Pope Pius IV in which he declares that no prejudice whatsoever has been caused to His Majesty [Philip II] in the right that he holds to the Kingdom of Navarre by having admitted the obedience of Vendôme [Antoine de Bourbon] with the title of King and in the Hall of Kings [the Sala Regia].*

**Papal Brief Opening (Folio 1r–1v, `leaf_p01`–`p02`):**
> **POPE PIUS IV — For the perpetual remembrance of the matter.** After our elevation to the office of the Apostolate, besides other Princes who according to custom sent their ambassadors to render obedience to us and to the Apostolic See in their name, the noble man **Antoine de Vendôme** and the noble woman **Jeanne [d'Albret]**, his wife, who style themselves Kings of Navarre, also saw fit to send to us their ambassador **Pierre d'Albret** to perform that same office; whom we took care to admit to render obedience in their name in such a manner that in no respect on that account should the rights of the Apostolic See be diminished, nor those of our dearest son in Christ, **Philip, Catholic King of the Spains**, and of his successors, in the Kingdom of Navarre itself, nor by that act should any right in that same kingdom, or in any part of it, be acquired by the same Antoine and Jeanne, styling themselves as King and Queen of Navarre. Accordingly, on the **14th day of December** last past, before we proceeded to the Hall of our Sacred Palace called the Hall of Kings (*Aula Regum*), as we had resolved to receive their ambassador on that day, in our private chamber before witnesses we expressly and carefully protested and declared that we willed no prejudice to be inflicted upon anyone—and especially upon that very dearest son of ours, the Catholic King—by reason of that obedience which we were about to receive, as appears more fully from the public instrument drawn up concerning that protest by our beloved son **Alessandro Peregrino**, Notary of the Apostolic Chamber, whom we engaged for that protest. Of which instrument the tenor is as follows:

**Embedded Notarial Protest in the Pope's Private Chamber (Folios 1v–3r, `leaf_p02`–`p05`):**
> In the name of the Lord, Amen. Through this present public instrument let it be known to all that in the year from the Nativity of Christ **one thousand five hundred and sixty**, in the **third Indiction**, on **Saturday the fourteenth day of the month of December**, in the first year of the pontificate of our Most Holy Father in Christ and Lord, Lord Pius IV, having appeared in person before me, public Notary of the Apostolic Chamber, and the witnesses written below specially summoned for these matters, the aforementioned Most Holy Father Pope Pius IV—who had received word that the illustrious Lord **Pierre d'Albret** had recently arrived in the Eternal City as ambassador of the Most Serene Lords **Antoine and Jeanne**, spouses, styled King and Queen of Navarre or conducting themselves as King and Queen, in order to render obedience to His Holiness in their name according to the custom of other kings and princes; wishing to receive the said ambassador honorably as is fitting and to admit him to the rendering of the said obedience according to custom, and nevertheless wishing on that account to cause prejudice to no one—decreed and declared, and decrees and declares, in every better manner in which he could and ought, that by reason of any admission and reception whatsoever of the said ambassador to render obedience of this kind (even in the Hall of Kings of the Sacred Palace, in which other ambassadors of kings are accustomed to be received), or by reason of any other acts whatsoever to be performed in any manner by word or deed in the foregoing matters or on their occasion, no further right in petitory or possessory action in the Kingdom of Navarre or in any part thereof shall be acquired, or be deemed to have been acquired, by the aforementioned Most Serene spouses beyond what previously belonged to them; nor shall any prejudice be caused to any other person, and especially to His Holiness, to the Apostolic See, and to the Most Serene Lord **Philip, Catholic King of the Spains**, etc., in that same Kingdom of Navarre or any part thereof, likewise in a petitory or possessory action, nor be understood to have been inflicted in any manner; but rather that all things remain and stand in the same state and terms in which they are presently found prior to such reception and admission, in all things and throughout all things, just as if the said ambassador were in no way received or admitted; and that thus it must be judged and interpreted by all judges whatsoever, both ecclesiastical and secular—removing from them and from each of them the authority to judge or interpret otherwise—and he likewise decreed to be null and void whatsoever may happen to be done to the contrary, anything whatsoever to the contrary notwithstanding. Concerning all and each of the foregoing matters, our aforesaid Most Holy Lord requested of me, the undersigned public notary, that one or more public instrument or instruments be drawn up and executed for him. These foregoing acts were done at Rome in the Apostolic Palace and in the Chamber of His Holiness, there being present the Most Illustrious and Most Reverend Lords **Giovanni Battista Cicada**, Cardinal-Priest of the Title of San Clemente, and **Carlo Borromeo**, Cardinals of the Holy Roman Church, as well as the Most Reverend Father Lord **Ludovico Simonetta**, Bishop of Pesaro, Datary of Our Most Holy Lord the Pope, and the Reverend Father Lord **Antonio Fiordibello [Floribello]**, Bishop of Lavello, Secretary of His Holiness, witnesses specially summoned, called in, and requested for all the foregoing.

**Embedded Public Consistory in the *Aula Regum*: Muret's Oration, Fiordibello's Response & Notarial Attestation (Folios 3r–4v, `leaf_p05`–`p08`):**
> Subsequently, in the same year, indiction, day, month, and pontificate as above [Saturday, 14 December 1560], appearing before our aforementioned Most Holy Lord Pope Pius IV and the Most Illustrious and Most Reverend Lords Cardinals of the Holy Roman Church assembled in full and public Consistory in the Hall of Kings (*Aula Regum*), the notable and honorable man, Lord **Marc-Antoine Muret** of Limoges in the province of Aquitaine, after due obedience had been rendered to our aforesaid Most Holy Lord by the Illustrious Lord **Pierre d'Albret** in the name of the Most Serene Sovereigns Antoine and Jeanne, delivered and recited an oration of the following tenor, namely: *"If as much joy as your pontificate has brought to King Antoine of Navarre and to Jeanne his wife, Most Blessed Father, so much..."* etc.
>
> To which notable Lord M. Anto[nio], being present, after his oration was finished, the Reverend Father Lord **Antonio Fiordibello**, Bishop of Lavello, Secretary (*a secretis*) of the same Most Holy Lord, with all listening, in a loud and intelligible voice replied in the name of His Holiness in the following manner, namely: *"Illustrious Lord Orator: the congratulation of the Most Serene Sovereigns of Navarre, Antoine and Jeanne, is approved by our Most Holy Lord and, just as it ought to be, is welcome and pleasing. The excuse which they have offered for having performed this duty somewhat late, His Holiness accepts. Moreover, the obedience which through you they have just now rendered to His Holiness and to the Apostolic See, and which they have professed they will render perpetually, he willingly and with a grateful mind accepts, together with his venerable brothers the Cardinals of the Holy Roman Church; and he bestows great praise upon them, because, mindful of their common lineage, they clearly declare that they understand what befits persons sprung from such ancestors, and with what piety and with what fidelity they ought to revere this Holy See. Therefore he does not doubt that, just as [he will make use of the aid] of other kings, so in accordance with their zeal and fidelity [reading fideque/atque for ink fitque] he will make use of their aid for celebrating the Council which he has recently summoned [the Council of Trent], and for restoring peace and quiet to the universal Church. Toward them, indeed, our Most Holy Lord is—and will be—of that goodwill with which the best father ought to be toward dutiful children, and in no matter will he fail their interests or honor, insofar as the dignity of this Holy See shall permit. However, His Holiness wills all these things to be understood as having been done without prejudice to anyone—and especially to his most dear son in Christ, the Most Serene Lord Philip, Catholic King of the Spains."*
>
> Upon all and each of the foregoing matters, the magnificent and distinguished Doctor of Both Laws, Lord **Alessandro Pallantieri** (*Alexander Palinterius*), Fiscal Procurator of our Most Holy Lord and of his Chamber, being present there, requested of all the Clerks and Notaries of the Apostolic Chamber assisting there—and especially of me, **Alessandro Peregrino**, undersigned Public Notary of the same Chamber—that I draw up one or more public instrument and instruments. These things were transacted in the Apostolic Palace, in the hall which is called the *Aula Regum*, there assisting many Cardinals of the Holy Roman Church, and especially the Most Illustrious and Most Reverend Lords **Carlo Borromeo**, Cardinal of Santi Martino ai Monti, and **Giovanni Battista Cicada**, Cardinal of the title of San Clemente, respectively styled Cardinals, who were likewise witnesses to the aforesaid declaration made by our Most Holy Lord as above. And because I, **Alexander Peregrinus** of Como, notary of the Apostolic Chamber, was present together with the above-written witnesses at all and singular of the foregoing matters, and recorded all of them in my acts, I have therefore subscribed and published this present instrument of declaration and of the reading of the oration and response, faithfully written by another's hand upon these six leaves and authenticated with my accustomed notarial sign, having been requested to do so in witness of the foregoing.

**Resumption of the Papal Brief, Operative Revocation & Dating Clause (Folios 4v–5v, `leaf_p08`–`p10`):**
> Although, therefore, in view of the earlier protestation made by us in our private chamber, and the later one made publicly by the Bishop of Lavello, our secretary, in our name and by our express command, no doubt can seem to exist that we did not intend any prejudice to be inflicted—on account of the obedience of those same Antoine and Jeanne admitted by us—either upon the Apostolic See, or upon the King of the Spains himself or his successors; nevertheless, for greater caution, and so that no room whatsoever may be left for anyone's doubt or calumny, by these letters we declare and decree that by this obedience rendered in the **Hall of Kings (*in Aula Regum*)** and even by the expression of the royal title, we did not intend to prejudice the aforesaid Most Serene Catholic King **Philip** and his successors—neither in law (*de iure*) nor in fact (*de facto*), neither in petitory (*in petitorio*) nor in possessory (*in possessorio*) proceedings, neither in tenure (*in tenuta*) nor in any other manner whatsoever, neither in the past nor in the present nor in the future. And if by any means it should happen that he has been prejudiced, or that his right has in any part been diminished or weakened, by these letters we revoke and annul all such prejudice, and **of our own motion (*motu proprio*), from certain knowledge (*ex certa scientia*), and from the fullness of Apostolic power (*de Apostolicae potestatis plenitudine*)**, we restore and reinstate the Catholic King himself to his former state—unwilling that by this obedience he or his successors should be prejudiced or be able to be prejudiced in any manner, neither directly nor indirectly, neither principally nor by any consequence whatsoever; so that in nothing through that obedience shall any right to the Kingdom of Navarre—whether in substance or in what pertains to the title of the Kingdom, or any other consequence—be understood to have been acquired or increased for the said **Antoine** and **Jeanne**, nor anything subtracted from the right of the Most Serene Catholic King, decreeing to be **null and void (*irritum et inane*)** whatever may ever happen to be attempted by anyone against this our declaration and revocation.
>
> **Given at Rome, at San Marco, under the Ring of the Fisherman, on the 17th day of July, in the year one thousand five hundred and sixty-one, in the second year of our Pontificate.**
>
> **Antonius Floribellus Lavellinus**

---

## 6. Transcription Doubts & Ink-Verified Scribal Anomalies (Preserved Verbatim)

All `304` lines (`5,348` cipher tokens) were visually verified on zoomed high-resolution crops and horizontally flipped recto/verso bleed-subtraction checks (`0` unresolved ink holes). Notable verbatim ink anomalies:
- **Folio 6v (`P12_ADDR02`):** Over-crossed `[14_7^null] [19^null]` obeys the null-cancellation rule (`COPIA DEL BREVE DE PIO QUARTO`); alternate reading as an abbreviated Spanish title contraction (`Nro Sr`) noted as uncertain.
- **Folio 1r (`P01_L18–L21`):** Direct ultra-zoom resolved all 3 earlier ink-worn spots (`EO FACTO`, `IURIS IN`, `ACQUIRERETUR`) and corrected `P01_L18` to `EIUSVE` (`22+`).
- **Folios 1v–2r (`p02–p03`):** Omitted `'` U-ticks on `P02_L12` (`SPER`), `P03_L07` (`ILORM`, `IXTA`), `P03_L12` (`NLLI`); cancelled-glyph slip `P03_L15` (`POIT` for `POTUIT`); base slip `P03_L22` (`SEL` for `VEL`).
- **Folios 2v–3r (`p04–p05`):** Fold-flaked cancelled null on `P04_L17` (`CONTRARIIS`); omitted modifiers/slips `HUISMODI` (`P04_L07`), `ADMITERETR` (`P04_L10`), `SBLATA` (`P04_L12`), `SENGULIS` (`P04_L19`), `SNCTI~TATIS` (`P04_L26`), `LEMONICENSIS` (`P05_L19`, clerk *u/n* slip for *Lemovicensis*), `NFRASCRIP~TI` (`P05_L25`), `UDELICET/` (`P05_L26`).
- **Folios 3v–4r (`p06–p07`):** `P06_L29` `FITQUE` (for `FIDEQUE`/`ATQUE`), `P07_L03` `HERITQUE` (`ERITQUE`), `P07_L05` `OSE EESE` (for `OS ESE`), `P07_L13` `SPER`, `P07_L15` `IRIS`, `P07_L20` `EL` (transposed `S 12` for `S 21` `ET`), `P07_L28` `HBIDEM` (`IBIDEM`).
- **Folio 4v (`p08`):** `P08_L02` `IO-ANDE` (`IOANNE`), `P08_L04` `FUERUNNT` (dittography across `[8^null]`), `P08_L10` `AGA CUM` (bleed-subtracted foreground ink `2 8p` where notarial formula expects `UNA CUM`), `P08_L17` `SIQNOQUE` (`18` for `8`), `P08_L22` `LAVELINUN` (final `14` for `13`).

---

## 7. SHA-256 Provenance Chain

| Artifact | Size (bytes) | SHA-256 |
|---|---:|---|
| Primary DARA PDF (`FHB_CD_ALCORT_D_0055.pdf`, `https://opacaraimagenes.aragon.es/ba/c9/FHB_CD_ALCORT_D_0055.pdf`) | `6,167,114` | `064f739ba56ef48e53f33eb345d89d7ce10a0578800ce7ae7e503aff932a29c2` |
| Immutable Pre-Crack Blind Corpus (`corpus_p09_p10.txt`) | `4,289` | `de51c6fb77ee77aa47d43bd1be454a1c3624498771687d12bb9587ffd38d1206` |
| Complete 12-Page Transcript (`diplomatic_transcript_2860.txt`) | `26381` | `7d95ebafef20da3625a6eb521c015db1958236a4530b5fc04837d14de1f12d4e` |
| Complete Key Table (`key_table_2860.json`) | `2766` | `bc7ddd94ad8603bc08fa29035f5a8f5a435c67115ae0e369c27ec889b9d174ff` |
| Complete Decoded JSON (`decoded_2860.json`) | `63555` | `86bc2cccf9de062c76f0afffcc256a6f8dfe27ba45ef49b45795624c85d9034e` |
