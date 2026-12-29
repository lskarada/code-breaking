# Decipherment of Catalogue #11850 — Socialist Revolutionary Party Strip (15 December 1907)

**Archival Shelfmark:** International Institute of Social History (IISG), Amsterdam — *Partija Socialistov-Revoljucionerov Archives*, `ARCH01038`, inv. `743`, images `111–113` (`https://hdl.handle.net/10622/ARCH01038.743`).
**Date:** `19 15/XII 07 г.` (15 December 1907 Old Style; verso pencil note: `Новѣйшая литература / Дек. 1907`).
**Physical Audit:** All three images inspected at full resolution (`img_111.jpg` recto, `img_112.jpg` 90° rotated duplicate of `img_111`, `img_113.jpg` verso).

---

## 1. Cipher System & Exact Key

Unlike the *Sbornik "Znanie" Book XIII* book-cipher notebooks in the same folder (`#11846`, `#11847`), `#11850` uses a classic Russian revolutionary **9-row non-wrapping Vigenère / shifted-alphabet fraction table** (Sinelnikov Type-2 tabular fraction cipher):

- **Keyword (`9` rows, numerators `1..9`):** **`ЕЛИЗАВЕТА`** (`1=Е, 2=Л, 3=И, 4=З, 5=А, 6=В, 7=Е, 8=Т, 9=А`)
- **Alphabet (`28` letters, standard SR reduced telegraph/cipher alphabet):**
  `а б в г д е ж з и к л м н о п р с т у ф х ц ч ш щ ы ю я`
  *(omits `й` [written `и`], `ъ` and `ь` [dropped], `э` [written `е`], and pre-1918 duplicates `ѣ → е`, `і → и`, `ѳ → ф`, `ѵ → и`)*
- **Decryption Formula (0 unmapped, 0 wraps across all 402 fractions):**
  $$\text{plain}(r/c) = \text{ALPHABET}\bigl[\,\text{index}(\text{KEYWORD}[r-1]) + c - 1\,\bigr]$$
- **Why Row `8` (`Т`) Is Absent:** Because the table does **not** wrap past `я`, row `8` (`Т`, index `17`) only covers the `11` letters `т..я`, every one of which already appears in rows `1..7` and `9`. Furthermore, **five of the eight active rows hit the exact non-wrapping ceiling `28 - index(KEYWORD[r-1])`**:
  - Row `1` (`Е`, idx `5`): max `c = 23` = ceiling `23` (`1/23 = я` in `Елиз[а]ветинская`)
  - Row `2` (`Л`, idx `10`): max `c = 18` = ceiling `18` (`2/18 = я` in `Зятков`)
  - Row `3` (`И`, idx `8`): max `c = 20` = ceiling `20` (`3/20 = я`)
  - Row `4` (`З`, idx `7`): max `c = 21` = ceiling `21` (`4/21 = я` in `Евгения`)
  - Row `6` (`В`, idx `2`): max `c = 26` = ceiling `26` (`6/26 = я` in `Ратушская`, `Мянике`)

### Statistical Verification (`cert_metrics.json`, zero-leakage general Russian 4-gram LM)
- **Total tokens:** `402` (`127` distinct), **`0` unmapped**, **`0` out-of-bounds wraps**.
- **Matched Null #1 (`n = 200` random 9-letter keywords):** real `-3.3863`/char vs. null `-6.9667 ± 0.2756` (max `-6.1813`), **`Z = +12.99 σ`**, **`0/200` beat real (`p < 0.005`)**.
- **Matched Null #2 (`n = 200` random 28-letter alphabet permutations):** real `-3.3863`/char vs. null `-6.4781 ± 0.1929` (max `-5.8559`), **`Z = +16.03 σ`**, **`0/200` beat real (`p < 0.005`)**.

---

## 2. Historical Identification

The strip is a **Socialist Revolutionary Party (PSR) clandestine military & literature-distribution contact roster in the Grand Duchy of Finland**, dated **15 December 1907**, listing officer/soldier contacts by Finland garrison unit and postal/`javka` addresses across **Helsingfors (Helsinki)**, **Tusby (Tuusula)**, **Åbo (Turku)**, and **Tavastehus (Hämeenlinna)**:
- Regiments and batteries (`II полка`, `III полк[а]`, `IV роты`, `VI роты`, `VII`, `VIII`, `горная артиллерия`, `II горн. батарея`, `ординарцы`) correspond directly to the Imperial Russian **Finland Rifle Regiments and Finland Artillery** stationed in those exact garrisons in 1907 (compare clear Finland garrison lists on `images 123–124` in the same folder `inv. 743`).
- Streets and addresses decode directly to real Finnish/Helsingfors/Tavastehus addresses: **`Елиз[а]ветинская — 19`** (*Elisabetsgatan 19*, Helsingfors), **`"Тюсбю"`** (*Tusby/Tuusula*), **`Або`** (*Åbo/Turku*), **`Тавазгуз`** (*Tavastehus/Hämeenlinna*), **`Ратушская ул., магаз. Линдеван`** (*Rådhusgatan* / *Raatihuoneenkatu*, Lindevan's shop, Tavastehus), and **`Манди Лахтисало, 2 — лин[и]я — 9`** (*Mandi Lahtisalo, Toinen linja 9*, Helsingfors).

---

## 3. Complete Line-by-Line Mechanical Decrypt, Russian Reading & English Translation

*(Raw mechanical output is produced deterministically by `python3 repro.py` with zero post-editing. Minor encipherer slips are preserved verbatim in the raw column and noted in square brackets in the reading.)*

### Image 111 (Recto)
Header: `19 15/XII 07 г.` (15 December 1907)
Right-margin pencil notes: `Ключъ у Гр. Вас. (кн. Тюра) или въ Петр.` ("Key is with Gr. Vas. (...) or in Petr[ograd/Petersburg].") and `Амелія. Сестра` ("Amelia. Sister").

| Line | Raw Mechanical Decrypt (`repro.py`) | Russian Reading | English Translation |
|---|---|---|---|
| L01 | `гор - наж ; арттлер .` | Гор-на[я] ; арт[и]лер[ія]. *(slips: `1/2` for `1/23=я`, `3/10` for `3/1=и`)* | Mountain artillery. |
| L02 | `зятков  [brace: очень хор.]` | Зятковъ *(очень хор.)* | Zyatkov *(very good)* |
| L03 | `алексее` | Алексѣе[въ] *(final `5/6=е` slip for `5/3=в`, or abbr.)* | Alekseyev |
| L04 | `баранов  [brace: очень хор.]` | Барановъ *(очень хор.)* | Baranov *(very good)* |
| L05 | `чуванин` | Чуванинъ | Chuvanin |
| L06 | `минченко` | Минченко | Minchenko |
| L07 | `попов` | Поповъ | Popov |
| L08 | `ординарцы` | Ординарцы | Orderlies |
| L09 | `[II] полка` | II полка | Of the 2nd Regiment |
| L10 | `ник . , копюсов  [brace L10-L11: очень хоро.]` | Ник., Копюсовъ *(очень хоро[шо].)* | Nik., Kopyusov *(very good)* |
| L11 | `ив , богенски '` | Ив., Богенскій *(apostrophe marks final `-й`)* | Iv., Bogensky |
| L12 | `демидовски .` | Демидовскій. | Demidovsky. |
| L13 | `воюшин .` | Воюшинъ. | Voyushin. |
| L14 | `шилов` | Шиловъ | Shilov |
| L15 | `жарнин` | Жарнинъ | Zharnin |
| L16 | `[IV] розыи  [brace: 5']` | IV ро[т]ы и... *(slip: `4/1=з` for `4/11=т`, cf. L19 `VI ротыи`)* | 4th Company ... |
| L17 | `агапетов` | Агапетовъ | Agapetov |
| L18 | `готлибовски '` | Готлибовскій | Gotlibovsky |
| L19 | `[VI] ротыи  [marks: ''' ...]` | VI роты и... *(or роты[й])* | 6th Company ... |
| L20 | `богданов` | Богдановъ | Bogdanov |
| L21 | `филипов` | Филипповъ | Filippov |
| L22 | `мышенииски` | Мышен[ин]скій *(or Мышенинскій; `6/7=и`)* | Mysheninsky |
| L23 | `[VII . . . . . .]` | VII ...... | 7th [Company] ...... |
| L24 | `шантруко` | Шантруко[въ] *(or Shantruko)* | Shantruko[v] |

### Image 113 (Verso — Left Column)

| Line | Raw Mechanical Decrypt (`repro.py`) | Russian Reading | English Translation |
|---|---|---|---|
| L25 | `[VIII . . . . . . .]` | VIII ....... | 8th [Company] ....... |
| L26 | `ханин .` | Ханинъ. | Khanin. |
| L27 | `[III] полкк  [mark: "-.]` | III полк[а] *(dittography `4/3=к` after `9/10=к`)* | Of the 3rd Regiment |
| L28 | `дементев` | Дементьевъ | Dementyev |
| L29 | `журавлев` | Журавлевъ | Zhuravlev |
| L30 | `ермаковски '''` | Ермаковскій | Ermakovsky |
| L31 | `залески .` | Залескій. | Zalesky. |
| L32 | `" тюсбю "` | «Тюсбю» *(Tusby / Tuusula, Finland)* | "Tusby" *(Tuusula)* |
| L33 | `» сапожник ,` | » сапожникъ, | » shoemaker, |
| L34 | `мянике` | Мянике *(Finnish surname Mäenike / Männikkö)* | Mänike |
| L35 | `[Poste restante] веити ; брандт` | Poste restante: Вейти ; Брандтъ | Poste restante: Veiti; Brandt |
| L36 | `абоо  [marks: " :]` | Або[о]: *(Åbo / Turku, Finland)* | Åbo (Turku): |
| L37 | `[II] горн ... батар ....` | II горн[ая] батар[ея] | 2nd Mountain Battery |
| L38 | `коваленко` | Коваленко | Kovalenko |
| L39 | `балденко` | Балденко | Baldenko |
| L40 | `галперин` | Гальперинъ | Galperin |
| L41 | `[vertical brace L38-L40, line 1] парол - от -` | пароль — отъ — | password — from — |
| L42 | `[vertical brace L38-L40, line 2] аландарола` | Аландарола *(or Аландарова; frac #9 ink is ambiguous between compressed `6/1=в` and `2/1=л`; kept conservatively as `2/1`)* | Alandarola *(or Alandarova)* |
| L43 | `тавазгуз  [flourish]` | Тавазгузъ *(Тавастгусъ / Tavastehus / Hämeenlinna)* | Tavastehus (Hämeenlinna) |
| L44 | `ратушская` | Ратушская *(Rådhusgatan / Raatihuoneenkatu, Tavastehus)* | Ratushskaya (Town Hall) |
| L45 | `ул .. магаз ..` | ул[ица], магаз[инъ] *(completes `Ратушская ул.` + `магаз. Линдеван`)* | St., shop [of] |
| L46 | `линдеван  [wavy underline]` | Линдеванъ *(Lindevan — underlined)* | Lindevan |
| L47 | `алексн ... машки` | Алекс[а]н[дра] Машки- *(unhyphenated column-edge wrap to L48, confirmed on scan)* | Alexan[dra] Mashki- |
| L48 | `рева - от - евге` | -рева — отъ — Евге- | -reva — from — Evge- |
| L49 | `ния .` | -нія. | -ny. |

### Image 113 (Verso — Right Column)
Pencil note below box: `Новѣйшая литература / Дек. 1907` ("Latest literature / Dec. 1907").

| Line | Raw Mechanical Decrypt (`repro.py`) | Russian Reading | English Translation |
|---|---|---|---|
| L50 | `[crossed-out box, line 1] клингстедт` | *(зачеркнуто)* Клингстедтъ *(Klingstedt)* | *(crossed out)* Klingstedt |
| L51 | `[crossed-out box, line 2] елизветин` | Елиз[а]ветин- *(Elisabetsgatan, Helsingfors)* | Eliz[a]vetin- |
| L52 | `[crossed-out box, line 3] ская - 19 .` | -ская — 19. | -skaya St. — 19. |
| L53 | `[NB box, line 1] манди` | Манди *(Mandi)* | Mandi |
| L54 | `[NB box, line 2: struck through]` | *(сильно зачеркнуто — ~5 дробей)* | *(heavily struck through — ~5 fractions)* |
| L55 | `[NB box, line 3] лахтисало .` | Лахтисало. *(Finnish surname Lahtisalo; `5/17=с` verified at high zoom)* | Lahtisalo. |
| L56 | `[NB box, line 4] 2 - линля .` | 2 — лин[и]я. *(`9/9=и` verified at high zoom; single writer dittography slip `9/11=л` at frac #4)* | 2nd Line *(Toinen linja / 2-я линия)*. |
| L57 | `[NB box, line 5] - 9 . NB` | — 9. NB | — No. 9. NB |
