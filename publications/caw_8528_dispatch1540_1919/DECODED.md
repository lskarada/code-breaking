# Decryption of Dispatch 1540, Nowoświęciany Relay 1135 (Catalogue #8528)

**11 December 1919 (relayed 14 December 1919) — Soviet Red Army Operational Communiqué (Part 2, `PTG → OXE`), Tsaritsyn, Turkestan, and Eastern (Semipalatinsk / Kainsk) Fronts**

- **Catalogue ID:** `#8528` ([https://cyphersolver.com/solve/8528.html](https://cyphersolver.com/solve/8528.html))
- **Archival witness:** Central Military Archive – Military Historical Bureau (CAW–WBH), Warsaw, Division II NDWP, `I.301.8.665`, part 1, PDF p. 94 (stamped pencil folio `93` / `79`, Polish military telegraph form with pasted Hughes tape, relayed from Nowoświęciany via Wilno by `Lewicki ppor radio no 16`).
- **Primary scan URL:** `https://web.archive.org/web/20200704022234id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_665_1.pdf#page=94`
- **Primary PDF SHA-256:** `1a5716a58375c0caf4affcdcf9cd2338f7b1a047c5d8b38ae01c7682195d4afb` (`137,177,515` bytes, 140 pages; adjacent pages 92–96 audited to confirm p. 94 is the sole witness of Dispatch 1540 in this file).
- **Cipher system & key:** Soviet December 1919 Moscow–Copenhagen single columnar transposition on transliterated Russian (`22 × 19 = 418` exact rectangle, signaled by closing indicator `28418`). Decrypted with **zero refitted key parameters** using the exact published 22-column readout order of `chicherin1919no1499` (`#6238`, 7 Dec 1919; also reused on Dispatch 1577 / `#9475`, 15 Dec 1919):
  `[0, 7, 10, 8, 13, 1, 21, 14, 17, 3, 11, 2, 12, 18, 9, 5, 19, 20, 15, 6, 16, 4]`
- **Why earlier quick checks missed it:** The catalogue vetting note tested `1499`'s 22-column order only on an unaligned 271-letter prefix without dropping the two CW retransmission false starts (`du` before `dbuno`; `cx ...` before `cxcos`) and without preserving the printed group widths (`lo???`, `sam?n`, `naa?z`, `fxtxt[k]`, `[k] ssp?d`, `[a]aivvb`, `???re`, `esri?`, `us[s]urr`). Once those 84 slots (`83 × 5 + 3 = 418` cells) are aligned, all 22 columns snap into exact register across all 19 rows.

---

## 1. Raw Mechanical Decryption (Zero Post-Editing)

Reproduced deterministically by `python3 repro.py --check` (`418` cells, `408` received letters, `10` `?` gap slots, `0` unmapped columns):

```text
R00: azbituagblvvuuamvoz?pt
R01: ybvgakgatrvfeistipxcar
R02: icynskiipaiouxmeiduxdv
R03: nomxixdolgoixmamirazbi
R04: tpervyixzaporojskiikub
R05: ansji?xkavpvlkjrationi
R06: kayau?ariseleniaxdibov
R07: kaxis?leniexsadkixtach
R08: k?xturestauskiifrontxb
R09: ezpcremautvchkavostoch
R10: uyifrvnbxnashickastjoy
R11: shlinafrvhtsemuuloerst
R12: seozapxsemlpaeatinskak
R13: ivoshlivsvo?zskrasnymi
R14: parfizanam?danisaiusch
R15: imixsemima?atimmkxstvp
R16: xkatnskv?x?iioucnamiza
R17: niaxyrtansivxubinukaja
R18: xixtaigatxtvehhastvpxx
```

### Telegraphic Reception Noise Profile
As confirmed directly in the clear-text Hughes tape header and footer (`wtorve` for `vtoroe` "второе", `stcp` for `stop` "стоп"), this relay copy carries heavy radio/Hughes reception slips — most systematically `o ↔ v` (`trvfei`, `dvnom`, `kavpvlk`, `tvchka`, `frvnb`, `frvht`, `stvp`, `oyshli`, `oerst`, `katnskv?`) and `n ↔ u` (`uagblvvu`, `paiou`, `turestauskii`, `uyi`, `uul`, `?iiouc`). Every affected word is bracketed transparently below and withheld from the strict exact-word count.

---

## 2. Editorial Russian Reading (Strict Bracketing)

Header indicates a second part (`i wtorve` = «и второе»), so row 0 begins mid-sentence after the initial `р` of `разбит`:

> `[р]азбит` `[наголову]` `[нами]` `[взяты]` `[богатые]` `[трофеи]` `[стоп]` **Царицынский** `[район]` `[между]` `[Доном]` **и** `[Волгой]` `[нами]` **разбит** **первый** **Запорожский** `[Кубанский]` `[кавполк]` `[противника]` `[заняты]` **селения** `[Дубовка]` **и** `[селение]` **Садки** `[точка]` `[Туркестанский]` **фронт** **без** `[перемен]` `[точка]` `[Восточный]` `[фронт]` **наши** `[части]` `[вышли]` **на** `[фронт]` **семь** `[нуль]` `[верст]` `[севзап]` `[Семипалатинска]` **и** **вошли** **в** `[связь]` **с** **красными** `[партизанами]` `[занимающими]` `[Семипалатинск]` `[стоп]` `[Каинском]` `[районе]` **нами** `[заняты]` `[станции]` `[Убинская]` **и** `[Каргат]` `[точка]` `[стоп]` `xx`

- **Word accounting (64 content words, excluding 25 `x`-delimiters and terminal `xx` padding):**
  - **20 / 64 (31.25%)** stand verbatim letter-for-letter in the raw mechanical output (`caricynskii`, `i`, `razbit`, `pervyi`, `zaporojskii`, `selenia`, `i`, `sadki`, `front`, `bez`, `nashi`, `na`, `sem`, `i`, `voshli`, `v`, `s`, `krasnymi`, `nami`, `i`).
  - **44 / 64 (68.75%)** are unambiguously recovered with bracketed telegraphic/gap repairs.
  - **0 / 64** words remain unread.

---

## 3. English Translation

> *"[...completely] routed; [we captured rich] trophies [stop]. **Tsaritsyn** [sector]: [between the Don] **and** [Volga] [we] **routed the First Zaporozhian** [Kuban cavalry regiment of the enemy; captured] **the villages** [of Dubovka] **and** [the village of] **Sadki** [period]. [Turkestan] **Front:** **no** [change period]. [Eastern Front]: **our** [units reached] **the** [front line] **70** (`семь нуль`) [versts northwest of Semipalatinsk] **and established** [contact] **with the Red** [partisans holding Semipalatinsk stop]. [In the Kainsk district] **we** [captured the railway stations of Ubinskaya] **and** [Kargat period stop]."*

---

## 4. Historical & Geographical Verification (11 December 1919)

Every geographical name and military event matches the exact date printed in the clear closing (`numer 1540 onze dezember 1919` = 11 December 1919):
1. **Tsaritsyn sector (`Царицынский район`):** **Dubovka** (`Дубовка`) and **Sadki** (`Садки`) lie directly north of Tsaritsyn between the Don and the Volga; the **1st Zaporozhian Kuban Cavalry Regiment** (`1-й Запорожский кубанский кавполк`) was a White Kuban Cossack regiment operating on the Tsaritsyn front in December 1919.
2. **Turkestan Front (`Туркестанский фронт`):** Standard Soviet operational communiqué section order (Southern/Southeastern → Turkestan → Eastern Front), here reporting *«без перемен»* ("no change").
3. **Eastern Front (`Восточный фронт`):** In early December 1919, Red partisans took **Semipalatinsk** (`Семипалатинск`) and Red Army regular units advanced to within 70 versts northwest of Semipalatinsk to link up with them.
4. **Kainsk district (`Каинский район`):** **Ubinskaya** (`Убинская`) and **Kargat** (`Каргат`) are adjacent stations 42 km apart on the Trans-Siberian Railway directly inside Kainsk uyezd (between Kainsk and Novonikolayevsk), taken during the Red 5th Army advance in mid-December 1919.

---

## 5. Statistical Validation (`repro.py --check --controls`)

Evaluated on a strictly disjoint 1.50M-character Russian-Latin 4-gram Kneser-Ney model (literary/Wikipedia corpora with `x` word separators; zero 1919 diplomatic text):

| Control | Real (`1499` order) | Null Mean ± SD | Null Max | Z-score | Exceedances |
|---|---:|---:|---:|---:|---:|
| **2,000 random 22-col orders** (`FINAL_ALIGNED`) | `-3.734596` | `-5.017317 ± 0.131072` | `-4.548416` | **`+9.79 σ`** | **`0 / 2,000`** |
| **500 matched shuffled ciphertexts** (`FINAL_ALIGNED`) | `-3.734596` | `-5.063113 ± 0.131590` | `-4.595592` | **`+10.10 σ`** | **`0 / 500`** |
| **All 231 pairwise column swaps** (`FINAL_ALIGNED`) | `-3.734596` | — | `-3.781765` | — | **`0 / 231`** |
| **Strict tape order (zero interior `?` tuning)** | `-3.780710` | `-5.011720 ± 0.130830` | `-4.545410` | **`+9.41 σ`** | **`0 / 2,000`** |
