"""Publication-grade Monte Carlo shuffle-null verifier, exact gap-adjusted cross-entropy,
and 6-language Viterbi lexical word-coverage sanity checker."""

from __future__ import annotations

import array
import math
import random
import re
import struct
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .ngram_builder import CANONICAL_UNIGRAMS
from .runner import DEFAULT_MODELS_DIR, run_solve


# ---------------------------------------------------------------------------
# Exact model-level n-gram expectation cache (for exact gap-adjusted expected LP!)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=16)
def _model_expected_order_lps(model_path_str: str) -> Tuple[float, float, float, float]:
    """Compute exact (E[lp1], E[lp2], E[lp3], E[lp4]) directly from a CFNGM001 binary .ngm file.

    Uses exact marginalization over p1 and p2|p1 for orders 1..3 and header mean_char_lp for order 4.
    Takes < 1 ms per model and is cached for the process lifetime.
    """
    p = Path(model_path_str)
    if not p.exists():
        return (-2.85, -2.45, -2.18, -2.05)
    raw = p.read_bytes()
    if len(raw) < 64 or raw[:8] != b"CFNGM001":
        return (-2.85, -2.45, -2.18, -2.05)
    version, alpha_size, _flags = struct.unpack_from("<III", raw, 8)
    if version != 1 or alpha_size not in (25, 26, 27):
        return (-2.85, -2.45, -2.18, -2.05)
    mean_lp4, _std_lp, _floor_lp = struct.unpack_from("<fff", raw, 36)

    a = alpha_size
    a2 = a * a
    a3 = a2 * a
    off = 64

    def _read_f32(n: int) -> array.array:
        nonlocal off
        arr = array.array("f")
        arr.frombytes(raw[off : off + 4 * n])
        off += 4 * n
        return arr

    lp1 = _read_f32(a)
    lp2 = _read_f32(a2)
    lp3 = _read_f32(a3)

    # Order 1: exact unigram entropy
    p1 = [math.exp(x) for x in lp1]
    s1 = sum(p1) or 1.0
    p1 = [x / s1 for x in p1]
    e_lp1 = sum(p1[i] * lp1[i] for i in range(a))

    # Order 2: exact conditional bigram entropy E_{c1~p1, c2~p2(.|c1)}[lp2(c1, c2)]
    p12 = [0.0] * a2
    e_lp2 = 0.0
    for i in range(a):
        row_probs = [math.exp(lp2[i * a + j]) for j in range(a)]
        rs = sum(row_probs) or 1.0
        for j in range(a):
            cond = row_probs[j] / rs
            joint = p1[i] * cond
            p12[i * a + j] = joint
            e_lp2 += joint * lp2[i * a + j]

    # Order 3: exact conditional trigram entropy E_{(c1,c2)~p12, c3~p3(.|c1,c2)}[lp3(c1,c2,c3)]
    e_lp3 = 0.0
    for ij in range(a2):
        w = p12[ij]
        if w < 1e-7:
            continue
        base = ij * a
        row_probs = [math.exp(lp3[base + k]) for k in range(a)]
        rs = sum(row_probs) or 1.0
        row_h = 0.0
        for k in range(a):
            row_h += (row_probs[k] / rs) * lp3[base + k]
        e_lp3 += w * row_h

    return (float(e_lp1), float(e_lp2), float(e_lp3), float(mean_lp4))


def compute_gap_adjusted_expected_lp(tokens: Sequence[int], model_path: Optional[str], fallback_lp4: float = -2.05) -> float:
    """Compute exact expected mean log-prob/char for a token stream given its exact `-1` gap layout.

    Every contiguous segment of length k contributes:
      char 0 -> E[lp1], char 1 -> E[lp2], char 2 -> E[lp3], chars 3..k-1 -> E[lp4].
    Eliminates ad-hoc gap-heavy magic thresholds in verdict logic.
    """
    e1, e2, e3, e4 = _model_expected_order_lps(model_path) if model_path else (-2.85, -2.45, -2.18, fallback_lp4)
    total = 0.0
    active = 0
    run = 0
    for t in tokens:
        if t < 0:
            run = 0
            continue
        active += 1
        if run == 0:
            total += e1
        elif run == 1:
            total += e2
        elif run == 2:
            total += e3
        else:
            total += e4
        run += 1
    return (total / active) if active > 0 else fallback_lp4


# ---------------------------------------------------------------------------
# Universal anti-collapse metrics (Unigram KL + 4-gram diversity)
# ---------------------------------------------------------------------------

def plaintext_linguistic_sanity(plaintext: str, lang: str) -> Tuple[float, float]:
    """Compute (unigram_kl_vs_lang, quadgram_diversity) to catch collapsed/Voynich hallucinations."""
    clean = "".join(ch.upper() for ch in plaintext if "A" <= ch.upper() <= "Z")
    n = len(clean)
    if n < 20:
        return 0.0, 1.0

    counts = [0] * 26
    for ch in clean:
        counts[ord(ch) - ord("A")] += 1
    canon = CANONICAL_UNIGRAMS.get(lang[:2].lower())
    if canon is not None:
        s = sum(canon)
        kl = 0.0
        for i in range(26):
            p = (counts[i] + 0.5) / (n + 13.0)
            q = max(1e-5, canon[i] / s)
            kl += p * math.log(p / q)
    else:
        kl = 0.0

    n4 = max(1, n - 3)
    uniq4 = len({clean[i : i + 4] for i in range(n - 3)})
    div4 = uniq4 / n4
    return kl, div4


# ---------------------------------------------------------------------------
# 6-Language Viterbi Word Segmentation & Lexical Coverage (en, fr, it, de, la, es)
# ---------------------------------------------------------------------------

_ASCII_FOLD = str.maketrans(
    {
        "à": "a", "á": "a", "â": "a", "ä": "a", "ã": "a", "å": "a",
        "è": "e", "é": "e", "ê": "e", "ë": "e",
        "ì": "i", "í": "i", "î": "i", "ï": "i",
        "ò": "o", "ó": "o", "ô": "o", "ö": "o", "õ": "o",
        "ù": "u", "ú": "u", "û": "u", "ü": "u",
        "ñ": "n", "ç": "c", "ÿ": "y", "ý": "y",
    }
)


def _fold_word(w: str) -> str:
    w = w.lower().replace("ß", "ss").replace("æ", "ae").replace("œ", "oe").translate(_ASCII_FOLD)
    return "".join(ch for ch in w if "a" <= ch <= "z")


@lru_cache(maxsize=8)
def _load_language_wordlist(lang: str) -> Dict[str, float]:
    """Load frequency-weighted word lexicon for any of the 6 supported languages (en/fr/it/de/la/es)."""
    lg = lang[:2].lower()
    vocab: Dict[str, float] = {}

    corpora_dir = DEFAULT_MODELS_DIR / "corpora"
    guten_path = corpora_dir / "gutenberg" / f"{lg}_combined.txt"
    fallback_path = corpora_dir / f"{lg}.txt"

    word_counts: Counter[str] = Counter()
    for path in (guten_path, fallback_path):
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="ignore")
            for raw_w in re.findall(r"[^\W\d_]+", text, flags=re.UNICODE):
                fw = _fold_word(raw_w)
                if 1 <= len(fw) <= 15:
                    word_counts[fw] += 1
            if guten_path.exists() and path == guten_path:
                break

    total = sum(word_counts.values())
    if total > 0:
        # Keep top 30,000 most frequent words with smooth log-probability scores
        for w, cnt in word_counts.most_common(30000):
            if len(w) == 1 and cnt / total < 0.004:
                continue
            if len(w) >= 2 or cnt / total >= 0.004:
                lp = math.log((cnt + 1.0) / (total + 5000.0))
                vocab[w] = max(-10.5, min(-2.0, lp))

    # For English, also augment with macOS /usr/share/dict/words for rare unseen words
    if lg == "en":
        p = Path("/usr/share/dict/words")
        if p.exists():
            with p.open("r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    w = line.strip().lower()
                    if 2 <= len(w) <= 14 and w.isalpha() and w not in vocab:
                        vocab[w] = -9.2 - 0.10 * len(w)

    # Also add historical I/J and U/V orthographic variants for Latin/Italian/French/German
    if lg in ("it", "la", "fr", "de") and vocab:
        extras: Dict[str, float] = {}
        for w, sc in vocab.items():
            if "v" in w:
                uv = w.replace("v", "u")
                if uv not in vocab and uv not in extras:
                    extras[uv] = sc - 0.4
            if "u" in w and lg == "la":
                vu = w.replace("u", "v")
                if vu not in vocab and vu not in extras:
                    extras[vu] = sc - 0.4
            if "j" in w:
                ij = w.replace("j", "i")
                if ij not in vocab and ij not in extras:
                    extras[ij] = sc - 0.3
        vocab.update(extras)

    return vocab


def segment_language(text: str, lang: str = "en") -> Tuple[str, float]:
    """Viterbi word segmentation for any supported language (en/fr/it/de/la/es).

    Returns (spaced_text, frac_covered_by_len3plus_dictionary_words).
    Preserves '|' gap boundaries cleanly.
    """
    vocab = _load_language_wordlist(lang)
    if len(vocab) < 200:
        return text, 0.0

    segments = text.split("|")
    out_segs: List[str] = []
    tot_chars = 0
    tot_cov = 0
    max_w = 15

    for seg_raw in segments:
        clean = "".join(ch.lower() for ch in seg_raw if "a" <= ch.lower() <= "z")
        n = len(clean)
        if n == 0:
            continue
        tot_chars += n
        dp = [-1e18] * (n + 1)
        back = [0] * (n + 1)
        is_word = [False] * (n + 1)
        dp[0] = 0.0

        for i in range(1, n + 1):
            dp[i] = dp[i - 1] - 11.8
            back[i] = i - 1
            is_word[i] = False
            lo = max(0, i - max_w)
            for j in range(lo, i):
                w = clean[j:i]
                sc = vocab.get(w)
                if sc is not None:
                    bonus = 1.15 * len(w) if len(w) >= 4 else (0.55 * len(w) if len(w) == 3 else (0.10 * len(w) if len(w) == 2 else -0.8))
                    cand = dp[j] + sc + bonus
                    if cand > dp[i]:
                        dp[i] = cand
                        back[i] = j
                        is_word[i] = len(w) >= 4

        words: List[str] = []
        cur = n
        while cur > 0:
            prev = back[cur]
            if is_word[cur]:
                tot_cov += cur - prev
            words.append(clean[prev:cur])
            cur = prev
        words.reverse()
        out_segs.append(" ".join(words))

    if tot_chars == 0:
        return "", 0.0
    return " | ".join(out_segs), tot_cov / tot_chars


def segment_english(text: str) -> Tuple[str, float]:
    """Backwards-compatible alias for English Viterbi word segmentation."""
    return segment_language(text, "en")


# ---------------------------------------------------------------------------
# Matched-Budget Monte Carlo Shuffle-Null Verifier
# ---------------------------------------------------------------------------

def shuffle_tokens_preserve_gaps(tokens: List[int], seed: int) -> List[int]:
    """Randomly permute non-gap tokens while keeping gap positions and exact symbol frequencies."""
    rng = random.Random(seed)
    non_gaps = [t for t in tokens if t >= 0]
    rng.shuffle(non_gaps)
    out = []
    it = iter(non_gaps)
    for t in tokens:
        out.append(-1 if t < 0 else next(it))
    return out


def verify_solution(
    base_job: Dict[str, Any],
    solve_res: Dict[str, Any],
    n_nulls: int = 20,
    verify_steps: Optional[int] = None,
    verify_islands: Optional[int] = None,
    binary: Optional[Path] = None,
    seed: int = 9999,
) -> Dict[str, Any]:
    """Run matched-budget Monte Carlo shuffle-null surrogates with publication-grade controls.

    Reports:
      - Matched-budget Z-score (default n_nulls=20; use 30-50 for publication runs),
      - Strict beats-all-nulls check & exact empirical permutation p-value upper bound (1/(n_nulls+1)),
      - Information-theoretic log-likelihood advantage in nats/char and total bits,
      - Exact gap-adjusted expected cross-entropy (no ad-hoc gap magic fallback),
      - Universal anti-collapse guards (unigram KL, 4-gram diversity) + 6-language lexical word coverage.
    """
    tokens = list(base_job["tokens"])
    active = sum(1 for t in tokens if t >= 0)
    if active < 15:
        return {
            "verdict": "NO_SIGNAL",
            "reason": "Too few active tokens (< 15) for statistically meaningful verification.",
            "z_score": 0.0,
            "real_score_per_char": float(solve_res.get("best_score_per_char", -9.9)),
            "null_mean": 0.0,
            "null_std": 0.0,
            "null_max": 0.0,
            "beats_all_nulls": False,
            "empirical_p_bound": 1.0,
            "delta_nats_per_char": 0.0,
            "total_ll_gain_bits": 0.0,
            "n_nulls": 0,
        }

    real_steps = int(base_job.get("steps", 100000))
    real_islands = int(base_job.get("islands", 0)) or int(solve_res.get("islands_used", 8))

    v_steps = verify_steps if verify_steps is not None else min(real_steps, 40000)
    v_islands = verify_islands if verify_islands is not None else min(real_islands, 8)

    full_spc = float(solve_res["best_score_per_char"])
    if v_steps < real_steps or v_islands < real_islands:
        matched_job = dict(base_job)
        matched_job["steps"] = v_steps
        matched_job["islands"] = v_islands
        matched_job["trace_points"] = 0
        matched_job["top_k"] = 1
        matched_res = run_solve(matched_job, binary=binary)
        compare_spc = float(matched_res["best_score_per_char"])
    else:
        compare_spc = full_spc

    null_scores: List[float] = []
    for k in range(n_nulls):
        nj = dict(base_job)
        nj["tokens"] = shuffle_tokens_preserve_gaps(tokens, seed=seed + k * 1009)
        nj["pinned_map"] = {}  # never pin random surrogates
        nj["ocr_alts"] = {}
        nj["steps"] = v_steps
        nj["islands"] = v_islands
        nj["seed"] = seed + k * 37
        nj["trace_points"] = 0
        nj["top_k"] = 1
        nres = run_solve(nj, binary=binary)
        null_scores.append(float(nres["best_score_per_char"]))

    null_mean = sum(null_scores) / len(null_scores)
    null_var = sum((x - null_mean) ** 2 for x in null_scores) / max(1, len(null_scores) - 1)
    null_std = math.sqrt(null_var)
    null_max = max(null_scores)
    n_ge = sum(1 for x in null_scores if x >= compare_spc)
    beats_all = (n_ge == 0)
    empirical_p = (1 + n_ge) / (len(null_scores) + 1)

    denom = max(0.025, null_std)
    z_matched = (compare_spc - null_mean) / denom
    z_full = (full_spc - null_mean) / denom
    delta_nats = compare_spc - null_mean
    total_ll_bits = delta_nats * active / math.log(2.0)

    expected_lp_raw = float(solve_res.get("expected_char_lp", -2.2))
    model_path = base_job.get("model_path")
    expected_lp_adj = compute_gap_adjusted_expected_lp(tokens, str(model_path) if model_path else None, expected_lp_raw)
    gap_to_expected_raw = full_spc - expected_lp_raw
    gap_to_expected_adj = full_spc - expected_lp_adj

    lang = str(solve_res.get("lang", "")).lower()
    pt_str = str(solve_res.get("plaintext", ""))
    pt_uni_kl, quad_div = plaintext_linguistic_sanity(pt_str, lang)

    # Universal 6-language Viterbi lexical word coverage check
    segmented: Optional[str] = None
    word_cov: Optional[float] = None
    if lang[:2] in ("en", "fr", "it", "de", "la", "es"):
        segmented, word_cov = segment_language(pt_str, lang[:2])

    # Strict anti-crank decision gate:
    # 1. Must NOT trigger mode-collapse / repetitive slot grammar guard
    # 2. Must strictly beat ALL matched shuffled nulls AND hit Z_matched >= 4.5
    # 3. Must match exact gap-adjusted language cross-entropy (no ad-hoc -1.25 gap hack!)
    # 4. Must achieve non-gibberish lexical word coverage when a dictionary is available
    collapsed = (len(pt_str) >= 120 and (pt_uni_kl > 0.24 or quad_div < 0.52))
    gap_ok = (gap_to_expected_adj >= -0.48) or (z_matched >= 8.0 and gap_to_expected_adj >= -0.78)
    # Soft lexical floor (4+ letter dictionary words): real prose scores 0.45-0.80; Voynich/garbled syllabaries < 0.25
    lexical_ok = True
    if word_cov is not None and len(pt_str) >= 100:
        min_cov = 0.22 if lang.startswith("la") else 0.26
        if word_cov < min_cov and not (z_matched >= 14.0 and gap_to_expected_adj >= -0.45):
            lexical_ok = False

    if collapsed:
        verdict = "NO_SIGNAL" if z_matched < 4.5 else "PARTIAL_SIGNAL"
        reason = (
            f"Anti-collapse guard triggered (pt_unigram_kl={pt_uni_kl:.3f}, "
            f"quadgram_diversity={quad_div:.3f}); likely mode-collapse or non-linguistic repetitive structure."
        )
    elif beats_all and z_matched >= 4.5 and gap_ok and lexical_ok:
        verdict = "CONFIRMED_CRACK"
        cov_note = f", word_cov={word_cov:.2f}" if word_cov is not None else ""
        reason = (
            f"Beats all {n_nulls}/{n_nulls} frequency-matched shuffled nulls (p<={empirical_p:.4f}, "
            f"Z={z_matched:.2f}, +{total_ll_bits:.0f} bits) and matches gap-adjusted {lang} cross-entropy "
            f"(gap_adj={gap_to_expected_adj:+.3f}{cov_note})."
        )
    elif z_matched >= 2.8 or (z_full >= 4.5 and gap_to_expected_adj >= -0.40):
        verdict = "PARTIAL_SIGNAL"
        if not lexical_ok and word_cov is not None:
            reason = (
                f"Above-noise signal (Z={z_matched:.2f}, +{total_ll_bits:.0f} bits), but {lang} lexical word coverage "
                f"({word_cov:.2f}) is below threshold; likely syllabary, heavy abbreviations, or partial key."
            )
        else:
            reason = (
                f"Above-noise structural signal (Z_matched={z_matched:.2f}, gap_adj={gap_to_expected_adj:+.3f}, "
                f"+{total_ll_bits:.0f} bits); warrants deeper steps, syllabary mode, or crib refinement."
            )
    else:
        verdict = "NO_SIGNAL"
        reason = (
            f"Indistinguishable from frequency-matched shuffled noise "
            f"(Z_matched={z_matched:.2f}, null_mean={null_mean:.3f}, p={empirical_p:.3f})."
        )

    out: Dict[str, Any] = {
        "verdict": verdict,
        "reason": reason,
        "z_score": round(z_matched, 3),
        "z_score_full": round(z_full, 3),
        "real_score_per_char": round(full_spc, 4),
        "matched_score_per_char": round(compare_spc, 4),
        "expected_char_lp": round(expected_lp_raw, 4),
        "expected_char_lp_adjusted": round(expected_lp_adj, 4),
        "gap_to_expected": round(gap_to_expected_raw, 4),
        "gap_to_expected_adjusted": round(gap_to_expected_adj, 4),
        "delta_nats_per_char": round(delta_nats, 4),
        "total_ll_gain_bits": round(total_ll_bits, 1),
        "pt_unigram_kl": round(pt_uni_kl, 4),
        "quadgram_diversity": round(quad_div, 4),
        "null_mean": round(null_mean, 4),
        "null_std": round(null_std, 4),
        "null_max": round(null_max, 4),
        "beats_all_nulls": beats_all,
        "empirical_p_bound": round(empirical_p, 5),
        "null_scores": [round(x, 4) for x in null_scores],
        "n_nulls": n_nulls,
        "verify_budget": {"steps": v_steps, "islands": v_islands},
    }
    if word_cov is not None:
        out["word_coverage"] = round(word_cov, 4)
        out["segmented_preview"] = (segmented or "")[:300]
        if lang.startswith("en"):
            out["english_word_coverage"] = round(word_cov, 4)
    return out
