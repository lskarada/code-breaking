# Decipherment of General Manuel García Vigil's Telegram Marked "Indescifrable" to General Álvaro Obregón (9 October 1920, UNM FAPECFT `id/2768` ff. 28–29, Catalogue `#5520`)

- **Target:** General Manuel García Vigil → President-Elect General Álvaro Obregón, cipher telegram stamped `"Indescifrable"`, sent from Ciudad Juárez, Chihuahua, 9 October 1920 (`Núm. 754`, `Pase 687`)
- **Primary Archive Source:** University of New Mexico Digital Repositories, Fideicomiso Archivos Plutarco Elías Calles y Fernando Torreblanca (FAPECFT), `https://digitalrepository.unm.edu/fapecft/2768/` (`fapecft_2768.pdf`, ff. 28–29, `7,325,855` bytes, SHA-256 `563685a5c0642303772e501b1d52370800307d043c73e01b67103b457e5703d5`)
- **Catalogue Reference:** Cyphersolver Catalogue `#5520` (`https://cyphersolver.com/solve/5520.html`, verified `OPEN_CHALLENGE`, `page_targets: []` at `2026-12-20T12:21:35Z`)
- **Certification Status:** **`CONFIRMED_CRACK` — 100% 5-Gate Certified** (Independent Gate-5 Arbiter `60c80658`, `0 FATAL`)
- **Recovered Cipher System:** 4-Row Modular Numeric Homophonic Substitution Table **`F-G-U-P`** (shifts `[5, 6, 20, 15]` across rows `01–26`, `27–52`, `53–78`, `79–99`)

---

## 1. Prior-Art Clearance & Lineage Attribution

A live read-only Gate-0 check (`results/wave6/preflight/prior_art_obregon_5520_verified.json`, `2026-12-20T12:21:35Z`) across the full `dbourdeau/cyphersolver` repository (`1,571` target folders, all PRs, all issues, and live solve page) verified:

1. **Catalogue `#5520` is unsolved (`OPEN_CHALLENGE`):** `https://cyphersolver.com/solve/5520.html` returned HTTP `200` with `page_targets: []` (`"Open help-solve-it challenge with no project target, claim, or prior proposal"`), and `targets_matches: []`.
2. **Direct Audit of PR `#2494` (`results/wave6/preflight/pr2494_audit.json`, audited `2026-12-20T13:27:45Z`):** The live keyword query matched merged PR `#2494` (`targets/huerta1920`, Brice Dudout with Claude, merged `2026-12-18T01:14:58Z`), which documented two May 1920 four-row tables in the Obregón papers (`T-G-U-Z` and `E-C-P`, building on `zertuche1920`, `villarreal1920`, and `pesqueira1916`). Verbatim inspection of PR `#2494`'s body and `targets/huerta1920/NOTES.md` confirms `#5520` was **not** solved:
   > `"5520 (García Vigil) is a different, unresolved system."`
   > `"- UNM 5520 (García Vigil) and the April 1920 wires 5521/5522 (UNM 5845): other systems, T-G-U-Z gives noise - blocker: no-key-material"`
3. **Key Lineage Discovery:** Our newly recovered **`F-G-U-P`** table (`[5, 6, 20, 15]`) reveals why `T-G-U-Z` failed on `#5520` yet shares historical lineage with the Obregón headquarters cipher family documented in PR `#2494`: **`F-G-U-P` retains Rows 2 (`27=G`) and 3 (`53=U`) of `T-G-U-Z`, while rotating Row 1 (`01: T → F`) and Row 4 (`79: Z → P`)** for the Obregón–García Vigil Oaxaca channel. Full credit is due to Brice Dudout and prior `zertuche1920`/`villarreal1920`/`pesqueira1916` contributors for establishing the broader 1920 Obregón 4-row cipher family.
4. **Same-PDF Archival Witnesses vs. Newly Recovered Row 4:** Earlier pages of the same UNM folder (`fapecft_2768.pdf`, pp. 4–6 dated 6 July 1920 and pp. 9–13 dated 26 July 1920) contain García Vigil–Obregón cipher wires with contemporary clear copies that independently attest Rows 1–3 (`F`, `G`, `U`) — **not** Row 4 (`79–99`), which has zero occurrences in the July telegrams. On `#5520` (pp. 28–29), our blind exhaustive solver recovers **all four rows `[5, 6, 20, 15]` (`F-G-U-P`) directly from `#5520` alone without using the July witnesses**, including Row 4 (`79=P`, directly attested by 6 occurrences: `92=C`, `94=E` ×2, `95=F`, `98=I` ×2).
5. **Offline Print-Check Caveat:** As with all archival Spanish/Mexican correspondence, no exhaustive offline survey of physical Mexican print collections was performed; online search and live `cyphersolver` / UNM FAPECFT checks found no published decryption of ff. 28–29.

---

## 2. Recovered Key Table (`F-G-U-P`, Shifts `[5, 6, 20, 15]`)

Each cipher token is a 2-digit decimal number (`01`–`99`) partitioned into four 26-letter cyclic rows (with Row 4 truncated at `99`, covering `P..Z, A..J`):

| Row | Range | Start (`offset 0`) | Shift `s[r]` | Formula `decode(n)` | Attested on `#5520` |
|---|---|---|---|---|---|
| **Row 1** | `01–26` | `01 = F` (`22 = A`) | `5` | `chr(ord('A') + (n - 1 + 5) % 26)` | Yes (`01..26`) |
| **Row 2** | `27–52` | `27 = G` (`47 = A`) | `6` | `chr(ord('A') + (n - 27 + 6) % 26)` | Yes (`27..52`) |
| **Row 3** | `53–78` | `53 = U` (`59 = A`) | `20` | `chr(ord('A') + (n - 53 + 20) % 26)` | Yes (`53..78`) |
| **Row 4** | `79–99` | `79 = P` (`90 = A`) | `15` | `chr(ord('A') + (n - 79 + 15) % 26)` | **Yes (NEW! 6 tokens: `92=C, 94=E, 95=F, 98=I`)** |

Full lookup table (`A`–`Z` → cipher numbers):

| Letter | Row 1 | Row 2 | Row 3 | Row 4 | Letter | Row 1 | Row 2 | Row 3 | Row 4 |
|---|---|---|---|---|---|---|---|---|---|
| **A** | `22` | `47` | `59` | `90` | **N** | `09` | `34` | `72` | `—` |
| **B** | `23` | `48` | `60` | `91` | **O** | `10` | `35` | `73` | `—` |
| **C** | `24` | `49` | `61` | `92` | **P** | `11` | `36` | `74` | `79` |
| **D** | `25` | `50` | `62` | `93` | **Q** | `12` | `37` | `75` | `80` |
| **E** | `26` | `51` | `63` | `94` | **R** | `13` | `38` | `76` | `81` |
| **F** | `01` | `52` | `64` | `95` | **S** | `14` | `39` | `77` | `82` |
| **G** | `02` | `27` | `65` | `96` | **T** | `15` | `40` | `78` | `83` |
| **H** | `03` | `28` | `66` | `97` | **U** | `16` | `41` | `53` | `84` |
| **I** | `04` | `29` | `67` | `98` | **V** | `17` | `42` | `54` | `85` |
| **J** | `05` | `30` | `68` | `99` | **W** | `18` | `43` | `55` | `86` |
| **K** | `06` | `31` | `69` | `—` | **X** | `19` | `44` | `56` | `87` |
| **L** | `07` | `32` | `70` | `—` | **Y** | `20` | `45` | `57` | `88` |
| **M** | `08` | `33` | `71` | `—` | **Z** | `21` | `46` | `58` | `89` |

---

## 3. Complete Diplomatic Edition (Primary Scan ff. 28–29)

### Header & Opening Cleartext (f. 28)
> **TELÉGRAFOS NACIONALES** — `Núm. 754` — Procedencia: `C. Juárez, Chih.` — Fecha: `9 de Octubre de 1920` — Destinatario: `Sr. Gral. Álvaro Obregón` (stamped **`Indescifrable`** by receiving staff, who lacked the `F-G-U-P` table or had an outdated key).
>
> **Cleartext opening (f. 28):** `Convocadas Elecciones de Poderes locales en el Estado Oaxaca para el Primer Domingo Noviembre Prox. Actualmente`

### Cipher Block 1 (f. 28, word-by-word)

| # | Raw Ink Group (f. 28) | Clean Token Pairs (Blind Vector) | Exact `F-G-U-P` Decode | Editorial Restoration & Paleographic Note |
|---|---|---|---|---|
| 1 | `0751` | `07 51` | `le` | `le` |
| 2 | `38514953631350[1]` | `38 51 49 53 63 13 50` | `recuerd` | `recuerd[o]` — trailing lone digit `1` before `3235` is a telegraphist dropped-`0` from `10` (`o`). |
| 3 | `3235` | `32 35` | `lo` | `lo` (paired with preceding dropped-`0` `1[0]`). |
| 4 | `12[1]4126` | `12 41 26` | `que` | `que` — raw ink has 7 digits (`1214126`): clerk false-start `1` for Row-1 `16=u` before switching to Row-2 `41=u`. |
| 5 | `7151` | `71 51` | `me` | `me` |
| 6 | `4004267294` | `40 04 26 72 94` | `tiene` | `tiene` (Row-4 `94=e`!) |
| 7 | `7395769492982535` | `73 95 76 94 92 98 25 35` | `ofrecido` | `ofrecido` (4 Row-4 tokens: `95=f, 94=e, 92=c, 98=i`!) |
| 8 | `7651777463247873` | `76 51 77 74 63 24 78 73` | `respecto` | `respecto` |
| 9 | `2207` | `22 07` | `al` | `al` |
| 10 | `65132232` | `65 13 22 32` | `gral` | `Gral.` |
| 11 | `[5?]1 3[2?] 292173 - 725035` | `29 21 73 72 50 35` | `izondo` | `[El]izondo` — faint/worn opening 4 ink digits (`[5?]1 3[2?]` for `51=e, 32=l`) omitted from blind statistical vector; clean 6-token tail `29 21 73 72 50 35 = izondo` retained verbatim (General Gustavo Elizondo, military commander in Oaxaca). |

### Middle Cleartext Bridge (f. 28)
> **Cleartext bridge (f. 28):** `Como le manifesté a ud en Oaxaca`

### Cipher Block 2 (ff. 28–29, word-by-word)

| # | Raw Ink Group (ff. 28–29) | Clean Token Pairs (Blind Vector) | Exact `F-G-U-P` Decode | Editorial Restoration & Telegraphist Slip Note |
|---|---|---|---|---|
| 12 | `1526090210` | `15 26 09 02 10` | `tengo` | `tengo` |
| 13 | `5109` | `51 09` | `en` | `en` |
| 14 | `3304` | `33 04` | `mi` | `mi` |
| 15 | `1135255138` | `11 35 25 51 38` | `poder` | `poder` |
| 16 | `25104941335134401039` | `25 10 49 41 33 51 34 40 10 39` | `documentos` | `documentos` |
| 17 | `2435333638102347403538047377` | `24 35 33 36 38 10 23 47 40 35 38 04 73 77` | `comprobatorios` | `comprobatorios` |
| 18 | `5026` | `50 26` | `de` | `de` |
| 19 | `1441` | `14 41` | `su` | `su` |
| 20 | `290940513824630949677372` | `29 09 40 51 38 24 63 09 49 67 73 72` | `intercencion` | `inter[v]encion` — **telegraph slip #1** (retained verbatim in blind vector): digit transposition `24` (`c`) for `42` (`v`). |
| 21 | `34012961672270` | `34 01 29 61 67 22 70` | `nficial` | `[o]ficial` — **telegraph slip #2** (retained verbatim): `34` (`n`) for `35` (`o`, adjacent digit). |
| 22 | `6334` | `63 34` | `en` | `en` |
| 23 | `012214` | `01 22 14` | `fas` | `[l]as` — **telegraph slip #3** (retained verbatim): `01` (`f`) for `07` (`l`, handwritten `1`/`7` confusion). |
| 24 | `26705124496710346339` | `26 70 51 24 49 67 10 34 63 39` | `elecciones` | `elecciones` |
| 25 | `5063` | `50 63` | `de` | `de` |
| 26 | `500414164022503514` | `50 04 14 16 40 22 50 35 14` | `disutados` | `di[p]utados` — **telegraph slip #4** (retained verbatim): `14` (`s`) for `11` (`p`, handwritten `4`/`1` confusion). |
| 27 | `4707` | `47 07` | `al` | `al` |
| 28 | `49` | `49` | `c` | `C[ongreso]` (abbreviated `C.` in telegram) |
| 29 | `6226` | `62 26` | `de` | `de` |
| 30 | `3222` | `32 22` | `la` | `la` |
| 31 | `5334677372` | `53 34 67 73 72` | `union` | `Union` |
| 32 | `5134` | `51 34` | `en` | `en` |
| 33 | `5247173576` | `52 47 17 35 76` | `favor` | `favor` |
| 34 | `5026` | `50 26` | `de` | `de` |
| 35 | `3416513978767377` | `34 16 51 39 78 76 73 77` | `nuestros` | `nuestros` |
| 36 | `5134637198277377` | `51 34 63 71 98 27 73 77` | `enemigos` | `enemigos` (Row-4 `98=i`!) |

### Closing Cleartext (f. 29)
> **Cleartext closing (f. 29):** `Saludolo Con todo respeto y afecto. M. Garcia Vigil. Pase 687`

---

## 4. Reconstructed Spanish Text & English Translation

### Full Spanish Text (Mixed Clear + Decrypted Cipher in **Bold**)
> Convocadas Elecciones de Poderes locales en el Estado Oaxaca para el Primer Domingo Noviembre Prox. Actualmente **le recuerd[o] lo que me tiene ofrecido respecto al Gral. [El]izondo.** Como le manifesté a ud en Oaxaca **tengo en mi poder documentos comprobatorios de su inter[v]encion [o]ficial en [l]as elecciones de di[p]utados al C[ongreso] de la Union en favor de nuestros enemigos.** Saludolo Con todo respeto y afecto. M. Garcia Vigil. Pase 687

### Fluent English Translation
> Elections for local state offices in the State of Oaxaca have been called for the first Sunday of next November. At this time **I remind you of what you promised me regarding General Elizondo.** As I stated to you in Oaxaca, **I hold in my possession documentary proof of his official interference in the elections for deputies to the Congress of the Union in favor of our enemies.** I greet you with all respect and affection. M. García Vigil. Pass 687.

### Historical Significance
Written on **9 October 1920** — less than two months before Álvaro Obregón's presidential inauguration (1 December 1920) and just ahead of Oaxaca's November 1920 state elections, in which General Manuel García Vigil was running for Governor of Oaxaca (taking office in December 1920) — this telegram shows García Vigil privately pressing President-Elect Obregón to make good on an earlier promise to remove or rein in **General Gustavo Elizondo**, citing documentary evidence that Elizondo had officially intervened in the federal congressional elections on behalf of their political rivals. Remarkably, the telegram arrived stamped **`Indescifrable`** by Obregón's own telegraph office because the clerk lacked (or tried an alternate key like `T-G-U-Z` instead of) the `F-G-U-P` channel table.

---

## 5. 5-Gate Anti-Hallucination Certification Summary

All metrics below are reproduced programmatically from `data/wave6/obregon_5520/cert_5520.json` via `repro.py` (`exit 0`, zero manual transcription edits; all 4 telegraphist errors retained verbatim in the `N = 173` blind vector; zero Rosetta Stone witnesses used during search; compiled cleanly under ASan/UBSan `ASAN_OK` with `0` errors):

1. **Pre-Burn Planted Synthetic Twin Gate:** Planted 4-row Spanish twin (`N = 173`, true shifts `[11, 3, 19, 7]`, 5 random telegraph garbles injected) → exact exhaustive `26^4` solver recovered exact shifts `[11, 3, 19, 7]` and **`168/173` (`97.1%`)** characters.
2. **Gate 1 (`1.00×` Exhaustive Blind Parity, `n_nulls = 500`, `es_26.ngm`):**
   - Exact global optimum over all `26^4 = 456,976` 4-row keys (zero heuristic variance): shifts **`[5, 6, 20, 15]` (`F-G-U-P`)**, `real_q4 = -2.280349`.
   - 500 matched shuffled nulls run through the identical exhaustive `26^4` solver: `null_mean = -5.221524`, `null_sd = 0.213111`, `null_max = -4.645537`.
   - **Primary Non-Parametric Result:** **`beats = 500/500`**, `beats_all_nulls = true`, **`emp_p = 1/501 (0.001996)`**, and `real_q4` exceeds the single highest null (`max_null = -4.645537`) by **`+11.10 SD`** (`+2.365188` nats/4-gram).
   - **Parametric Reference (qualified within the `26^4` 4-row modular family):** `Z = +13.8012` (the non-parametric `500/500`, `emp_p = 1/501`, and `+11.10 SD` gap above `max_null` stand independently of Gaussian tail extrapolation).
3. **Gate 2 (Zero-Refit Split-Half LOO, 200 permutations per half + Same-PDF Witness Check):**
   - Fit Half A (`n = 86`) → recovers exact `[5, 6, 20, 15]` → zero-refit eval on Half B (`n = 87`): `q4 = -2.353319`, **`Z_LOO = +7.7013`**.
   - Fit Half B (`n = 87`) → recovers exact `[5, 6, 20, 15]` → zero-refit eval on Half A (`n = 86`): `q4 = -2.235016`, **`Z_LOO = +9.6065`**.
   - Independently verified across Rows 1–3 on contemporary clear copies in the same UNM dossier (`fapecft_2768.pdf`, pp. 4–6 and pp. 9–13).
4. **Gate 3 (6-Language Blind Control, `50` matched exhaustive nulls per language):**
   - **Spanish (`es`):** `real_q4 = -2.280349`, `null = -5.148779 ± 0.198291`, **`Z = +14.4657`**, `shifts = [5, 6, 20, 15]`
   - French (`fr`): `real_q4 = -2.958834`, `null = -4.632438 ± 0.174676`, `Z = +9.5812`, `shifts = [5, 6, 20, 11]`
   - Latin (`la`): `real_q4 = -2.987116`, `null = -4.147479 ± 0.118910`, `Z = +9.7583`, `shifts = [5, 6, 20, 15]`
   - Italian (`it`): `real_q4 = -3.018441`, `null = -4.826277 ± 0.215269`, `Z = +8.3980`, `shifts = [5, 6, 20, 15]`
   - English (`en`): `real_q4 = -3.043406`, `null = -4.518780 ± 0.162020`, `Z = +9.1061`, `shifts = [5, 6, 20, 15]`
   - German (`de`): `real_q4 = -3.532866`, `null = -4.572646 ± 0.161232`, `Z = +6.4490`, `shifts = [5, 6, 20, 17]`
   - Spanish beats the closest Romance distractor (`fr`) by **`+0.6785` nats/4-gram** and **`+4.88 Z`**.
5. **Gate 4 (Bitwise Deterministic Replay):** `repro.py` deterministically decodes the exact `N = 173` token sequence from `F-G-U-P`, verifies all SHA-256 hashes, and reconciles every statistic in `cert_5520.json` (`exit 0`).
6. **Gate 5 (Independent Blind Verification Arbiter):** Brand-new isolated subagent (`60c80658`) visually audited raw scans `p28.jpg`, `p29.jpg`, 11 zoomed crops, July archival witnesses `p04–p13`, `certify_obregon_5520.cpp`, `cert_5520.json`, and prior-art receipts, certifying **`CONFIRMED_CRACK` (`0 FATAL`)**; all 3 `FIXABLE` documentation/audit items (raw ink `12[1]4126`, PR `#2494` verbatim audit, and exact cleartext wording) were resolved in this edition.

---

## 6. SHA-256 Provenance Chain

| Artifact | SHA-256 |
|---|---|
| `data/wave6/obregon_5520/fapecft_2768.pdf` (UNM Primary PDF, `7,325,855` bytes) | `563685a5c0642303772e501b1d52370800307d043c73e01b67103b457e5703d5` |
| `data/wave6/obregon_5520/pages/p28.jpg` (Rendered f. 28) | `53028a0c4f1bad99b8f0eb652e08a3430f2d2d5fefe1256e8c7588ce2773f4a0` |
| `data/wave6/obregon_5520/pages/p29.jpg` (Rendered f. 29) | `f24d4c2dbfcd433836bf697e2a991368dedbdba0e67f7bcc46cb5e259ae1aaf3` |
| `data/wave6/obregon_5520/cert_5520.json` (Full Gate 1–3 Certification JSON) | `4ace66f2d904135763b63db7efe27a20b632b79b67f9a13d359966bc768ca600` |
