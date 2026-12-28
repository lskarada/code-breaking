# Decipherment of Catalogue #6281 — Chicherin to Litvinov, Dispatch No. 405 (25 February 1920)

- **Catalogue ID:** `#6281` (Cyphersolver `OPEN_CHALLENGE`, verified 2026-12-28T12:37Z; 0 targets, 0 PRs, 0 issues, 0 academic literature hits)
- **Archive & Shelfmark:** Central Military Archive (CAW-WBH), Division II NDWP, `I.301.8.653`, part 3, PDF pp. 22–23 (pencil leaves `281–282` / lower `246–247`)
- **Primary Scan URL:** `https://web.archive.org/web/20200703175031id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_653_3.pdf#page=22`
- **Primary PDF SHA-256:** `a17bd547eab5dddae05aac83a47bad403acb7459282e5e8332fd6a8a73152062` (`130,685,604` bytes)
- **Correspondents & Date:** Georgy Chicherin (Moscow, `msk`) → Maxim Litvinov (Copenhagen, `oxe`), dated `25. fevrier 1920`, dispatch `numero 405`, Copenhagen series `numero deux cent soixansept` (**267** — note catalogue correction from "277"), intercepted by Polish Field Radio Station No. 6 (*tel. kapral Oksza*, 25 Feb 1920, 17:00)
- **Cipher System & Key:** Soviet `ROSSIA` single columnar transposition, exact complete rectangle **`28 × 35 = 980` cells** matching indicator **`ROSSIA 72980`** (`sem dwa dewiat wosem nol`), using the pre-existing frozen `ROSSIA` 28-column order `K28` (shared with `#6276`, `#6603`, `#9498`; `0` key parameters fitted to `#6281`, and also independently recovered `28/28` blind from `#6281` ciphertext alone at cyclic shift `0`).

## 1. Raw Mechanical Decryption (28 × 35 = 980 cells, Zero Post-Editing)

Produced deterministically by `python3 repro.py --check` from `transcription.txt` + `key.json` (edition alignment: `929/980` known cells; all 8 remaining 4- and 6-letter malformed boxes kept strictly masked as `?`, plus 1 missing 5-cell group in sent column `k=0`, 2 missed letters between fused boxes 173–174, and 4 operator-dashed cells `-` in boxes 106 and 186):

```text
r00: iaponbinap?mnilipropervyidek
r01: reromirepe?ecovorypritrockom
r02: cherezkons?laxuedduxsiaponsk
r03: imposolstv?moperesmotrctrakt
r04: atogizakli?cheniinovogosogla
r05: sh?niiadaleeonashihpredlojen
r06: ii?hresnoiusleduiascegooodae
r07: he?ezueddvivmaevvologdeomocm
r08: do?ladepiatomusezdudaleevscp
r09: re?lojeniiaantantenapravlial
r10: isiiaponiiqteperpopytkalazda
r11: vitnasrazbilasantantaotzyoac
r12: tsoldatnekotoryepraritelstva
r13: vstupilivperegovoryescerazpr
r14: edlagaemperegovoryiaponiieei
r15: meemagresivnyvnnmereni?neho?
r16: imhmeshivatsiauovnutrennied?
r17: laaaponiipriznaemosoby?ekon?
r18: micheskieitorgovycintiresyi?
r19: poniinadalnemvostokeprevysh?
r20: iueciedrvcie?myzainteresevan
r21: yvzakliughen?isoglasheniiaob
r22: odudnopoleznogozeeaemustanov
r23: itmodusvivendigarantiruiusci
r24: imirvzaimnyevygodyoboihiziap
r25: o?iidohodia?golosatrebuiu?c?
r26: e?oglasheni?asnamidliaobe?p?
r27: c?eniian?jd?aponeeukctory?e?
r28: o?oglash?ni?ndovletvorits?o?
r29: v?idunescha?tnyhrezultato?v?
r30: orjeniia?si?irirastusceioppo
r31: ziciivsa?oi?oponiiononesomne
r32: nnoskoro?ak?mehitsiapredlaga
r33: emperego?or?dliagarantiimirn
r34: ogosojit?ls?vaqprodeljqsledq
```

## 2. Russian Reading (Brackets Mark Reception Slips and Masked Cells)

`889/929` (`95.69%`) raw character agreement on known cells; `146/146` lexical words read coherently (`80/146` = `54.8%` exact verbatim raw-grid words with zero slips and zero masks):

> Япони[и] нап[о]мнили про первый декре[т] о мире, пе[р]е[г]оворы при Троцком через конс[у]ла «Уэда» (`x ueddu x`) с японским посольств[о]м о пересмотр[е] трактато[в] и закл[ю]чении нового соглаш[е]ния, далее о наших предложения[х] [в]есной и следу[ю]щего [г]ода [ч]е[р]ез Уэд[а] и в мае в Вологде, о мо[е]м до[к]ладе Пятому съезду; далее вс[е] п[р]е[д]ложения Антанте направлялись и Японии. Теперь попытка [р]аздавить нас разбилась, Антанта отзы[в]ает солдат, некоторые пра[в]ительства вступили в переговоры. Еще раз предлагаем переговоры Японии. [Н]е имеем агрессивны[х] н[а]мерени[й], не хо[т]им [в]мешиваться [в]о внутренние д[е]ла [Я]понии, признаем особы[е] экон[о]мические и торговы[е] инт[е]ресы [Я]понии на Дальнем Востоке, превыша[ю]щие др[уг]ие. Мы заинтерес[о]ваны в заключен[ии] соглашения об[о]юднополезного, [ж]е[л]аем установить *modus vivendi*, гарантирующий мир, взаимные выгоды обоих. Из Япо[н]ии доходя[т] голоса, требую[щ]ие [с]оглашени[я] с нами для обе[сп]еч[е]ния н[у]жд [я]пон[ц]е[в], к[о]торы[е] э[т]о [с]оглаш[е]ни[е] [у]довлетворит. С[т]о[п]. В [в]иду несча[с]тных результато[в] в[т]оржения [в] Си[б]ири, растущей оппозиции в са[м]ой [Я]понии оно несомненно скоро [з]ак[он]чится. Предлагаем перегово[р]ы для гарантии мирного сожит[е]льс[т]ва. Продолж. след.

## 3. English Translation

> "[In our note to] Japan we recalled the first Decree on Peace, the negotiations under Trotsky through Consul Ueda (`x ueddu x`) with the Japanese Embassy regarding revision of the treaties and conclusion of a new agreement; further, our proposals in spring and the following year through Ueda and in May at Vologda, and my report to the Fifth Congress; further, all proposals to the Entente were addressed to Japan as well. Now the attempt to crush us has been shattered, the Entente is withdrawing its soldiers, and some governments have entered into negotiations. Once again we propose negotiations to Japan. We have no aggressive intentions, do not wish to interfere in Japan's internal affairs, and recognize Japan's special economic and commercial interests in the Far East, exceeding those of others. We are interested in concluding a mutually beneficial agreement and wish to establish a *modus vivendi* guaranteeing peace and the mutual benefits of both sides. Voices are reaching us from Japan demanding an agreement with us to meet the needs of the Japanese people, which this agreement will satisfy. Stop. In view of the unfortunate results of the intervention in Siberia [and] the growing opposition within Japan itself, it will undoubtedly soon come to an end. We propose negotiations to guarantee peaceful coexistence. To be continued."

## 4. Archival & Prior-Art Context

- **Historical content:** Chicherin's internal telegraphic synopsis for Maxim Litvinov in Copenhagen of the Soviet Government's 24 February 1920 peace proposal to Japan (the formal diplomatic radio note of 24 February 1920 was published in *Dokumenty vneshnei politiki SSSR*, Vol. II; this 25 February encrypted dispatch no. 405 is Chicherin's condensed third-person summary ending *"Продолж. след."* — directly analogous to `#6277`, `#6244`, and `#9488` in `targets/rossia1920`). No prior decipherment or printed copy of this cipher dispatch no. 405 was found in live Cyphersolver targets/PRs/issues, OpenAlex, Crossref, or Zenodo.
- **Catalogue metadata correction:** The clear header on PDF p. 22 reads `numero deux cent soixansept` (**Copenhagen series no. 267**), correcting the catalogue's `folio_note` ("series no. 277").
- **Alignment transparency:** Polish Field Radio Station No. 6 noted `"220 grup, nie wiadomo, ile brakuje"`. Our fixed-key alignment proves that 18 consecutive sent columns (`k=10..27`, boxes `73..196`, with fused boxes `172–174` spanning 25 cells) have zero missing groups (`630 = 18 × 35` cells), sent column `k=0` lacks 1 five-letter group after `prepo`, sent column `k=8` has 3 garbled/retransmitted boxes (`59 revbnt`, `61 barjou`, `62 rivri`), and sent column `k=9` has 1 exact duplicate (`72 eises`).

## 5. Statistical Certification (`repro.py --check --controls`)

| Stream | Known Cells | `K28` 4-gram Score | 2,000 Random Keys (`Z`, exc) | 500 Shuffled CTs (`Z`, exc) | All 378 Single Swaps | Blind `col_solver` Recovery |
|---|---:|---:|---:|---:|---:|---|
| Strict Masked (`0` malformed/fused fitted) | `906 / 980` | `-2.75668` | **`+17.65 σ`** (`0/2000`) | **`+20.44 σ`** (`0/500`) | **`0 / 378`** (`+0.034`) | **28/28 exact at shift 0** |
| Edition (fused `172–174` scan letters kept) | `929 / 980` | `-2.73535` | **`+18.77 σ`** (`0/2000`) | **`+22.85 σ`** (`0/500`) | **`0 / 378`** (`+0.165`) | **28/28 exact at shift 0** |
