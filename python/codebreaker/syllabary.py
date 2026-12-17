"""Parallel Rosetta-Stone EM + Viterbi monotonic syllabary & nomenclator aligner.

Designed for 15th-17th century diplomatic ciphers (e.g., Machiavelli 1510 Dieci di Balia,
Sforza/Simonetta 1464, Spanish cifra general) where a contemporary decipherment exists on a
sibling folio and each cipher symbol emits 0 (NULL), 1 letter, 2-3 letter syllable, or short
nomenclator word.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Tuple


def _logsumexp(a: float, b: float) -> float:
    if a == -math.inf:
        return b
    if b == -math.inf:
        return a
    if a >= b:
        return a + math.log1p(math.exp(b - a))
    return b + math.log1p(math.exp(a - b))


def align_parallel_syllabary(
    cipher_tokens: Sequence[str],
    plaintext: str,
    *,
    max_sym_len: int = 4,
    allow_nulls: bool = True,
    n_iters: int = 12,
    band_slack: int = 28,
    min_sym_count: int = 2,
) -> Dict[str, object]:
    """Learn a symbol -> {NULL | 1-letter | syllable | short word} dictionary from a parallel cipher/plaintext pair.

    Uses banded monotonic Forward-Backward EM over hidden character boundaries, followed by exact
    Viterbi decoding to extract the consensus mapping, per-symbol posterior confidence, and
    aligned token-to-plaintext pairs.
    """
    ct = [str(t) for t in cipher_tokens if str(t) and str(t) != "|"]
    pt = "".join(ch.upper() for ch in plaintext if "A" <= ch.upper() <= "Z")
    T = len(ct)
    M = len(pt)
    if T == 0 or M == 0:
        return {"mapping": {}, "confidence": {}, "alignment": [], "log_likelihood": -math.inf, "compression_ratio": 0.0}

    min_len = 0 if allow_nulls else 1
    max_len = max(1, max_sym_len)
    avg_ratio = M / max(1, T)

    # Length prior gently prefers 1-letter letters over 2-char syllables, nulls, and longer codewords
    def length_prior_lp(k: int) -> float:
        if k == 1:
            return -0.25
        if k == 2:
            return -1.35
        if k == 0:
            return -2.10
        return -2.0 - 0.85 * (k - 2)

    # Band helper around the diagonal j ≈ i * (M / T) for O(T * band * max_len) speed
    half_band = max(band_slack, int(0.18 * M) + 12)

    def j_bounds(i: int) -> Tuple[int, int]:
        center = int(round(i * avg_ratio))
        lo = max(0, center - half_band)
        hi = min(M, center + half_band)
        # Guarantee start (0,0) and end (T,M) remain reachable within step bounds [min_len, max_len]
        lo = max(lo, i * min_len, M - (T - i) * max_len)
        hi = min(hi, i * max_len, M - (T - i) * min_len)
        if lo > hi:
            lo = max(0, M - (T - i) * max_len)
            hi = min(M, i * max_len)
        return lo, hi

    # Initialize uniform-with-prior emission log-probs P(str | sym)
    sym_probs: Dict[str, Dict[str, float]] = {}
    default_lp = -5.5
    last_ll = -math.inf

    for it in range(max(1, n_iters)):
        # Forward pass: alpha[i][j] = log P(pt[:j] | ct[:i])
        alpha: List[Dict[int, float]] = [dict() for _ in range(T + 1)]
        alpha[0][0] = 0.0

        for i in range(T):
            sym = ct[i]
            sp = sym_probs.get(sym)
            cur = alpha[i]
            nxt = alpha[i + 1]
            lo_nxt, hi_nxt = j_bounds(i + 1)
            for j, a_ij in cur.items():
                if a_ij == -math.inf:
                    continue
                k_lo = max(min_len, lo_nxt - j)
                k_hi = min(max_len, hi_nxt - j, M - j)
                for k in range(k_lo, k_hi + 1):
                    sub = "NULL" if k == 0 else pt[j : j + k]
                    emit = sp.get(sub, default_lp + length_prior_lp(k)) if sp is not None else length_prior_lp(k)
                    val = a_ij + emit
                    nj = j + k
                    prev = nxt.get(nj, -math.inf)
                    nxt[nj] = _logsumexp(prev, val)

        total_ll = alpha[T].get(M, -math.inf)
        if total_ll == -math.inf:
            # Widen band and retry once if diagonal band was too tight
            half_band = M
            continue
        last_ll = total_ll

        # Backward pass + expected emission counts
        beta: List[Dict[int, float]] = [dict() for _ in range(T + 1)]
        beta[T][M] = 0.0
        exp_counts: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))

        for i in range(T - 1, -1, -1):
            sym = ct[i]
            sp = sym_probs.get(sym)
            cur_a = alpha[i]
            nxt_b = beta[i + 1]
            cur_b = beta[i]
            for j, a_ij in cur_a.items():
                b_acc = -math.inf
                for k in range(min_len, min(max_len, M - j) + 1):
                    nj = j + k
                    b_nxt = nxt_b.get(nj, -math.inf)
                    if b_nxt == -math.inf:
                        continue
                    sub = "NULL" if k == 0 else pt[j : j + k]
                    emit = sp.get(sub, default_lp + length_prior_lp(k)) if sp is not None else length_prior_lp(k)
                    b_acc = _logsumexp(b_acc, emit + b_nxt)
                    post = math.exp(max(-60.0, a_ij + emit + b_nxt - total_ll))
                    if post > 1e-8:
                        exp_counts[sym][sub] += post
                if b_acc > -math.inf:
                    cur_b[j] = b_acc

        # M-step with Dirichlet smoothing toward length prior (sparse Dirichlet sharpens true mapping!)
        new_probs: Dict[str, Dict[str, float]] = {}
        for sym, sub_map in exp_counts.items():
            # Soft sharpen (power 1.15 on later iterations) to break tie ambiguity cleanly
            pow_w = 1.0 if it < 2 else 1.15
            weighted = {sub: (cnt ** pow_w) for sub, cnt in sub_map.items()}
            denom = sum(weighted.values()) + 0.15
            new_probs[sym] = {
                sub: math.log(max(1e-12, w / denom)) + 0.12 * length_prior_lp(0 if sub == "NULL" else len(sub))
                for sub, w in weighted.items()
            }
        sym_probs = new_probs

    # Exact Viterbi decoding for the best monotonic alignment
    vit: List[Dict[int, float]] = [dict() for _ in range(T + 1)]
    back: List[Dict[int, int]] = [dict() for _ in range(T + 1)]
    vit[0][0] = 0.0

    for i in range(T):
        sym = ct[i]
        sp = sym_probs.get(sym, {})
        lo_nxt, hi_nxt = j_bounds(i + 1)
        for j, v_ij in vit[i].items():
            k_lo = max(min_len, lo_nxt - j)
            k_hi = min(max_len, hi_nxt - j, M - j)
            for k in range(k_lo, k_hi + 1):
                sub = "NULL" if k == 0 else pt[j : j + k]
                emit = sp.get(sub, default_lp + length_prior_lp(k))
                cand = v_ij + emit
                nj = j + k
                if cand > vit[i + 1].get(nj, -math.inf):
                    vit[i + 1][nj] = cand
                    back[i + 1][nj] = j

    alignment: List[Tuple[str, str]] = []
    if M in back[T]:
        j = M
        for i in range(T, 0, -1):
            pj = back[i][j]
            sub = "NULL" if j == pj else pt[pj:j]
            alignment.append((ct[i - 1], sub))
            j = pj
        alignment.reverse()

    # Consensus mapping & per-symbol agreement confidence
    sym_votes: Dict[str, Counter[str]] = defaultdict(Counter)
    for sym, sub in alignment:
        sym_votes[sym][sub] += 1

    mapping: Dict[str, str] = {}
    confidence: Dict[str, Dict[str, object]] = {}
    for sym, cnts in sorted(sym_votes.items()):
        tot = sum(cnts.values())
        best_sub, best_n = cnts.most_common(1)[0]
        agree = best_n / max(1, tot)
        if tot >= min_sym_count or agree >= 0.99:
            mapping[sym] = best_sub
        confidence[sym] = {
            "best": best_sub,
            "count": tot,
            "agreement": round(agree, 3),
            "top_candidates": cnts.most_common(3),
        }

    return {
        "mapping": mapping,
        "confidence": confidence,
        "alignment": alignment,
        "log_likelihood": round(last_ll, 3) if math.isfinite(last_ll) else -999999.0,
        "compression_ratio": round(M / max(1, T), 4),
    }


def apply_syllabary_map(
    cipher_tokens: Sequence[str],
    mapping: Dict[str, str],
    unknown_placeholder: Optional[str] = None,
) -> Tuple[str, float]:
    """Decode a cipher token stream using a learned variable-length syllabary/nomenclator dictionary.

    Returns (decoded_text, fraction_of_active_tokens_covered).
    """
    out: List[str] = []
    active = 0
    covered = 0
    for raw in cipher_tokens:
        t = str(raw)
        if t == "|":
            if out and out[-1] != "|":
                out.append("|")
            continue
        active += 1
        val = mapping.get(t)
        if val is None:
            if unknown_placeholder is not None:
                out.append(unknown_placeholder.format(sym=t))
            elif out and out[-1] != "|":
                out.append("|")
        elif val.upper() == "NULL":
            covered += 1
        else:
            covered += 1
            out.append(val.upper())
    return "".join(out), covered / max(1, active)
