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
  - **Single visual scan collation:** Token `42` (`L05`) verified directly on the 220-DPI scan as `mthtm` (round-arch `h` identical to `hsen`/`hullh`/`thypo`), completing `koto[r]yh vojde[i]` in row 27.

## 3. Raw Mechanical Decryption Grid (Zero Post-Edits)

### Edition Stream (`786/870` known cells)
```text
    01234567890123456789012345678
r00 soob?iitefrantuza?kkomgr?souk
r01 omil?txkomuntgrna?posyla?tttv
r02 etge?manskimnrrav?sumgandvoet
r03 voie?aboiimunazav?simyvnasnro
r04 en?i?aeeee?prrvy??ideriinaipr
r05 tevs?bolgsh?stamo?iats?auoyns
r06 huto?kizreu?aeenu?esha?utprav
r07 yeve?huposl?drlev?vremidvomny
r08 podd?rjival?sasci?uolecestoap
r09 otom?nivosh?evodn?pravitetest
r10 voss?csdemacovsam?piapovedcva
r11 lior?entaciinaant?ntuonssibov
r12 alrv?tgsonienvres?itelonyeiom
r13 enty?ystugaiumaki?ramipropave
r14 dgva?imcskalrnuso?eloviuerudi
r15 lkss?scekolnblsu??iakogdapicg
r16 idet?deistvuixkap?ski?xpodaiu
r17 aetg?iazmeizkiess?etnuptotovi
r18 asst?pbcsranryvoa?imipartulun
r19 moie?tto?obetvov??grazvituare
r20 voli?oiistopvgerm?n?iyevolpuc
r21 iuao?mozittoclora?onusilindro
r22 dypo?eshalisoedin?nru?sovvsss
r23 ieis?hranilislary?apparatnaas
r24 tist?pgromadnala??lioviny?upr
r25 avyh?rdeyahnezavr?imcakstgona
r26 bocu?dotonyvypria?utqliniunas
r27 ecre?golovynlkoto?yhvojdesnto
r28 ptej?idlmlogsapvo?stvennai?lo
r29 ?gat?sla?xixoxsxx?amzrtakd?le
```

## 4. Row-by-Row Reading (Russian & English)
Square brackets `[...]` mark letters obscured by the two fadeout columns (`c=4`, `c=17`), reception slips, or genuinely unreadable stretches (`[…]`).

**Russian (continuous reading in part):**
> **Сообщ[и]те француза[м]: [Исполнительный?] комитет Коминтерна посылает [о]твет германским [независимым] […] [р]абочим у независимых настроение […] те все больше становятся […] правые верхи [в] последнее время […] поддерживали защиту отечества, потом они вошли в одно правительство с соцдемами, сами проповедовали ориентацию на Антанту, […] в решительные моменты выступают […] проповедуя им […] колеблющиеся, когда [речь] идет [о] действии, «Каутский» […] [изменники?] […] стоп […] развитию революции. Стоп. В Германии революцию тормозит то, что […] помешали соединению [с] Советской [Рос]сией, сохранились [ст]арый аппарат […] стоп. Громадная половина […] правых [в] рядах независимых […] [ра]бочие […] выпрямят линию […] через головы […] которых вождей […] собственная […] [и] мир [и] так далее.**

**English (translation of recovered passages):**
> "Inform the French: the [Executive?] Committee of the Comintern is sending a reply to the German Independents [USPD] […] the mood among the Independent workers […] they are increasingly becoming […] the right-wing leadership lately […] supported the 'defense of the fatherland', then entered a single government with the Social Democrats, themselves preached orientation toward the Entente, […] at decisive moments come out […] preaching to them […] vacillating when it comes to action, 'Kautsky' […] [traitors?] […] stop […] to the development of the revolution. Stop. In Germany the revolution is braked by the fact that […] prevented union with Soviet Russia, the old apparatus survived […] stop. An enormous [part/half] […] of the right-wingers in the ranks of the Independents […] the workers […] will straighten the line […] over the heads […] of whose leaders […] their own […] [and] peace, and so on."

## 5. Historical Context
This dispatch (`no. 361`, Copenhagen series `247`, dated 20 February 1920) is the **opening installment** of Chicherin's multi-part radiogram series relaying the **Executive Committee of the Communist International (IKKI) Open Letter of 5 February 1920 to the German Independent Social Democratic Party (USPD)** to Litvinov in Copenhagen for onward transmission to the French socialists (*"Сообщите французам..."*). It directly precedes the already-known later installments of the same series: no. 362 (`#6220`), no. 364 (`#6279`), no. 366 (`#6280`), and no. 367 (`#12227`).

## 6. Statistical Verification (`repro.py --check --controls`)
Zero key parameters were fitted to `#6278` (frozen pre-existing `ROSSIA W29` order). Every control run uses a 4-gram transliterated Russian language model (`ru_lat_4gram.bin`):

| Stream | Known Cells | Valid 4-grams | `W29` Mean 4-gram | `W29` Gain | Margin vs Rival `K29` | 2,000 Random Keys (`Z_avg` / `Z_gain`, exc) | 500 Shuffled CTs (`Z_avg`, exc) | Non-empty Swaps (351) Beating `W29` (`avg`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`strict_masked`** (0 malformed tokens aligned) | `728 / 870` (83.7%) | 395 | `-3.33122` | `+639.42` | `+1.92413` (`+773.77` gain) | **`+10.26 σ` / `+9.67 σ`** (`0/2000`) | **`+10.53 σ`** (`0/500`) | `4/351` (1 in gain) |
| **`edition`** (14 malformed tokens aligned) | `786 / 870` (90.3%) | 549 | `-3.47950` | `+807.31` | `+1.57480` (`+865.19` gain) | **`+11.64 σ` / `+11.28 σ`** (`0/2000`) | **`+12.86 σ`** (`0/500`) | **`0/351`** (`margin +0.00483`) |

Round-trip check `encrypt(decrypt(ct)) == ct` passes verbatim on both streams with `0` unmapped cells, and all `44/44` Russian anchor spans verify at exact offsets in `repro.py --check`.
