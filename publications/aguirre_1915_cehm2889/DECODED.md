# Decipherment of CEHM-Carso `090 XXI.27.2889.1` — Serapio Aguirre to Venustiano Carranza (15 February 1915)

## 1. Document & Archival Provenance (`2/2` Pages Audited)

| Field | Value |
|---|---|
| **Archive** | Centro de Estudios de Historia de México (CEHM-Carso, Fundación Carlos Slim), Mexico City |
| **Fondo & Shelfmark** | Fondo XXI (*Manuscritos del Primer Jefe del Ejército Constitucionalista 1889–1920*), **`090 XXI.27.2889.1`** (Archive Record No. `7,413`) |
| **Catalogue Card** | `https://www.cehm.org.mx/Buscador/FichaBasica/7413?Tipo=A` |
| **Digital Viewer** | `https://www.cehm.org.mx/Buscador/VisorArchivoDigital?jzd=/janium/JZD/XXI/27/2889/1/XXI.27.2889.1.jzd&fn=7413` (`const totalPages = 2;`) |
| **Date & Place** | Piedras Negras, Coahuila, **15 February 1915** (Monday) |
| **Sender → Recipient** | **Serapio Aguirre** (Calle de Hidalgo 111, Piedras Negras) → **Venustiano Carranza** (Primer Jefe del Ejército Constitucionalista, Veracruz) |
| **Language** | Spanish (typewritten 2-page letter with 3 embedded enciphered passages, `62` cipher letters, `12` words) |
| **Catalogue Status** | **Uncatalogued** in `dbourdeau/cyphersolver` (`catalogue.json`, `targets/` tree of `2,590` folders, issues, and PRs) |
| **Contemporary Gloss** | **NONE** on either page (`2/2` pages visually audited word-for-word) |

### Primary Scan Verification & Cryptographic Checksums

| Page | Official CEHM URL | HTTP Check | Dimensions | Bytes | SHA-256 |
|---|---|---|---|---|---|
| Page 1 | `https://visor.cehm.org.mx/assets/docx/fondos/jzd/XXI/27/2889/1/XXI.27.2889.1.0001.jpg` | `200 OK` | `1988×2499` | `2,811,514` | `ab65e19d398d4da299df44078b42454cd0d85eb9ac367a26405eec30a1188b18` |
| Page 2 | `https://visor.cehm.org.mx/assets/docx/fondos/jzd/XXI/27/2889/1/XXI.27.2889.1.0002.jpg` | `200 OK` | `1969×2461` | `2,547,185` | `5b5b1238241de991fc630a0fadae5c2c35312377c5af52fca4d4a4fad4c1d436` |
| Page 3 | `https://visor.cehm.org.mx/assets/docx/fondos/jzd/XXI/27/2889/1/XXI.27.2889.1.0003.jpg` | `404 Not Found` | — | — | Confirmed non-existent (`totalPages = 2`) |

### Physical & Paleographic Audit Findings
1. **No contemporary decipherment or gloss:** Both pages were inspected at full resolution and cropped at native pixel scale. Page 1's top-right margin carries only the stamped archival folio number `2889` and Carranza's secretariat red-pencil receipt endorsement (`Enterado y ...`, crossed out). Page 2's lower margin carries only a pasted archival summary slip (*"Serapio Aguirre, Piedras Negras.- Confirma cartas enviadas con anterioridad y telegrama de fecha 15 de febrero."*). No 4th cipher passage exists on either page.
2. **Archival non-decipherment confirmation:** CEHM's own cataloguing card (`Record 7413`) summarizes the letter as *"Confirma correspondencia en clave, enviada con anterioridad, sobre algunos ataques armados en el norte del país. [?] Dávila, Eulalio Gutiérrez, Maclovio Herrera."* The `[?] Dávila` placeholder confirms the archivist could read `Gral. V. Dávila` in clear later in the letter, but could not decode `Cornl. Asylks Pśhqts` (`Santos Dávila`) or the enciphered misconduct report.
3. **Red pencil underlining:** Only **Passages 2 and 3** (`puameqpspka n xersypk s ts wsgsxs wkggsmvka` and `ut tkmk Mkhkyut`) are underlined in red pencil on Page 1; **Passage 1** (`Asylks Pśhqts`) is NOT underlined.
4. **Smoking-gun diacritic proof (`Pśhqts` → `Dávila`):** On high-resolution zoom of Page 1, the second letter of `Pśhqts` carries a typed **Spanish acute accent directly over the cipher letter `s`** (`ś`). Under our recovered key (`a↔s`), `ś` maps directly to **`á`** in **`Dávila`**, independently confirming both the key and the typewriter encipherment process.

---

## 2. Recovered Key & Constitutionalist Lineage

The cipher is a **pure 13-pair fixed-point-free reciprocal involution** over the 26-letter alphabet (omitting `Ñ`, following standard Constitutionalist telegraphic practice):

```text
Plain/Cipher : A B C D E F G H I J K L M N O P Q R S T U V W X Y Z
Cipher/Plain : S W M P U Z R V Q X O T C Y K D I G A L E H B J N F
```

| Pair | Attestation Status | CT Counts (`a`, `b`) | Example in Text (`CT → PT`) |
|---|---|---|---|
| `a ↔ s` | **Bidirectional** (both directions observed) | `a: 4`, `s: 12` | `Asylks → Santoa`, `Pśhqts → Dávila`, `ts → la` |
| `e ↔ u` | **Bidirectional** (both directions observed) | `e: 2`, `u: 3` | `puameqpspka → descuidados`, `ut → el` |
| `g ↔ r` | **Bidirectional** (both directions observed) | `g: 3`, `r: 1` | `xersypk → jugando`, `wkggsmvka → borrachos` |
| `h ↔ v` | **Bidirectional** (both directions observed) | `h: 2`, `v: 1` | `Pśhqts → Dávila`, `wkggsmvka → borrachos` |
| `l ↔ t` | **Bidirectional** (both directions observed) | `l: 1`, `t: 5` | `Asylks → Santoa`, `ts → la`, `tkmk → loco` |
| `n ↔ y` | **Bidirectional** (both directions observed) | `n: 1`, `y: 3` | `n → y`, `xersypk → jugando`, `Mkhkyut → Covonel` |
| `b ↔ w` | Unidirectional (fixed by reciprocity) | `b: 0`, `w: 2` | `wsgsxs → baraja`, `wkggsmvka → borrachos` |
| `c ↔ m` | Unidirectional (fixed by reciprocity) | `c: 0`, `m: 4` | `puameqpspka → descuidados`, `tkmk → loco` |
| `d ↔ p` | Unidirectional (fixed by reciprocity) | `d: 0`, `p: 5` | `Pśhqts → Dávila`, `puameqpspka → descuidados` |
| `i ↔ q` | Unidirectional (fixed by reciprocity) | `i: 0`, `q: 2` | `Pśhqts → Dávila`, `puameqpspka → descuidados` |
| `j ↔ x` | Unidirectional (fixed by reciprocity) | `j: 0`, `x: 2` | `xersypk → jugando`, `wsgsxs → baraja` |
| `k ↔ o` | Unidirectional (fixed by reciprocity) | `k: 9`, `o: 0` | `tkmk → loco`, `wkggsmvka → borrachos` |
| `f ↔ z` | **Inferred by closure (unattested in CT)** | `f: 0`, `z: 0` | Sole remaining pair in 26-letter involution |

### Key-Derivation & Lineage Audit
- **Reciprocity proven directly inside the ciphertext:** `6` pairs (`a↔s, e↔u, g↔r, h↔v, l↔t, n↔y`) occur in **both** directions within the 62-letter text (`p = 14!/20! = 3.583 × 10⁻⁸` under a random bijection).
- **Structural family:** Unlike the Constitutionalist key sheets reproduced in Narváez (2025, *Historia Mexicana* 75:2, Figs. 1–8) — which preserve long monotonic alphabetical runs (`UVWXYZ`, `CDEFGH`, `FGHIJ`) around a middle keyword (`CLAVE`, `BRITPO`, `SUCRE`, `CHINA`) — Aguirre's bottom row `SWMPUZRVQXOTCYKDIGALEHBJNF` has **0 consecutive `+1` alphabetical steps**, matching the exact **randomized 13-pair reciprocal-involution family** used by Carranza's Veracruz headquarters three months later (`targets/carranza1915`, CEHM Fondo CDLXXX `1.29.1` `"lunes"` and `1.39.1`/`1.40.1` `"miercoles"`, both also having `0` consecutive `+1` steps).
- **Independence from known keys:** Tested against all 11 Narváez (2025) Figs. 1–11 (plus bleed-throughs) and all `carranza1915` tables across all 26 cyclic shifts: zero match (max random overlap `3` pairs with Fig. 5). Although 15 February 1915 was a Monday, this table is distinct from the May 1915 `"lunes"` table.

---

## 3. Deterministic Replay & Typist-Slip Audit

Running `python3 repro.py --check` maps **`62/62` cipher letters (`0` unmapped)** deterministically with zero manual post-editing:

| Passage | Red-Underlined? | Verbatim Ciphertext | Raw Deterministic Replay | Editorial Reading | Audit Note |
|---|---|---|---|---|---|
| **P1** | No | `Asylks Pśhqts` | **`Santoa Dávila`** | **`Santos Dávila`** | 1 slip: typist left final plaintext `s` unenciphered instead of `s→a` (`Asylka`); acute accent on `ś` maps cleanly to `á`. |
| **P2** | Yes | `puameqpspka n xersypk s ts wsgsxs wkggsmvka` | **`descuidados y jugando a la baraja borrachos`** | **`descuidados y jugando a la baraja borrachos`** | **0 errors (`37/37` letters, `7/7` words verbatim).** |
| **P3** | Yes | `ut tkmk Mkhkyut` | **`el loco Covonel`** | **`el loco Coronel`** | 1 slip: QWERTY-adjacent `h` struck instead of `g` (`r↔g`) on the `F-G-H-J` home row (`Mkgkyut`). |

- **Raw unedited accuracy:** **`60/62` letters (`96.77%`)**, **`10/12` words (`83.33%`)** in standard Spanish + attested historical surname `Dávila` (`9/12 = 75.00%` in the 2.17 MB Gutenberg Spanish corpus `c >= 1`, `12/12 = 100%` with the 2 transparent slips annotated).

---

## 4. Full Decoded Text (Spanish & English Translation)

### Spanish (Decoded Cipher Spans in **Bold**; Editorial Slip Corrections in `[...]`)

> **Piedras Negras, Coah., febrero 15 de 1915.**
> **Señor Dn. Venustiano Carranza, Primer Jefe del E. C. y En. del Pod. Ejec. de la Nación, Veracruz, Ver.**
>
> Muy estimado Sr. y amigo distinguido:
>
> Confirmo mis dos anteriores de fechas 21 de enero ppdo. y 8 del que cursa, así como mis mensajes de ésta última y de hoy del que adjunto copia y que dice: *"AUN NO RECIBO SU MENSAJE 29.- CONFIRMO MI ANTERIOR 8 ACTUAL- TENGO VERDERA ANCIA CONOCER SUS APRECIABLES ORDNES ESTA CLAVE. ANTIER NOTICIAS ALARMANTES MONCLOVA, HOY SABESE VILLISTAS RETROCEDIERON SUR, DONDE FUERZAS NUESTRAS ATACANLOS, SUPONESE SEAN EULALIO GUIERREZ, QUIEN RUMORASE TAMBIEN ATACA ZACATECAS.- SALUDOLO RESPETUOSAMENTE.- I. de I. de C.- S. AGUIRRE."*
>
> Con efecto, el 12 del corriente las avanzadas Villistas se encontraron con las nuestras que eran al mando del Cornl. **Santo[s] Dávila**, en un punto al Sur de Monclova, donde éste y su gente estaban muy **descuidados y jugando a la baraja borrachos**, así es que cuando acordaron estaban bien sitiados y perdidos; unos fueron fusilados, otros se rindieron, y muy pocos escaparon, entre éstos **el loco Co[r]onel** herido levemente del antebrazo izquierdo, viniéndose hasta aquí a decir al Jefe de las Armas Gral. V. Dávila *"que se había escapado milagrosamente de entre el enemigo pistola en mano y obligado a matar a tres que le perseguían a pie y aprovechando un caballo que encontró a unos 200 pasos de distancia para salvarse"*, pero posteriormente se ha averiguado la verdad y es la que queda dicha al principio; con tal motivo el Gral. Dávila dicen que sufrió un fuerte coraje a la influencia del cual quería disponer su fusilamiento, pues que perdió toda su gente que serían alrededor de cincuenta hombres. En cuanto a las versiones de que por la retaguardia están atacando a los Villistas creo sea verosímil pues no se explica de otra manera que hayan retrocedido cuando venían a recuperar Monclova, ignorándose por supuesto qué fuerzas sean, persistiendo la creencia de que sea una parte de las comandadas por el Gral. Eulalio Gutiérrez, pero sobre éste han sido tan diversas las noticias de la Prensa que no hay francamente a qué atenerse, pero bien pudiera suceder, así como también puede ser cierto el ataque a Zacatecas por el mismo, fundando esta presunción en que la Oficina de la Western Union en Eagle Pass no recibe ya mensajes para aquella plaza como lo estaba haciendo todavía hasta ayer.
>
> Hoy supe también que el Gral. Maclovio Herrera deberá llegar muy en breve a Monclova comandando como tres mil hombres, así es que a pesar de no haber podido recuperar por ahora la plaza de Monterrey, siquiera hay la gran probabilidad de conservar estos puntos que son por demás interesantes como puntos de aprovisionamiento.
>
> Yo creo convenientes sus órdenes en el sentido de que debe revolucionarse con verdadera actividad tomando la ofensiva nuestras fuerzas, con lo que si no era posible alcanzar victorias, por cualquier circunstancia, al menos estableceríase una hostilización que siempre tendría preocupado al enemigo, pero estar como están, haciendo retiradas y descuidándose de manera tan reprochable, los resultados no hay para qué predecirse.
>
> Nada más tengo en estos momentos que me diera el placer de comunicarle, y pendiente de lo que usted se sirva ordenar, me hago el honor de reiterarle mis consideraciones distinguidas y suscribirme como siempre de usted,
> Afectísimo amigo, correligionario y atento seguro servidor. — **S. Aguirre**

### English Translation (Key Cipher Paragraph & Summary)

> *In fact, on the 12th of this month, the Villista advance guards ran into ours, which were under the command of Colonel **Santo[s] Dávila**, at a point south of Monclova, where he and his men were completely **careless and playing cards drunk**, so that by the time they realized it they were surrounded and lost; some were shot, others surrendered, and very few escaped—among them **the crazy Co[r]onel**, lightly wounded in the left forearm, who came all the way here to tell the Garrison Commander, Gen. V[icente] Dávila, "that he had miraculously escaped from among the enemy pistol in hand, forced to kill three who pursued him on foot, and taking advantage of a horse he found some 200 paces away to save himself." Afterward, however, the truth was discovered, and it is what was stated at the beginning; on that account Gen. Dávila is said to have flown into such a rage that he wanted to order his execution by firing squad, since he lost his entire force of around fifty men.*

*(Aguirre goes on to report that the Villistas unexpectedly withdrew south while advancing to retake Monclova—possibly attacked from the rear by Gen. Eulalio Gutiérrez, whose rumored attack on Zacatecas aligns with Western Union in Eagle Pass halting telegrams to Zacatecas—and notes that Gen. Maclovio Herrera is expected at Monclova shortly with ~3,000 men. Notably, Aguirre later writes in clear "descuidándose de manera tan reprochable" ["neglecting themselves in such a reprehensible manner"], directly echoing the enciphered "descuidados". Both Serapio Aguirre and Santos Dávila Arizpe were Coahuilan signatories of the March 1913 Plan de Guadalupe.)*

---

## 5. Statistical Certification (`cert_metrics.json`, Raw Unedited 62-Letter Replay)

All statistical controls were run strictly on the **unedited raw deterministic 62-letter output** (`santoadaviladescuidadosyjugandoalabarajaborrachosellococovonel`, zero manual edits) using `models/es_26.ngm`:

| Test / Control | Observed | Null Mean ± SD | `Z`-Score | Win Rate / Rank |
|---|---|---|---|---|
| **Null 1A (`n=500` random 13-pair involutions, 4-gram)** | `-2.27202` | `-7.94174 ± 0.88594` | **`+6.400`** | **`500/500`** |
| **Null 1A (`n=500` random 13-pair involutions, words)** | `10/12 (83.3%)` | `0.0682 ± 0.0772` | **`+9.909`** | **`500/500`** |
| **Null 1B (`n=500` random 26-letter perms, 4-gram)** | `-2.27202` | `-8.07322 ± 0.86757` | **`+6.687`** | **`500/500`** |
| **Null 1B (`n=500` random 26-letter perms, words)** | `10/12 (83.3%)` | `0.0642 ± 0.0750` | **`+10.257`** | **`500/500`** |
| **Null 1C (`n=500` shuffled CT under `K`, 4-gram)** | `-2.27202` | `-5.06601 ± 0.36383` | **`+7.679`** | **`500/500`** |
| **Null 1D (`n=50` equal-budget blind SA anti-hallucination)** | `-2.27202` | `-3.54438 ± 0.19544` | **`+6.510`** | **`50/50`** *(exact 62/62 recovery!)* |
| **6-Language Control (`es` vs `it/en/fr/la/de`)** | **`es: -2.27202`** | `#2 it: -2.99139` | margin `+0.719` | **`#1/6` (`p2` margin `+0.998`)** |

- **Blind SA Proof:** Equal-budget Simulated Annealing over 13-pair involutions with zero human priors recovers the exact 62-letter raw string `santoadaviladescuidadosyjugandoalabarajaborrachosellococovonel` and beats `50/50` identically-searched frequency-preserving ciphertext shuffles (`Z = +6.510`).
- **Exact Combinatorics:** `25!! = 7,905,853,580,625` 13-pair involutions (`p = 1.265 × 10⁻¹³`); general bijection across 18 observed CT types `8!/26! = 9.998 × 10⁻²³`; probability 6 reverse pairs match reciprocally given 6 forward pairs `14!/20! = 3.583 × 10⁻⁸`.

---

## 6. Prior-Art Clearance

- **Live Gate-0 Receipt (`gate0_aguirre_1915.json`, `2026-12-28T12:59:27Z`):** **`CLEAR`** (`exit 0`, `safe_for_first_ever_claim = True`, `targets_tree = 2,590` SHA `3903a8386e`), `0` `cyphersolver` targets/PRs/issues, and `academic_literature` (`OpenAlex` + `Crossref` + `Zenodo`) **`OPEN_CLEAR`** (`0` hits, `0` errors).
- **Direct Supplementary Checks:** `gh search issues` & `gh search prs` across `Aguirre`, `Serapio`, `7413`, `2889`, `XXI.27`, `Piedras Negras`, `borrachos`, `baraja`; direct Zenodo API query (`total: 0`); local `data/cyphersolver/catalogue.json` (`0` hits); full text/HTML/11-key audit of Narváez (2025, *Historia Mexicana* 75:2) and Narváez (2015) — **0 prior decipherments or key publications found**.
- **Scope Note:** Offline print monograph Narváez (2019, *Criptografía diplomática, política y militar en México, 1813–1926*) and unpublished AHGE legajo `14-2-64` sheets outside Narváez (2025) Figs. 1–11 were not physically checked.
