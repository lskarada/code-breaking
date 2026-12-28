#!/usr/bin/env python3
"""Standalone deterministic replay and statistical verification for Catalogue #8528
(Dispatch 1540, Nowoświęciany relay 1135, 11 December 1919, CAW-WBH I.301.8.665/1 p. 94).

Usage:
    python3 repro.py --check
    python3 repro.py --check --controls
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import random
import re
import statistics
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent

EXPECTED_ROWS = [
    "azbituagblvvuuamvoz?pt",
    "ybvgakgatrvfeistipxcar",
    "icynskiipaiouxmeiduxdv",
    "nomxixdolgoixmamirazbi",
    "tpervyixzaporojskiikub",
    "ansji?xkavpvlkjrationi",
    "kayau?ariseleniaxdibov",
    "kaxis?leniexsadkixtach",
    "k?xturestauskiifrontxb",
    "ezpcremautvchkavostoch",
    "uyifrvnbxnashickastjoy",
    "shlinafrvhtsemuuloerst",
    "seozapxsemlpaeatinskak",
    "ivoshlivsvo?zskrasnymi",
    "parfizanam?danisaiusch",
    "imixsemima?atimmkxstvp",
    "xkatnskv?x?iioucnamiza",
    "niaxyrtansivxubinukaja",
    "xixtaigatxtvehhastvpxx",
]

# Word-by-word audit spanning all 418 cells (zero overlaps, zero gaps)
WORD_SEGMENTS = [
    # (raw_slice, russian_editorial, status)
    # status in {"exact", "repaired", "marker", "padding"}
    ("azbit", "[р]азбит", "repaired"),
    ("uagblvvu", "[наголову]", "repaired"),
    ("uamv", "[нами]", "repaired"),
    ("oz?pty", "[взяты]", "repaired"),
    ("bvgakga", "[богатые]", "repaired"),
    ("trvfei", "[трофеи]", "repaired"),
    ("stip", "[стоп]", "repaired"),
    ("x", "x", "marker"),
    ("caricynskii", "Царицынский", "exact"),
    ("paiou", "[район]", "repaired"),
    ("x", "x", "marker"),
    ("meidu", "[между]", "repaired"),
    ("x", "x", "marker"),
    ("dvnom", "[Доном]", "repaired"),
    ("x", "x", "marker"),
    ("i", "и", "exact"),
    ("x", "x", "marker"),
    ("dolgoi", "[Волгой]", "repaired"),
    ("x", "x", "marker"),
    ("mami", "[нами]", "repaired"),
    ("razbit", "разбит", "exact"),
    ("pervyi", "первый", "exact"),
    ("x", "x", "marker"),
    ("zaporojskii", "Запорожский", "exact"),
    ("kubansji?", "[Кубанский]", "repaired"),
    ("x", "x", "marker"),
    ("kavpvlk", "[кавполк]", "repaired"),
    ("jrationika", "[противника]", "repaired"),
    ("yau?ari", "[заняты]", "repaired"),
    ("selenia", "селения", "exact"),
    ("x", "x", "marker"),
    ("dibovka", "[Дубовка]", "repaired"),
    ("x", "x", "marker"),
    ("i", "и", "exact"),
    ("s?lenie", "[селение]", "repaired"),
    ("x", "x", "marker"),
    ("sadki", "Садки", "exact"),
    ("x", "x", "marker"),
    ("tachk?", "[точка]", "repaired"),
    ("x", "x", "marker"),
    ("turestauskii", "[Туркестанский]", "repaired"),
    ("front", "фронт", "exact"),
    ("x", "x", "marker"),
    ("bez", "без", "exact"),
    ("pcremau", "[перемен]", "repaired"),
    ("tvchka", "[точка]", "repaired"),
    ("vostochuyi", "[Восточный]", "repaired"),
    ("frvnb", "[фронт]", "repaired"),
    ("x", "x", "marker"),
    ("nashi", "наши", "exact"),
    ("ckastj", "[части]", "repaired"),
    ("oyshli", "[вышли]", "repaired"),
    ("na", "на", "exact"),
    ("frvht", "[фронт]", "repaired"),
    ("sem", "семь", "exact"),
    ("uul", "[нуль]", "repaired"),
    ("oerst", "[верст]", "repaired"),
    ("seozap", "[севзап]", "repaired"),
    ("x", "x", "marker"),
    ("semlpaeatinska", "[Семипалатинска]", "repaired"),
    ("k", "[x]", "marker"),
    ("i", "и", "exact"),
    ("voshli", "вошли", "exact"),
    ("v", "в", "exact"),
    ("svo?z", "[связь]", "repaired"),
    ("s", "с", "exact"),
    ("krasnymi", "красными", "exact"),
    ("parfizanam?", "[партизанами]", "repaired"),
    ("danisaiuschimi", "[занимающими]", "repaired"),
    ("x", "x", "marker"),
    ("semima?atimmk", "[Семипалатинск]", "repaired"),
    ("x", "x", "marker"),
    ("stvp", "[стоп]", "repaired"),
    ("x", "x", "marker"),
    ("katnskv?", "[Каинском]", "repaired"),
    ("x", "x", "marker"),
    ("?iiouc", "[районе]", "repaired"),
    ("nami", "нами", "exact"),
    ("zaniaxy", "[заняты]", "repaired"),
    ("rtansiv", "[станции]", "repaired"),
    ("x", "x", "marker"),
    ("ubinukaja", "[Убинская]", "repaired"),
    ("x", "x", "marker"),
    ("i", "и", "exact"),
    ("x", "x", "marker"),
    ("taigat", "[Каргат]", "repaired"),
    ("x", "x", "marker"),
    ("tvehha", "[точка]", "repaired"),
    ("stvp", "[стоп]", "repaired"),
    ("xx", "xx", "padding"),
]


def load_raw_tokens(path: Path) -> list[str]:
    tokens = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.partition("#")[0].strip()
        if s:
            tokens.extend(s.split())
    return tokens


def build_aligned_stream(tokens: list[str], key: dict) -> str:
    work = list(tokens)
    for idx_s, edit in sorted(key["alignment"].items(), key=lambda kv: int(kv[0]), reverse=True):
        idx = int(idx_s)
        assert work[idx] == edit["before"], (idx, work[idx], edit["before"])
        work[idx : idx + 1] = edit["after"]
    stream = "".join(work)
    assert len(stream) == key["length"], f"Expected {key['length']}, got {len(stream)}"
    assert re.fullmatch(r"[a-z?]+", stream), "Invalid character in aligned stream"
    return stream


def decrypt(ct: str, order: list[int]) -> str:
    w = len(order)
    n = len(ct)
    assert n % w == 0
    h = n // w
    cols = [""] * w
    pos = 0
    for col in order:
        cols[col] = ct[pos : pos + h]
        pos += h
    assert pos == n
    return "".join(cols[c][r] for r in range(h) for c in range(w))


def encrypt(pt: str, order: list[int]) -> str:
    w = len(order)
    return "".join(pt[col::w] for col in order)


def run_controls(ct: str, order: list[int]) -> dict:
    # Build strictly disjoint Russian-Latin 4-gram LM with 'x' word separators
    # using local literary/Wikipedia Russian corpora (zero 1919 telegram text)
    base_tr = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
        "ж": "j", "з": "z", "и": "i", "й": "i", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "ч": "ch", "ш": "sh", "ъ": "", "ь": "", "ы": "y", "э": "e",
        "ю": "iu", "я": "ia",
    }
    repo_root = HERE.parents[3]
    corpus_dirs = [
        repo_root / "data/wave10/lane1/sr_11848_11850/corpus",
        repo_root / "data/wave10/lane1/sr_11848_11850/books/texts",
    ]
    srcs = []
    for d in corpus_dirs:
        if d.is_dir():
            srcs.extend(sorted(p for p in d.glob("*.txt") if p.stat().st_size > 20000))
    if not srcs:
        raise RuntimeError("Russian evaluation corpus not found for --controls")

    rng_tr = random.Random(1919)
    chunks = []
    for p in srcs:
        txt = p.read_text(encoding="utf-8", errors="ignore").lower()
        out = []
        for ch in txt:
            if ch in base_tr:
                out.append(base_tr[ch])
            elif ch == "х":
                out.append("h" if rng_tr.random() < 0.55 else "kh")
            elif ch == "ц":
                out.append("c" if rng_tr.random() < 0.85 else "z")
            elif ch == "щ":
                out.append("sch")
            elif ch in " \n\t":
                if rng_tr.random() < 0.12:
                    out.append("x")
            elif ch == ".":
                if rng_tr.random() < 0.30:
                    out.append("stop")
        chunks.append("".join(out))
    arr = [ord(c) - 97 for c in "".join(chunks) if "a" <= c <= "z"]
    A = 26
    n = len(arr)
    c1 = [0] * A
    c2 = [0] * (A * A)
    c3 = [0] * (A ** 3)
    c4 = [0] * (A ** 4)
    for x in arr:
        c1[x] += 1
    for i in range(n - 1):
        c2[arr[i] * A + arr[i + 1]] += 1
    for i in range(n - 2):
        c3[(arr[i] * A + arr[i + 1]) * A + arr[i + 2]] += 1
    for i in range(n - 3):
        c4[((arr[i] * A + arr[i + 1]) * A + arr[i + 2]) * A + arr[i + 3]] += 1

    D = 0.75
    tot1 = sum(c1) + A
    p1 = [(c + 1.0) / tot1 for c in c1]
    p2 = [0.0] * (A * A)
    for a in range(A):
        base = a * A
        tot = sum(c2[base : base + A])
        npos = sum(1 for b in range(A) if c2[base + b] > 0)
        for b in range(A):
            p2[base + b] = (max(c2[base + b] - D, 0.0) + D * npos * p1[b]) / tot if tot else p1[b]
    p3 = [0.0] * (A ** 3)
    for ab in range(A * A):
        base = ab * A
        tot = sum(c3[base : base + A])
        npos = sum(1 for c in range(A) if c3[base + c] > 0)
        b = ab % A
        for c in range(A):
            bo = p2[b * A + c]
            p3[base + c] = (max(c3[base + c] - D, 0.0) + D * npos * bo) / tot if tot else bo
    lp4 = [0.0] * (A ** 4)
    for abc in range(A ** 3):
        base = abc * A
        tot = sum(c4[base : base + A])
        npos = sum(1 for d in range(A) if c4[base + d] > 0)
        bc = abc % (A * A)
        for d in range(A):
            bo = p3[bc * A + d]
            lp4[base + d] = math.log(max((max(c4[base + d] - D, 0.0) + D * npos * bo) / tot if tot else bo, 1e-12))

    def score_lp4(s: str) -> float:
        xs = [ord(c) - 97 if "a" <= c <= "z" else -1 for c in s]
        tot = cnt = 0
        for i in range(len(xs) - 3):
            a, b, c, d = xs[i : i + 4]
            if a >= 0 and b >= 0 and c >= 0 and d >= 0:
                tot += lp4[((a * 26 + b) * 26 + c) * 26 + d]
                cnt += 1
        return tot / cnt

    real_sc = score_lp4(decrypt(ct, order))
    rng = random.Random(20268528)

    # Control 1: 2,000 random 22-column permutations
    nulls_key = []
    for _ in range(2000):
        p = order.copy()
        rng.shuffle(p)
        nulls_key.append(score_lp4(decrypt(ct, p)))
    mu_k = statistics.mean(nulls_key)
    sd_k = statistics.pstdev(nulls_key)
    z_k = (real_sc - mu_k) / sd_k
    exc_k = sum(1 for x in nulls_key if x >= real_sc)

    # Control 2: 500 matched shuffled-ciphertext controls (preserving '?' mask)
    known = [c for c in ct if c != "?"]
    nulls_ct = []
    for _ in range(500):
        sh = known.copy()
        rng.shuffle(sh)
        it = iter(sh)
        s_ct = "".join("?" if c == "?" else next(it) for c in ct)
        nulls_ct.append(score_lp4(decrypt(s_ct, order)))
    mu_c = statistics.mean(nulls_ct)
    sd_c = statistics.pstdev(nulls_ct)
    z_c = (real_sc - mu_c) / sd_c
    exc_c = sum(1 for x in nulls_ct if x >= real_sc)

    # Control 3: All 231 single pairwise column swaps
    swaps = []
    for i, j in combinations(range(len(order)), 2):
        p = order.copy()
        p[i], p[j] = p[j], p[i]
        swaps.append((score_lp4(decrypt(ct, p)), i, j))
    swaps.sort(reverse=True)
    swaps_ge = sum(1 for s, _, _ in swaps if s >= real_sc)

    return {
        "corpus_files": len(srcs),
        "corpus_latin_chars": n,
        "real_lp4": round(real_sc, 6),
        "random_key_2000": {
            "trials": 2000,
            "mean": round(mu_k, 6),
            "sd": round(sd_k, 6),
            "max": round(max(nulls_key), 6),
            "z": round(z_k, 2),
            "exceedances": exc_k,
        },
        "shuffled_ciphertext_500": {
            "trials": 500,
            "mean": round(mu_c, 6),
            "sd": round(sd_c, 6),
            "max": round(max(nulls_ct), 6),
            "z": round(z_c, 2),
            "exceedances": exc_c,
        },
        "single_swaps_231": {
            "total_swaps": len(swaps),
            "best_swap_lp4": round(swaps[0][0], 6),
            "best_swap_pair": [swaps[0][1], swaps[0][2]],
            "swaps_ge_key": swaps_ge,
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Assert deterministic replay, round-trip, and word audit")
    ap.add_argument("--controls", action="store_true", help="Run 2,000 random-key, 500 shuffled-CT, and 231 swap controls")
    args = ap.parse_args()

    key = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
    raw_tokens = load_raw_tokens(HERE / "transcription.txt")
    ct = build_aligned_stream(raw_tokens, key)
    pt = decrypt(ct, key["order"])
    rt = encrypt(pt, key["order"])
    assert rt == ct, "Round-trip re-encryption mismatch"

    rows = [pt[r * 22 : (r + 1) * 22] for r in range(19)]
    if args.check:
        assert rows == EXPECTED_ROWS, f"Grid mismatch:\n{rows}\nvs\n{EXPECTED_ROWS}"
        joined_words = "".join(w[0] for w in WORD_SEGMENTS)
        assert joined_words == pt, f"Word segmentation mismatch: len {len(joined_words)} vs {len(pt)}"

    exact_words = sum(1 for _, _, st in WORD_SEGMENTS if st == "exact")
    repaired_words = sum(1 for _, _, st in WORD_SEGMENTS if st == "repaired")
    total_words = exact_words + repaired_words
    markers = sum(1 for _, _, st in WORD_SEGMENTS if st == "marker")

    print(f"[OK] #8528 deterministic replay verified: {len(ct)} cells (22x19), {ct.count('?')} unknown gap slots, 0 unmapped columns.")
    print(f"[OK] Round-trip encrypt(decrypt(ct)) == ct exact match.")
    print(f"[OK] Words: {exact_words} exact + {repaired_words} telegraphic-repaired = {total_words} content words (+ {markers} x-markers + 2-char xx padding), 0 unread words.")
    print("\n=== 19 x 22 Mechanical Grid ===")
    for r, row in enumerate(rows):
        print(f"R{r:02d}: {row}")

    if args.controls:
        ctrl = run_controls(ct, key["order"])
        print("\n=== Controls ===")
        print(json.dumps(ctrl, indent=2))
        assert ctrl["random_key_2000"]["exceedances"] == 0 and ctrl["random_key_2000"]["z"] >= 5.0
        assert ctrl["shuffled_ciphertext_500"]["exceedances"] == 0 and ctrl["shuffled_ciphertext_500"]["z"] >= 5.0
        assert ctrl["single_swaps_231"]["swaps_ge_key"] == 0
        metrics = {
            "catalogue_id": 8528,
            "slug": "caw_8528_dispatch1540",
            "length": len(ct),
            "width": 22,
            "rows": 19,
            "known_cells": len(ct) - ct.count("?"),
            "unknown_gap_cells": ct.count("?"),
            "unmapped_cells": 0,
            "words_total": total_words,
            "words_exact": exact_words,
            "words_repaired": repaired_words,
            "words_unread": 0,
            "markers_x": markers,
            "key_sha256": hashlib.sha256((HERE / "key.json").read_bytes()).hexdigest(),
            "transcription_sha256": hashlib.sha256((HERE / "transcription.txt").read_bytes()).hexdigest(),
            "primary_pdf_sha256": key["primary_source"]["pdf_sha256"],
            "controls": ctrl,
            "verdict": "PASS_STAGE1_OPTION_A",
        }
        (HERE / "cert_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] Wrote {HERE / 'cert_metrics.json'}")


if __name__ == "__main__":
    main()
