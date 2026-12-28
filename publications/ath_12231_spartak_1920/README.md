# Catalogue #12231 — `ATH` Astrakhan (11th Red Army) to `3IR` & `4CO` (27 Jan – 1 Feb 1920, Cipher "Спартак" № 20)

First-ever decipherment of CAW–WBH `I.301.8.654/4` PDF pp. 36 & 63 (**Catalogue #12231**) using the Polish Cipher Bureau's **"Спартак" (Spartak) № 20** table (`I.301.8.631/5`, PDF p. 16, fol. 416, `porucz. Kowalewski dn. 1/I 1920 r.`), proving Spartak's previously undocumented **period-2 alternating double-table (`T0_even` / `T1_odd`)** mechanism.

## Quick Verification

```bash
python3 publications/ath_12231_spartak_1920/repro.py --check
```

## Summary

- **Archival Witness:** CAW–WBH, NDWP Division II, `I.301.8.654/4`, PDF pp. 36 (`MSG 65`) & 63 (`MSG 59`, `MSG 56`), 27 Jan – 1 Feb 1920 (`0` contemporary glosses on these three messages).
- **Archival Key Book:** CAW–WBH `I.301.8.631/5`, PDF p. 16, fol. 416 (`"Спартак" № 20 — porucz. Kowalewski dn. 1/I 1920 r.`).
- **Cipher System:** Period-2 alternating double-table 10×10 Russian syllabary (`i % 2 == 0 → T0_even`, `i % 2 == 1 → T1_odd`, resetting to `T0` after clear punctuation/numbers). **28 distinct codes** prove dual-parity values (`0` conflicts across `230` literally attested tokens); **8 previously unrecorded opposite-parity entries** recovered.
- **Plaintext Highlights:**
  - **`MSG 56` (`62/62` pairs = `100.0%` exact, 0 errors):** *«ТРИ ИР НАЧРАДИО НЕМЕДЛЕННО СООБЩИТЕ ГДЕ ВАШ «ДВА СЕМ РАДИОКОД» ПОЧЕМУ ЕГО У ВАС НЕТ [nr 67] ВОЕНКОМ РАДИО ОДИН ОДИН ПАЛКИН»* — ("3IR Chief of Radio: Immediately report where your 'Two-Seven Radiocode' is; why do you not have it? No. 67. Military Commissar of Radio 11, Palkin.")
  - **`MSG 65` (`101/101` exact across `65.4–65.8` + `9/9` date in `65.2`):** *«[...] ПЕРВАГО ФЕВРАЛЯ [...]. ПО П[РИКА]ЗАНИ[Ю ВОЕ]НКОМА ШТАБА ПРОШУ ВЕР[НУТЬ] **ШИФР СПАРТАК**. ОЗНАЧЕННЫЙ ШИФР ОТМЕНЕН С ДЕСЯТАГО ЕНВАРЯ И ПОЛЬЗОВАНИЕ ИМ ВОСПРЕЩЕНО. НР ШЕСТЬ ЧЕТЫРЕ. НАЧШИФРОВОТДЕЛЕНИЯ ШТАРМА ОДИНАДЦАТЬ МАИОРОВ»* — literally naming **`ШИФР СПАРТАК`** and banning its use as of 10 January 1920!
  - **`MSG 59` (interference-damaged; 5 clean spans):** *«...РО ДОНЕСИ[ТЕ] РАДИО Р... ...РОСТЬ ... ЗАХВАЧЕННО [06] ПРОТИВНИ[К] . КОГДА СНЯЛАС ЧЕ[РНА]ГО Р[Ы]Н[КА] И ГДЕ НА[ХО]ДИТСЯ [...] nr 563 [...] ДИ[81] ОДИН [...] [ВО]ЕНКОМ МЫЛКИН»* — corroborated by Bureau-glossed 4-digit dispatches `nr 57` & `nr 58` on the exact same page (`p. 63`).
- **Statistical Certification (`cert_metrics.json`):**
  - Suite A (`n=500` fixed-key permutations): clean `163` pairs **`Z = +6.389` (`500/500`)**; all 3 messages verbatim `322` pairs (0 edits) **`Z = +6.092` (`500/500`)**.
  - Suite B (`n=500` random binary parity sequences): **`LP Z = +6.836` (`500/500`), `WC Z = +6.080` (`500/500`)**.
  - Suite C (`n=200` raw archival Kowalewski grid shuffles, **0 added cells**): **`200/200`** (`Z = +3.640` clean / `+2.955` full).
- **Live Gate-0 Clearance:** `CLEAR` (`gate0_12231_fresh.json`, `2026-12-28T13:44:52Z`, `targets_tree = 2,590`, `OPEN_CHALLENGE`, `academic_literature = OPEN_CLEAR`).

## Bundle Contents

| File | Description |
|---|---|
| `transcription.txt` | Full verbatim diplomatic transcription of `MSG 56`, `MSG 65`, `MSG 59` with archival URLs & SHA-256 hashes |
| `key.json` | Full `T0_even` / `T1_odd` period-2 double-table key with Kowalewski provenance & witness counts |
| `key.tsv` | Tab-separated 100-code dual-table key (`code`, `T0_even`, `T1_odd`, counts, statuses, Kowalewski p. 16) |
| `repro.py` | Zero-dependency deterministic replay & `--check` verifier (`322` pairs, `0` unmapped) |
| `DECODED.md` | Full archival audit, period-2 mechanism proof, Russian/English texts, limits, and certification |
| `cert_metrics.json` | Machine-readable Suite A (`n=500`), Suite B (`n=500`), and Suite C (`n=200`) null metrics |
| `gate0_12231_fresh.json` | Live fail-closed Gate-0 clearance receipt (`CLEAR`, `exit 0`) |
