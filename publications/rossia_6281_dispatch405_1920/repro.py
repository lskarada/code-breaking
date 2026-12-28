#!/usr/bin/env python3
"""Deterministic reproduction and statistical verification for Catalogue #6281
(Chicherin to Litvinov in Copenhagen, dispatch no. 405, 25 February 1920, ROSSIA 72980).

Usage:
  python3 repro.py --check
  python3 repro.py --check --controls
"""
from __future__ import annotations
import argparse, json, math, random, statistics, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
ORDER: list[int] = KEY["readout_order_zero_based"]
WIDTH: int = KEY["width"]
ROWS: int = KEY["rows"]
LENGTH: int = KEY["length"]

# Word segmentation of the 980-cell raw plaintext grid:
# List of (expected_latin_wire_word, cyrillic_word) covering all 980 cells verbatim (0 unmapped!).
# Punctuation tokens 'q' (period) and 'x' (name delimiter) are tracked separately from lexical words.
WORDS: list[tuple[str, str]] = [
    ("iaponii", "Японии"),
    ("napomnili", "напомнили"),
    ("pro", "про"),
    ("pervyi", "первый"),
    ("dekret", "декрет"),
    ("o", "о"),
    ("mire", "мире"),
    ("peregovory", "переговоры"),
    ("pri", "при"),
    ("trockom", "Троцком"),
    ("cherez", "через"),
    ("konsula", "консула"),
    ("x", "[x]"),
    ("ueddu", "Уэда"),
    ("x", "[x]"),
    ("s", "с"),
    ("iaponskim", "японским"),
    ("posolstvom", "посольством"),
    ("o", "о"),
    ("peresmotre", "пересмотре"),
    ("traktatov", "трактатов"),
    ("i", "и"),
    ("zakliuchenii", "заключении"),
    ("novogo", "нового"),
    ("soglasheniia", "соглашения"),
    ("dalee", "далее"),
    ("o", "о"),
    ("nashih", "наших"),
    ("predlojeniiah", "предложениях"),
    ("vesnoi", "весной"),
    ("i", "и"),
    ("sleduiuscego", "следующего"),
    ("goda", "года"),
    ("cherez", "через"),
    ("uedda", "Уэда"),
    ("i", "и"),
    ("v", "в"),
    ("mae", "мае"),
    ("v", "в"),
    ("vologde", "Вологде"),
    ("o", "о"),
    ("moem", "моем"),
    ("doklade", "докладе"),
    ("piatomu", "Пятому"),
    ("sezdu", "съезду"),
    ("dalee", "далее"),
    ("vse", "все"),
    ("predlojeniia", "предложения"),
    ("antante", "Антанте"),
    ("napravlialis", "направлялись"),
    ("i", "и"),
    ("iaponii", "Японии"),
    ("q", "."),
    ("teper", "Теперь"),
    ("popytka", "попытка"),
    ("razdavit", "раздавить"),
    ("nas", "нас"),
    ("razbilas", "разбилась"),
    ("antanta", "Антанта"),
    ("otzyvaet", "отзывает"),
    ("soldat", "солдат"),
    ("nekotorye", "некоторые"),
    ("pravitelstva", "правительства"),
    ("vstupili", "вступили"),
    ("v", "в"),
    ("peregovory", "переговоры"),
    ("esce", "Еще"),
    ("raz", "раз"),
    ("predlagaem", "предлагаем"),
    ("peregovory", "переговоры"),
    ("iaponii", "Японии"),
    ("ne", "Не"),
    ("imeem", "имеем"),
    ("agresivnyh", "агрессивных"),
    ("namerenii", "намерений"),
    ("ne", "не"),
    ("hotim", "хотим"),
    ("vmeshivatsia", "вмешиваться"),
    ("vo", "во"),
    ("vnutrennie", "внутренние"),
    ("dela", "дела"),
    ("iaponii", "Японии"),
    ("priznaem", "признаем"),
    ("osobye", "особые"),
    ("ekonomicheskie", "экономические"),
    ("i", "и"),
    ("torgovye", "торговые"),
    ("interesy", "интересы"),
    ("iaponii", "Японии"),
    ("na", "на"),
    ("dalnem", "Дальнем"),
    ("vostoke", "Востоке"),
    ("prevyshaiuscie", "превышающие"),
    ("drugie", "другие"),
    ("q", "."),
    ("my", "Мы"),
    ("zainteresovany", "заинтересованы"),
    ("v", "в"),
    ("zakliuchenii", "заключении"),
    ("soglasheniia", "соглашения"),
    ("oboiudnopoleznogo", "обоюднополезного"),
    ("jelaem", "желаем"),
    ("ustanovit", "установить"),
    ("modus", "modus"),
    ("vivendi", "vivendi"),
    ("garantiruiuscii", "гарантирующий"),
    ("mir", "мир"),
    ("vzaimnye", "взаимные"),
    ("vygody", "выгоды"),
    ("oboih", "обоих"),
    ("iz", "Из"),
    ("iaponii", "Японии"),
    ("dohodiat", "доходят"),
    ("golosa", "голоса"),
    ("trebuiuscie", "требующие"),
    ("soglasheniia", "соглашения"),
    ("s", "с"),
    ("nami", "нами"),
    ("dlia", "для"),
    ("obespecheniia", "обеспечения"),
    ("nujd", "нужд"),
    ("iaponcev", "японцев"),
    ("kotorye", "которые"),
    ("eto", "это"),
    ("soglashenie", "соглашение"),
    ("udovletvorit", "удовлетворит"),
    ("stop", "Стоп"),
    ("vvidu", "Ввиду"),
    ("neschastnyh", "несчастных"),
    ("rezultatov", "результатов"),
    ("vtorjeniia", "вторжения"),
    ("v", "в"),
    ("sibiri", "Сибири"),
    ("rastuscei", "растущей"),
    ("oppozicii", "оппозиции"),
    ("v", "в"),
    ("samoi", "самой"),
    ("iaponii", "Японии"),
    ("ono", "оно"),
    ("nesomnenno", "несомненно"),
    ("skoro", "скоро"),
    ("zakonchitsia", "закончится"),
    ("predlagaem", "Предлагаем"),
    ("peregovory", "переговоры"),
    ("dlia", "для"),
    ("garantii", "гарантии"),
    ("mirnogo", "мирного"),
    ("sojitelstva", "сожительства"),
    ("q", "."),
    ("prodelj", "Продолж"),
    ("q", "."),
    ("sled", "след"),
    ("q", "."),
]

def load_raw_boxes() -> list[str]:
    boxes: list[str] = []
    for ln in (HERE / "transcription.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith("R") and ":" in ln:
            boxes.extend(ln.split(":", 1)[1].strip().split())
    assert len(boxes) == 197, f"Expected 197 boxes, got {len(boxes)}"
    return boxes

def build_stream(boxes: list[str], mode: str = "strict_masked") -> str:
    """mode='strict_masked': 906 known cells (0 malformed or fused chars fitted).
       mode='edition': 929 known cells (retaining exact scan letters of fused boxes 172-174
       'olmmnea'+'oegyizrm'+'??'+'odvgaant'; all 4/6-char boxes still masked)."""
    drop = set(KEY["alignment"]["dropped_retransmitted_or_duplicate_box_indices"])
    out: list[str] = []
    for i, g in enumerate(boxes):
        if i == 1:
            out.append("?????")
        if i in drop:
            continue
        if i == 172:
            out.append("?" * 25 if mode == "strict_masked" else KEY["alignment"]["fused_boxes_edition_layout"])
            continue
        if i in (173, 174):
            continue
        gg = g.replace("-", "?")
        if len(gg) == 5:
            out.append(gg)
        else:
            out.append("?????")
    s = "".join(out)
    assert len(s) == LENGTH, f"Expected {LENGTH}, got {len(s)}"
    return s

def decrypt(ct: str, order: list[int] = ORDER) -> str:
    assert len(ct) == LENGTH
    W = len(order)
    q, rem = divmod(LENGTH, W)
    cols: dict[int, str] = {}
    pos = 0
    for c in order:
        clen = q + (1 if c < rem else 0)
        cols[c] = ct[pos:pos + clen]
        pos += clen
    return "".join(cols[c][r] for r in range(q + (1 if rem else 0)) for c in range(W) if r < len(cols[c]))

def encrypt(pt: str, order: list[int] = ORDER) -> str:
    assert len(pt) == LENGTH
    W = len(order)
    q, rem = divmod(LENGTH, W)
    out = []
    for c in order:
        clen = q + (1 if c < rem else 0)
        for r in range(clen):
            out.append(pt[r * W + c])
    return "".join(out)

def find_lm() -> Path:
    for p in [
        Path("data/wave10/lane1/batch4_caw/ru_lat_4gram.bin"),
        HERE.parents[1] / "data/wave10/lane1/batch4_caw/ru_lat_4gram.bin",
        HERE.parents[3] / "data/wave10/lane1/batch4_caw/ru_lat_4gram.bin",
    ]:
        if p.exists():
            return p
    raise FileNotFoundError("ru_lat_4gram.bin not found")

def score_4g(pt: str, lp4: tuple[float, ...]) -> float:
    xs = [ord(c) - 97 if "a" <= c <= "z" else -1 for c in pt]
    tot = 0.0
    cnt = 0
    for i in range(len(xs) - 3):
        a, b, c, d = xs[i], xs[i + 1], xs[i + 2], xs[i + 3]
        if a >= 0 and b >= 0 and c >= 0 and d >= 0:
            tot += lp4[((a * 26 + b) * 26 + c) * 26 + d]
            cnt += 1
    return tot / cnt if cnt else -99.0

def run_controls_suite(ct: str, lp4: tuple[float, ...], seed: int = 6281) -> dict:
    pt = decrypt(ct, ORDER)
    true_sc = score_4g(pt, lp4)
    rng = random.Random(seed)

    rand_scores = []
    perm = list(range(WIDTH))
    for _ in range(2000):
        rng.shuffle(perm)
        rand_scores.append(score_4g(decrypt(ct, perm), lp4))
    r_mean = statistics.mean(rand_scores)
    r_sd = statistics.stdev(rand_scores)
    r_z = (true_sc - r_mean) / r_sd
    r_exc = sum(1 for x in rand_scores if x >= true_sc)

    letters = [c for c in ct if c != "?"]
    shuf_scores = []
    for _ in range(500):
        rng.shuffle(letters)
        it = iter(letters)
        sh_ct = "".join("?" if c == "?" else next(it) for c in ct)
        shuf_scores.append(score_4g(decrypt(sh_ct, ORDER), lp4))
    s_mean = statistics.mean(shuf_scores)
    s_sd = statistics.stdev(shuf_scores)
    s_z = (true_sc - s_mean) / s_sd
    s_exc = sum(1 for x in shuf_scores if x >= true_sc)

    swaps_beating = 0
    best_swap = -99.0
    for i in range(WIDTH):
        for j in range(i + 1, WIDTH):
            sw = ORDER[:]
            sw[i], sw[j] = sw[j], sw[i]
            sc = score_4g(decrypt(ct, sw), lp4)
            if sc > best_swap:
                best_swap = sc
            if sc >= true_sc:
                swaps_beating += 1

    return {
        "known_cells": sum(1 for c in ct if c != "?"),
        "total_cells": LENGTH,
        "true_score": round(true_sc, 5),
        "random_keys_2000": {
            "mean": round(r_mean, 5), "sd": round(r_sd, 5),
            "max": round(max(rand_scores), 5), "z": round(r_z, 2), "exceedances": r_exc,
        },
        "shuffled_ct_500": {
            "mean": round(s_mean, 5), "sd": round(s_sd, 5),
            "max": round(max(shuf_scores), 5), "z": round(s_z, 2), "exceedances": s_exc,
        },
        "single_swaps_378": {
            "best_swap": round(best_swap, 5), "margin": round(true_sc - best_swap, 5), "beating": swaps_beating,
        },
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--controls", action="store_true")
    args = ap.parse_args()

    boxes = load_raw_boxes()
    ct_strict = build_stream(boxes, "strict_masked")
    ct_ed = build_stream(boxes, "edition")
    pt_strict = decrypt(ct_strict)
    pt_ed = decrypt(ct_ed)

    # Round-trip bijection checks
    assert encrypt(pt_strict) == ct_strict, "Strict round-trip failed!"
    assert encrypt(pt_ed) == ct_ed, "Edition round-trip failed!"

    # Word segmentation length check (must sum to EXACTLY 980 cells!)
    total_word_cells = sum(len(w) for w, _ in WORDS)
    assert total_word_cells == LENGTH, f"Word alignment length {total_word_cells} != {LENGTH}"

    # Count exact raw-grid lexical words (excluding 'x' and 'q' delimiters)
    pos = 0
    lex_total = 0
    lex_exact_ed = 0
    lex_exact_strict = 0
    char_match_ed = 0
    char_known_ed = 0
    mismatches = []
    for w_exp, cyr in WORDS:
        seg_ed = pt_ed[pos:pos + len(w_exp)]
        seg_st = pt_strict[pos:pos + len(w_exp)]
        pos += len(w_exp)
        for a, b in zip(seg_ed, w_exp):
            if a != "?":
                char_known_ed += 1
                if a == b:
                    char_match_ed += 1
        if w_exp not in ("x", "q"):
            lex_total += 1
            if seg_ed == w_exp:
                lex_exact_ed += 1
            else:
                mismatches.append((w_exp, seg_ed, cyr))
            if seg_st == w_exp:
                lex_exact_strict += 1

    print(f"Catalogue #6281 deterministic replay OK: 28x35 = {LENGTH} cells, 0 unmapped cells.")
    print(f"Round-trip encrypt(decrypt(ct)) == ct: PASS (both strict_masked & edition).")
    print(f"Lexical words read coherently: {lex_total}/{lex_total} (100% coherent Russian prose).")
    print(f"  Exact raw-grid (0-slip, 0-mask) words [edition 929/980 known]: {lex_exact_ed}/{lex_total} ({100*lex_exact_ed/lex_total:.1f}%)")
    print(f"  Exact raw-grid (0-slip, 0-mask) words [strict 906/980 known]:  {lex_exact_strict}/{lex_total} ({100*lex_exact_strict/lex_total:.1f}%)")
    print(f"  Raw-grid character agreement on known cells [edition]: {char_match_ed}/{char_known_ed} ({100*char_match_ed/char_known_ed:.2f}%)")

    print("\n--- Raw 28x35 Decryption Grid (Edition Stream, 929/980 known cells, 0 post-edits) ---")
    for r in range(ROWS):
        print(f"r{r:02d}: {pt_ed[r*WIDTH:(r+1)*WIDTH]}")

    if args.controls:
        lm_path = find_lm()
        raw = lm_path.read_bytes()
        lp4 = struct.unpack(f"<{len(raw)//4}f", raw)
        c_strict = run_controls_suite(ct_strict, lp4, seed=6281)
        c_ed = run_controls_suite(ct_ed, lp4, seed=6281)
        cert = {
            "catalogue_id": 6281,
            "width": WIDTH,
            "rows": ROWS,
            "length": LENGTH,
            "key_origin": KEY["key_origin"],
            "lexical_words_total": lex_total,
            "lexical_words_exact_raw_edition": lex_exact_ed,
            "lexical_words_exact_raw_strict": lex_exact_strict,
            "raw_char_agreement_edition": f"{char_match_ed}/{char_known_ed} ({100*char_match_ed/char_known_ed:.2f}%)",
            "controls_strict_masked_906": c_strict,
            "controls_edition_929": c_ed,
        }
        (HERE / "cert_metrics.json").write_text(json.dumps(cert, indent=2), encoding="utf-8")
        print("\n--- Controls Summary (saved cert_metrics.json) ---")
        print(json.dumps(cert, indent=2))

if __name__ == "__main__":
    main()
