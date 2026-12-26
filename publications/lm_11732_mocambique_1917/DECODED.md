# Decipherment of Catalogue #11732 — Lourenço Marques Telegraph Service to Lisbon (18 January 1917)

## Document & Physical Audit
- **Archive:** Museu da Presidência da República (Lisbon), Arquivo António José de Almeida:
  - **Primary Witness:** `PT/MPR/AAJA/CX235/0110` (Record `169057`, `apaja_cx_235_doc110_001.tif`, `2048×2002` JPEG, SHA-256 `7bd76587eb8d8778376ede6799a03a0c19d8f1f191802e7396da4d81199c907c`), stamped `EST. C. DOS TEL. DE LISBOA / 19 JAN. 17 / 1ª SECÇÃO`.
  - **Second Copy (2 records, 3 scans inspected in full):**
    - `PT/MPR/AAJA/CX235/0112` (Record `169059`, `apaja_cx_235_doc112_001.tif` SHA-256 `f1d971e5a15b78e6f7b5a33cc3b75b85c89ad7bf4b3614b0d0e73002b7ed98fe` and `doc112_002.tif` SHA-256 `688de34c722f4a4d0fdce663b68a156de11120e20b9023405259ba481085e763`), neat ink copy carrying header `de L Marques`, `N.º 97`, `Palavras 39`, `em 18 às 16 h 35 m`, address `Repartição Ultramar Lisbon`, signature `= Telegrafos`.
    - `PT/MPR/AAJA/CX235/0113` (Record `169060`, `apaja_cx_235_doc113_001.tif` SHA-256 `fe431bf4f744820eccf65b8f8a3386740cc2d83fef7e69e83dc5be47b66c59ab`), carbon duplicate of `0110`.
- **Cross-witness consistency:** All **18 of 18** numeric code groups agree digit-for-digit across both independent manuscript copies (`0110/0113` and `0112`).

## Recovered Codebook & Pagination Rule
- **Codebook:** *Diccionario Cryptographico especialmente coordenado para a correspondencia official* (Lisbon, 1890; NYPL copy on Google Books `zNuWr_gIfCoC`, local PDF SHA-256 `6a21a488ab27725c1a49a2eebaa9d1a2e7ae639b3878c3aa5dd567910abeb8af`).
- **Rule** (for 4- or 5-digit group `g`):
  - `printed_page = (g // 100) - 19`
  - `line = g % 100`
- **Coverage:** **18 of 18 code groups (`100.0%`)** decode verbatim as sent with zero corrections and zero unmapped tokens.

## Raw Deterministic Key Output (`repro.py`)
```text
⟦Conveniente⟧ ⟦Amadeu⟧ ⟦Antecipar. Antecipação⟧ ⟦Caixa⟧ antes ⟦Publicar. Publicação⟧ organisação visto ⟦Inspector⟧ como ⟦Quadro⟧
⟦Geral⟧ não fazerem parte ⟦Associar se. Associação⟧ privativa ⟦Empregado⟧ provincia ponto responda urgente
pois ⟦Organisação⟧ é ⟦Publicado⟧ ⟦Segunda-feira⟧ ponto importancia ⟦Entrar⟧ ⟦Cento⟧ ⟦Setenta e sete⟧ ⟦Escudo⟧ ⟦Setenta e quatro⟧
```

## Portuguese Reading
> *(Cabeçalho em 0110:)* Telégrafos L. Marques a Telégrafos Repartição Ultramar Lisboa — *(0112: N.º 97, 39 palavras, em 18 às 16h35m, Repartição Ultramar Lisbon ... = Telégrafos)*
>
> Conveniente Amadeu antecipar caixa antes [da] publicação [da] organização, visto [o] Inspector como [o] Quadro Geral não fazerem parte [da] Associação privativa [dos] empregados [da] província. Responda urgente, pois [a] organização é publicada segunda-feira. Importância [a] entrar: cento [e] setenta e sete escudos [e] setenta e quatro [centavos].

## English Translation
> *(Header:)* Lourenço Marques Telegraphs to Overseas Telegraph Department, Lisbon (Cable no. 97, 39 words, sent 18 January 1917 at 16:35, received 19 January 1917)
>
> Expedient for Amadeu to advance the fund (*caixa*) before publication of the reorganization, since the Inspector as well as the General Staff (*Quadro Geral*) do not belong to the private association of employees of the province. Reply urgently, as the reorganization is published on Monday [22 January 1917]. Amount to pay in: 177 escudos 74 [centavos].

## Historical & Calendar Verification
- **Exact weekday alignment:** The cable was dispatched from Lourenço Marques on Thursday **18 January 1917** (`16:35`) and stamped received at Lisbon on Friday **19 January 1917** (`19 JAN. 17`). Its urgent plea — *"responda urgente pois organisação é publicada segunda-feira"* — refers to the upcoming Monday, **22 January 1917**.
- **Institutional match:** Lourenço Marques postal-telegraph personnel operated the *Caixa de Auxílio aos Empregados dos Correios e Telégrafos da Província de Moçambique* (founded 1913), a private mutual-aid fund/association (*caixa* / *associação privativa*) restricted to provincial staff, from which metropolitan/general-staff personnel (*Inspector* and *Quadro Geral*) were excluded under the incoming reorganization.
- **Note on `3097` (`Amadeu`):** Verified crystal-clear as `3097` on both independent witnesses (`0110` and `0112`), decoding verbatim to `p. 11, line 97 = Amadeu` (a personal name of an official in the telegraph service; no single-digit neighbor yields a common grammatical preposition or auxiliary, though we note for completeness that `8097` would give `p. 61, line 97 = Director do correio`, while `3` vs. `8` is completely unambiguous in both hands).
