# Decipherment of Catalogue #6185 — Urgent Cipher Telegram from Estremoz, Sidónio Pais Archive (c. October 1918)

## Document & Physical Audit
- **Archive:** Museu da Presidência da República (Lisbon), Arquivo Sidónio Pais, `PT/MPR/ASP/CX028/0032` (Record `132464`, Representation `32665`, File `207104`).
- **Official viewer URL:** `https://www.arquivo.museu.presidencia.pt/viewer?id=132464&FileID=207104&recordType=Description`
- **Primary scan inspected (`1/1` page — confirmed sole file in Representation `32665`, no verso):**
  - `mpr_apsp_cx028_doc032_001.tif` (`2048×2603` JPEG, `552,322` bytes, SHA-256 `1bf5d01e55e8ff8237d8f17d8bedcd7bb7c4daa7349754397115e1f4d7f6e168`, fetched from `https://www.arquivo.museu.presidencia.pt/storageimage/?id=CDE5D1A9E9D52DF5C2BE25326CFBA7B7&proto=vault`).
  - Written in dark ink on printed stationery `SECRETARIA DA PRESIDENCIA DA REPUBLICA / N.º ...............`.
  - Header: `De Extremoz` / `Com.te Cav.a 1 - Urgentissimo.`
  - Body: `34` five-digit code groups (all distinct) interleaved with clear Portuguese words, punctuation, and attached suffixes (`13759s`, `24331s`, `74962s`).
- **Box audit:** All `33` sibling descriptions in `PT/MPR/ASP/CX028` (`0011..0043`) were checked via the MPR REST API; no contemporary clear decipherment accompanies `CX028/0032`.

## Recovered Codebook & Exact 5-Block Portuguese Army Pagination Law
- **Codebook:** *Diccionario Cryptographico especialmente coordenado para a correspondencia official* (Lisbon, Typographia do Instituto Geographico Portuguez, 1890; NYPL copy on Google Books `https://books.google.com/books?id=zNuWr_gIfCoC`, local PDF SHA-256 `6a21a488ab27725c1a49a2eebaa9d1a2e7ae639b3878c3aa5dd567910abeb8af`).
- **Digit layout for `#6185` (`L1 P1 P2 P3 L2`):** for 5-digit group `d1 d2 d3 d4 d5`:
  - `label = int(d2 + d3 + d4)` (3-digit custom page label)
  - `line  = int(d1 + d5)` (2-digit row `00..99`)
- **Exact 5-block Portuguese Army pagination bijection** mapping all `236` content pages (`n = 1..236`, where printed page `p = n` for words `n <= 214` and `p = n + 2` for the yellow geography section `n >= 215`, skipping unnumbered divider leaves pp. `215–216`) onto `236` three-digit labels in `101..699` (alternating step `+2` and step `+3` every `50` pages, with inter-block jumps of `+9` and `+10`):
  - **Block 1 (`n = 1..50`, pp. `1..50`):** `label = 2*n + 99` (`101..199`, step `2`, odd)
  - **Block 2 (`n = 51..100`, pp. `51..100`):** `label = 3*n + 55` (`208..355`, step `3`, `≡ 1 mod 3`)
  - **Block 3 (`n = 101..150`, pp. `101..150`):** `label = 2*n + 163` (`365..463`, step `2`, odd)
  - **Block 4 (`n = 151..200`, pp. `151..200`):** `label = 3*n + 19` (`472..619`, step `3`, `≡ 1 mod 3`)
  - **Block 5 (`n = 201..236`, pp. `201..214`, `217..238`):** `label = 2*n + 227` (`629..699`, step `2`, odd)
- **Sparsity signature:** Only `236` of `1,000` possible 3-digit integers (`23.6%`) are valid Army labels (none `<= 100`, none `>= 700`, and none `≡ 0` or `2 mod 6`). On `#6185`, **`33/34` (`97.1%`)** groups hit valid labels across **all 5 blocks** (`P(>=33 | p=236/1000) = 5.30e-20`; conditional on `101..699`, `P = 9.40e-13`). The sole invalid label is `81641` (`label = 164 ≡ 2 mod 6`, impossible under the law), an unambiguous 1-digit copyist slip (`7→4`) for **`81671`** (`label = 167`, Block 1, `p. 34, line 81 = ca (syllaba)`), completing the surname **`Ta-rou-ca`** (`36101 95718 816[7]1`).

## Independent Out-of-Sample Proof (MPR `101541`, 2 June 1926)
*(Prior archival locator credit: `dbourdeau/cyphersolver` `research/hunt_2026-12-22/mpr/README.md` catalogued MPR Record `101541` as glossed, and earlier CypherSolver targets such as `evora1913` / `#3318` established use of the 1890 *Diccionario Cryptographico*.)* The **exact same 5-block pagination bijection** (with zero parameter changes — only the 5-digit permutation rotated to `P1 L2 L1 P2 P3`, i.e., `label = d1 d4 d5`, `line = d3 d2`) is independently confirmed by a Portuguese Army telegram from the same archive carrying contemporary black-ink interlinear decipherment glosses: **MPR Record `101541`** (`PT/MPR/AOC/CX030/040`, 2 June 1926, Lt.-Col. Ferreira do Amaral to Gen. Gomes da Costa, forwarded by Major Martins to Gen. Óscar Carmona). All **`21/21` (`100%`)** legible glossed groups hit valid labels (`P = 6.78e-14`) across **all 5 blocks** and match the 1890 book eye-verified verbatim:

| MPR `101541` Group | Block | Label | Printed Page.Line | Eye-Verified 1890 Entry | 1926 Interlinear Gloss |
|---|---:|---:|---:|---|---|
| `18437` | 1 | `137` | `19.48` | `Arma.` | *armas* |
| `18381` | 1 | `181` | `41.38` | `Carril.` | *carril* |
| `26608` | 2 | `208` | `51.66` | `Comboio.` | *Comboio* |
| `23659` | 2 | `259` | `68.63` | `Delegado.` | *delegados* |
| `21365` | 2 | `265` | `70.31` | `des (syllaba).` | *des-* |
| `26395` | 2 | `295` | `80.36` | `Distribuir. Distribuição.` | *distribuir* |
| `30504` | 2 | `304` | `83.50` | `Elemento` | *elementos* |
| `36122` | 2 | `322` | `89.16` | `Entroncamento.` | *Entroncamento* |
| `31637` | 2 | `337` | `94.61` | `Esta.` | *esta* |
| `30483` | 3 | `383` | `110.40` | `General.` | *General* |
| `34685` | 3 | `385` | `111.64` | `Gomes.` | *Gomes* |
| `49309` | 3 | `409` | `123.39` | `Informar. Informação.` | *informação* |
| `49633` | 3 | `433` | `135.69` | `Linha.` | *linha* |
| `55814` | 4 | `514` | `165.85` | `Policia.` | *Policia* |
| `55038` | 4 | `538` | `173.05` | `Provocar. Provocação.` | *provocar* |
| `53868` | 4 | `568` | `183.83` | `Rigoroso.` | *rigorosa* |
| `61804` | 4 | `604` | `195.81` | `Sueste.` | *Sueste* |
| `65007` | 4 | `607` | `196.05` | `Sul.` | *Sul* |
| `61049` | 5 | `649` | `211.01` | `Vigilancia.` | *Vigilancia* |
| `64867` | 5 | `667` | `222.84` | `* Coimbra.` | *Coimbra* |
| `64977` | 5 | `677` | `227.94` | `* Lisboa.` | *Lisboa* |

## Raw Deterministic Key Output (`repro.py`)
Every entry below is eye-verified directly against the printed 1890 book (`Diccionario_cryptographico_1890.pdf`); zero manual post-editing is applied to the raw deterministic replay:

```text
Elvas - ⟦Constando⟧ - que ⟦Corpo de cavallaria⟧
⟦Cinco⟧ ⟦fol (syllaba)⟧ ⟦Morto⟧
⟦Espéra⟧ mas ⟦Aqui⟧ V. Ex.a
⟦Com⟧ ⟦Alguns. Algumas⟧ ⟦Força⟧s
que ⟦Lido⟧s ⟦as (syllaba)⟧ ⟦Dez⟧
⟦Tres⟧ ⟦irão (syllaba)⟧ ⟦Atacar⟧
⟦* Evora⟧. Este ⟦Telegramma⟧ é ⟦Particular⟧
dignando-se V. Ex.a responder ⟦Nome⟧
⟦ta (syllaba)⟧ ⟦rou (syllaba)⟧ ⟦[INVALID_LABEL_164]⟧ ou
⟦Teixeira⟧ caso V. Ex.a ⟦Não⟧. ⟦quei (syllaba)⟧
⟦ra (syllaba)⟧ fica ⟦Absolutamente⟧ ⟦Como⟧
se ⟦Nada⟧ ⟦Passa⟧s ⟦Se⟧
na certeza que ⟦Aguardar⟧ ⟦mos (syllaba)⟧
```

## Portuguese Reading (with Transparent Editorial Notes)
> *(Cabeçalho:)* De Estremoz — Com.te Cav.ª 1 — Urgentíssimo. Elvas.
>
> Constando que [o comandante do?] Corpo de Cavalaria Cinco [foi (*83730* `fol` por `foi`)] morto, esperamos (*43346* `Espéra` + `mas` por `mos`) aqui V. Ex.ª com algumas forças que [ligadas (*24331s* `Lidos` por `24334s` `Ligados` ou `24231s` `Juntos`)] às 13 [horas (*ou* às 10, [Cav.] 3)] irão atacar Évora. Este telegrama é particular, dignando-se V. Ex.ª responder [em] nome [de] Ta-rou-ca (*81641* por *81671* `ca`) ou Teixeira. Caso V. Ex.ª não queira, fica absolutamente como se nada [se] passasse, na certeza [de] que aguardamos.

## English Translation
> *(Header:)* From Estremoz — Commander of Cavalry [Regiment] 1 — Most Urgent. Elvas.
>
> It being reported that [the commander of] Cavalry Regiment 5 [was (*83730* `fol` for `foi`)] killed, we await Your Excellency here with some forces which, [joined (*24331s* `Lidos` for `24334s` `Ligados` or `24231s` `Juntos`)], at 13[:00] [or at 10[:00], Cavalry 3] will attack Évora. This telegram is private, Your Excellency being requested to reply in the name of Tarouca (*81641* for *81671* `ca`) or Teixeira. Should Your Excellency decline, it remains completely as if nothing had happened, in the assurance that we await [your reply].

## Transparent Editorial Audit of Encoder & Copyist Slips
1. **`81641` → invalid label `164` (`164 ≡ 2 mod 6`, mathematically impossible under the 5-block law):** Unambiguous 1-digit copyist slip (`7→4`) for **`81671`** (`label = 167`, `p. 34, line 81 = ca (syllaba)`), completing the 3-syllable surname **`Ta-rou-ca`** (`36101 ta` + `95718 rou` + `816[7]1 ca` + `ou` + `46132 Teixeira`).
2. **`83730` → `p. 105, line 80 = fol (syllaba)` before `54573` (`p. 147, line 53 = Morto`):** Throughout this message, the encoder systematically looks up short words alphabetically as bold `(syllaba)` entries rather than under verb/preposition paradigms (`31419` → `p. 21.39 as (syllaba)` instead of `21.41 A's`; `54174` → `p. 127.54 irão (syllaba)` instead of `127.35 Irão`; `75414 85443` → `quei-ra` instead of `175.21 Queira`). On printed `p. 105`, bold **`78 foi (syllaba).`** sits just two lines above nearly identical bold **`80 fol (syllaba).`** (`73738` vs. `83730`). A 2-line encoder visual slip (`fol` misread for `foi`) directly produces **`foi morto`** ("was killed") — matching the historical killing of Col. Pereira da Silva, commander of Cavalry 5 in Évora, on 15 October 1918.
3. **`24331s` → `p. 135, line 21 = Lido` + `s` (`Lidos`):** Preserved verbatim as `Lido` in `key.tsv` and `repro.py`. Semantically *"algumas forças que lidos..."* is anomalous; two 1-digit Hamming neighbors fit the clause cleanly: **`24334`** (`1→4`, 3 lines below on the same printed `p. 135, line 24 = Ligado` + `s` → *"ligadas"*, "linked/joined") and **`24231`** (`3→2`, same line `21` on `p. 130, line 21 = Junto` + `s` → *"juntas"*, "joined/together").
4. **Clear `mas` after `43346` (`Espéra`):** Likely a manuscript copyist misreading of cursive clear suffix **`mos`** (*Esperamos*, mirroring the closing verb `21154 54574` = `Aguardar` + `mos`).
5. **`31419 32866 26350` (`as` `Dez` `Tres`):** Encoded verbatim as `as (syllaba)` + `Dez` + `Tres`. High-zoom re-audit of `file_207104.jpg` confirms every digit of `83730`, `24331s`, `81641`, `43346 mas`, and `31419 32866 26350` is crisp ink (zero transcription misreads). In the 1890 book, `de (syllaba)` = `p. 66.62` (`62532`) and `De.` = `p. 66.63` (`62533`), 11 pages and Hamming distance 4 from `Dez.` = `p. 77.36` (`32866`), ruling out `32866` as a 1-digit or lookup slip for `de`. Two natural military readings remain: *"às 13 [horas]"* (1:00 PM, compound encoding of `13` rather than `p. 204.27 Treze` `26357`) or *"às 10 [horas], [Cavalaria] 3"* (Cavalry Regiment No. 3 was the Estremoz garrison).

## Historical Context
- **Event & Date (c. 15 October 1918):** During the anti-Sidonist republican uprising of **12–15 October 1918** against President Sidónio Pais's *República Nova*, the garrison of **Cavalry Regiment No. 5 (*Regimento de Cavalaria n.º 5*)** in **Évora** joined the revolt, General Brás Mouzinho de Albuquerque was detained by the insurgents, and on **15 October 1918** the commander of Cavalry 5, **Colonel Pereira da Silva**, was **killed** (*morto*).
- **Units & Geography:** **Cavalry Regiment No. 3** (*Dragões de Olivença*) was garrisoned in **Estremoz** (`De Extremoz`), and **Cavalry Regiment No. 1** (*Lanceiros n.º 1*) was garrisoned in **Elvas** (`Com.te Cav.a 1 ... Elvas`), ~40 km apart along the direct military corridor east of Évora. The telegram is a discreet private feeler (`Este telegramma é particular ... caso V. Ex.a não queira, fica absolutamente como se nada [se] passasse`) from Estremoz inviting the Commander of Cavalry 1 in Elvas to join an armed movement on Évora — copied onto *Secretaria da Presidência da República* stationery and preserved among President Sidónio Pais's papers (`PT/MPR/ASP/CX028/0032`).
