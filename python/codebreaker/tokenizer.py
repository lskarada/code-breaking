"""Flexible historical ciphertext tokenizer & ground-truth reference encryptors."""

from __future__ import annotations

import math
import random
import re
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import Dict, List, Optional, Sequence, Set, Tuple

GAP_MARKERS = {"[?]", "?", "...", "|", "/gap/", "<gap>", "[gap]", "---", "*"}


@dataclass
class TokenizedCipher:
    tokens: List[int]
    vocab_size: int
    vocab_labels: List[str]
    format_detected: str
    label_to_id: Dict[str, int]


def tokenize_ciphertext(
    raw: str,
    mode: str = "auto",
    chunk_width: int = 2,
    alpha_25: bool = False,
) -> TokenizedCipher:
    """Parse raw ciphertext into canonical integer token IDs with -1 gap sentinels.

    Modes:
      - auto: detects whitespace-separated multi-char/numeric tokens vs. letter stream
      - chars: single alphabetic A-Z characters (canonical 0..25 or 0..24 if alpha_25)
      - whitespace: whitespace/comma/semicolon delimited tokens (DECODE / nomenclator format)
      - fixed_digits: continuous digits split into fixed chunks of `chunk_width`
    """
    text = raw.strip()
    if not text:
        return TokenizedCipher([], 0, [], "empty", {})

    detected = mode
    if mode == "auto":
        # Check if tokens are space/comma delimited multi-char symbols or numbers
        parts = re.split(r"[\s,;]+", text)
        non_empty = [p for p in parts if p]
        numeric_ratio = sum(1 for p in non_empty if any(ch.isdigit() for ch in p)) / max(1, len(non_empty))
        avg_len = sum(len(p) for p in non_empty) / max(1, len(non_empty))
        if len(non_empty) >= 10 and (numeric_ratio > 0.35 or (1.15 <= avg_len <= 4.0 and not all(p.isalpha() for p in non_empty))):
            detected = "whitespace"
        elif re.fullmatch(r"[\d\s]+", text) and len(re.sub(r"\s+", "", text)) >= 20:
            detected = "fixed_digits"
        else:
            detected = "chars"

    if detected == "chars":
        tokens: List[int] = []
        A = 25 if alpha_25 else 26
        labels = [chr(ord("A") + (i + 1 if (alpha_25 and i >= 9) else i)) for i in range(A)]
        l2i = {ch: i for i, ch in enumerate(labels)}
        i = 0
        n = len(text)
        while i < n:
            if text[i : i + 3] == "[?]":
                tokens.append(-1)
                i += 3
                continue
            ch = text[i]
            i += 1
            if ch == "|" or ch == "?":
                tokens.append(-1)
                continue
            up = ch.upper()
            if "A" <= up <= "Z":
                if alpha_25:
                    if up == "J":
                        up = "I"
                    idx = ord(up) - ord("A")
                    if idx > 9:
                        idx -= 1
                    tokens.append(idx)
                else:
                    tokens.append(ord(up) - ord("A"))
        return TokenizedCipher(tokens, A, labels, "chars", l2i)

    if detected == "fixed_digits":
        digits = re.sub(r"\s+", "", text)
        raw_toks = [digits[i : i + chunk_width] for i in range(0, len(digits) - len(digits) % chunk_width, chunk_width)]
    else:
        raw_toks = [p for p in re.split(r"[\s,;]+", text) if p]

    # If all non-gap tokens are single A-Z letters, preserve canonical A-Z ordering for polyalpha/trans/playfair!
    non_gaps = [t for t in raw_toks if t.lower() not in GAP_MARKERS]
    if non_gaps and all(len(t) == 1 and t.isalpha() and t.isascii() for t in non_gaps):
        A = 25 if alpha_25 else 26
        labels = [chr(ord("A") + (i + 1 if (alpha_25 and i >= 9) else i)) for i in range(A)]
        l2i = {ch: i for i, ch in enumerate(labels)}
        tokens = []
        for t in raw_toks:
            if t.lower() in GAP_MARKERS:
                tokens.append(-1)
            else:
                up = t.upper()
                if alpha_25:
                    if up == "J":
                        up = "I"
                    idx = ord(up) - ord("A")
                    if idx > 9:
                        idx -= 1
                    tokens.append(idx)
                else:
                    tokens.append(ord(up) - ord("A"))
        return TokenizedCipher(tokens, A, labels, detected, l2i)

    l2i = {}
    labels = []
    tokens = []
    for t in raw_toks:
        if t.lower() in GAP_MARKERS:
            tokens.append(-1)
            continue
        if t not in l2i:
            l2i[t] = len(labels)
            labels.append(t)
        tokens.append(l2i[t])
    return TokenizedCipher(tokens, len(labels), labels, detected, l2i)


# ---------------------------------------------------------------------------
# Continuous-digit / unspaced Renaissance numeric cipher tokenization helpers
# ---------------------------------------------------------------------------

def _tokenized_from_segments(segments: Sequence[Sequence[str]], fmt: str) -> TokenizedCipher:
    """Build a canonical TokenizedCipher from pre-split token segments, inserting -1 gap sentinels."""
    l2i: Dict[str, int] = {}
    labels: List[str] = []
    tokens: List[int] = []
    for seg in segments:
        if not seg:
            continue
        if tokens and tokens[-1] != -1:
            tokens.append(-1)
        for t in seg:
            if t not in l2i:
                l2i[t] = len(labels)
                labels.append(t)
            tokens.append(l2i[t])
    return TokenizedCipher(tokens, len(labels), labels, fmt, l2i)


def _apply_prefix_split(digit_segments: Sequence[str], prefix_digits: Set[str]) -> List[List[str]]:
    """Parse continuous digit segments with a variable-length prefix-free escape set.

    Digits in `prefix_digits` consume the following digit to form 2-digit tokens;
    all other digits emit 1-digit tokens.
    """
    out: List[List[str]] = []
    for seg in digit_segments:
        toks: List[str] = []
        i = 0
        n = len(seg)
        while i < n:
            d = seg[i]
            if d in prefix_digits:
                if i + 1 < n:
                    toks.append(seg[i : i + 2])
                    i += 2
                else:
                    # Dangling prefix digit at segment end -> drop cleanly
                    i += 1
            else:
                toks.append(d)
                i += 1
        if toks:
            out.append(toks)
    return out


def _prequential_bits_per_digit(tokens: Sequence[int], total_digits: int) -> float:
    """Exact prequential (online Krichevsky-Trofimov / Dirichlet) bigram MDL in bits per raw digit.

    Lower is strictly better: automatically penalizes BOTH under-splitting (context pollution
    when a 2-digit prefix is left unmerged) AND over-splitting (sparse inflated vocabulary V).
    """
    v_size = max((t for t in tokens if t >= 0), default=-1) + 1
    if v_size <= 1 or total_digits <= 0:
        return 99.0
    uni = [0] * v_size
    uni_tot = 0
    bg: Dict[Tuple[int, int], int] = {}
    bg_tot = [0] * v_size
    bits = 0.0
    prev = -1
    denom_u_base = 0.5 * v_size
    denom_b_base = 0.25 * v_size
    for t in tokens:
        if t < 0:
            prev = -1
            continue
        p1 = (uni[t] + 0.5) / (uni_tot + denom_u_base)
        if prev >= 0:
            pair = (prev, t)
            c_pt = bg.get(pair, 0)
            c_p = bg_tot[prev]
            lam = c_p / (c_p + 4.0)
            p = lam * ((c_pt + 0.25) / (c_p + denom_b_base)) + (1.0 - lam) * p1
            bg[pair] = c_pt + 1
            bg_tot[prev] = c_p + 1
        else:
            p = p1
        bits -= math.log2(max(1e-12, p))
        uni[t] += 1
        uni_tot += 1
        prev = t
    return bits / total_digits


def generate_digit_tokenizations(digit_stream: str) -> List[Tuple[str, TokenizedCipher]]:
    """Generate candidate tokenizations for an unspaced Renaissance continuous-digit cipher.

    Accepts raw continuous digits with optional whitespace or gap sentinels (`|`, `?`, `[?]`).
    Returns a list of `(strategy_name, TokenizedCipher)` pairs covering:
      - `single_digit`: each digit as an individual token
      - `pairs_even` / `pairs_odd`: non-overlapping 2-digit chunks at offset 0 or 1
      - `prefix_split_hi` / `prefix_split_lo` (plus optional `prefix_split_auto`):
        variable-length prefix-free encodings where high/low/inferred escape digits
        consume the following digit as a 2-digit token while remaining digits stay 1-digit,
        auto-inferred via prequential bigram Minimum Description Length (bits per raw digit).
    """
    text = digit_stream.strip()
    if not text:
        return []

    # Normalize explicit gap markers while preserving contiguous digit segments
    norm = text.replace("[?]", "|").replace("<gap>", "|").replace("[gap]", "|")
    raw_segs = re.split(r"[|?]+", norm)
    digit_segments = [re.sub(r"\D+", "", s) for s in raw_segs]
    digit_segments = [s for s in digit_segments if s]
    if not digit_segments:
        return []

    total_digits = sum(len(s) for s in digit_segments)
    out: List[Tuple[str, TokenizedCipher]] = []

    # 1. Single-digit stream
    tok_single = _tokenized_from_segments([list(s) for s in digit_segments], "single_digit")
    if tok_single.tokens:
        out.append(("single_digit", tok_single))

    # 2. Fixed 2-digit pairs at even offset (0, 2, 4, ...)
    even_segs = [
        [s[i : i + 2] for i in range(0, len(s) - (len(s) % 2), 2)]
        for s in digit_segments
        if len(s) >= 2
    ]
    tok_even = _tokenized_from_segments(even_segs, "pairs_even")
    if tok_even.tokens:
        out.append(("pairs_even", tok_even))

    # 3. Fixed 2-digit pairs at odd offset (1, 3, 5, ...)
    odd_segs = [
        [s[i : i + 2] for i in range(1, len(s) - ((len(s) - 1) % 2), 2)]
        for s in digit_segments
        if len(s) >= 3
    ]
    tok_odd = _tokenized_from_segments(odd_segs, "pairs_odd")
    if tok_odd.tokens:
        out.append(("pairs_odd", tok_odd))

    # 4. Variable-length prefix-free escape splits (hi, lo, and data-inferred auto via prequential MDL)
    if total_digits < 12:
        return out

    digit_counts = Counter(ch for seg in digit_segments for ch in seg)
    present_digits = [d for d in "0123456789" if digit_counts[d] / total_digits >= 0.012]
    if not present_digits:
        return out

    eval_cache: Dict[Tuple[str, ...], Tuple[float, Optional[TokenizedCipher]]] = {}

    def eval_prefix_set(pset: Tuple[str, ...]) -> Tuple[float, Optional[TokenizedCipher]]:
        key = tuple(sorted(pset))
        if key in eval_cache:
            return eval_cache[key]
        if not all(digit_counts[d] / total_digits >= 0.012 for d in key):
            eval_cache[key] = (99.0, None)
            return 99.0, None
        segs = _apply_prefix_split(digit_segments, set(key))
        tok = _tokenized_from_segments(segs, f"prefix_split:{''.join(key)}")
        active = sum(1 for t in tok.tokens if t >= 0)
        if active < 10 or tok.vocab_size < 10:
            eval_cache[key] = (99.0, None)
            return 99.0, None
        bpd = _prequential_bits_per_digit(tok.tokens, total_digits)
        eval_cache[key] = (bpd, tok)
        return bpd, tok

    def retag(tok: TokenizedCipher, label: str, pset: Tuple[str, ...]) -> TokenizedCipher:
        return TokenizedCipher(
            tokens=tok.tokens,
            vocab_size=tok.vocab_size,
            vocab_labels=tok.vocab_labels,
            format_detected=f"{label}:{''.join(sorted(pset))}",
            label_to_id=tok.label_to_id,
        )

    hi_pool: List[Tuple[str, ...]] = [
        ("9",),
        ("8", "9"),
        ("7", "8", "9"),
        ("6", "7", "8", "9"),
        ("0", "9"),
        ("0", "8", "9"),
        ("0", "7", "8", "9"),
    ]
    lo_pool: List[Tuple[str, ...]] = [
        ("0",),
        ("1",),
        ("0", "1"),
        ("1", "2"),
        ("0", "1", "2"),
        ("1", "2", "3"),
        ("0", "1", "2", "3"),
        ("1", "2", "3", "4"),
    ]

    best_hi: Tuple[float, Optional[Tuple[str, ...]], Optional[TokenizedCipher]] = (99.0, None, None)
    for cand in hi_pool:
        bpd, tok = eval_prefix_set(cand)
        if tok is not None and bpd < best_hi[0]:
            best_hi = (bpd, tuple(sorted(cand)), tok)

    best_lo: Tuple[float, Optional[Tuple[str, ...]], Optional[TokenizedCipher]] = (99.0, None, None)
    for cand in lo_pool:
        bpd, tok = eval_prefix_set(cand)
        if tok is not None and bpd < best_lo[0]:
            best_lo = (bpd, tuple(sorted(cand)), tok)

    emitted_sets: Set[Tuple[str, ...]] = set()
    if best_hi[2] is not None and best_hi[1] is not None:
        out.append(("prefix_split_hi", retag(best_hi[2], "prefix_split_hi", best_hi[1])))
        emitted_sets.add(best_hi[1])
    if best_lo[2] is not None and best_lo[1] is not None and best_lo[1] not in emitted_sets:
        out.append(("prefix_split_lo", retag(best_lo[2], "prefix_split_lo", best_lo[1])))
        emitted_sets.add(best_lo[1])

    # General data-driven MDL search over all 1-digit, 2-digit, and beam-extended 3-digit prefix sets
    # so arbitrary non-contiguous escape sets (e.g. {2, 7}) are inferred accurately too.
    scored_pairs: List[Tuple[float, Tuple[str, ...], TokenizedCipher]] = []
    for k in (1, 2):
        for comb in combinations(present_digits, k):
            bpd, tok = eval_prefix_set(comb)
            if tok is not None:
                scored_pairs.append((bpd, tuple(sorted(comb)), tok))
    scored_pairs.sort(key=lambda x: x[0])

    # Beam-extend top 8 pairs by adding a 3rd digit
    beam_triples: List[Tuple[float, Tuple[str, ...], TokenizedCipher]] = list(scored_pairs)
    seen_triples: Set[Tuple[str, ...]] = set()
    for _, pair, _ in [x for x in scored_pairs if len(x[1]) == 2][:8]:
        for d in present_digits:
            if d in pair:
                continue
            tr = tuple(sorted(pair + (d,)))
            if tr in seen_triples:
                continue
            seen_triples.add(tr)
            bpd, tok = eval_prefix_set(tr)
            if tok is not None:
                beam_triples.append((bpd, tr, tok))
    beam_triples.sort(key=lambda x: x[0])

    for bpd, pset, tok in beam_triples:
        if pset not in emitted_sets:
            out.append(("prefix_split_auto", retag(tok, "prefix_split_auto", pset)))
            emitted_sets.add(pset)
            break

    # 5. Parity-resynchronizing strategies for null-interrupted 2-digit streams (e.g. Capilupi 1544/1546)
    # 5a. Line/whitespace-reset 2-digit pairs (if raw input had multiple whitespace-separated blocks)
    ws_blocks = [re.sub(r"\D+", "", b) for b in re.split(r"[\n\r|?]+", norm)]
    ws_blocks = [b for b in ws_blocks if len(b) >= 2]
    if len(ws_blocks) >= 2:
        lr_segs = [[b[i : i + 2] for i in range(0, len(b) - (len(b) % 2), 2)] for b in ws_blocks]
        tok_lr = _tokenized_from_segments(lr_segs, "pairs_line_reset")
        if tok_lr.tokens and tok_lr.tokens != tok_even.tokens:
            out.append(("pairs_line_reset", tok_lr))

    # 5b. Single-digit null/delimiter anchor strip: test whether removing a rare digit (1..15% freq)
    # restores clean 2-digit pairing (low prequential bigram MDL per remaining digit)
    best_anchor: Tuple[float, Optional[str], Optional[TokenizedCipher]] = (
        _prequential_bits_per_digit(tok_even.tokens, total_digits),
        None,
        None,
    )
    for d in present_digits:
        frac = digit_counts[d] / total_digits
        if not (0.015 <= frac <= 0.16):
            continue
        stripped_segs: List[List[str]] = []
        rem_digits = 0
        for seg in digit_segments:
            for chunk in seg.split(d):
                if len(chunk) >= 2:
                    rem_digits += len(chunk) - (len(chunk) % 2)
                    stripped_segs.append([chunk[i : i + 2] for i in range(0, len(chunk) - (len(chunk) % 2), 2)])
        if rem_digits < int(0.65 * total_digits):
            continue
        tok_a = _tokenized_from_segments(stripped_segs, f"anchor_strip_pairs:{d}")
        active_a = sum(1 for t in tok_a.tokens if t >= 0)
        if active_a >= 12 and tok_a.vocab_size >= 10:
            bpd_a = _prequential_bits_per_digit(tok_a.tokens, rem_digits)
            if bpd_a < best_anchor[0] - 0.04:
                best_anchor = (bpd_a, d, tok_a)
    if best_anchor[2] is not None:
        out.append(("anchor_strip_pairs", best_anchor[2]))

    return out


def generate_superscript_tokenizations(raw_tokens: Sequence[str], keep_gaps: bool = True) -> List[Tuple[str, TokenizedCipher]]:
    """Standardized 4-mode tokenization sweep for Renaissance ciphers with superscript modifiers (e.g. `m^o`, `r^~`).

    Modes emitted:
      - `base_only`: strip superscripts (`m^o` -> `m`)
      - `distinct_sup`: treat each base+superscript pair as a distinct symbol (`m^o` != `m`)
      - `expand_post`: emit `[base, SUP_<mark>]` (matches consonant+vowel superscript convention, e.g. `m^o = mo`)
      - `expand_pre`: emit `[SUP_<mark>, base]`
    """
    out: List[Tuple[str, TokenizedCipher]] = []
    for mode in ("base_only", "distinct_sup", "expand_post", "expand_pre"):
        segs: List[List[str]] = [[]]
        for raw in raw_tokens:
            t = str(raw).strip()
            if not t:
                continue
            if t.lower() in GAP_MARKERS:
                if keep_gaps and segs[-1]:
                    segs.append([])
                continue
            if "^" not in t:
                segs[-1].append(t)
                continue
            base, sup = t.split("^", 1)
            if mode == "base_only":
                if base:
                    segs[-1].append(base)
            elif mode == "distinct_sup":
                segs[-1].append(t)
            elif mode == "expand_post":
                if base:
                    segs[-1].append(base)
                if sup:
                    segs[-1].append(f"SUP_{sup}")
            elif mode == "expand_pre":
                if sup:
                    segs[-1].append(f"SUP_{sup}")
                if base:
                    segs[-1].append(base)
        tok = _tokenized_from_segments([s for s in segs if s], f"superscript:{mode}")
        if tok.tokens:
            out.append((mode, tok))
    return out


# ---------------------------------------------------------------------------
# Reference encryptors for ground-truth calibration & stress tests
# ---------------------------------------------------------------------------

def clean_az(text: str, alpha_25: bool = False) -> str:
    out = []
    for ch in text.upper():
        if "A" <= ch <= "Z":
            if alpha_25 and ch == "J":
                ch = "I"
            out.append(ch)
    return "".join(out)


def encrypt_mono(plaintext: str, seed: int = 1) -> Tuple[str, Dict[str, str]]:
    rng = random.Random(seed)
    pt = clean_az(plaintext)
    alpha = [chr(ord("A") + i) for i in range(26)]
    perm = list(alpha)
    rng.shuffle(perm)
    enc_map = dict(zip(alpha, perm))
    ct = "".join(enc_map[c] for c in pt)
    dec_map = {v: k for k, v in enc_map.items()}
    return ct, dec_map


def encrypt_homophonic(
    plaintext: str,
    total_symbols: int = 55,
    seed: int = 2,
    null_rate: float = 0.0,
    n_null_syms: int = 0,
    codeword_rate: float = 0.0,
    n_codewords: int = 0,
) -> Tuple[List[str], Dict[str, str], List[int]]:
    """Encrypt plaintext into a homophonic/nomenclator numeric token stream.

    Returns (cipher_tokens, true_sym_to_pt_map, non_null_mask_positions).
    """
    rng = random.Random(seed)
    pt = clean_az(plaintext)
    counts = {chr(ord("A") + i): 0 for i in range(26)}
    for c in pt:
        counts[c] += 1
    total = max(1, len(pt))

    # Allocate homophones roughly proportional to letter frequency (flattening frequencies!)
    alloc = {c: 1 for c in counts}
    extra = max(0, total_symbols - 26)
    ranked = sorted(counts.keys(), key=lambda c: counts[c], reverse=True)
    for _ in range(extra):
        # Assign next homophone to letter with highest frequency-per-allocated-symbol
        best_c = max(ranked, key=lambda c: counts[c] / alloc[c])
        alloc[best_c] += 1

    sym_pool = [f"{i:03d}" for i in range(10, 10 + total_symbols + n_null_syms + n_codewords)]
    rng.shuffle(sym_pool)
    idx = 0
    letter_to_syms: Dict[str, List[str]] = {}
    true_map: Dict[str, str] = {}
    for c in sorted(alloc.keys()):
        syms = sym_pool[idx : idx + alloc[c]]
        idx += alloc[c]
        letter_to_syms[c] = syms
        for s in syms:
            true_map[s] = c

    null_syms = sym_pool[idx : idx + n_null_syms]
    idx += n_null_syms
    for s in null_syms:
        true_map[s] = "NULL"

    cw_syms = sym_pool[idx : idx + n_codewords]
    for s in cw_syms:
        true_map[s] = "NULL"  # rare unmapped nomenclator codewords

    # Round-robin / randomized homophone emission to flatten ciphertext frequencies realistically
    rr = {c: 0 for c in letter_to_syms}
    out_toks: List[str] = []
    pt_positions: List[int] = []
    for ch in pt:
        if null_syms and rng.random() < null_rate:
            out_toks.append(rng.choice(null_syms))
        if cw_syms and rng.random() < codeword_rate:
            out_toks.append(rng.choice(cw_syms))
        syms = letter_to_syms[ch]
        if rng.random() < 0.7:
            s = syms[rr[ch] % len(syms)]
            rr[ch] += 1
        else:
            s = rng.choice(syms)
        pt_positions.append(len(out_toks))
        out_toks.append(s)
    return out_toks, true_map, pt_positions


def encrypt_vigenere(plaintext: str, key: str, beaufort: bool = False) -> str:
    pt = clean_az(plaintext)
    k = [ord(c) - ord("A") for c in clean_az(key)]
    out = []
    for i, ch in enumerate(pt):
        p = ord(ch) - ord("A")
        kv = k[i % len(k)]
        c = (kv - p) % 26 if beaufort else (p + kv) % 26
        out.append(chr(ord("A") + c))
    return "".join(out)


def encrypt_porta(plaintext: str, key: str) -> str:
    """Standard 26-letter reciprocal Della Porta cipher (13 rows A-M <-> N-Z)."""
    pt = clean_az(plaintext)
    rows = [(ord(c) - ord("A")) // 2 for c in clean_az(key)]
    out = []
    for i, ch in enumerate(pt):
        p = ord(ch) - ord("A")
        r = rows[i % len(rows)]
        c = (13 + (p + r) % 13) if p < 13 else ((p - 13 - r) % 13)
        out.append(chr(ord("A") + c))
    return "".join(out)


def encrypt_autokey(plaintext: str, primer: str, beaufort: bool = False) -> str:
    """Plaintext-feedback Autokey Vigenere / Beaufort cipher."""
    pt = clean_az(plaintext)
    pr = [ord(c) - ord("A") for c in clean_az(primer)]
    out = []
    for i, ch in enumerate(pt):
        p = ord(ch) - ord("A")
        kv = pr[i] if i < len(pr) else (ord(pt[i - len(pr)]) - ord("A"))
        c = (kv - p) % 26 if beaufort else (p + kv) % 26
        out.append(chr(ord("A") + c))
    return "".join(out)


def encrypt_syllabary(
    plaintext: str,
    syllables: Sequence[str],
    *,
    seed: int = 7,
    null_rate: float = 0.0,
    n_null_syms: int = 0,
    syl_use_prob: float = 0.85,
) -> Tuple[List[str], Dict[str, str]]:
    """Encrypt plaintext with a Renaissance mixed letter + syllable + optional null cipher.

    Returns (token_list, true_sym_to_string_map).
    """
    rng = random.Random(seed)
    pt = clean_az(plaintext)
    syls = sorted({clean_az(s) for s in syllables if len(clean_az(s)) >= 2}, key=len, reverse=True)
    alpha = [chr(ord("A") + i) for i in range(26)]
    total_syms = len(alpha) + len(syls) + n_null_syms
    pool = [f"{i:03d}" for i in range(10, 10 + total_syms)]
    rng.shuffle(pool)

    str_to_sym: Dict[str, str] = {}
    true_map: Dict[str, str] = {}
    idx = 0
    for ch in alpha:
        str_to_sym[ch] = pool[idx]
        true_map[pool[idx]] = ch
        idx += 1
    for syl in syls:
        str_to_sym[syl] = pool[idx]
        true_map[pool[idx]] = syl
        idx += 1
    null_syms = pool[idx : idx + n_null_syms]
    for ns in null_syms:
        true_map[ns] = "NULL"

    out: List[str] = []
    i = 0
    n = len(pt)
    while i < n:
        if null_syms and rng.random() < null_rate:
            out.append(rng.choice(null_syms))
        matched = False
        if rng.random() < syl_use_prob:
            for syl in syls:
                if pt.startswith(syl, i):
                    out.append(str_to_sym[syl])
                    i += len(syl)
                    matched = True
                    break
        if not matched:
            out.append(str_to_sym[pt[i]])
            i += 1
    return out, true_map


def encrypt_columnar(plaintext: str, perm: Sequence[int]) -> str:
    pt = clean_az(plaintext)
    W = len(perm)
    out = []
    for col in perm:
        for pos in range(col, len(pt), W):
            out.append(pt[pos])
    return "".join(out)


def encrypt_double_columnar(plaintext: str, perm1: Sequence[int], perm2: Sequence[int]) -> str:
    return encrypt_columnar(encrypt_columnar(plaintext, perm1), perm2)


def _grid_from_seed(seed: int) -> Tuple[List[str], Dict[str, Tuple[int, int]]]:
    rng = random.Random(seed)
    alpha = [c for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ"]
    rng.shuffle(alpha)
    pos = {ch: (i // 5, i % 5) for i, ch in enumerate(alpha)}
    return alpha, pos


def prepare_playfair_plaintext(plaintext: str) -> str:
    pt = clean_az(plaintext, alpha_25=True)
    out = []
    i = 0
    while i < len(pt):
        a = pt[i]
        if i + 1 >= len(pt):
            out.append(a)
            out.append("X" if a != "X" else "Z")
            break
        b = pt[i + 1]
        if a == b:
            out.append(a)
            out.append("X" if a != "X" else "Z")
            i += 1
        else:
            out.append(a)
            out.append(b)
            i += 2
    return "".join(out)


def encrypt_playfair(plaintext: str, seed: int = 11) -> Tuple[str, str, str]:
    pt = prepare_playfair_plaintext(plaintext)
    sq, pos = _grid_from_seed(seed)
    ct = []
    for i in range(0, len(pt), 2):
        r1, c1 = pos[pt[i]]
        r2, c2 = pos[pt[i + 1]]
        if r1 == r2:
            ct.append(sq[r1 * 5 + (c1 + 1) % 5])
            ct.append(sq[r2 * 5 + (c2 + 1) % 5])
        elif c1 == c2:
            ct.append(sq[((r1 + 1) % 5) * 5 + c1])
            ct.append(sq[((r2 + 1) % 5) * 5 + c2])
        else:
            ct.append(sq[r1 * 5 + c2])
            ct.append(sq[r2 * 5 + c1])
    return "".join(ct), pt, "".join(sq)


def encrypt_doppelkasten(plaintext: str, seed1: int = 21, seed2: int = 22) -> Tuple[str, str, str, str]:
    pt = clean_az(plaintext, alpha_25=True)
    if len(pt) % 2 == 1:
        pt += "X"
    sqL, posL = _grid_from_seed(seed1)
    sqR, posR = _grid_from_seed(seed2)
    ct = []
    for i in range(0, len(pt), 2):
        r1, c1 = posL[pt[i]]
        r2, c2 = posR[pt[i + 1]]
        if r1 != r2:
            ct.append(sqR[r1 * 5 + c2])
            ct.append(sqL[r2 * 5 + c1])
        else:
            ct.append(sqR[r1 * 5 + (c1 + 1) % 5])
            ct.append(sqL[r1 * 5 + (c2 + 1) % 5])
    return "".join(ct), pt, "".join(sqL), "".join(sqR)
