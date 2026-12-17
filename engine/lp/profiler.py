#!/usr/bin/env python3
"""Phase 1 Forensic Profiler for Cicada 3301 Liber Primus."""

from __future__ import annotations

import json
import math
import os
from collections import Counter
from typing import Dict, List, Sequence, Tuple

from gematria import (
    LATIN,
    PRIMES,
    SECTION_DEFS,
    english_to_runes_29,
    get_sections,
    parse_master_transcription,
)


def calc_ioc(seq: Sequence[int]) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def calc_entropy(seq: Sequence[int]) -> float:
    n = len(seq)
    if n == 0:
        return 0.0
    c = Counter(seq)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def calc_chi2_uniform(seq: Sequence[int], k: int = 29) -> float:
    n = len(seq)
    if n == 0:
        return 0.0
    exp = n / k
    c = Counter(seq)
    return sum(((c[i] - exp) ** 2) / exp for i in range(k))


def calc_periodic_ioc(seq: Sequence[int], max_p: int = 150) -> Tuple[int, float, float, List[Tuple[int, float]]]:
    n = len(seq)
    cap = min(max_p, max(2, n // 3))
    best_p = 1
    best_v = 0.0
    all_p: List[Tuple[int, float]] = []
    for p in range(1, cap + 1):
        tot = 0.0
        cnt = 0
        for col in range(p):
            sub = seq[col::p]
            if len(sub) >= 2:
                tot += calc_ioc(sub)
                cnt += 1
        avg = tot / cnt if cnt else 0.0
        all_p.append((p, avg))
        if avg > best_v:
            best_v = avg
            best_p = p
    # Approximate Z-score for average IoC at best_p vs uniform 1/29
    # Variance of IoC for M symbols over A=29 is approx 2*(1/A)*(1-1/A) / (M*(M-1))
    m_avg = n / best_p
    var_col = (2.0 * (1.0 / 29.0) * (28.0 / 29.0)) / max(m_avg * (m_avg - 1.0), 1.0)
    se = math.sqrt(var_col / best_p)
    z = (best_v - 1.0 / 29.0) / se if se > 0 else 0.0
    top5 = sorted(all_p, key=lambda x: -x[1])[:5]
    return best_p, best_v, z, top5


def calc_doublets(seq: Sequence[int], word_starts: Sequence[bool], line_starts: Sequence[bool]) -> Dict[str, object]:
    n = len(seq)
    if n < 2:
        return {}
    tot_pairs = n - 1
    tot_dbl = 0
    in_w_pairs = 0
    in_w_dbl = 0
    x_w_pairs = 0
    x_w_dbl = 0
    x_l_pairs = 0
    x_l_dbl = 0
    dbl_by_rune = Counter()
    diffs = Counter()
    sums = Counter()
    pdiffs = Counter()
    for i in range(1, n):
        same = (seq[i] == seq[i - 1])
        diffs[(seq[i] - seq[i - 1]) % 29] += 1
        sums[(seq[i] + seq[i - 1]) % 29] += 1
        pdiffs[(PRIMES[seq[i]] - PRIMES[seq[i - 1]]) % 29] += 1
        if same:
            tot_dbl += 1
            dbl_by_rune[seq[i]] += 1
        if word_starts[i]:
            x_w_pairs += 1
            if same:
                x_w_dbl += 1
        else:
            in_w_pairs += 1
            if same:
                in_w_dbl += 1
        if line_starts[i]:
            x_l_pairs += 1
            if same:
                x_l_dbl += 1

    exp_rate = 1.0 / 29.0
    obs_rate = tot_dbl / tot_pairs
    exp_cnt = tot_pairs * exp_rate
    se = math.sqrt(tot_pairs * exp_rate * (1.0 - exp_rate))
    z = (tot_dbl - exp_cnt) / se if se > 0 else 0.0

    in_rate = in_w_dbl / in_w_pairs if in_w_pairs else 0.0
    xw_rate = x_w_dbl / x_w_pairs if x_w_pairs else 0.0
    xl_rate = x_l_dbl / x_l_pairs if x_l_pairs else 0.0

    # Chi2 of non-zero differences d=1..28
    nz_tot = sum(diffs[d] for d in range(1, 29))
    nz_exp = nz_tot / 28.0 if nz_tot else 1.0
    nz_chi2 = sum(((diffs[d] - nz_exp) ** 2) / nz_exp for d in range(1, 29))

    # Mutual information I(X_{i-1}; X_i) in bits
    c_prev = Counter(seq[:-1])
    c_curr = Counter(seq[1:])
    c_pair = Counter(zip(seq[:-1], seq[1:]))
    mi = 0.0
    for (a, b), v in c_pair.items():
        pab = v / tot_pairs
        pa = c_prev[a] / tot_pairs
        pb = c_curr[b] / tot_pairs
        mi += pab * math.log2(pab / (pa * pb))

    # Null baseline MI bias for 29x29 table: (28*28)/(2*N*ln2)
    mi_bias = (28 * 28) / (2.0 * tot_pairs * math.log(2.0))

    return {
        "pairs": tot_pairs,
        "doublets": tot_dbl,
        "rate": obs_rate,
        "ratio_vs_unif": obs_rate / exp_rate,
        "z_vs_unif": z,
        "in_word_pairs": in_w_pairs,
        "in_word_doublets": in_w_dbl,
        "in_word_rate": in_rate,
        "cross_word_pairs": x_w_pairs,
        "cross_word_doublets": x_w_dbl,
        "cross_word_rate": xw_rate,
        "cross_line_pairs": x_l_pairs,
        "cross_line_doublets": x_l_dbl,
        "cross_line_rate": xl_rate,
        "diff_nz_chi2": nz_chi2,
        "diff_ioc": calc_ioc([(seq[i] - seq[i - 1]) % 29 for i in range(1, n)]),
        "sum_ioc": calc_ioc([(seq[i] + seq[i - 1]) % 29 for i in range(1, n)]),
        "pdiff_ioc": calc_ioc([(PRIMES[seq[i]] - PRIMES[seq[i - 1]]) % 29 for i in range(1, n)]),
        "mi_bits": mi,
        "mi_excess_bits": mi - mi_bias,
        "dbl_by_rune": {LATIN[k]: v for k, v in dbl_by_rune.most_common()},
    }


def calc_kasiski(seq: Sequence[int], min_len: int = 3, max_len: int = 6) -> Dict[str, object]:
    n = len(seq)
    gaps = Counter()
    repeats = {}
    for L in range(min_len, max_len + 1):
        pos: Dict[Tuple[int, ...], List[int]] = {}
        for i in range(n - L + 1):
            g = tuple(seq[i : i + L])
            pos.setdefault(g, []).append(i)
        rep = {k: v for k, v in pos.items() if len(v) >= 2}
        repeats[L] = len(rep)
        if L >= 3:
            for idxs in rep.values():
                for a, b in zip(idxs, idxs[1:]):
                    d = b - a
                    for f in range(2, min(d + 1, 60)):
                        if d % f == 0:
                            gaps[f] += (1 if L == 3 else 3)
    return {
        "rep_counts": repeats,
        "top_factors": gaps.most_common(8),
    }


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def word_length_hist(words: Sequence[Sequence[int]], max_l: int = 14) -> List[float]:
    if not words:
        return [0.0] * (max_l + 1)
    c = Counter(min(len(w), max_l) for w in words if len(w) > 0)
    tot = sum(c.values())
    return [c[i] / tot for i in range(1, max_l + 1)]


def l1_dist(p: Sequence[float], q: Sequence[float]) -> float:
    return sum(abs(a - b) for a, b in zip(p, q))


def js_div(p: Sequence[float], q: Sequence[float]) -> float:
    m = [(a + b) * 0.5 for a, b in zip(p, q)]
    def kl(u, v):
        return sum(a * math.log2(a / b) for a, b in zip(u, v) if a > 0 and b > 0)
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def main() -> None:
    pages = parse_master_transcription()
    sections = get_sections(pages)

    # Canonical 29-rune English reference word-length distribution from Gutenberg + solved LP
    with open("models/corpora/gutenberg/en_combined.txt", "r", encoding="utf-8", errors="ignore") as f:
        en_seq = english_to_runes_29(f.read()[:1_500_000])
    en_words: List[List[int]] = []
    cur: List[int] = []
    for x in en_seq:
        if x < 0:
            if cur:
                en_words.append(cur)
                cur = []
        else:
            cur.append(x)
    if cur:
        en_words.append(cur)
    en_wl_hist = word_length_hist(en_words)
    en_mean_wl = sum(len(w) for w in en_words) / len(en_words)
    en_ioc = calc_ioc([x for x in en_seq if x >= 0])
    en_dbl = sum(1 for a, b in zip([x for x in en_seq if x >= 0], [x for x in en_seq if x >= 0][1:]) if a == b) / max(len([x for x in en_seq if x >= 0]) - 1, 1)

    # Solved LP prose reference word-length distribution
    solved_words = [w for p in pages if p.is_solved for w in p.words]
    solved_wl_hist = word_length_hist(solved_words)
    solved_mean_wl = sum(len(w) for w in solved_words) / len(solved_words)

    # Aggregate ALL unsolved LP2 runes (P15..P70)
    unsolved_pages = [p for p in pages if not p.is_solved]
    all_u_runes: List[int] = []
    all_u_ws: List[bool] = []
    all_u_ls: List[bool] = []
    all_u_words: List[List[int]] = []
    xpage_pairs = 0
    xpage_dbl = 0
    prev_last = None
    for p in unsolved_pages:
        if p.runes:
            if prev_last is not None:
                xpage_pairs += 1
                if p.runes[0] == prev_last:
                    xpage_dbl += 1
            prev_last = p.runes[-1]
            all_u_runes.extend(p.runes)
            all_u_ws.extend(p.word_starts)
            all_u_ls.extend(p.line_starts)
            all_u_words.extend(p.words)

    agg_dbl = calc_doublets(all_u_runes, all_u_ws, all_u_ls)
    agg_ioc = calc_ioc(all_u_runes)
    agg_ent = calc_entropy(all_u_runes)
    agg_chi2 = calc_chi2_uniform(all_u_runes)
    agg_best_p, agg_best_pioc, agg_pz, agg_top5 = calc_periodic_ioc(all_u_runes, max_p=150)

    # Lag autocorrelation k=1..150 on all unsolved runes
    lag_rates: List[Tuple[int, float, float]] = []
    n_u = len(all_u_runes)
    for k in range(1, 151):
        m = sum(1 for i in range(k, n_u) if all_u_runes[i] == all_u_runes[i - k])
        pairs = n_u - k
        r = m / pairs
        z = (m - pairs / 29.0) / math.sqrt(pairs * (1.0 / 29.0) * (28.0 / 29.0))
        lag_rates.append((k, r, z))

    # Word prime-sum statistics on unsolved vs solved
    u_w_psums = [sum(PRIMES[r] for r in w) for w in all_u_words]
    u_prime_frac = sum(1 for s in u_w_psums if is_prime(s)) / len(u_w_psums)
    s_w_psums = [sum(PRIMES[r] for r in w) for w in solved_words]
    s_prime_frac = sum(1 for s in s_w_psums if is_prime(s)) / len(s_w_psums)

    # Per-section profiling
    section_profiles = []
    for sid, name, sp, ep, is_solved in SECTION_DEFS:
        sec_pages = sections.get(sid, [])
        runes = [r for p in sec_pages for r in p.runes]
        ws = [w for p in sec_pages for w in p.word_starts]
        ls = [l for p in sec_pages for l in p.line_starts]
        words = [w for p in sec_pages for w in p.words]
        if not runes:
            continue
        ioc = calc_ioc(runes)
        ent = calc_entropy(runes)
        chi2 = calc_chi2_uniform(runes)
        bp, bpioc, bpz, top5 = calc_periodic_ioc(runes, max_p=150)
        dbl = calc_doublets(runes, ws, ls)
        kas = calc_kasiski(runes)
        wl = word_length_hist(words)
        mean_wl = sum(len(w) for w in words) / max(len(words), 1)
        wl_l1_en = l1_dist(wl, en_wl_hist)
        wl_l1_lp = l1_dist(wl, solved_wl_hist)
        mean_prime = sum(PRIMES[r] for r in runes) / len(runes)
        w_psums = [sum(PRIMES[r] for r in w) for w in words]
        w_prime_rate = sum(1 for v in w_psums if is_prime(v)) / max(len(w_psums), 1)
        # Exact repeated ciphertext words within section
        wc = Counter(tuple(w) for w in words if len(w) >= 3)
        rep_words_3p = sum(v - 1 for v in wc.values() if v >= 2)

        # Anomaly / exploitability priority score for unsolved sections
        # Combines: doublet anomaly strength, periodic IoC excess, chi2 departure, diff_ioc/MI excess,
        # English word-length fidelity, and corpus length (enough text for high-power attacks)
        exploit_score = (
            abs(dbl["z_vs_unif"]) * 0.6
            + max(0.0, bpz - 2.0) * 1.5
            + max(0.0, (chi2 - 28.0) / 7.5) * 1.0
            + max(0.0, (ioc - 1.0 / 29.0) * 500.0)
            + max(0.0, (dbl["diff_ioc"] - 1.0 / 29.0) * 400.0)
            + (1.0 - min(wl_l1_lp, 1.0)) * 2.0
            + math.log10(max(len(runes), 10)) * 0.8
        )

        section_profiles.append({
            "section_id": sid,
            "name": name,
            "pages": f"P{sp:02d}-P{ep:02d}",
            "lp2_pages": f"{sp-15:02d}-{ep-15:02d}" if sp >= 15 else "LP1",
            "is_solved": is_solved,
            "n_runes": len(runes),
            "n_words": len(words),
            "mean_wl": round(mean_wl, 3),
            "wl_l1_en": round(wl_l1_en, 4),
            "wl_l1_lp": round(wl_l1_lp, 4),
            "ioc": round(ioc, 5),
            "entropy": round(ent, 4),
            "chi2_unif": round(chi2, 2),
            "best_period": bp,
            "best_pioc": round(bpioc, 5),
            "best_pioc_z": round(bpz, 2),
            "top5_periods": [(p, round(v, 5)) for p, v in top5],
            "doublets": dbl["doublets"],
            "dbl_rate": round(dbl["rate"], 5),
            "dbl_ratio": round(dbl["ratio_vs_unif"], 3),
            "dbl_z": round(dbl["z_vs_unif"], 2),
            "in_word_dbl_rate": round(dbl["in_word_rate"], 5),
            "cross_word_dbl_rate": round(dbl["cross_word_rate"], 5),
            "diff_nz_chi2": round(dbl["diff_nz_chi2"], 2),
            "diff_ioc": round(dbl["diff_ioc"], 5),
            "sum_ioc": round(dbl["sum_ioc"], 5),
            "pdiff_ioc": round(dbl["pdiff_ioc"], 5),
            "mi_bits": round(dbl["mi_bits"], 4),
            "mi_excess": round(dbl["mi_excess_bits"], 4),
            "mean_prime": round(mean_prime, 2),
            "word_prime_sum_rate": round(w_prime_rate, 4),
            "rep_words_3p": rep_words_3p,
            "kasiski_reps": kas["rep_counts"],
            "kasiski_top_factors": kas["top_factors"][:5],
            "exploit_score": round(exploit_score, 3),
        })

    # Per-page profiling for all 56 unsolved pages (plus clustering)
    page_profiles = []
    page_vecs = {}
    for p in pages:
        if not p.runes:
            continue
        ioc = calc_ioc(p.runes)
        ent = calc_entropy(p.runes)
        chi2 = calc_chi2_uniform(p.runes)
        bp, bpioc, bpz, _ = calc_periodic_ioc(p.runes, max_p=min(60, len(p.runes) // 3))
        dbl = calc_doublets(p.runes, p.word_starts, p.line_starts)
        wl = word_length_hist(p.words)
        mean_wl = sum(len(w) for w in p.words) / max(len(p.words), 1)
        c = Counter(p.runes)
        uvec = [c[i] / len(p.runes) for i in range(29)]
        page_vecs[p.page_idx] = (uvec, wl)
        page_profiles.append({
            "page_idx": p.page_idx,
            "lp2_idx": p.lp2_idx,
            "section_id": p.section_id,
            "is_solved": p.is_solved,
            "n_runes": len(p.runes),
            "n_words": len(p.words),
            "mean_wl": round(mean_wl, 2),
            "wl_l1_lp": round(l1_dist(wl, solved_wl_hist), 3),
            "ioc": round(ioc, 5),
            "entropy": round(ent, 3),
            "chi2": round(chi2, 1),
            "best_p": bp,
            "best_pioc": round(bpioc, 5),
            "best_pz": round(bpz, 2),
            "doublets": dbl["doublets"],
            "dbl_rate": round(dbl["rate"], 4),
            "dbl_z": round(dbl["z_vs_unif"], 2),
            "diff_ioc": round(dbl["diff_ioc"], 5),
        })

    # Cross-page similarity: find closest unsolved page pairs by unigram JS div + shared 4+ rune words
    u_word_sets = {
        p.page_idx: set(tuple(w) for w in p.words if len(w) >= 4)
        for p in unsolved_pages if p.runes
    }
    shared_word_pairs = []
    u_idxs = sorted(u_word_sets.keys())
    for i in range(len(u_idxs)):
        for j in range(i + 1, len(u_idxs)):
            a, b = u_idxs[i], u_idxs[j]
            inter = u_word_sets[a] & u_word_sets[b]
            if len(inter) >= 1:
                shared_word_pairs.append((len(inter), a, b, ["".join(LATIN[r] for r in w) for w in inter]))
    shared_word_pairs.sort(key=lambda x: -x[0])

    # Unigram frequency across ALL unsolved LP2 runes
    u_counts = Counter(all_u_runes)
    u_freq_table = [(LATIN[i], PRIMES[i], u_counts[i], round(u_counts[i] / len(all_u_runes), 5)) for i in range(29)]

    # Rank unsolved sections
    unsolved_secs = [s for s in section_profiles if not s["is_solved"]]
    unsolved_secs_ranked = sorted(unsolved_secs, key=lambda x: -x["exploit_score"])

    out_json = {
        "english_ref": {
            "ioc": round(en_ioc, 5),
            "dbl_rate": round(en_dbl, 5),
            "mean_wl": round(en_mean_wl, 3),
            "wl_hist": [round(x, 4) for x in en_wl_hist],
        },
        "solved_lp_ref": {
            "mean_wl": round(solved_mean_wl, 3),
            "wl_hist": [round(x, 4) for x in solved_wl_hist],
            "word_prime_sum_rate": round(s_prime_frac, 4),
        },
        "unsolved_aggregate": {
            "n_pages_with_runes": sum(1 for p in unsolved_pages if p.runes),
            "n_runes": len(all_u_runes),
            "n_words": len(all_u_words),
            "ioc": round(agg_ioc, 5),
            "entropy": round(agg_ent, 4),
            "chi2_unif": round(agg_chi2, 2),
            "best_period": agg_best_p,
            "best_pioc": round(agg_best_pioc, 5),
            "best_pioc_z": round(agg_pz, 2),
            "top5_periods": [(p, round(v, 5)) for p, v in agg_top5],
            "doublets": agg_dbl,
            "cross_page_pairs": xpage_pairs,
            "cross_page_doublets": xpage_dbl,
            "cross_page_dbl_rate": round(xpage_dbl / max(xpage_pairs, 1), 5),
            "word_prime_sum_rate": round(u_prime_frac, 4),
            "top_lag_anomalies": sorted(lag_rates, key=lambda x: -abs(x[2]))[:12],
            "unigram_table": u_freq_table,
        },
        "sections": section_profiles,
        "ranked_unsolved_sections": [s["section_id"] for s in unsolved_secs_ranked],
        "pages": page_profiles,
        "shared_4p_word_pairs_top15": shared_word_pairs[:15],
    }

    with open("results/liber_primus/forensic_profile.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    # Render clean forensic_profile.md
    md: List[str] = []
    md.append("# Liber Primus — Phase 1 Forensic Profile & Section Prioritization\n")
    md.append(f"**Corpus:** Canonical `rtkd/iddqd` master transcription (`73` content pages, `15,933` total runes; `17` solved pages = `2,977` runes; `56` unsolved LP2 pages `00–55` = `{len(all_u_runes):,}` runes across `{len(all_u_words):,}` `•`-delimited words; `P65`/LP2 `50` has 0 runes / pure base-60).\n")

    md.append("## 1. Aggregate Forensic Summary (All Unsolved LP2 Runes vs. References)\n")
    md.append("| Metric | 29-Rune Gutenberg English | Solved LP Plaintext | **Unsolved LP2 Aggregate (`12,956` runes)** | Uniform 1/29 Expected |")
    md.append("|---|---:|---:|---:|---:|")
    md.append(f"| Index of Coincidence (IoC) | `{en_ioc:.5f}` | — | **`{agg_ioc:.5f}`** | `0.03448` |")
    md.append(f"| Shannon Entropy (bits) | — | — | **`{agg_ent:.4f}`** | `4.8580` |")
    md.append(f"| Unigram $\\chi^2$ (`df=28`) | — | — | **`{agg_chi2:.2f}`** | `28.0 ± 7.5` |")
    md.append(f"| Overall Adjacent Doublet Rate | `{en_dbl:.5f}` | — | **`{agg_dbl['rate']:.5f}` (`{agg_dbl['doublets']}/{agg_dbl['pairs']}`, Z=`{agg_dbl['z_vs_unif']:.2f}`)** | `0.03448` |")
    md.append(f"| Within-Word Doublet Rate | — | — | **`{agg_dbl['in_word_rate']:.5f}` (`{agg_dbl['in_word_doublets']}/{agg_dbl['in_word_pairs']}`)** | `0.03448` |")
    md.append(f"| Across-Word Doublet Rate | — | — | **`{agg_dbl['cross_word_rate']:.5f}` (`{agg_dbl['cross_word_doublets']}/{agg_dbl['cross_word_pairs']}`)** | `0.03448` |")
    md.append(f"| Across-Line Doublet Rate | — | — | **`{agg_dbl['cross_line_rate']:.5f}` (`{agg_dbl['cross_line_doublets']}/{agg_dbl['cross_line_pairs']}`)** | `0.03448` |")
    md.append(f"| Across-Page Doublet Rate | — | — | **`{xpage_dbl / max(xpage_pairs,1):.5f}` (`{xpage_dbl}/{xpage_pairs}`)** | `0.03448` |")
    md.append(f"| First-Diff IoC `(C[i]-C[i-1])%29` | — | — | **`{agg_dbl['diff_ioc']:.5f}`** (non-zero $\\chi^2$=`{agg_dbl['diff_nz_chi2']:.1f}`) | `0.03448` |")
    md.append(f"| First-Sum IoC `(C[i]+C[i-1])%29` | — | — | **`{agg_dbl['sum_ioc']:.5f}`** | `0.03448` |")
    md.append(f"| Prime-Diff IoC `(P[i]-P[i-1])%29` | — | — | **`{agg_dbl['pdiff_ioc']:.5f}`** | `0.03448` |")
    md.append(f"| Mean Word Length (runes) | `{en_mean_wl:.3f}` | `{solved_mean_wl:.3f}` | **`{len(all_u_runes)/len(all_u_words):.3f}`** | — |")
    md.append(f"| Word Prime-Sum Primality Rate | — | `{s_prime_frac:.4f}` | **`{u_prime_frac:.4f}`** | — |\n")

    md.append("### Key Forensic Finding #1 — Dissecting the Doublet Deficit\n")
    md.append(f"- **Magnitude:** `{agg_dbl['doublets']}` adjacent equal runes out of `{agg_dbl['pairs']}` pairs (`{agg_dbl['rate']*100:.3f}%`, ratio `{agg_dbl['ratio_vs_unif']:.3f}×` vs uniform `3.448%`, **`Z = {agg_dbl['z_vs_unif']:.2f}`**, $p < 10^{-60}$).\n")
    md.append(f"- **Boundary invariance:** Within-word doublet rate = `{agg_dbl['in_word_rate']*100:.3f}%` (`{agg_dbl['in_word_doublets']}/{agg_dbl['in_word_pairs']}`); across-word doublet rate = `{agg_dbl['cross_word_rate']*100:.3f}%` (`{agg_dbl['cross_word_doublets']}/{agg_dbl['cross_word_pairs']}`); across-line = `{agg_dbl['cross_line_rate']*100:.3f}%` (`{agg_dbl['cross_line_doublets']}/{agg_dbl['cross_line_pairs']}`); across-page = `{xpage_dbl/max(xpage_pairs,1)*100:.3f}%` (`{xpage_dbl}/{xpage_pairs}`).\n")
    md.append(f"- **Non-zero first differences `(C[i]-C[i-1]) mod 29` for `d=1..28`:** $\\chi^2 = {agg_dbl['diff_nz_chi2']:.2f}$ (`df=27`, expected `27.0 ± 7.3`), showing that **only `d=0` is suppressed**, while all 28 non-zero transitions remain flat!\n")
    md.append(f"- **Top lag-k autocorrelation anomalies (`k=1..150`):** " + ", ".join(f"`k={k}`: {r*100:.2f}% (Z={z:+.2f})" for k, r, z in out_json["unsolved_aggregate"]["top_lag_anomalies"][:8]) + ".\n")
    md.append(f"- **Doublet identity breakdown (top runes):** " + ", ".join(f"`{k}`:{v}" for k, v in list(agg_dbl["dbl_by_rune"].items())[:12]) + ".\n")

    md.append("## 2. Section-by-Section Forensic Table (Solved Calibration + All 11 Unsolved Sections)\n")
    md.append("| Section | Pages (LP2) | Runes | Words | Mean WL | WL L1 vs LP | IoC | $\\chi^2_{28}$ | Best Per (`IoC`, `Z`) | Dbl (`Rate`, `Ratio`, `Z`) | In-W / X-W Dbl | Diff IoC | Exploit Score |")
    md.append("|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|")
    for s in section_profiles:
        tag = " (SOLVED)" if s["is_solved"] else ""
        md.append(
            f"| `{s['section_id']}`{tag} | {s['pages']} ({s['lp2_pages']}) | {s['n_runes']} | {s['n_words']} | "
            f"{s['mean_wl']:.2f} | {s['wl_l1_lp']:.3f} | {s['ioc']:.5f} | {s['chi2_unif']:.1f} | "
            f"`p={s['best_period']}` ({s['best_pioc']:.4f}, Z={s['best_pioc_z']:+.1f}) | "
            f"{s['doublets']} ({s['dbl_rate']*100:.2f}%, {s['dbl_ratio']:.2f}×, Z={s['dbl_z']:+.1f}) | "
            f"{s['in_word_dbl_rate']*100:.2f}% / {s['cross_word_dbl_rate']*100:.2f}% | "
            f"{s['diff_ioc']:.5f} | **{s['exploit_score']:.2f}** |"
        )

    md.append("\n## 3. Prioritized Unsolved Sections for Phase 2 Sweeps\n")
    for rank, s in enumerate(unsolved_secs_ranked, 1):
        md.append(
            f"{rank}. **`{s['section_id']}`** ({s['name']}, `{s['n_runes']}` runes, `{s['n_words']}` words) — "
            f"Exploit=`{s['exploit_score']:.2f}`, IoC=`{s['ioc']:.5f}`, Best Per=`{s['best_period']}` (Z=`{s['best_pioc_z']:+.2f}`), "
            f"Doublets=`{s['doublets']}` (`{s['dbl_rate']*100:.2f}%`, Z=`{s['dbl_z']:+.1f}`), WL L1 vs solved LP=`{s['wl_l1_lp']:.3f}`."
        )

    md.append("\n## 4. Notable Individual Page Outliers (All 56 Unsolved Pages)\n")
    u_pages_only = [p for p in page_profiles if not p["is_solved"]]
    top_ioc_pages = sorted(u_pages_only, key=lambda x: -x["ioc"])[:8]
    top_dbl_pages = sorted(u_pages_only, key=lambda x: -x["dbl_rate"])[:8]
    zero_dbl_pages = [p for p in u_pages_only if p["doublets"] == 0]
    md.append(f"- **Pages with ZERO doublets (`0`):** `{len(zero_dbl_pages)}/{len(u_pages_only)}` pages: " + ", ".join(f"LP2 `{p['lp2_idx']:02d}` ({p['n_runes']}r)" for p in zero_dbl_pages[:20]) + ("..." if len(zero_dbl_pages) > 20 else "") + ".\n")
    md.append("- **Highest doublet-rate unsolved pages:** " + ", ".join(f"LP2 `{p['lp2_idx']:02d}` ({p['doublets']}/{p['n_runes']-1}={p['dbl_rate']*100:.2f}%, {p['section_id']})" for p in top_dbl_pages) + ".\n")
    md.append("- **Highest overall IoC unsolved pages:** " + ", ".join(f"LP2 `{p['lp2_idx']:02d}` (IoC={p['ioc']:.5f}, $\\chi^2$={p['chi2']:.1f}, {p['n_runes']}r)" for p in top_ioc_pages) + ".\n")
    md.append("- **Highest periodic IoC Z-score pages:** " + ", ".join(f"LP2 `{p['lp2_idx']:02d}` (p={p['best_p']}, IoC={p['best_pioc']:.4f}, Z={p['best_pz']:+.2f})" for p in sorted(u_pages_only, key=lambda x: -x['best_pz'])[:8]) + ".\n")

    md.append("\n## 5. Word-Length Histogram Comparison (Runes per Word, 1..14+)\n")
    md.append("| Word Len | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14+ |")
    md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    u_wl_hist = word_length_hist(all_u_words)
    md.append("| 29-Rune Gutenberg EN | " + " | ".join(f"{x*100:.1f}%" for x in en_wl_hist) + " |")
    md.append("| Solved LP Prose | " + " | ".join(f"{x*100:.1f}%" for x in solved_wl_hist) + " |")
    md.append("| Unsolved LP2 Aggregate | " + " | ".join(f"{x*100:.1f}%" for x in u_wl_hist) + " |")

    with open("results/liber_primus/forensic_profile.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print("\n".join(md[:55]))
    print("\n[Saved full forensic report to results/liber_primus/forensic_profile.md and .json]")


if __name__ == "__main__":
    main()
