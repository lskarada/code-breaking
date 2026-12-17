#!/usr/bin/env python3
"""Canonical 29-rune Gematria Primus engine, LP parser, and solved-page calibration."""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

RUNES: str = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
assert len(RUNES) == 29

LATIN: Tuple[str, ...] = (
    "F", "U", "TH", "O", "R", "C", "G", "W", "H", "N",
    "I", "J", "EO", "P", "X", "S", "T", "B", "E", "M",
    "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA",
)
assert len(LATIN) == 29

PRIMES: Tuple[int, ...] = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
    31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97, 101, 103, 107, 109,
)
assert len(PRIMES) == 29

RUNE_TO_IDX: Dict[str, int] = {r: i for i, r in enumerate(RUNES)}
IDX_TO_RUNE: Tuple[str, ...] = tuple(RUNES)
PRIME_TO_IDX: Dict[int, int] = {p: i for i, p in enumerate(PRIMES)}

LATIN_TO_IDX: Dict[str, int] = {
    "F": 0, "U": 1, "V": 1, "TH": 2, "O": 3, "R": 4, "C": 5, "K": 5, "Q": 5,
    "G": 6, "W": 7, "H": 8, "N": 9, "I": 10, "J": 11, "EO": 12, "P": 13,
    "X": 14, "S": 15, "Z": 15, "T": 16, "B": 17, "E": 18, "M": 19, "L": 20,
    "NG": 21, "ING": 21, "OE": 22, "D": 23, "A": 24, "AE": 25, "Y": 26,
    "IA": 27, "IO": 27, "EA": 28,
}

# Section mapping for all 73 content pages in rtkd/iddqd master transcription.
# Master page index P00..P72; LP2 page index = P - 15 for P >= 15.
SECTION_DEFS: List[Tuple[str, str, int, int, bool]] = [
    # (section_id, display_name, start_page, end_page_inclusive, is_solved)
    ("LP1_S0_WARNING",       "A Warning",               0,  0, True),
    ("LP1_S1_WELCOME",       "Welcome",                 1,  2, True),
    ("LP1_S2_WISDOM",        "Some Wisdom",             3,  3, True),
    ("LP1_S3_KOAN1",         "Koan 1",                  4,  7, True),
    ("LP1_S4_LOSS_DIVINITY", "The Loss of Divinity",    8, 11, True),
    ("LP1_S5_KOAN2",         "Koan 2",                 12, 13, True),
    ("LP1_S6_INSTRUCTION",   "An Instruction",         14, 14, True),
    ("LP2_S01_CROSSES",      "Crosses (LP2 00-02)",    15, 17, False),
    ("LP2_S02_SPIRALS",      "Spirals (LP2 03-07)",    18, 22, False),
    ("LP2_S03_BRANCHES",     "Branches (LP2 08-14)",   23, 29, False),
    ("LP2_S04_MOBIUS_SQ",    "Mobius Sq (LP2 15)",     30, 30, False),
    ("LP2_S05_MOBIUS",       "Mobius (LP2 16-22)",     31, 37, False),
    ("LP2_S06_MAYFLY",       "Mayfly (LP2 23-26)",     38, 41, False),
    ("LP2_S07_WING_TREE",    "Wing Tree (LP2 27-33)",  42, 48, False),
    ("LP2_S08_CUNEIFORM",    "Cuneiform (LP2 34-39)",  49, 54, False),
    ("LP2_S09_SPIRAL_BR",    "Spiral Branches (40-48)",55, 63, False),
    ("LP2_S10_RSA_RUNES",    "Base60+Runes (LP2 49-51)",64, 66, False),
    ("LP2_S11_DEAD_TREE",    "Dead Tree (LP2 52-55)",  67, 70, False),
    ("LP2_S12_AN_END",       "An End (LP2 56)",        71, 71, True),
    ("LP2_S13_PARABLE",      "Parable (LP2 57)",       72, 72, True),
]


@dataclass
class LPPage:
    page_idx: int
    lp2_idx: Optional[int]
    section_id: str
    is_solved: bool
    raw: str
    runes: List[int] = field(default_factory=list)
    word_starts: List[bool] = field(default_factory=list)
    clause_starts: List[bool] = field(default_factory=list)
    line_starts: List[bool] = field(default_factory=list)
    para_starts: List[bool] = field(default_factory=list)
    words: List[List[int]] = field(default_factory=list)
    word_has_clause_end: List[bool] = field(default_factory=list)
    non_rune_tokens: List[str] = field(default_factory=list)


def page_to_section(p: int) -> Tuple[str, bool]:
    for sid, _, s, e, solved in SECTION_DEFS:
        if s <= p <= e:
            return sid, solved
    raise ValueError(f"Unknown page index {p}")


def parse_master_transcription(path: str = "data/liber_primus/lp_master_rtkd.txt") -> List[LPPage]:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    hdr_end = text.find("\n\n")
    body = text[hdr_end + 2 :] if hdr_end != -1 else text
    raw_pages = body.split("%")
    pages: List[LPPage] = []
    for p_idx, raw in enumerate(raw_pages):
        stripped = raw.strip()
        if not stripped or stripped == "§":
            continue
        sid, solved = page_to_section(p_idx)
        lp2_idx = (p_idx - 15) if p_idx >= 15 else None
        runes: List[int] = []
        w_starts: List[bool] = []
        c_starts: List[bool] = []
        l_starts: List[bool] = []
        p_starts: List[bool] = []
        words: List[List[int]] = []
        w_clause_end: List[bool] = []
        non_rune_tokens: List[str] = []

        cur_word: List[int] = []
        cur_nonr: List[str] = []
        next_w = True
        next_c = True
        next_l = True
        next_p = True

        for ch in raw:
            if ch in RUNE_TO_IDX:
                if cur_nonr:
                    tok = "".join(cur_nonr).strip()
                    if tok:
                        non_rune_tokens.append(tok)
                    cur_nonr = []
                idx = RUNE_TO_IDX[ch]
                runes.append(idx)
                w_starts.append(next_w)
                c_starts.append(next_c)
                l_starts.append(next_l)
                p_starts.append(next_p)
                cur_word.append(idx)
                next_w = False
                next_c = False
                next_l = False
                next_p = False
            elif ch in "-.&$§":
                if cur_word:
                    words.append(cur_word)
                    w_clause_end.append(ch in ".&$§")
                    cur_word = []
                if cur_nonr:
                    tok = "".join(cur_nonr).strip()
                    if tok:
                        non_rune_tokens.append(tok)
                    cur_nonr = []
                next_w = True
                if ch in ".&$§":
                    next_c = True
                if ch in "&$§":
                    next_p = True
            elif ch == "/":
                next_l = True
            elif ch in "\n\r ":
                pass
            else:
                cur_nonr.append(ch)
                next_w = True
        if cur_word:
            words.append(cur_word)
            w_clause_end.append(False)
        if cur_nonr:
            tok = "".join(cur_nonr).strip()
            if tok:
                non_rune_tokens.append(tok)

        pages.append(
            LPPage(
                page_idx=p_idx,
                lp2_idx=lp2_idx,
                section_id=sid,
                is_solved=solved,
                raw=raw,
                runes=runes,
                word_starts=w_starts,
                clause_starts=c_starts,
                line_starts=l_starts,
                para_starts=p_starts,
                words=words,
                word_has_clause_end=w_clause_end,
                non_rune_tokens=non_rune_tokens,
            )
        )
    return pages


def get_sections(pages: List[LPPage]) -> Dict[str, List[LPPage]]:
    out: Dict[str, List[LPPage]] = {}
    for p in pages:
        out.setdefault(p.section_id, []).append(p)
    return out


def english_to_runes_29(text: str, use_ing: bool = True, use_qu_cw: bool = True) -> List[int]:
    """Encode English prose to 29-rune Gematria Primus indices with -1 word breaks."""
    s = text.upper()
    out: List[int] = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if "A" <= c <= "Z":
            if use_ing and i + 3 <= n and s[i : i + 3] == "ING":
                out.append(21)
                i += 3
                continue
            if i + 2 <= n:
                dig = s[i : i + 2]
                if dig == "TH":
                    out.append(2); i += 2; continue
                if dig == "EO":
                    out.append(12); i += 2; continue
                if dig == "NG":
                    out.append(21); i += 2; continue
                if dig == "OE":
                    out.append(22); i += 2; continue
                if dig == "AE":
                    out.append(25); i += 2; continue
                if dig in ("IA", "IO"):
                    out.append(27); i += 2; continue
                if dig == "EA":
                    out.append(28); i += 2; continue
            if c == "Q":
                if use_qu_cw and i + 1 < n and s[i + 1] == "U":
                    out.append(5); out.append(7); i += 2; continue
                out.append(5); i += 1; continue
            out.append(LATIN_TO_IDX[c])
            i += 1
        else:
            if out and out[-1] != -1:
                out.append(-1)
            i += 1
    return out


def runes_to_latin(indices: Sequence[int], word_starts: Optional[Sequence[bool]] = None) -> str:
    out: List[str] = []
    for i, idx in enumerate(indices):
        if word_starts is not None and i > 0 and word_starts[i]:
            out.append(" ")
        if 0 <= idx < 29:
            out.append(LATIN[idx])
        else:
            out.append("?")
    return "".join(out)


def first_n_primes(n: int) -> List[int]:
    ps: List[int] = []
    x = 2
    while len(ps) < n:
        is_p = True
        for p in ps:
            if p * p > x:
                break
            if x % p == 0:
                is_p = False
                break
        if is_p:
            ps.append(x)
        x += 1
    return ps


def generate_stream_primes_totient(n: int, offset: int = 0) -> List[int]:
    ps = first_n_primes(n + offset)
    return [(p - 1) % 29 for p in ps[offset : offset + n]]


def build_quick_bigram_scorer(corpus_path: str = "models/corpora/gutenberg/en_combined.txt", limit: int = 800_000):
    with open(corpus_path, "r", encoding="utf-8", errors="ignore") as f:
        raw = f.read(limit)
    seq = english_to_runes_29(raw)
    c1 = [0.5] * 29
    c2 = [[0.5] * 29 for _ in range(29)]
    c_start = [0.5] * 29
    prev = -1
    for x in seq:
        if x < 0:
            prev = -1
        else:
            c1[x] += 1.0
            if prev < 0:
                c_start[x] += 1.0
            else:
                c2[prev][x] += 1.0
            prev = x
    tot1 = sum(c1)
    tot_s = sum(c_start)
    lp1 = [math.log(v / tot1) for v in c1]
    lp_start = [math.log(v / tot_s) for v in c_start]
    lp2 = []
    for a in range(29):
        row_s = sum(c2[a])
        lp2.append([math.log(v / row_s) for v in c2[a]])
    return lp1, lp_start, lp2


def dp_decode_pt_interrupt(
    runes: Sequence[int],
    word_starts: Sequence[bool],
    key_fn: Callable[[int], int],
    lp_start: Sequence[float],
    lp2: Sequence[Sequence[float]],
    int_rune: int = 0,
    max_skips: int = 40,
    sub: bool = True,
) -> Tuple[List[int], List[int], float]:
    """Exact Viterbi DP for plaintext-side interrupt-rune skips."""
    n = len(runes)
    neg = -1e18
    dp: Dict[int, Dict[int, Tuple[float, Optional[Tuple[int, int, bool]]]]] = {0: {-1: (0.0, None)}}
    back = []
    for i in range(n):
        ct = runes[i]
        wb = word_starts[i]
        ndp: Dict[int, Dict[int, Tuple[float, Optional[Tuple[int, int, bool]]]]] = {}
        for s, states in dp.items():
            k = key_fn(i - s)
            pt = (ct - k) % 29 if sub else (ct + k) % 29
            best_sc = neg
            best_prev = None
            for prev_pt, (sc, _) in states.items():
                add = lp_start[pt] if (wb or prev_pt < 0) else lp2[prev_pt][pt]
                v = sc + add
                if v > best_sc:
                    best_sc = v
                    best_prev = (s, prev_pt, False)
            cur = ndp.setdefault(s, {})
            if pt not in cur or best_sc > cur[pt][0]:
                cur[pt] = (best_sc, best_prev)

            if ct == int_rune and s + 1 <= max_skips:
                pt2 = int_rune
                best_sc2 = neg
                best_prev2 = None
                for prev_pt, (sc, _) in states.items():
                    add = lp_start[pt2] if (wb or prev_pt < 0) else lp2[prev_pt][pt2]
                    v = sc + add
                    if v > best_sc2:
                        best_sc2 = v
                        best_prev2 = (s, prev_pt, True)
                cur2 = ndp.setdefault(s + 1, {})
                if pt2 not in cur2 or best_sc2 > cur2[pt2][0]:
                    cur2[pt2] = (best_sc2, best_prev2)
        back.append(ndp)
        dp = ndp

    best_sc = neg
    best_s = 0
    best_pt = 0
    for s, states in dp.items():
        for pt, (sc, _) in states.items():
            if sc > best_sc:
                best_sc, best_s, best_pt = sc, s, pt

    pts = [0] * n
    skips: List[int] = []
    s, pt = best_s, best_pt
    for i in range(n - 1, -1, -1):
        pts[i] = pt
        prev = back[i][s][pt][1]
        assert prev is not None
        ps, ppt, was_skip = prev
        if was_skip:
            skips.append(i)
        s, pt = ps, ppt
    skips.reverse()
    return pts, skips, best_sc / max(n, 1)


def blind_crack_affine_rev(
    runes: Sequence[int],
    word_starts: Sequence[bool],
    lp_start: Sequence[float],
    lp2: Sequence[Sequence[float]],
) -> Tuple[float, bool, int, int, List[int]]:
    """Blindly search reverse x affine (a*c + b mod 29) for a in 1..28, b in 0..28."""
    best = (-1e18, False, 1, 0, [])
    for rev in (False, True):
        seq = list(reversed(runes)) if rev else list(runes)
        # Recompute word starts if reversed
        if rev:
            # Words reversed in order, preserve word lengths in reverse
            ws = [False] * len(seq)
            ws[0] = True
            for i in range(1, len(seq)):
                if word_starts[len(seq) - i]:
                    ws[i] = True
        else:
            ws = list(word_starts)
        for a in range(1, 29):
            for b in range(29):
                pts = [(a * c + b) % 29 for c in seq]
                sc = 0.0
                for i, p in enumerate(pts):
                    sc += lp_start[p] if (ws[i] or i == 0) else lp2[pts[i - 1]][p]
                sc /= max(len(pts), 1)
                if sc > best[0]:
                    best = (sc, rev, a, b, pts)
    return best


def blind_crack_vigenere_pt_interrupt(
    runes: Sequence[int],
    word_starts: Sequence[bool],
    lp1: Sequence[float],
    lp_start: Sequence[float],
    lp2: Sequence[Sequence[float]],
    period_range: range = range(2, 20),
    int_rune: int = 0,
    max_skips: int = 35,
) -> Tuple[float, int, List[int], List[int], List[int]]:
    """Blindly crack periodic Vigenère + plaintext-side interrupt rune via EM/coordinate ascent."""
    n = len(runes)
    best_overall = (-1e18, 1, [], [], [])

    # Step 1: screen periods using prefix IoC + unigram shift fit on prefix before first several interrupts,
    # plus full EM alternating Viterbi alignment and key column re-estimation!
    for period in period_range:
        # Initialize key using first min(n, max(45, 5*period)) runes (likely 0-1 interrupts!)
        prefix_n = min(n, max(48, 5 * period))
        key = [0] * period
        for col in range(period):
            best_k = 0
            best_s = -1e18
            for k in range(29):
                s = sum(lp1[(runes[i] - k) % 29] for i in range(col, prefix_n, period))
                if s > best_s:
                    best_s = s
                    best_k = k
            key[col] = best_k

        # Coordinate ascent + Viterbi alignment (up to 6 EM iterations)
        prev_key = None
        for _it in range(8):
            pts, skips, sc = dp_decode_pt_interrupt(
                runes, word_starts, lambda idx, k=key, p=period: k[idx % p],
                lp_start, lp2, int_rune=int_rune, max_skips=max_skips, sub=True
            )
            skip_set = set(skips)
            # Re-estimate each key slot by greedy bigram+unigram improvement holding skips fixed
            new_key = list(key)
            # Build key index array
            k_pos = [-1] * n
            ki = 0
            for i in range(n):
                if i not in skip_set:
                    k_pos[i] = ki % period
                    ki += 1
            for col in range(period):
                idxs = [i for i in range(n) if k_pos[i] == col]
                if not idxs:
                    continue
                best_k = new_key[col]
                best_s = -1e18
                for k in range(29):
                    s = 0.0
                    for i in idxs:
                        p = (runes[i] - k) % 29
                        if word_starts[i] or i == 0:
                            s += lp_start[p]
                        else:
                            prev_p = (runes[i - 1] - new_key[k_pos[i - 1]]) % 29 if k_pos[i - 1] >= 0 else int_rune
                            s += lp2[prev_p][p]
                        if i + 1 < n and not word_starts[i + 1]:
                            nxt_p = (runes[i + 1] - new_key[k_pos[i + 1]]) % 29 if k_pos[i + 1] >= 0 else int_rune
                            s += lp2[p][nxt_p]
                    if s > best_s:
                        best_s = s
                        best_k = k
                new_key[col] = best_k
            key = new_key
            if key == prev_key:
                break
            prev_key = list(key)

        pts, skips, sc = dp_decode_pt_interrupt(
            runes, word_starts, lambda idx, k=key, p=period: k[idx % p],
            lp_start, lp2, int_rune=int_rune, max_skips=max_skips, sub=True
        )
        if sc > best_overall[0]:
            best_overall = (sc, period, key, pts, skips)

    return best_overall


def run_phase0_calibration() -> Dict[str, object]:
    pages = parse_master_transcription()
    assert len(pages) == 73, f"Expected 73 content pages, got {len(pages)}"
    total_runes = sum(len(p.runes) for p in pages)
    assert total_runes == 15933, f"Expected 15933 runes, got {total_runes}"

    # Verify magic square prime sums on P03
    p3_lines = [l.strip() for l in pages[3].raw.split("\n") if "-" in l and any(c.isdigit() for c in l)]
    for l in p3_lines:
        row_sum = 0
        for tok in l.rstrip("/").split("-"):
            if tok.isdigit():
                row_sum += int(tok)
            else:
                row_sum += sum(PRIMES[RUNE_TO_IDX[c]] for c in tok if c in RUNE_TO_IDX)
        assert row_sum == 1033, f"Magic square row sum mismatch: {row_sum}"

    lp1, lp_start, lp2 = build_quick_bigram_scorer()
    results: Dict[str, object] = {}

    # 1. Blind crack P00 (A Warning -> Atbash: a=28, b=28, rev=False)
    sc, rev, a, b, pts = blind_crack_affine_rev(pages[0].runes, pages[0].word_starts, lp_start, lp2)
    txt0 = runes_to_latin(pts, pages[0].word_starts)
    assert (rev, a, b) == (False, 28, 28), f"P00 blind fail: {(rev, a, b)}"
    assert txt0.startswith("A WARNNG BELIEUE NOTHNG FROM THIS BOOC"), txt0[:80]
    results["P00_warning"] = {"rev": rev, "a": a, "b": b, "score": round(sc, 4), "preview": txt0[:90]}

    # 2. Blind crack P04-P07 (Koan 1 -> Atbash + 3: a=28, b=2, rev=False)
    r47 = [x for p in pages[4:8] for x in p.runes]
    ws47 = [x for p in pages[4:8] for x in p.word_starts]
    sc, rev, a, b, pts47 = blind_crack_affine_rev(r47, ws47, lp_start, lp2)
    txt47 = runes_to_latin(pts47, ws47)
    assert (rev, a, b) == (False, 28, 2), f"P04-07 blind fail: {(rev, a, b)}"
    assert txt47.startswith("A COAN A MAN DECIDED TO GO AND STUDY WITH A MASTER"), txt47[:80]
    results["P04_07_koan1"] = {"rev": rev, "a": a, "b": b, "score": round(sc, 4), "preview": txt47[:90]}

    # 3. Also test synthetic reversed Atbash to verify reverse detection works
    rev_runes = list(reversed(pages[0].runes))
    rev_ws = [False] * len(rev_runes)
    rev_ws[0] = True
    for i in range(1, len(rev_runes)):
        if pages[0].word_starts[len(rev_runes) - i]:
            rev_ws[i] = True
    sc_r, rev_r, a_r, b_r, pts_r = blind_crack_affine_rev(rev_runes, rev_ws, lp_start, lp2)
    assert (rev_r, a_r, b_r) == (True, 28, 28), f"Synthetic reversed Atbash failed: {(rev_r, a_r, b_r)}"
    results["synthetic_reversed_atbash"] = {"rev": rev_r, "a": a_r, "b": b_r, "score": round(sc_r, 4)}

    # 4. Blind crack P01-P02 (Welcome -> Vigenere DIVINITY + F-interrupt)
    r12 = [x for p in pages[1:3] for x in p.runes]
    ws12 = [x for p in pages[1:3] for x in p.word_starts]
    sc12, per12, key12, pts12, sk12 = blind_crack_vigenere_pt_interrupt(
        r12, ws12, lp1, lp_start, lp2, period_range=range(2, 16), int_rune=0, max_skips=25
    )
    key12_str = "".join(LATIN[k] for k in key12)
    txt12 = runes_to_latin(pts12, ws12)
    assert key12_str == "DIUINITY", f"P01-02 blind key fail: {key12_str} (per={per12})"
    assert txt12.startswith("WELCOME WELCOME PILGRIM TO THE GREAT JOURNEY"), txt12[:80]
    results["P01_02_welcome"] = {
        "period": per12, "key": key12_str, "skips": len(sk12),
        "score": round(sc12, 4), "preview": txt12[:90]
    }

    # 5. Blind crack P12-P13 (Koan 2 -> Vigenere FIRFUMFERENFE + F-interrupt)
    r1213 = [x for p in pages[12:14] for x in p.runes]
    ws1213 = [x for p in pages[12:14] for x in p.word_starts]
    sc_k2, per_k2, key_k2, pts_k2, sk_k2 = blind_crack_vigenere_pt_interrupt(
        r1213, ws1213, lp1, lp_start, lp2, period_range=range(2, 18), int_rune=0, max_skips=15
    )
    key_k2_str = "".join(LATIN[k] for k in key_k2)
    txt_k2 = runes_to_latin(pts_k2, ws1213)
    assert key_k2_str == "FIRFUMFERENFE", f"P12-13 blind key fail: {key_k2_str} (per={per_k2})"
    assert txt_k2.startswith("A COAN DURNG A LESSON THE MASTER EXPLAINED THE I"), txt_k2[:80]
    results["P12_13_koan2"] = {
        "period": per_k2, "key": key_k2_str, "skips": len(sk_k2),
        "score": round(sc_k2, 4), "preview": txt_k2[:90]
    }

    # 6. Blind crack P71 (LP2 Page 56 An End -> Euler totient phi(p)=p-1 + F-interrupt)
    # Blindly sweep math streams (primes, totient, primes+1, fibonacci, lucas) x offsets 0..5 x add/sub x int_rune 0..28
    ps = first_n_primes(250)
    fib = [1, 1]
    while len(fib) < 250:
        fib.append((fib[-1] + fib[-2]) % 29)
    luc = [2, 1]
    while len(luc) < 250:
        luc.append((luc[-1] + luc[-2]) % 29)
    streams = {
        "primes": [p % 29 for p in ps],
        "totient": [(p - 1) % 29 for p in ps],
        "primes_p1": [(p + 1) % 29 for p in ps],
        "fib": fib,
        "lucas": luc,
    }
    best71 = (-1e18, "", 0, True, -1, [], [])
    for sname, st in streams.items():
        for off in range(4):
            for sub in (True, False):
                for ir in (0, -1):  # F-interrupt vs none
                    pts71, sk71, sc71 = dp_decode_pt_interrupt(
                        pages[71].runes, pages[71].word_starts,
                        lambda idx, arr=st, o=off: arr[idx + o],
                        lp_start, lp2, int_rune=ir, max_skips=6 if ir >= 0 else 0, sub=sub
                    )
                    if sc71 > best71[0]:
                        best71 = (sc71, sname, off, sub, ir, pts71, sk71)
    txt71 = runes_to_latin(best71[5], pages[71].word_starts)
    assert best71[1] == "totient" and best71[2] == 0 and best71[3] is True and best71[4] == 0, best71[:5]
    assert txt71 == "AN END WITHIN THE DEEP WEB THERE EXISTS A PAGE THAT HASHES TO IT IS THE DUTY OF EUERY PILGRIM TO SEEC OUT THIS PAGE", txt71
    results["P71_an_end"] = {
        "stream": best71[1], "offset": best71[2], "sub": best71[3],
        "int_rune": best71[4], "skips": best71[6], "score": round(best71[0], 4), "text": txt71
    }

    # Export canonical solved plaintext corpus for Stream 1 running-key tests
    solved_texts = {
        "P00_warning": txt0,
        "P01_02_welcome": txt12,
        "P03_wisdom": runes_to_latin(pages[3].runes, pages[3].word_starts),
        "P04_07_koan1": txt47,
        "P08_11_loss_divinity": runes_to_latin([x for p in pages[8:12] for x in p.runes], [x for p in pages[8:12] for x in p.word_starts]),
        "P12_13_koan2": txt_k2,
        "P14_instruction": runes_to_latin(pages[14].runes, pages[14].word_starts),
        "P71_an_end": txt71,
        "P72_parable": runes_to_latin(pages[72].runes, pages[72].word_starts),
    }
    with open("data/liber_primus/solved_plaintext.json", "w", encoding="utf-8") as f:
        json.dump(solved_texts, f, indent=2)
    with open("data/liber_primus/solved_plaintext.txt", "w", encoding="utf-8") as f:
        f.write("\n\n".join(solved_texts.values()) + "\n")

    return results


if __name__ == "__main__":
    res = run_phase0_calibration()
    print(json.dumps(res, indent=2))
    print("\nALL PHASE 0 BLIND CALIBRATION GATES PASSED 100%!")
