# Verified Historical Cipher Editions & Decipherments

Each subdirectory below is a **self-contained, deterministically reproducible publication bundle** containing the full diplomatic edition (`REPORT.md`), recovered key table, raw transcription, Gate 1–4 statistical proof JSONs (including all `n = 500` matched-parity shuffled null arrays), live Gate-0 prior-art receipts, Zenodo metadata (`zenodo.json`), and a zero-dependency Python 3.9+ verification script (`repro.py`).

Primary archival PDFs/images remain hosted by their respective archives (DARA Aragón / Fundación Hospital de Benasque and UNM Digital Repositories / FAPECFT) and are linked by official URL and verified SHA-256 hash rather than redistributed.

| Tag | Historical Target | Archive Witness | Cipher Family | Gate-1 Parity (`n = 500`) | Standalone Replay |
|---|---|---|---|---|---|
| `v2026.12.20-philip2-2861` | **1575 Viceregal Naples Letter to King Philip II** (`#2861`) | `ES/FHB - CD/ALCORT/D/0056` ([DARA `i=764906`](https://dara.aragon.es/opac/app/item?i=764906)) | Spanish Habsburg syllabary/nomenclator (`375/379 = 98.94%`) | `500/500`, `Z = +8.5430`, `emp_p = 1/501` | `python3 publications/philip2_2861_naples_1575/repro.py` |
| `v2026.12.20-benasque-2860` | **Pope Pius IV 17 July 1561 Secret Papal Brief to King Philip II on Navarre** (`#2860`) | `ES/FHB - CD/ALCORT/D/0055` ([DARA `i=764905`](https://dara.aragon.es/opac/app/item?i=764905)) | 6-leaf Latin syllabary (`1,496` tokens, `0` unmapped) | `500/500`, `Z_obj = +31.7915`, `Z_spc = +13.3747` | `python3 publications/benasque_2860_pius4_1561/repro.py` |
| `v2026.12.20-benasque-2864` | **c. 1685–1689 Secret Italian Intelligence Dispatch on Mantua, Guastalla, Milan & Saxony** (`#2864`) | `ES/FHB - CD/ALCORT/D/0086` ([DARA `i=764907`](https://dara.aragon.es/opac/app/item?i=764907)) | 104-entry Italian vowel-homophone + `16×5` CV syllabary (`837/861 = 97.21%`) | `500/500`, `Z = +30.790`, `emp_p = 1/501` | `python3 publications/benasque_2864_mantua_1685/repro.py` |
| `v2026.12.20-obregon-5520` | **Gen. Manuel García Vigil → Gen. Álvaro Obregón 9 Oct 1920 `"Indescifrable"` Telegram** (`#5520`) | `UNM FAPECFT id/2768`, ff. 28–29 ([UNM `fapecft/2768`](https://digitalrepository.unm.edu/fapecft/2768/)) | 4-row modular numeric homophonic table `F-G-U-P` (`[5, 6, 20, 15]`) | `500/500`, `+11.10 SD` over `max_null`, `Z = +13.8012` | `python3 publications/obregon_5520_garcia_vigil_1920/repro.py` |

## Verify All Four Publications in One Command
```bash
for s in publications/*/repro.py; do python3 "$s" || exit 1; done
```
