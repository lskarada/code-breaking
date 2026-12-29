# Catalogue #11478 — Archival Clear-Draft Resolution & Key Recovery

**Document:** General José Ceballos (Guadalajara) → Minister of War Ignacio Mejía (Mexico City), 9 April 1876  
**Resolution Type:** **Archival Clear-Draft Alignment & Key Recovery** *(NOT a blind ciphertext-only crack)*  
**Prior Locator Credit:** `research/hunt_2026-12-23/mexico/attach.json` (cited in `data/cyphersolver/catalogue.json` `folio_note`: *"Clear draft of the Ceballos telegram, April 1876 (AHSEDENA XI/481.4/10831 p. 1042)"*)

---

## 1. Primary Archival Witnesses & SHA-256 Provenance

1. **Received Enciphered Telegram (`#11478`):** AHSEDENA, Fondo Operaciones Militares, `exp. XI/481.4/10846`, PDF pp. 37–39 (`SEDENA_AH_XI_481_4_10846.pdf`, SHA-256 `28dba66a5a2d36ea466abc87b739a84f790c783c637d60168d3808030f85f56c`).
   - `p037_Im0.jpg` (folio `00027`, red `27`; SHA-256 `eaec9fbbd3dfeb3ffa102a7506d1e74a54e6be0f5a053f40f329e650f4922803`): Deposited Guadalajara 9 April 1876, received Mexico City 10 April 1876 at 9:36 PM. Truncated at leaf bottom with hyphenated `De-` (second leaf absent from `exp. 10846`).
   - `p038_Im0.jpg` (folio `00027v`; SHA-256 `5fbfc7b965b0f9a5df6bfb213d5fcc8693b21034c10e281663b3ae68eeda695e`): Verso pencil draft by Mejía: `[... ] clave puede traducirse su telegrama fha 9 / Mejía` (missing opening words `[Dígame U. con qué]` on lost second leaf, confirmed verbatim by `exp. 10831 p. 1036`).
   - `p039_Im0.jpg` (folio `00028`, red `28`; SHA-256 `1157c05282e63498e7a46a4f3121e661d9580ebc8254d0dc79572f813a2ffc08`): Ceballos's 12 April reply (`Telegrama fué con clave del Sr Presidente que U. ha usado varias veces.`) followed by Mejía's 12 April rejoinder draft (`Ni con la clave del Sr. Pres^te. puede decifrarse su telégrama del dia nueve. Rectifique U. que clave és.`).
2. **Guadalajara Clear Draft & Follow-Up Correspondence:** AHSEDENA, Fondo Operaciones Militares, `exp. XI/481.4/10831`, PDF pp. 1036–1037, 1042–1043 (`SEDENA_AH_XI_481_4_10831.pdf`, 1,178 pp., SHA-256 `86deea7c0bc499b571a6b03e334dd2c30cd082cc6711a686bf32b2d3d080666d`).
   - `p1042_Im0.jpg` (folio `00885`, blue `909`, pencil `902`; SHA-256 `e34f5a049c6ccb8ed324f2e0184880fcc50c2490f76a3fbc93d331b77fcbe050`): Exact word-for-word 9 April 1876 clear draft (`C. Ministro de Guerra / Mejico`). Bears faint pencil numbers **`109  70`** directly above `Tepic` and ink/pencil underlines beneath `complicada`, `mal espíritu`, `miseria`, and `sufre` (matching the three words enciphered numerically on `p037`).
   - `p1036_Im0.jpg` & `p1037_Im0.jpg` (folio `00881`/`00881v`; SHA-256 `2e2d8f7a...`, `fc70dfbd...`): Mejía's 11 April query as received in Guadalajara on 12 April at 9:42 AM (`Digame U. con que clave puede traducirse su telegrama fecha nueve.`), with Ceballos's handwritten draft reply (`Abril 12/76 = Telegrama fué / con clave del Sr. Presidente que V. ha usado varias veces.`).
   - `p1043_Im0.jpg` (folio `00886`, blue `910`, pencil `903`; SHA-256 `a78a70549a00cc238b34b25f9f0484f3a0094a832fe36441aa2f15a677c0b87d`): Mejía's 12 April telegram received in Guadalajara 15 April at 4:06 PM (`Ni con la clave del Sor Presidente puede decifrarse su telegrama del dia nueve. Rectifique U que clave es.`), followed by Ceballos's 15 April endorsement: **`"Abril 15 — Rectifico mi telégma del 9 en debida clave, 'Situacion de Tepic &a' — El mismo al Presidte"`**.

---

## 2. Verbatim Ciphertext vs. Deterministic Replay vs. Clear Draft

### Received Ciphertext (`exp. 10846 p. 37`, verbatim)
> `Ysla de Alpez 6 y 19. 13. 17. 20. 10. 6. 8. 3. 8 han vuelto á sublevarse los sometidos Galavis y otros tal vez instigados por polacos de agua. Luna muy mal 15. 24. 17. 10. 21. 10. 23. 25. por la 13. 10. 24. 15. 21. 10. 24. 15. 21. 10. 8. holanda, sufre hace tiempo. De-`

### Raw Deterministic Replay (`repro.py`, 29/29 numeric tokens mapped, 0 unmapped, 0 contradictions)
> `Situacion de Tepic c [y] omplicada han vuelto á sublevarse los sometidos Galavis y otros tal vez instigados por revolucionarios de Jalisco. Guarnicion muy mal espiritu por la miseri[seri]a que, sufre hace tiempo. De-`

### Clear Draft (`exp. 10831 p. 1042`, verbatim)
> `Situacion en Tepic complicada. Han vuelto á sublevarse los sometidos Galavis y otros tal vez instigados por revolucionarios de Jalisco. Guarnicion muy mal espíritu por la miseria que sufre hace tiempo. Demanda pronto y eficaz remedio.`

### English Translation
> *"Situation in [transmitted: of] Tepic complicated. The submitted [former rebels] Galavís and others have risen in revolt again, perhaps instigated by revolutionaries from Jalisco. Garrison in very poor morale due to the misery [destitution] it has suffered for some time. De– [cipher leaf breaks off here; supplied from the Guadalajara clear draft `p. 1042` only, not present in the cipher: 'Demanda pronto y eficaz remedio' — 'Demands prompt and effective remedy.']"*

---

## 3. Recovered Hybrid Nomenclator Key (`0` Contradictions)

### A. Numeric Monoalphabetic Letter Substitution (13/26–29 letters directly recovered in `[3, 25]`)

| Cipher # | 3 | 6 | 8 | 10 | 13 | 15 | 17 | 19 | 20 | 21 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Plaintext** | `d` | `c` | `a` | `i` | `m` | `e` | `p` | `o` | `l` | `r` | `t` | `s` | `u` |

**Token-by-Token Alignment across All 3 Numeric Groups (`29` raw / `25` deduped tokens):**
1. **G1 (`complicada`, 10 numeric tokens + 1 stray `y`):**
   `6 [y] 19. 13. 17. 20. 10. 6. 8. 3. 8` → `c [y] o m p l i c a d a` (telegraphist stray `y` splits `6=c` from `19=o`).
2. **G2 (`espíritu`, 8 numeric tokens):**
   `15. 24. 17. 10. 21. 10. 23. 25.` → `e s p i r i t u` (`8/8` exact).
3. **G3 (`miseria`, 11 raw / 7 deduped tokens):**
   `13. 10. 24. 15. 21. 10. [24. 15. 21. 10.] 8.` → `m i s e r i [s e r i] a` (exact 4-token telegraphist dittography `24. 15. 21. 10. = s-e-r-i`).

### B. Cover-Word Nomenclator Table (6/6 words)

| Cover Word (`p037`) | Clear Word (`p1042`) |
|---|---|
| `Ysla` | `Situacion` |
| `Alpez` | `Tepic` |
| `polacos` | `revolucionarios` |
| `agua` | `Jalisco` |
| `Luna` | `Guarnicion` |
| `holanda` | `que` |

*(Plus preposition variant `en` → `de` in `Situacion de Tepic`, independently confirmed by Ceballos's own 15 April quotation `"Situacion de Tepic &a"` on `p1043`.)*

---

## 4. Key Algebra & Historical Explanation of Mejía's Failure

1. **Non-linear irregular table:** The 13 recovered numeric slots exhibit **10 alphabetical order inversions** (`3:d < 6:c < 8:a`, `10:i < 15:e`, `13:m < 15:e`, `17:p < 19:o < 20:l`, `23:t < 24:s`). Exhaustive checks over `n ∈ {26, 27, 28, 29}` confirm the table is neither an affine/Caesar shift nor a standard keyword-plus-alphabetical-tail permutation, and is distinct from the reciprocal letter cipher of Ceballos's November 1876 telegrams (`exp. 11632`, Narváez 2015). Unobserved slots are left unassigned rather than extrapolated.
2. **Why Mejía failed on 11–12 April 1876:** Three compounding causes are documented directly in the archive:
   - **Wrong cipher key:** Ceballos initially assumed his office had used President Lerdo de Tejada's key (`p039`/`p1036–1037`), but after Mejía wired that `"Ni con la clave del Sor Presidente puede decifrarse"`, Ceballos realized on 15 April that his 9 April dispatch had NOT been enciphered `"en debida clave"` and retransmitted it rectified (`p1043`).
   - **Telegraphic transmission errors:** `p037` suffers a stray `y` splitting `6` from `19...` (`6 y 19...`), a 4-token dittography (`24. 15. 21. 10.`) turning `miseria` into `miseriseria`, and loss of the continuation leaf after `De-`.
   - **Hybrid cover-word + numeric encoding:** Even with the right numeric alphabet, six core words (`Ysla`, `Alpez`, `polacos`, `agua`, `Luna`, `holanda`) required a separate arbitrary nomenclator list (`p1042`'s tiny pencil `109 70` above `Tepic` likely reflects an aborted lookup or word-count annotation).
3. **Neighboring pages audited (`exp. 10831 pp. 1030–1060`):** Visual audit of the surrounding March–May 1876 correspondence in `exp. 10831` confirms all adjacent telegrams (`pp. 1030, 1038–1041, 1044–1056`) are in clear Spanish, while `pp. 1036–1037` preserve the missing Guadalajara half of the 11–12 April query exchange. No rectified April 15 ciphertext copy appears in `pp. 1030–1060`.
