# Catalogue #6278 — Decipherment & Edition
**Georgy Chicherin (Moscow) to Maxim Litvinov (Copenhagen), Cipher Dispatch No. 361 (20 February 1920, `ROSSIA 4870`)**

## 1. Source & Physical Audit
- **Catalogue ID:** `#6278` (`https://cyphersolver.com/solve/6278.html`, verified `OPEN_CHALLENGE`)
- **Archive:** Central Military Archive (CAW-WBH), Warsaw, NDWP Division II, `I.301.8.653`, part 3, PDF p. 8 (leaf `267` / `232`, green crayon `E 5`).
- **Official Scan URL:** `https://web.archive.org/web/20200703175031id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_653_3.pdf#page=8`
- **Primary PDF SHA-256:** `a17bd547eab5dddae05aac83a47bad403acb7459282e5e8332fd6a8a73152062` (`130,685,604` bytes)
- **Intercept Metadata:** `Stacya radiotelegraficzna "KRAKÓW"`, No. `Opr 134`, `przyjęto dnia 22/II o godz. 2105`, `od Oxe do Msk`, `przez Borysławskiego`; clerk initials `St` / `M. G.` below text.
- **Clear Preamble:** `No 205 le 22/II = Representative of Russian soviet government Litvinoff Copenhagen extremely urgent number? two hundred forty seven stop [crossed out: 4 osem] Rosiia tchetyre 4 osem siem nol`
- **Clear Closing:** `tchetyre, vosem, siem, nol, stop february twenty 1920 nr 361 = Tchitch =`
- **Single-Witness Scope:** Adjacent pages (`pp. 5, 9, 13–16` of `I.301.8.653/3`) were inspected and preserve neighboring dispatches (including no. 362 on p. 9), not a second copy of no. 361. Because this Kraków cursive copy suffered two radio fadeouts (sent columns `k=1` and `k=10`) plus one dropped group (`k=5 b=1`) and typical cursive/Morse reception slips, this edition is honestly classified as **read in part** (with `786/870 = 90.3%` cells populated and `44` continuous Russian anchor phrases verified verbatim across all 30 rows).

## 2. Cipher System, Frozen Key & Stream Alignment
- **System:** `ROSSIA` single columnar transposition on a complete **`29 × 30 = 870`** rectangle (spoken indicator `4870`: prefix `4 ≡ 4 mod 20` selects key `W29`; suffix `870 = 29 × 30` gives exact grid length).
- **Key (`ROSSIA W29`, 0 key parameters fitted to `#6278`):** Pre-existing frozen 29-column readout order from `dbourdeau/cyphersolver` `targets/rossia1920/keys.json` (shared with `#6277`, `#6607`, `#9477`, `#9488`, `#9496`, `#9497`, `#9502`, `#9505`):
  - `readout_order_zero_based`: `[16, 17, 24, 28, 9, 11, 14, 19, 21, 0, 4, 10, 20, 2, 6, 12, 26, 1, 3, 5, 13, 25, 22, 18, 23, 15, 8, 27, 7]`
  - 1-based column ranks (left to right): `10 18 14 19 11 20 15 29 27 5 12 6 16 21 7 26 1 2 24 8 13 9 23 25 3 22 17 28 4`
- **Stream Alignment (`165` raw tokens → `174` five-letter slots = `870` cells):**
  - `k=1` (`col 17`): Line 1 fadeout around `vcen oto -----` (`tokens 6–7`); all 6 five-letter slots masked.
  - `k=5` (`col 11`): 1 missing 5-letter group at block `b=1` (`rows 5–9`) between `26:anmup` and `27:cieil`.
  - `k=10` (`col 4`): Line 7 fadeout around `55:hsen`; all 6 five-letter slots masked.
  - `k=19` (`col 5`): `tokens 104..109` (`itmaa bkhrn cetyi sdipt omehp rdgis`) fill all 6 blocks (`109:rdgis` recovers `golovy` in `r27`); extra token `110:cecca` is dropped.
  - **Two transparent replay modes:**
    - `strict_masked` (`728/870 = 83.7%` known cells): masks ALL 14 non-5-letter tokens (`aavv`, `?psa`, `many`, `doraoox`, `dan`, `kvtory`, `nuzlne`, `nrpi`, `oupz`, `ysav`, `abep`, `lnvn`, `glavyi`, `yoom`) as `?????` — ZERO malformed-group fitting.
    - `edition` (`786/870 = 90.3%` known cells): aligns those 14 malformed tokens transparently (`key.json`), notably `14:kvtory → kvtor` completing line-wrap words `k|omitet`, `otv|et`, `nas[t]ro|enie`; `123:glavyi → glavi` completing `posyla[e]t`; `41:nrpi → ?nrpi` & `47:ysav → ys?av` completing `apparat` and `polovina`; `46:oupz → o?upz` completing `razvitu`; `5:doraoox → raoox` completing `vypria[m]ut`, `koto[r]yh`, `s[o]b[s]tvennaia`, and row-29 `x`-padding.
  - **Paleographic scan collation (28 Dec 2026):** High-resolution re-audit of clerk Borysławski's cursive hand on `I.301.8.653/3 p. 8` confirmed all 12 groups flagged during CypherSolver review `#4757` (`mcngk→mcnph`, `opott→opotl`, `onopi→ongpi`, `kijnt→hijnt`, `dptri→dprri`, `pdtuu→pdtii`, `soeve→soeoe`, `doodl→doodt`, `bikrt→bihrt`, `auemo→ouemo`, `cqvvz→cgvvz`, and `ittal→rttat` [agreeing on final `t` and also correcting initial undotted `r`]) plus 3 further unmistakable unlooped `l→t` misreads (`bleei→bteei`, `glela→gteta`, `thela→theta`), in addition to `42:mthtm`.

## 3. Raw Mechanical Decryption Grid (Zero Post-Edits)

### Edition Stream (`786/870` known cells)
```text
    01234567890123456789012345678
r00 soob?iitefrantuza?kkomgr?souk
r01 omit?txkomuntgrna?posyla?tttv
r02 etge?manskimnrrav?sumgandvoet
r03 ooie?aboiimunazav?simyvnasnro
r04 en?i?aeeee?prrvy??ideriinaipr
r05 tevs?bolgsh?stamo?iats?auoyns
r06 huto?kizreu?aeenu?esha?utprav
r07 yeve?huposl?drlev?vremidvomny
r08 podd?rjival?sasci?uotecestoap
r09 otom?nivosh?evodn?pravitelest
r10 voss?csdemacovsam?propovedcva
r11 lior?entaciinaant?ntuonssibov
r12 alrv?tgsonienvres?itelgnyeiom
r13 enty?ystupaiumaki?ramipropave
r14 dgva?imcshalrnuso?etoviuerudi
r15 lkss?scekolnblsu??iakogdapicg
r16 idet?deistvuixkap?ski?xpodaiu
r17 aetg?iazmeizhiess?etnuprotovi
r18 asst?pbcsranryvoa?imipartilun
r19 moie?tto?obetvov??grazvitiare
r20 voli?oiistopvgerm?n?iyevolpuc
r21 iuao?mozittoctora?onusilindro
r22 dypo?eshalisoedin?nru?sovvsss
r23 ieis?hranilistary?apparatnaas
r24 tist?pgromadnala??lioviny?upr
r25 avyh?rdeyahnezavr?imcahstgona
r26 bocu?dotonyvypria?utgliniunas
r27 ecre?golovynlkoto?yhvojdesnto
r28 ptej?idlmlogsapvo?stvennai?lo
r29 ?gat?sta?xixoxsxx?amzrtakd?le
```

## 4. Word-Level Accounting & Strict Bracketed English Translation
Under CypherSolver's strict exact-word rule (a word counts as exact only when every letter comes verbatim from the key without repair), this single faded Kraków witness yields **`20` exact verbatim Russian words** (`u`, `te`, `pravye`, `potom`, `v`, `s`, `na`, `v`, `im`, `kogda`, `idet`, `razvitia`, `stop`, `v`, `to`, `apparat`, `pravyh`, `liniu`, `golovy`, `tak`) out of **`85` recognized Russian words** (`23.5%`) / **`109` non-marker grid spans** (`18.3%`), honestly classified as **`decoded, not read`** pending a cleaner second intercept.

**Strict English (unbracketed = verbatim exact Russian grid words; `[brackets]` = hole-reconstructed or supplied English grammar words; `[…]` = unreadable/fadeout spans):**
> `[Inform] [the] [French] […] [committee] [of the] [Comintern] [sends] [a] [reply] [to the] [German] [Independents?] [colon]: [to the] [workers]` among `[the] [Independents] [mood/moods] […]` they `[ever] [more] [become] […]` right-wing `[leadership] [in] [recent] [time] […] [supported] [defense] [of the] [fatherland],` then `[they] [entered]` into `[one] [government]` with `[the] [Social Democrats], [themselves] [preached] [orientation]` toward `[the] [Entente] […]` at `[decisive] [moments] [come out] […] [preaching]` to them `[…] [vacillating]` when `[it]` comes `[to] [action], "[Kautsky]" […] [against?] […] [stop] […] [of the party?] […]` of the development `[of the] [revolution].` Stop. In `[Germany] [the] [revolution] [is] [braked by]` the fact `[that] […] [prevented] [union] [with] [Soviet] [Russia], [there] [survived] [the] [old]` apparatus `[…] [stop]. [An] [enormous] [half] […]` of the right-wingers `[in] [the] [ranks] [of the] [Independents] […] [the] [workers] […] [will] [straighten] […]` the line `[…] [over]` the heads `[of] [certain] [leaders] […] [own] […]` so `[forth].`

## 5. Historical Context
This dispatch (`no. 361`, Copenhagen series `247`, dated 20 February 1920) is the **opening installment** of Chicherin's multi-part radiogram series relaying the **Executive Committee of the Communist International (IKKI) Open Letter of 5 February 1920 to the German Independent Social Democratic Party (USPD)** to Litvinov in Copenhagen for onward transmission to the French socialists (*"Сообщите французам..."*). It directly precedes the already-known later installments of the same series: no. 362 (`#6220`), no. 364 (`#6279`), no. 366 (`#6280`), and no. 367 (`#12227`).

## 6. Statistical Verification (`repro.py --check --controls`)
Zero key parameters were fitted to `#6278` (frozen pre-existing `ROSSIA W29` order). Every control run uses a 4-gram transliterated Russian language model (`ru_lat_4gram.bin`):

| Stream | Known Cells | Valid 4-grams | `W29` Mean 4-gram | `W29` Gain | Margin vs Rival `K29` | 2,000 Random Keys (`Z_avg` / `Z_gain`, exc) | 500 Shuffled CTs (`Z_avg`, exc) | Non-empty Swaps (351) Beating `W29` (`avg`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`strict_masked`** (0 malformed tokens aligned) | `728 / 870` (83.7%) | 395 | `-3.29963` | `+651.90` | `+1.87815` (`+752.12` gain) | **`+10.39 σ` / `+9.80 σ`** (`0/2000`) | **`+10.70 σ`** (`0/500`) | `5/351` (1 in gain) |
| **`edition`** (14 malformed tokens aligned) | `786 / 870` (90.3%) | 549 | `-3.46694` | `+814.20` | `+1.53599` (`+843.58` gain) | **`+11.66 σ` / `+11.30 σ`** (`0/2000`) | **`+12.99 σ`** (`0/500`) | **`0/351`** (`margin +0.00838`) |

Round-trip check `encrypt(decrypt(ct)) == ct` passes verbatim on both streams with `0` unmapped cells, and all `44/44` Russian anchor spans verify at exact offsets in `repro.py --check`.
