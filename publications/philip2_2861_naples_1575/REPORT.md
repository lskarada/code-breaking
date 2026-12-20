# 1575 Viceregal Naples Cipher Letter to King Philip II (`ES/FHB - CD/ALCORT/D/0056`, Catalogue `#2861`)

**Status:** 5-Gate-Verified Full Reading (`375 / 379` cipher tokens = `98.94%`, `0` unmapped tokens, `4` unresolved external nomenclator tokens)  
**Target:** 1575 Viceregal Naples Cipher Letter to King Philip II (`#2861`)  
**Archive Reference:** `ES/FHB - CD/ALCORT/D/0056` — Fundación Hospital de Benasque, Fondo Colección Documental / Fundación Alcort (DARA record `i=764906`, Valle de Benasque, Huesca, Aragón, Spain)  
**Document Date & Place:** Naples, **14 April 1575** (*"De Napoles a 14 de Abril 1575"*, clear-text closing on `folio_4.jpg`)  
**Language:** 16th-century Castilian Spanish (with minor Neapolitan/Italianate orthography, e.g. `da presente`)  
**Cipher System:** Philip II *Cifra General* (Devos `Cg. 4–10` family, 1567–1575) — 2-axis consonant–vowel + liquid-cluster (`CrV` / `ClV`) syllabary with reverse `VN` / `P_R` / `ES` syllabic bases and nomenclator codes  

---

## 1. Live Gate-0 Prior-Art Receipt & Transparency Statement

- **Fresh Live Gate-0 Receipt:** `results/wave6/preflight/prior_art_philip2_2861_clean.json`
  - **Checked UTC:** `2026-12-20T04:14:41Z`
  - **Repository Scanned:** `dbourdeau/cyphersolver` full Git Tree (`1,571` entries in `targets/`, tree SHA `da943c2f13`)
  - **`targets/` Folder Matches:** `[]` (no solved or in-progress target folder exists for `#2861`)
  - **Live Challenge Page (`https://cyphersolver.com/solve/2861.html`):** HTTP `200`, `page_state: "CLAIMED_ON_PAGE"` — reflects strictly the user's own Wave-5 soft claim (`lskarada`, issue `#2718`, posted `2026-12-18`, recorded in PR `#2761`, standing until `2027-01-01`). No other contributor claim or solution exists on the page.
  - **Automated Gate Verdict:** `BLOCKED_PRIOR_ART` (`4` PR matches, `13` issue matches, `CLAIMED_ON_PAGE`). Exact audit of every returned match:
    1. **User's own prior soft claims / audit threads:** Issues `#2717`–`#2724`, `#2727`, and PR `#2761` (recording `lskarada`'s own soft claim `#2718` on `2026-12-18`).
    2. **Prior negative key-sheet test (explicitly credited):** **Brice Dudout (with Claude), issue `#779` / PR `#801`** established that the Benasque key sheet `ES/FHB - CD/ALCORT/D/0042` is an earlier c. 1547–1553 imperial cipher that does **not** decrypt `#2860`, `#2861`, `#2862`, or `#2864`. Our recovery confirms that `#2861` uses Philip II's distinct 1567–1575 two-axis *Cifra General* system rather than `D/0042`.
    3. **Unrelated false-positive keyword/number collisions:** PR `#75` / issue `#63` and PR `#2047` (unrelated 1497 and 1522 Spanish letters containing the word `"vituallas"`); issues `#2185` and `#2190` (Chinese four-digit telegraph codebook numbers containing `"2861"`).
- **Offline Print-Check Caveat:** Live web searches across DARA Aragón (`i=764906`) and Spanish archival indexes returned only the DARA catalogue description (*"Carta cifrada dirigida al rey de España, que se completa con varias líneas en alfabeto latino"*), with no published transcription or decipherment found online. Because unindexed local Spanish archival print editions or unpublished municipal inventories cannot be ruled out solely by web search, we frame this work as a verified independent cryptanalysis and open-access edition rather than an absolute claim of zero offline prior transcription.

---

## 2. Historical Significance & Attribution

Addressed to `S. C. R. M.d` (*Sacra Católica Real Magestad*, King Philip II of Spain) from Naples on **14 April 1575**, this 12-line encrypted retained draft exposes waste and suspected profiteering in Mediterranean fleet provisioning:

- The writer expresses *"great distress at seeing Your Majesty's treasury so exhausted everywhere and so little account kept of it"*.
- He reports that provisions (*vituallas*) currently procured in Naples **through the hand of the Royal Treasurer Alonso Sánchez** (*"por mano del tesorero Alonso Sanchez"* — historically *Tesorero General del Reino de Nápoles* in 1575) are **inferior in quality** to those obtainable elsewhere yet **cost Your Majesty a fourth part more** (*"la quarta parte mas"*) than what basic care and foresight would have secured.
- Anticipating the King's objection (*"and if it be asked of me why I do not remedy this, since I am here in place of Señor Don Juan [de Austria]"*), he answers *"because I cannot, nor is it in my hands"*, and petitions Philip II to order an inquiry while truthful accounts (*relaciones verdaderas*) are prepared to substantiate his charge.
- **Sender Attribution (Hedged):** Catalogue `#2861` lists an unknown sender, and `folio_4.jpg` is an unsigned minute (confirmed by the struck-through opening draft on Line 1 and the marginal endorsement *"a su M.d sobre lo de las vituallas"*). Line 9 (*"pues estoi aqui en logar del señor Don Juan"*) together with the clear-text verso note on `folio_1.jpg` mentioning *"el duq[ue] de Sesa en cosas de hazyenda"* strongly points to **Gonzalo Fernández de Córdoba, 3rd Duke of Sessa** (Don Juan of Austria's lieutenant in Naples in spring 1575), presented here as a well-supported historical attribution rather than an autograph signature.

---

## 3. Complete Diplomatic Edition & English Translation

Deterministic token-by-token replay (`repro.py`) decodes **`375 / 379` cipher tokens (`98.94%`)** across `97` unique cipher token types, with **`0` unmapped tokens** and **`4` explicitly marked unresolved external nomenclator tokens** (`97`, `m`, `u` on L02; `45` on L03). Struck-through manuscript spans are enclosed in `[ ... ]`.

| Line | Raw Deterministic Replay (`repro.py`) | Word-Segmented 1575 Spanish |
|---|---|---|
| **L01** | `ENO[TRACARTAQUEVACONETEDE]S[PACHODIGOA[V.M.]QUEESCRIVIREAPARTELOQUESEMEO]` | `En o[tra carta que va con e(s)te de]s[pacho digo a V.M. que escrivire a parte lo que se me o-]` |
| **L02** | `FRECECERCADELASVITUALLASYMUNICIONEQUEENESTA[NOM:97]Y[NOM:m][NOM:u]SEPROVEEN` | `[o]frece cerca de las vituallas y municione(s) que en esta [NOM:97] y [NOM:m][NOM:u] se proveen` |
| **L03** | `PARALA[NOM:45]ENESTADIREQUEESGRANDEDESENTAMIENTOQUETENGODEVERLAHAZIEN` | `para la [NOM:45]. En esta dire que es grande desentamiento que tengo de ver la hazien-` |
| **L04** | `DADE[V.M.]TANACABADAENTODASPARTESYQUESETENGATANPOCAQUENTACONELLAPUES` | `da de V.M. tan acabada en todas partes y que se tenga tan poca quenta con ella, pues` |
| **L05** | `ESCOSASINNIN[GUNADUDA]QUELASVITUALLASQUEDAPRESENTESEPROVEENAQUIPORMA` | `es cosa sin nin[guna duda] que las vituallas que da presente se proveen aqui por ma-` |
| **L06** | `NODELTESOREROALONSOSANCHEZCONNOSERTANBUENASCOMOSEPODRIANHA` | `no del tesorero Alonso Sanchez, con no ser tan buenas como se podrian ha-` |
| **L07** | `VERPOROTRAVIAQUESTANA[V.M.]LAQUARTAPARTEMASDEAQUELLOENQUESEPODRIAN` | `ver por otra via, questan a V.M. la quarta parte mas de aquello en que se podrian` |
| **L08** | `HAVERCOMPRADOCONUNPOCODECUYDADOYPREVENCIONYSISEMEDICEREQUEPOR` | `haver comprado con un poco de cuydado y prevencion; y si se me dicere que por-` |
| **L09** | `QUENOLOREMEDIOPUESESTOIAQUIENLOGARDELSENORDONJUANRESPON` | `que no lo remedio pues estoi aqui en logar del Señor Don Juan, respon-` |
| **L10** | `DEREQUEPORQUENOPUEDONIESENMIMANOSUPLICOA[V.M.]MANDECONSIDERARENNE` | `dere que porque no puedo ni es en mi mano. Suplico a V.M. mande considerar en ne-` |
| **L11** | `GOCIOQUETANTOIMPORTAQUEENTRETANTOSEYRANHAZIENDORELACIONESVERDADE` | `gocio que tanto importa, que entre tanto se yran haziendo relaciones verdade-` |
| **L12** | `RASPORDONDESEVEAMUYCLAROSERASILOQUEAQUIESCRIVO` | `ras por donde se vea muy claro ser asi lo que aqui escrivo.` |

*Clear Spanish closing (`folio_4.jpg`):*
> *"Guarde n[uest]ro S[eñ]or la S. C. R. persona y stado de V. M.d por muy largos años con la salud y acresçentamiento que yo desseo y la xp[ist]iandad a menester. De Napoles a 14 de Abril 1575."*  
> *Marginal endorsement:* *"a su M.d sobre lo de las vituallas."*

### English Translation

> **[Struck draft opening, L01–L03:]** *In an[other letter which goes with this di]s[patch I tell Your Majesty that I shall write separately what oc]curs to me concerning the provisions and munitions which in this [NOM:97] and [NOM:m][NOM:u] are supplied for the [NOM:45].*  
> **[Main body, L03–L12:]** *In this letter I will say that great is the distress I feel upon seeing Your Majesty's treasury so exhausted everywhere and so little account kept of it; for it is a thing beyond any [doubt] that the provisions presently supplied here through the hand of the Treasurer Alonso Sánchez—while not being as good as those which could be obtained by another route—cost Your Majesty a fourth part more than what they could have been bought for with a little care and foresight. And if it be asked of me why I do not remedy it, since I am here in place of Señor Don Juan, I shall answer: because I cannot, nor is it in my hands. I beseech Your Majesty to order consideration of a matter of such great importance, while in the meantime truthful accounts shall be compiled whereby it may be seen very clearly that what I write here is so.*

### Unresolved Nomenclator Codes & Scribal Notes
- **Unresolved external nomenclators (`4 / 379 = 1.06%`):** `97`, `m`, `u` (L02: *"en esta [97] y [m][u]"*) and `45` (L03: *"para la [45]"*) require the external 1575 nomenclator sheet for exact identification (contextually plausible slots such as *"ciudad y reyno"* / *"armada"*, left strictly unexpanded in deterministic output). By contrast, `up` occurs `4×` (L01, L04, L07, L10) unambiguously as **`[V.M.]`** (*Vuestra Magestad*).
- **Verified scribal features on 5× ink crops:** L01 `CON ETE` (struck draft omits `S`), L02 `MUNICIONE` (omitted final `S`), L03 `GRANDE DESENTAMIENTO` (dittographic `8+ 8+` or 16th-c. variant of *descontentamiento*/*sentimiento*), L05 `DA PRESENTE` (`8'` = `DA`, Neapolitan/Italianate preposition), and L08 `DICERE` (`8. g+ c+`, 16th-c. *dixere*/*dicere*).

---

## 4. Recovered Key Table (`key_table_2861.json`)

- **Axis 1 — Vowel Modifiers (Trailing / Superscript):** `'` = `A`, `+` = `E`, `.` = `I`, `6` = `O`, `p` = `U`.
- **Axis 2 — Liquid-Cluster Infixes:** `-` (bar through base) inserts `R` (`CrV`, e.g., `a-6=PRO`, `a-+=PRE`, `a-=PRA`, `8-.=DRI`, `6-'=GRA`, `g-.=CRI`; on reverse base `o`, `o-'=AN`, `o-.=IM`); `_` (underline beneath base) inserts `L` (`ClV`, e.g., `a_.=PLI`, `g_'=CLA`).
- **Consonant / CV Bases:** `2=N` (`266=NGO`), `3=M`, `4=L`, `6=G`, `8=D`, `a=P`, `b=QU` (`b+=QUE, b.=QUI, bp=QU`), `c=R`, `d=S`, `ch=CH` (`ch6=CHO, ch+=CHE`), `e=T`, `f=V`, `g=C` (`g+=CE/XE`), `n=B`, `s=H`, `E=J` (`Ep=JU`), `16=LL` (`16=LL, 16'=LLA, 166=LLO`), `7+=FRE`, `t'=TRA`.
- **Reverse / Special Bases:** `o=A` standalone, `_N` modified (`o'=AN, o+=EN, o6=ON, op=UN`); `tt=TRE` standalone (`tt'=PAR, tt6=POR`); `v=S` (`v+=ES`); `+=R` (`+'=AR`).
- **Standalone Vowels / Letters / Nomenclators:** `10=A`, `12=I`, `13=O`, `1.=ZI`, `h=Y`, `T=E`, `G=Z`, `up=[V.M.]`; unresolved nomenclators: `97`, `m`, `u`, `45`.

---

## 5. Five-Gate Blind Certification Summary (Verbatim from `verify_stats_output.txt`)

All automated statistical gates ran with **zero hand-pinned letters, zero letter priors, zero order swaps**, and strictly uniform 2-axis decomposition (`N = 679` atoms, `V = 44`):

| Gate | Protocol | Verified Output (`repro.py`, `exit 0`) | Verdict |
|---|---|---|---|
| **Gate 1** | `1.00×` intact-compound matched nulls (`n_nulls = 500`, `es_26`, blind) | `real = -1534.8600` (`-2.2605/atom`), `null = -1704.7596 +/- 19.8876` (`pop_sd = 19.8677`, `max_null = -1643.6000`), **`Z_samp = +8.5430`** (`Z_pop = +8.5515`), **`beats = 500/500`**, `emp_p = 0.001996`, `p_param_samp = 6.540e-18`, **`bonf(m=485) = 3.172e-15`**, `bonf(m_all=1800) = 1.177e-14 << 1e-4` | **PASS** |
| **Gate 2** | Zero-refit Split-Half LOO (`200` permutations per direction) | `L01_06 -> L07_12`: `heldout = -740.7790` (`-2.3006/atom`, `cov = 322/328`), **within-class `Z = +5.1268` (`200/200`)**, unrestricted `Z = +5.6813` (`200/200`). `L07_12 -> L01_06`: `heldout = -833.8215` (`-2.4524/atom`, `cov = 340/351`), **within-class `Z = +3.8455` (`200/200`)**, unrestricted `Z = +5.2611` (`200/200`). | **PASS** |
| **Gate 3** | 5-Language Blind Control (`n_nulls = 25` each) | **`es_26`: `-1556.0900` (`-2.2917/atom`), `Z = +7.5339` (`25/25`)** — clear outlier over `la_uv_26` (`-1633.4100`, `Z = +5.2582`), `en_26` (`-1782.5600`, `Z = +4.4037`), `it_uv_26` (`-1650.3500`, `Z = +3.9185`), `fr_26` (`-1603.1100`, `Z = +3.0473`). | **PASS** |
| **Gate 4** | Bitwise Deterministic Replay | `orig = -1534.86`, `rep1 = -1534.86`, `rep2 = -1534.86`, `exact_match = True`, blind `pt_sha256 = 71785bc46e534f3ac88691c124724930c67ccf9bbba85eea45cbebf141034617` | **PASS** |
| **Gate 5** | Independent Blind Verification Arbiter (`5dbddd22`) | Anti-circularity pre-crack check (`transcript_v1 Z = +6.42`, `v2 Z = +8.22`), 5× ink crop audit, historical corroboration of Treasurer Alonso Sánchez & Don Juan of Austria in Naples (April 1575) | **CONFIRMED_CRACK** |

---

## 6. End-to-End SHA-256 Provenance Chain

All hashes below were independently verified on `2026-12-20` by `repro.py` and `results/local_audit/incident_2861/recovered/verification.json` (which resolved the earlier Wave-5 local PDF stub overwrite by re-fetching the intact DARA PDF and matching all four exported folios byte-for-byte):

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| Recovered DARA Aragón PDF (`FHB_CD_ALCORT_D_0056.pdf`, `https://opacaraimagenes.aragon.es/a4/63/FHB_CD_ALCORT_D_0056.pdf`) | `1,903,106` | `05cb0f906708182483efb94682574142efaace91ecf30dba88f7b750878afe5f` |
| Exported Page 1 (`folio_4.jpg`, byte-identical to DARA PDF page 1 `/JPXDecode` stream) | `1,127,763` | `cbd2d3a18a88af8a3bce2379bb2f62a81e7e064f770195df785f2282c30a9e84` |
| Diplomatic Cipher Transcription (`transcript_v3_final.txt`) | `1,620` | `f54c01141bd8dd5692c915bbc14f5732421de9d57c804ea2014dfb66a2835778` |
| Recovered Key Table (`key_table_2861.json`) | `3,370` | `3e4cd6e178b05bfdcf227aa8d33259ab158708e82c5653acc2beac8640da5bf2` |
| Deterministic Decoded Output (`decoded_2861.json`) | `55,726` | `f5d18b9b6f96a34f2c428f245c80ebab042fbacba2cc83a6b0c9efa80e6ed061` |
| Gate-4 Blind Solver Plaintext SHA-256 | — | `71785bc46e534f3ac88691c124724930c67ccf9bbba85eea45cbebf141034617` |
