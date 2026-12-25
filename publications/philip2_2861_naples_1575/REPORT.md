# 1575 Viceregal Naples Cipher Letter to King Philip II (`ES/FHB - CD/ALCORT/D/0056`, Catalogue `#2861`)

**Status:** 5-Gate-Verified Cipher Block Read (`375 / 379` cipher tokens = `98.94%`, `0` unmapped tokens, `4` open external nomenclator codes) + 27-Line Latin-Letter Syllable-Spaced Spanish Postscript Transcribed (PDF pp. 1–2)  
**Target:** 1575 Viceregal Naples Cipher Letter to King Philip II (`#2861`)  
**Archive Reference:** `ES/FHB - CD/ALCORT/D/0056` — Fundación Hospital de Benasque, Fondo Colección Documental / Fundación Alcort (DARA record `i=764906`, Valle de Benasque, Huesca, Aragón, Spain)  
**Document Date & Place:** Naples, **14 April 1575** (*"De Napoles a 14 de Abril 1575"*, clear-text closing on PDF p. 1 / f. 1r, exported locally as `folio_4.jpg`)  
**Language:** 16th-century Castilian Spanish (with minor Neapolitan/Italianate orthography, e.g. `da presente`)  
**Cipher System:** Two-axis Spanish consonant–vowel + liquid-cluster (`CrV` / `ClV`) syllabary with reverse `VN` / `P_R` / `ES` syllabic bases and nomenclator codes — **key reconstructed from the ciphertext alone** *(earlier unverified "Philip II Cifra General / Devos Cg. 4–10" attribution dropped because no printed table in Devos 1950 has been matched value by value)*  

---

## 1. Live Gate-0 Prior-Art Receipt & Transparency Statement

- **Fresh Live Gate-0 Receipt:** `results/wave6/preflight/prior_art_philip2_2861_clean.json`
  - **Checked UTC:** `2026-12-20T04:14:41Z`
  - **Repository Scanned:** `dbourdeau/cyphersolver` full Git Tree (`1,571` entries in `targets/`, tree SHA `da943c2f13`)
  - **`targets/` Folder Matches:** `[]` (no solved or in-progress target folder exists for `#2861`)
  - **Live Challenge Page (`https://cyphersolver.com/solve/2861.html`):** HTTP `200`, `page_state: "CLAIMED_ON_PAGE"` — reflects strictly the user's own Wave-5 soft claim (`lskarada`, issue `#2718`, posted `2026-12-18`, recorded in PR `#2761`, standing until `2027-01-01`). No other contributor claim or solution exists on the page.
  - **Automated Gate Verdict:** `BLOCKED_PRIOR_ART` (`4` PR matches, `13` issue matches, `CLAIMED_ON_PAGE`). Exact audit of every returned match:
    1. **User's own prior soft claims / audit threads:** Issues `#2717`–`#2724`, `#2727`, and PR `#2761` (recording `lskarada`'s own soft claim `#2718` on `2026-12-18`).
    2. **Prior negative key-sheet test (explicitly credited):** **Brice Dudout (with Claude), issue `#779` / PR `#801`** established that the Benasque key sheet `ES/FHB - CD/ALCORT/D/0042` is an earlier c. 1547–1553 imperial cipher that does **not** decrypt `#2860`, `#2861`, `#2862`, or `#2864`. Our ciphertext-only recovery confirms that `#2861` uses a distinct two-axis Spanish syllabary/nomenclator system rather than `D/0042`.
    3. **Unrelated false-positive keyword/number collisions:** PR `#75` / issue `#63` and PR `#2047` (unrelated 1497 and 1522 Spanish letters containing the word `"vituallas"`); issues `#2185` and `#2190` (Chinese four-digit telegraph codebook numbers containing `"2861"`).
- **Offline Print-Check Caveat:** Live web searches across DARA Aragón (`i=764906`) and Spanish archival indexes returned only the DARA catalogue description (*"Carta cifrada dirigida al rey de España, que se completa con varias líneas en alfabeto latino"*), with no published transcription or decipherment found online. Because unindexed local Spanish archival print editions or unpublished municipal inventories cannot be ruled out solely by web search, we frame this work as a verified independent cryptanalysis and open-access edition rather than an absolute claim of zero offline prior transcription.

---

## 2. Physical Structure of the 4-Page PDF, Historical Significance & Sessa Attribution

### 2.1 Exact 4-Page Physical Description (`FHB_CD_ALCORT_D_0056.pdf`)
*(Erratum note: an earlier local export rotated the four JPEG filenames so that PDF page 1 was saved as `folio_4.jpg` and PDF page 2 as `folio_1.jpg`, which led our initial summary to misdescribe PDF page 2 as blank and mislocate the Duke of Sessa mention as a page-4 docket. Verified directly against the intact 4-page DARA PDF via `verification.json`:)*

- **PDF Page 1 (`f. 1r`, local export `folio_4.jpg`):** Salutation `+ / S. C. R. M.d`, 12-line cipher block (`L01–L12`, with `L01` struck through), clear secretarial closing (`Guarde nro S.or ... De Napoles a 14 de Abril 1575`), horizontal dividing rule, **8 lines of syllable-spaced Spanish in Latin letters** (`en es ta ma te rya ...`), and bottom-left secretarial marginal endorsement (`a su M.d sobre lo de las vituallas`).
- **PDF Page 2 (`f. 1v`, local export `folio_1.jpg`):** **Not blank** — **19 lines of the same syllable-spaced Spanish in Latin letters** continuing directly from the bottom of f. 1r (`vã e llos a to ma llas ...`), containing *"el duq[ue] de se sa ẽ / co sas de ha zy ẽ da"* on lines 5–6.
- **PDF Page 3 (`f. 2r`, local export `folio_2.jpg`):** Blank (paper fold, water staining, and faint ink show-through).
- **PDF Page 4 (`f. 2v`, local export `folio_3.jpg`):** Blank except for the vertical archival/filing docket along the upper-right margin (`[...] a su M.d En Nap[ole]s 14 de abril`, with an underlined archival number above right, reading `184` or `284` [?]).

### 2.2 Historical Significance & Direct Duke of Sessa Attribution
Addressed to `S. C. R. M.d` (*Sacra Católica Real Magestad*, King Philip II of Spain) from Naples on **14 April 1575**, this retained bifolio draft exposes waste and suspected profiteering in Mediterranean fleet provisioning:

- The cipher block reports that provisions (*vituallas*) currently procured in Naples **through the hand of the Royal Treasurer Alonso Sánchez** (*"por mano del tesorero Alonso Sanchez"* — historically *Tesorero General del Reino de Nápoles* in 1575) are **inferior in quality** to those obtainable elsewhere yet **cost Your Majesty a fourth part more** (*"la quarta parte mas"*) than what basic care and foresight would have secured.
- Anticipating the King's objection (*"and if it be asked of me why I do not remedy this, since I am here in place of Señor Don Juan [de Austria]"*), he answers *"because I cannot, nor is it in my hands"*, and petitions Philip II to order an inquiry while truthful accounts (*relaciones verdaderas*) are prepared to substantiate his charge.
- **Sender Attribution Grounded Directly in the f. 1v Text:** Rather than resting on an exterior docket, the attribution to **Gonzalo Fernández de Córdoba, 3rd Duke of Sessa** (Don Juan of Austria's lieutenant in Naples in spring 1575) is grounded directly in the first-person postscript on **PDF p. 2 (f. 1v, lines 4–15)**. Referring to himself in self-deprecating third person, the writer remarks: *"I warrant there will be no lack of someone who laughs that **the Duke of Sessa** should give advice on treasury matters, and will forget that we ruined/indebted men (`los perdydos`) and those of us who lack money know more about it than the well-off (`los sobrados`) who have no need of it..."* — contrasting his notorious personal debts with his clean record managing royal finances without oppressing vassals (*"pues se la acreçente syn desaforar sus vasallos"*, referring to his earlier governorship of Milan). Together with cipher L09 (*"pues estoi aqui en logar del Señor Don Juan"*), this establishes the 3rd Duke of Sessa as the author of this unsigned retained draft.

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

*Clear Spanish closing (`PDF p. 1 / f. 1r`, local `folio_4.jpg`):*
> *"Guarde n[uest]ro S[eñ]or la S. C. R. persona y stado de V. M.d por muy largos años con la salud y acresçentamiento que yo desseo y la xp[ist]iandad a menester. De Napoles a 14 de Abril 1575."*  
> *Bottom-left secretarial endorsement (`PDF p. 1 / f. 1r`):* *"a su M.d sobre lo de las vituallas."*

### English Translation (Cipher Block, L01–L12)

> **[Struck draft opening, L01–L03:]** *In an[other letter which goes with this di]s[patch I tell Your Majesty that I shall write separately what oc]curs to me concerning the provisions and munitions which in this [NOM:97] and [NOM:m][NOM:u] are supplied for the [NOM:45].*  
> **[Main body, L03–L12:]** *In this letter I will say that great is the distress I feel upon seeing Your Majesty's treasury so exhausted everywhere and so little account kept of it; for it is a thing beyond any [doubt] that the provisions presently supplied here through the hand of the Treasurer Alonso Sánchez—while not being as good as those which could be obtained by another route—cost Your Majesty a fourth part more than what they could have been bought for with a little care and foresight. And if it be asked of me why I do not remedy it, since I am here in place of Señor Don Juan, I shall answer: because I cannot, nor is it in my hands. I beseech Your Majesty to order consideration of a matter of such great importance, while in the meantime truthful accounts shall be compiled whereby it may be seen very clearly that what I write here is so.*

### Unresolved Nomenclator Codes & Scribal Notes
- **Unresolved external nomenclators (`4 / 379 = 1.06%`):** `97`, `m`, `u` (L02: *"en esta [97] y [m][u]"*) and `45` (L03: *"para la [45]"*) require the external 1575 nomenclator sheet for exact identification (contextually plausible slots such as *"ciudad y reyno"* / *"armada"*, left strictly unexpanded in deterministic output). **Check against the 27-line Latin-letter postscript (Section 3B):** the postscript does **not** repeat the struck-through L02–L03 phrasing and provides no direct key or gloss for `97`, `m`, `u`, or `45`; all four remain open. By contrast, `up` occurs `4×` (L01, L04, L07, L10) unambiguously as **`[V.M.]`** (*Vuestra Magestad*).
- **Verified scribal features on 5× ink crops:** L01 `CON ETE` (struck draft omits `S`), L02 `MUNICIONE` (omitted final `S`), L03 `GRANDE DESENTAMIENTO` (dittographic `8+ 8+` or 16th-c. variant of *descontentamiento*/*sentimiento*), L05 `DA PRESENTE` (`8'` = `DA`, Neapolitan/Italianate preposition), and L08 `DICERE` (`8. g+ c+`, 16th-c. *dixere*/*dicere*).

---

## 3B. Complete Transcription of Both Latin-Letter Syllable-Spaced Spanish Blocks (PDF p. 1 bottom & PDF p. 2)

Beneath the dated closing on PDF p. 1 (`f. 1r`) and continuing across PDF p. 2 (`f. 1v`), a freer personal drafting hand (distinct from the neat secretarial hand of the cipher and closing) adds **27 lines of plain Spanish written syllable by syllable** (`8` lines on f. 1r + `19` lines on f. 1v).

### Relationship to the Cipher Block
1. **Direct thematic continuation (`en esta materya`):** While the 12-line cipher block reports that provisions bought via Treasurer Alonso Sánchez are inferior and cost 25% more, the postscript explains the purchasing mechanism and remedy: when buying with ready cash in hand (*"con el dynero en la mano"*), one should not buy from middlemen/resellers (*"revendedores, que son los mercaderes que se aperçyben a comprallas quando syenten la neçesydad"*), but directly at the source where those merchants themselves obtain them (*"syno de donde van ellos a tomallas"*). It then turns into a self-deprecating personal defense of the Duke of Sessa offering financial advice to the King.
2. **Why it is written syllable by syllable:** Because the letter's cipher is a **syllabary**, pre-segmenting draft prose into open/closed syllables (*"en es ta ma te rya..."*) prepares a *minuta* for direct syllable-by-syllable encipherment by the cipher clerk — left here in plain Latin letters on the retained draft, complete with an authorial revision (`[mucho mas]` → `algo`) and `//` paragraph breaks.
3. **No resolution of open cipher codes (`97`, `m`, `u`, `45`):** Because the postscript speaks generally of *"estas cosas"*, *"los revendedores"*, and *"los mercaderes"* without echoing the struck L02–L03 clause, it does **not** identify `97`, `m`, `u`, or `45`.

### Block 1 — PDF Page 1 (`f. 1r`, local `folio_4.jpg`, 8 lines below `De Napoles a 14 de Abril 1575`)

| Line | Verbatim Syllable-Spaced Transcription | Word-Segmented 1575 Spanish |
|---|---|---|
| **P1_L01** | `en es ta ma te rya en po cas Ra` | `En esta materya, en pocas ra-` |
| **P1_L02** | `zo nes dy go q[ue] p u dyẽ do se cõ pra^r` | `zones dygo que, pudyendose comprar` |
| **P1_L03** | `quã do se ha ze cõ el dy ne ro` | `quando se haze con el dynero` |
| **P1_L04** | `en la ma no no se ã de to mar es` | `en la mano, no se an de tomar es-` |
| **P1_L05** | `tas co sas de los Re vẽ de do res` | `tas cosas de los revendedores,` |
| **P1_L06** | `q[ue] sõ los mer ca de res q[ue] se a per` | `que son los mercaderes que se aper-` |
| **P1_L07** | `çy bẽ a cõ pra llas quã do syẽ ten` | `çyben a comprallas quando syenten` |
| **P1_L08** | `la ne çe sy dad sy no de dõ de` | `la neçesydad, syno de donde` |

*(Bottom-left secretarial note beneath P1_L08: `a su M.d sobre lo de las vituallas`; tiny flourish/catchmark beneath final `de`.)*

### Block 2 — PDF Page 2 (`f. 1v`, local `folio_1.jpg`, 19 lines continuing directly from f. 1r)

| Line | Verbatim Syllable-Spaced Transcription | Word-Segmented 1575 Spanish |
|---|---|---|
| **P2_L01** | `vã e llos a to ma llas a qui p u` | `van ellos a tomallas. Aqui pu-` |
| **P2_L02** | `dyera de zyr [mu cho mas] {interlinear: algo} sy fuera` | `dyera dezyr [struck: mucho mas →] algo sy fuera` |
| **P2_L03** | `fis cal mas para so ly çi ta dor bas` | `fiscal, mas para solyçitador bas-` |
| **P2_L04** | `ta // {looped: yo fio q[ue] no fal te qui ẽ se Rya}` | `ta. // Yo fio que no falte quien se rya` |
| **P2_L05** | `de q[ue] a cõ se ge el duq[ue] de se sa ẽ` | `de que aconsege el duq[ue] de Sesa en` |
| **P2_L06** | `co sas de ha zy ẽ da y ol vy da ra` | `cosas de hazyenda, y olvydara` |
| **P2_L07** | `q[ue] los per dy dos y a q[ue] llos a quyẽ` | `que los perdydos y aquellos a quyen` |
| **P2_L08** | `nos fal ta sa be mos mas de lla` | `nos falta sabemos mas della` |
| **P2_L09** | `q[ue] los so br a dos q[ue] no lã me nes ter` | `que los sobrados que no la(n) menester,` |
| **P2_L10** | `y co no çe mos los ye Ros q[ue] a ue mos` | `y conoçemos los yerros que auemos` |
| **P2_L11** | `he cho me jor q[ue] los q[ue] nũ ca tro pe` | `hecho mejor que los que nunca trope-` |
| **P2_L12** | `ça rõ lo q[ue] por la bõ dad de dyos` | `çaron; lo que por la bondad de Dyos` |
| **P2_L13** | `no ma cae çy do ẽ la q[ue] tra te de` | `no m'a[a]caeçydo en la que trate de` |
| **P2_L14** | `v. m.d pues se la a cre çen te sy[n] des` | `V. M.d, pues se la acreçente syn des-` |
| **P2_L15** | `a fo rar sus va sa llos // por qui ẽ` | `aforar sus vasallos. // Por quien [es]` |
| **P2_L16** | `v. m.d y le su pli co per do ne lo q[ue] dy` | `V. M.d, y le suplico perdone lo que dy-` |
| **P2_L17** | `go q[ue] a cu[?] do a la ne çe sy dad pre sen` | `go, que acudo [?] a la neçesydad presen-` |
| **P2_L18** | `te y a las car gas q[ue] an te v. m.d mã` | `te y a las cargas que ante [sic] V. M.d man-` |
| **P2_L19** | `da do q[ue] po dr ya de zyr q[ue] [du?/ha?] rã` | `dado, que podrya dezyr que [duran?/haran?]` |

*Paleographic & drafting notes on Block 2:*
- **P2_L02:** `mu cho mas` is struck through with a horizontal pen line, with `algo` inserted interlinearly above `mu cho`.
- **P2_L04:** `yo fio q[ue] no fal te qui ẽ se Rya` is enclosed above and below by a single looped pen line (marking/bracketing rather than striking through the letters, as the sentence continues syntactically on P2_L05–L15).
- **P2_L15–L19 (drafting elisions & faded ink):** `por qui ẽ / v. m.d` compresses the formula *por quien [es] V. M.d*; on P2_L17 the syllable `cu` in `a cu do` is slightly blotted (`acudo` fits both stroke count and syntax *acudir a la necesidad*); on P2_L18 the ink reads literally `q[ue] an te v. m.d mã / da do` (likely a rapid drafting slip/omission around *mandado*); on P2_L19 the final two syllables after `de zyr q[ue]` are noticeably faded (`[du?/ha?] rã`) and are marked as uncertain rather than silently restored.

### English Translation (27-Line Latin-Letter Postscript)

> *On this matter, in a few words I say that when purchases can be made with cash in hand, one must not buy these things from resellers (`revendedores`), who are the merchants who stock up on them when they sense the need, but rather from where those merchants themselves go to obtain them. Here I could say [struck: much more →] something if I were a prosecutor (`fiscal`), but for a mere petitioner (`solicitador`) this suffices.*
>
> *I warrant there will be no lack of someone who laughs that the Duke of Sessa should give advice on treasury matters, and forgets that we ruined men (`los perdidos`) and those of us who lack it know more about it than the well-off (`los sobrados`) who have no need of it, and we recognize the mistakes we have made better than those who never stumbled — something which, by the goodness of God, has not befallen me with the [treasury] of Your Majesty that I managed, since I increased it without violating the privileges of (`desaforar`) your vassals.*
>
> *For [the sake of] who Your Majesty [is], I also beseech You to pardon what I say, for I am responding [?] to the present necessity and to the burdens which [before Your Majesty have been?] commanded, which one might say [continue? / will ...?].*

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
| Exported Page 1 (`folio_4.jpg`, f. 1r: cipher + closing + 8 Latin lines, byte-identical to DARA PDF page 1 `/JPXDecode` stream) | `1,127,763` | `cbd2d3a18a88af8a3bce2379bb2f62a81e7e064f770195df785f2282c30a9e84` |
| Exported Page 2 (`folio_1.jpg`, f. 1v: 19 Latin lines incl. Duke of Sessa passage, byte-identical to DARA PDF page 2) | `1,148,943` | `5cf4cc2677eb90aba61014f4e5ca226d99b323aecd531bbcbf5b1110fcda0671` |
| Exported Page 3 (`folio_2.jpg`, f. 2r: blank, byte-identical to DARA PDF page 3) | `1,006,346` | `b538f92055ea941aacce50f30d7803456bd0b721d8f13df9a54d8acd7dea190c` |
| Exported Page 4 (`folio_3.jpg`, f. 2v: exterior vertical docket, byte-identical to DARA PDF page 4) | `993,212` | `62e55974cc8719bae425eb43011b853c64549ad7d29a5883d8611a5ae7a8d0ee` |
| Diplomatic Cipher Transcription (`transcript_v3_final.txt`) | `1,620` | `f54c01141bd8dd5692c915bbc14f5732421de9d57c804ea2014dfb66a2835778` |
| Recovered Key Table (`key_table_2861.json`) | `3,660` | `f3c43133a8d2515a9242b612df160170f91f5501cab04779a3201f138fc6eb64` |
| Deterministic Decoded Output (`decoded_2861.json`) | `55,726` | `fcd5f9b925119e754cfd96d101c99cdc41e661b5fa59d9d8aa797cd465b67cf9` |
| Gate-4 Blind Solver Plaintext SHA-256 | — | `71785bc46e534f3ac88691c124724930c67ccf9bbba85eea45cbebf141034617` |
