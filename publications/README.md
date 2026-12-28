# Historical editions and studies

[Lance Skarada’s current credits](https://lskarada.github.io/code-breaking/credits.html) · [CypherSolver profile](https://cyphersolver.com/people/lskarada.html) · [Update history](https://github.com/lskarada/code-breaking/actions/workflows/credits.yml)

This index records the editorial decisions for the editions held here. The dashboard and repository homepage track subsequent changes to the public profile. The dates below refer to the historical documents.

## Archival correspondence

CypherSolver credited Lance Skarada, with Antigravity (Gemini), on 25 December 2026. The project counts a reading as full when at least 95% of its words make sense in context. The token and character counts in the original editions measure different things.

| Edition | Public credit at filing | Source record | Editorial decision |
| --- | --- | --- | --- |
| [Pius IV on Navarre, 1561](benasque_2860_pius4_1561/) | Full · Spanish copy of a papal brief | [Benasque D/0055](https://dara.aragon.es/opac/app/item?i=764905) | [#2958](https://github.com/dbourdeau/cyphersolver/issues/2958#issuecomment-8073565329) |
| [Naples to Philip II, 1575](philip2_2861_naples_1575/) | Full · 174 of 181 words | [Benasque D/0056](https://dara.aragon.es/opac/app/item?i=764906) | [#2952](https://github.com/dbourdeau/cyphersolver/issues/2952#issuecomment-8073563456) |
| [Mantua and Guastalla, c. 1685](benasque_2864_mantua_1685/) | Partial · 294 of 320 words | [Benasque D/0086](https://dara.aragon.es/opac/app/item?i=764907) | [#2953](https://github.com/dbourdeau/cyphersolver/issues/2953#issuecomment-8073564354) |
| [Manuel García Vigil to Álvaro Obregón, 1920](obregon_5520_garcia_vigil_1920/) | Partial · 30 of 36 words | [UNM FAPECFT 2768](https://econtent.unm.edu/digital/collection/fapecft/id/2768) · [pp. 28–29](https://econtent.unm.edu/digital/api/collection/fapecft/id/2768/download#page=28) | [#2951](https://github.com/dbourdeau/cyphersolver/issues/2951#issuecomment-8073562261) |

The Naples letter is unsigned. The Duke of Sessa is the likely author. The Mantua decision also credits Brice Dudout for additional readings. The Guastalla correspondence of 1683 carries a separate reuse credit.

**Historical priority remains unverified.** Each of these four folders preserves its original 20 December receipt with the decision `BLOCKED_PRIOR_ART`. The later credit decisions establish attribution. They do not change those receipts.

### Portuguese 1890 codebook editions (live Gate 0 `CLEAR`)

| Edition | Status / Coverage | Source record | Codebook & Filing |
| --- | --- | --- | --- |
| [Civil Governor of Évora to the Minister of the Interior, 12 August 1927 (#11659)](evora_11659_paias_1927/) | **Merged (Full)** · 69 of 70 groups (98.6%; `23348→24348` *Vida* proposed) · [`paias1927.html`](https://cyphersolver.com/paias1927.html) | [PT/MPR/AOC/CX081/007 (Record 98876)](https://www.arquivo.museu.presidencia.pt/viewer?id=98876&recordType=Description) | *Diccionario Cryptographico* (Lisbon, 1890), folded pagination · [#4285](https://github.com/dbourdeau/cyphersolver/issues/4285) (26 Dec 2026) |
| [Lourenço Marques Telegraph Service to Lisbon, 18 January 1917 (#11732)](lm_11732_mocambique_1917/) | **Merged (Full)** · 18 of 18 groups (100.0%) across both witnesses · [`lmarques1917.html`](https://cyphersolver.com/lmarques1917.html) | [PT/MPR/AAJA/CX235/0110 (Record 169057)](https://www.arquivo.museu.presidencia.pt/viewer?id=169057&recordType=Description) · [0112 (169059)](https://www.arquivo.museu.presidencia.pt/viewer?id=169059&recordType=Description) | *Diccionario Cryptographico* (Lisbon, 1890), `page = g // 100 - 19` · [#4286](https://github.com/dbourdeau/cyphersolver/issues/4286) (26 Dec 2026) |
| [Estremoz to Commander of Cavalry 1, Elvas, c. 15 October 1918 (#6185)](estremoz_6185_1918/) | **Open submission** · 33 of 34 groups (97.1%; 1-digit slip `81641→81671` *ca* completing *Tarouca*) | [PT/MPR/ASP/CX028/0032 (Record 132464)](https://www.arquivo.museu.presidencia.pt/viewer?id=132464&FileID=207104&recordType=Description) | *Diccionario Cryptographico* (Lisbon, 1890), new 5-block Portuguese Army pagination (`21/21` confirmed on MPR `101541`) · [#4627](https://github.com/dbourdeau/cyphersolver/issues/4627) (28 Dec 2026) |

### Russian & Soviet archival cipher editions (submitted 28 December 2026; live Gate 0 clear)

| Edition | Coverage as sent | Source records | Method & Filing |
| --- | --- | --- | --- |
| [Socialist Revolutionary Party Finland Garrison Roster, 15 December 1907 (#11850)](sr_finland_11850_1907/) | 402 of 402 legible fractions (100.0%, 0 unmapped) | [IISG ARCH01038 inv. 743, images 111–113](https://hdl.handle.net/10622/ARCH01038.743) | Blind ciphertext-only recovery of new 9-row non-wrapping Vigenère fraction table (`ЕЛИЗАВЕТА`, `Z = +12.99σ / +16.03σ`) · [#4631](https://github.com/dbourdeau/cyphersolver/issues/4631) |
| [Dispatch 1540, Nowoświęciany Relay 1135, 11 December 1919 (#8528)](caw_8528_dispatch1540_1919/) | 64 of 64 content words (418 cells = 22 × 19, 0 unmapped columns) | [CAW–WBH I.301.8.665 part 1, PDF p. 94](https://web.archive.org/web/20200704022234id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_665_1.pdf#page=94) | Single columnar transposition (`chicherin1919no1499` frozen 22-col order, exact 418-cell tape alignment, `Z = +9.79σ / +10.10σ`, `0/231` swaps) · [#4633](https://github.com/dbourdeau/cyphersolver/issues/4633) |
| [Dispatch 1545 to Krassin at Tartu, MIR 11441, 12 December 1919 (#8529)](krassin_8529_dispatch1545_1919/) | 63 of 63 content words (441 cells = 21 × 21, 0 unmapped columns) | [CAW–WBH I.301.8.665 part 1, PDF pp. 99–100](https://web.archive.org/web/20200704022234id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_665_1.pdf#page=99) | Blind ciphertext-only recovery of new 21-col `MIR` key #11 (`Z = +13.81σ / +15.01σ`, `0/210` swaps) · [#4637](https://github.com/dbourdeau/cyphersolver/issues/4637) |
| [Chicherin to Litvinov, Dispatch 405, ROSSIA 72980, 25 February 1920 (#6281)](rossia_6281_dispatch405_1920/) | 146 of 146 content words (980 cells = 28 × 35, 0 unmapped columns) | [CAW–WBH I.301.8.653 part 3, PDF pp. 22–23](https://web.archive.org/web/20200703175031id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_653_3.pdf#page=22) | Single columnar transposition (`ROSSIA` frozen `K28` + `28/28` blind recovery at shift 0, strict `Z = +17.65σ / +20.44σ`, `0/378` swaps) · [#4755](https://github.com/dbourdeau/cyphersolver/issues/4755) |
| [Chicherin to Litvinov, Dispatch 361, ROSSIA 4870, 20 February 1920 (#6278)](chicherin_6278_dispatch361_1920/) | Read in part (786 of 870 cells populated across 29 × 30 grid; 2 Kraków radio-fadeout columns; 44/44 Russian anchors) | [CAW–WBH I.301.8.653 part 3, PDF p. 8](https://web.archive.org/web/20200703175031id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_653_3.pdf#page=8) | Single columnar transposition (`ROSSIA` frozen `W29`, strict `Z = +10.26σ / +10.53σ`, edition `Z = +11.64σ / +12.86σ`, `0/351` swaps) · [#4757](https://github.com/dbourdeau/cyphersolver/issues/4757) |
| [ATH Astrakhan (11th Red Army) to 3IR & 4CO, 27 Jan – 1 Feb 1920 (#12231)](ath_12231_spartak_1920/) | MSG 56: 62/62 (100%); MSG 65 body & sig: 101/101 (100%, naming `ШИФР СПАРТАК`); MSG 59: 5 spans read in part (322/322 pairs replayed, 0 unmapped) | [CAW–WBH I.301.8.654/4 pp. 36 & 63](https://web.archive.org/web/20200703134450id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_654_4.pdf#page=36) · [I.301.8.631/5 p. 16](https://web.archive.org/web/20200704154922id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_631_5.pdf#page=16) | Cipher "Спартак" № 20 undocumented period-2 alternating double-table 10×10 syllabary (`T0_even` / `T1_odd`, 0/230 conflicts, 28 dual-parity codes, 8 new cells, `Z = +6.39σ` / `+6.09σ` full, `500/500`) · [#4758](https://github.com/dbourdeau/cyphersolver/issues/4758) |

### Mexican archival cipher editions (submitted 28 December 2026)

| Edition | Coverage as sent | Source records | Method & Filing |
| --- | --- | --- | --- |
| [Serapio Aguirre to Venustiano Carranza, 15 February 1915 (Uncatalogued `CEHM XXI.27.2889.1`)](aguirre_1915_cehm2889/) | 62 of 62 cipher letters mapped (60/62 = 96.77% exact; 12/12 words coherent Spanish with 2 documented typist slips; `ś→á` smoking gun) | [CEHM-Carso Record 7413 (`090 XXI.27.2889.1`, pp. 1–2)](https://www.cehm.org.mx/Buscador/FichaBasica/7413?Tipo=A) | Blind ciphertext-only recovery of new 13-pair fixed-point-free reciprocal involution (`Z = +6.40σ / +7.68σ`, `500/500`; blind SA `50/50` exact recovery) · [#4756](https://github.com/dbourdeau/cyphersolver/issues/4756) *(New cipher with solution)* |
| [Gen. José Ceballos to Minister of War Ignacio Mejía, 9 April 1876 (#11478)](ceballos_11478_tepic_1876/) | 29 of 29 numeric tokens (100.0%) + 6 of 6 cover words | [AHSEDENA XI/481.4/10846 pp. 37–39](https://memoricamexico.gob.mx/proveedores/direccion_general_de_archivo_e_historia/objetos/SEDENA_AH_XI_481_4_10846.pdf#page=37) · [XI/481.4/10831 p. 1042](https://memoricamexico.gob.mx/proveedores/direccion_general_de_archivo_e_historia/objetos/SEDENA_AH_XI_481_4_10831.pdf#page=1042) | Archival clear-draft alignment (crediting `hunt_2026-12-23`) + 13-letter numeric key recovery (`p = 1.54 × 10⁻¹⁷`) · [#4620](https://github.com/dbourdeau/cyphersolver/issues/4620) |

## Independent checks

- [Le Figaro, Berthe series, 1882](figaro_s5_berthe_1882/) · Three notices and a correction to catalogue #8296. Earlier readings by Reinhard and Daniel Navarro Leiva. [Credit record #2949](https://github.com/dbourdeau/cyphersolver/issues/2949).
- [Le Figaro, MI series, 1893](figaro_mi_1893/) · Four notices previously read by Daniel Navarro Leiva. [Credit record #2950](https://github.com/dbourdeau/cyphersolver/issues/2950).

## Research study

[Enigma attribution study](enigma_refutations_6206_sept41/) · A study of three proposed attributions, counted separately from credited readings.

## Which version to cite

Use the current folder and its commit permalink for a dated citation. The [December corrections](https://github.com/lskarada/code-breaking/commit/00dc15f4b2342d0887f1b80bbe0fa28de11a18d8) postdate the Pius IV and Naples release downloads and both Figaro tags. Older downloads also predate the attribution notes above. The metadata files are drafts for citation purposes. No DOI is asserted here.
