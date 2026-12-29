# Decryption of Dispatch 1545 to Krassin at Yourieff (Tartu), Series 25 (Catalogue #8529)

**12 December 1919 (relayed from Minsk 14 December 1919) — Soviet Diplomatic Instructions to Leonid Krassin at the Tartu Peace Conference (`PTG → ELN`, `MIR 11441`)**

- **Catalogue ID:** `#8529` ([https://cyphersolver.com/solve/8529.html](https://cyphersolver.com/solve/8529.html))
- **Archival witness:** Central Military Archive – Military Historical Bureau (CAW–WBH), Warsaw, Division II NDWP, `I.301.8.665`, part 1, PDF pp. 99–100 (stamped pencil folios `98/82` and `99`, Polish military telegraph forms with pasted Hughes tape, relayed from Minsk via Wilno, received by `kpl Bukrant` on 13 Dec at 12:15).
- **Primary scan URL:** `https://web.archive.org/web/20200704022234id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_665_1.pdf#page=99`
- **Primary PDF SHA-256:** `1a5716a58375c0caf4affcdcf9cd2338f7b1a047c5d8b38ae01c7682195d4afb` (`137,177,515` bytes, 140 pages; adjacent pages 98 and 101 audited to confirm pp. 99–100 are the sole complete witness of Dispatch 1545 in this volume).
- **Cipher system & brand-new recovered key:** Soviet December 1919 **MIR** single columnar transposition on transliterated Russian (`21 × 21 = 441` exact square, signaled by closing `11441 mirstop` — `key_number = 11`, `length = 441`; opening `1141` omits one repeated digit `4`). A blind ciphertext-only simulated annealing search over widths `16..27` uniquely recovered the **previously unknown 21-column `MIR` key #11**:
  `[18, 2, 7, 11, 4, 8, 13, 15, 19, 5, 16, 6, 10, 0, 9, 20, 14, 17, 3, 12, 1]`
- **Why earlier quick checks missed it:** The catalogue vetting note tested only the 22-column order of Dispatch 1499 and 20-column order of Dispatch 1586 on an unaligned 310-letter prefix, whereas `11441` (`441 = 21 × 21`) uses its own 21-column `MIR` key #11.

---

## 1. Raw Mechanical Decryption (Zero Post-Editing)

Reproduced deterministically by `python3 repro.py --check` (`441` cells, `437` received letters, `4` `?` gap slots, `0` unmapped columns):

```text
R00: otnosinelnoperehodaxn
R01: arovyxtadozaiavitdwoe
R02: toctiepcrvoenafstondk
R03: uioherrit?riumynepeko
R04: shaemsiavtoroeschitac
R05: mxnarovuxpcgranichnoi
R06: rekvitietievpreddolik
R07: vidaciivoprosaobxiud?
R08: nichex?voobs?hcpereho
R09: danamirnoepoloienievo
R10: prosotehilidrugihmest
R11: nyhoperaciiahestvopro
R12: sncaiplomaticheskiias
R13: tradigicheskiiirazres
R14: haetsiavzavisimostiot
R15: obslanovkikotoraianav
R16: iazyvocosianamxespoiu
R17: deuifhcskiminaotutlan
R18: iaristepxleninxnastai
R19: vaetuanemedlcnnomvozv
R20: vascheniixkrasinastop
```

*(Post-submission scan audit, 28 Dec 2026: Five visually verified Hughes-tape ink misreads fixed on native pp. 99–100 scans — `tok01 aluee→nluee`, `tok42 otten→otteh`, `tok61 iaeei→iaeai`, `tok65 tisst→tosst`, `tok88 ex→ax` — plus two gap/duplicate alignment refinements on 4- and 6-letter tokens: `tok59 ovtp→ov?tp` and `tok41 ohatae→ohtae`. All remaining discrepancies are verified verbatim on the Hughes tape.)*

---

## 2. Editorial Russian Reading (Strict Bracketing)

> `[относительно]` **перехода** **Наровы** `[надо]` **заявить** `[двоеточие]` `[первое]` **на** `[эстонскую]` `[территорию]` **мы** **не** `[покушаемся]` **второе** `[считаем]` **Нарову** `[пограничной]` `[рекой]` `[третье]` **впредь** **до** **ликвидации** **вопроса** **об** `[Юдениче]` `[и]` `[вообще]` **перехода** **на** **мирное** `[положение]` **вопрос** **о** **тех** **или** **других** **местных** **операциях** **есть** **вопрос** `[не]` `[дипломатический]` **а** `[стратегический]` **и** **разрешается** **в** **зависимости** **от** `[обстановки]` **которая** `[навязывается]` **нам** `[эстоно-юденическими]` `[наступлениями]` `[стоп]` **Ленин** **настаивает** `[на]` `[немедленном]` `[возвращении]` **Красина** **стоп**

- **Word accounting (63 content words, excluding 10 `x`-delimiters; CypherSolver's `reading.tsv` splits at 64 words):**
  - **37 / 63 (58.7%)** stand verbatim letter-for-letter in the raw mechanical output (**36 / 63 = 57.1%** from the 5 ink fixes alone; equivalent to **38 / 64 = 59.4%** on CypherSolver's 64-word split), adding **`vtoroe`**, **`vopros`**, and **`zavisimosti`** to the original 34 exact words.
  - **26 / 63 (41.3%)** carry bracketed telegraphic/gap repairs (read in part under CypherSolver's 95% exact-word bar).
  - **0 / 63** words remain unread.

---

## 3. English Translation

> *"[Regarding] the crossing of the Narova [River], it [must] be declared [colon]: [first], we do not [encroach] upon [Estonian territory]; [second], we [regard] the Narova as the [frontier river]; [third], pending the liquidation of the question of [Yudenich and in general] the transition to a peaceful [footing], the question of one or another local operations is a [strategic], [not a diplomatic question], and is decided according to the [situation forced] upon us by [Estonian–Yudenich offensives stop]. **Lenin insists** [on] the [immediate return] of **Krassin stop**."*

---

## 4. Historical Context (12 December 1919, Tartu Peace Negotiations)

- Sent on **12 December 1919** (`no 183`, `numero vingth cinq`, `nr 1545`) from Petrograd/Moscow (`PTG`) via Reval to the Russian peace delegation led by Leonid Krassin at **Yourieff (Tartu)** (`yourieff delegation russe krassine`), where Soviet–Estonian peace talks opened on 5 December 1919.
- Directly parallels the language and policy of Dispatch 1576 (`chicherin1919no1576`, 15 Dec 1919: Narova frontier, guarantees against General Yudenich, *"покушаемся"*), and records Lenin's directive for Krassin's immediate recall from Tartu (after which Adolf Joffe assumed leadership of the Soviet delegation and signed the armistice on 31 December 1919).
- **Prior-art check scope:** Live `dbourdeau/cyphersolver` (targets/PRs/issues/solve page) and OpenAlex returned 0 hits; Crossref (`title_combined`) and Zenodo hit the 35 s source timeout in `gate0_8529.json`, and printed Soviet document series (*Dokumenty vneshnei politiki SSSR*, vol. II, and Lenin biographical chronicles) have not yet been checked.

---

## 5. Statistical Validation (`repro.py --check --controls`)

Evaluated on a strictly disjoint 1.50M-character Russian-Latin 4-gram Kneser-Ney model (literary/Wikipedia corpora with `x` word separators; zero 1919 diplomatic text):

| Control | Real (`MIR 11` order) | Null Mean ± SD | Null Max | Z-score | Exceedances |
|---|---:|---:|---:|---:|---:|
| **2,000 random 21-col orders** | `-2.892478` | `-4.838761 ± 0.137558` | `-4.318618` | **`+14.15 σ`** | **`0 / 2,000`** |
| **500 matched shuffled ciphertexts** | `-2.892478` | `-4.927474 ± 0.130318` | `-4.516408` | **`+15.62 σ`** | **`0 / 500`** |
| **All 210 pairwise column swaps** | `-2.892478` | — | `-3.067179` | — | **`0 / 210`** |
