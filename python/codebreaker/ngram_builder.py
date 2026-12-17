"""Compile plain-text historical corpora into L2-cache-friendly binary .ngm tables.

Binary format CFNGM001 (little-endian):
  Header (64 bytes):
    magic[8]       : b"CFNGM001"
    version        : uint32 (1)
    alpha_size     : uint32 (25, 26, or 27)
    flags          : uint32 (bit0=fold_ij, bit1=fold_uv, bit2=has_space)
    lang[16]       : ASCII null-padded language code
    mean_char_lp   : float32 (expected per-char conditional 4-gram log-prob)
    std_char_lp    : float32 (std dev across 100-char chunks)
    floor_lp       : float32 (minimum log-prob entry)
    reserved[4]    : uint32[4]
  Payload (float32 arrays):
    unigram[A]     : log P(a)
    bigram[A^2]    : log P(b | a)
    trigram[A^3]   : log P(c | a, b)
    quadgram[A^4]  : log P(d | a, b, c)
"""

from __future__ import annotations

import argparse
import array
import math
import os
import struct
import unicodedata
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

MAGIC = b"CFNGM001"
VERSION = 1
FLAG_FOLD_IJ = 1
FLAG_FOLD_UV = 2
FLAG_HAS_SPACE = 4

# Canonical unigram letter distributions (A-Z) for Dirichlet stabilization of sparse corpora
CANONICAL_UNIGRAMS = {
    "en": [
        8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15,
        0.77, 4.03, 2.41, 6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06,
        2.76, 0.98, 2.36, 0.15, 1.97, 0.07,
    ],
    "fr": [
        7.64, 0.90, 3.26, 3.67, 14.72, 1.07, 0.87, 0.74, 7.53, 0.61,
        0.07, 5.46, 2.97, 7.10, 5.80, 2.52, 1.36, 6.69, 7.95, 7.24,
        6.31, 1.84, 0.05, 0.43, 0.13, 0.33,
    ],
    "it": [
        11.75, 0.93, 4.50, 3.74, 11.79, 1.15, 1.64, 0.64, 10.14, 0.01,
        0.01, 6.51, 2.51, 6.88, 9.83, 3.06, 0.51, 6.37, 4.98, 5.62,
        3.01, 2.10, 0.03, 0.01, 0.02, 1.18,
    ],
    "la": [
        8.89, 1.58, 3.99, 2.77, 11.38, 0.93, 1.21, 0.69, 11.44, 0.01,
        0.01, 3.15, 5.38, 6.28, 5.40, 3.03, 1.51, 6.67, 7.60, 8.00,
        8.46, 0.96, 0.01, 0.60, 0.07, 0.01,
    ],
    "de": [
        6.52, 1.89, 3.06, 5.08, 17.40, 1.66, 3.01, 4.76, 7.55, 0.27,
        1.21, 3.44, 2.53, 9.78, 2.51, 0.79, 0.02, 7.00, 7.27, 6.15,
        4.35, 0.67, 1.89, 0.03, 0.04, 1.13,
    ],
    "es": [
        12.53, 1.42, 4.68, 5.86, 13.68, 0.69, 1.01, 0.70, 6.25, 0.44,
        0.02, 4.97, 3.15, 6.71, 8.68, 2.51, 0.88, 6.87, 7.98, 4.63,
        3.93, 0.90, 0.01, 0.22, 0.90, 0.52,
    ],
}

# High-signal canonical bigrams per language to reinforce sparse starter corpora
CANONICAL_BIGRAMS = {
    "en": "TH HE IN ER AN RE ON AT EN ND TI ES OR TE OF ED IS IT AL AR ST TO NT NG SE HA AS OU IO LE VE CO ME DE HI RI RO IC NE EA RA CE LI CH LL BE MA SI OM UR",
    "fr": "ES LE DE EN RE NT ON ER TE EL AN SE ET LA AI IT ME OU EM IE QU NE UR DE UN CE IL CO US EU NS TI RI PAR POUR QUE LES DES UNE DANS PLUS AVEC SUR",
    "it": "ER ES ON RE EL EN DE DI TI TO LA AN IN RA CO NO RI NE CH AL LE TA TE AT SI AR LI OR CI RO NI CHE PER CON NON DEL UNA NEL DAL SONO",
    "la": "UM IS US IT ER NT EM AM ES EN AT IN QU RE TE TI OR AR OS UN NE ET SE AL AN IA RI NI ST CI QUE EST NON CUM SED PRO PER AUT",
    "de": "EN ER CH DE EI TE IN ND IE GE ST NE BE ES UN RE AN HE AU NG SE DI ICH EIN DER DIE UND DAS DEN VON MIT NICHT SICH SCH",
    "es": "DE EN ES EL LA OS AS ER RA RE AN AR ON OR NT AD AL CO SE DO CI TA TE IO UE UN NO LE LO QUE LOS LAS DEL POR CON UNA PARA",
}


def fold_char(ch: str, fold_ij: bool = False, fold_uv: bool = False, keep_space: bool = False) -> int:
    """Map Unicode character to alphabet index, or -1 if ignored."""
    if ch.isspace():
        return 26 if keep_space else -1
    # Transliterate common European ligatures/umlauts before NFD strip
    if ch in ("ß", "ẞ"):
        return -2  # handled by normalize_text
    decomp = unicodedata.normalize("NFKD", ch)
    base = "".join(c for c in decomp if not unicodedata.combining(c))
    if not base:
        return -1
    c = base[0].upper()
    if "A" <= c <= "Z":
        if fold_uv and c == "V":
            c = "U"
        if fold_ij:
            if c == "J":
                c = "I"
            idx = ord(c) - ord("A")
            if idx > 9:  # past J
                idx -= 1
            return idx
        return ord(c) - ord("A")
    return -1


def normalize_text(text: str, alpha_size: int = 26, fold_ij: bool = False, fold_uv: bool = False) -> List[int]:
    """Normalize text into a flat list of integer alphabet indices."""
    keep_space = alpha_size == 27
    if alpha_size == 25:
        fold_ij = True
    text = (
        text.replace("ß", "ss")
        .replace("ẞ", "SS")
        .replace("æ", "ae")
        .replace("Æ", "AE")
        .replace("œ", "oe")
        .replace("Œ", "OE")
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("Ä", "AE")
        .replace("Ö", "OE")
        .replace("Ü", "UE")
    )
    out: List[int] = []
    prev_space = True
    for ch in text:
        idx = fold_char(ch, fold_ij=fold_ij, fold_uv=fold_uv, keep_space=keep_space)
        if idx < 0:
            continue
        if keep_space and idx == 26:
            if not prev_space:
                out.append(26)
                prev_space = True
        else:
            out.append(idx)
            prev_space = False
    return out


def _english_dict_supplement(alpha_size: int, fold_ij: bool, fold_uv: bool) -> List[List[int]]:
    """Optionally harvest common English words & connectives from macOS /usr/share/dict."""
    words_path = Path("/usr/share/dict/words")
    conn_path = Path("/usr/share/dict/connectives")
    if not words_path.exists():
        return []
    connectives: List[str] = []
    if conn_path.exists():
        connectives = [w.strip() for w in conn_path.read_text(encoding="utf-8", errors="ignore").splitlines() if w.strip().isalpha()]
    if not connectives:
        connectives = ["the", "and", "of", "to", "in", "that", "is", "for", "with", "as", "by", "on", "from", "at", "which", "be", "not", "this", "have", "or"]

    # Select clean lowercase common-length words (avoiding bizarre rare/proper nouns)
    common_words: List[str] = []
    with words_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.strip()
            if 3 <= len(w) <= 10 and w.islower() and w.isalpha():
                common_words.append(w)

    # Stride-sample ~12,000 varied words glued with frequent function words to enrich cross-word & stem 3/4-grams
    step = max(1, len(common_words) // 12000)
    sampled = common_words[::step]
    chunks: List[str] = []
    n_conn = len(connectives)
    for i, w in enumerate(sampled):
        c1 = connectives[(i * 7) % n_conn]
        c2 = connectives[(i * 13 + 3) % n_conn]
        chunks.append(f"{c1} {w} {c2}")
    joined = " ".join(chunks)
    return [normalize_text(joined, alpha_size=alpha_size, fold_ij=fold_ij, fold_uv=fold_uv)]


def build_ngram_model(
    sequences: Sequence[Tuple[List[int], float]],
    alpha_size: int,
    lang: str,
    fold_ij: bool = False,
    fold_uv: bool = False,
) -> Tuple[bytes, dict]:
    """Build interpolated conditional 1/2/3/4-gram log-prob tables and serialize to CFNGM001."""
    A = alpha_size
    A2 = A * A
    A3 = A2 * A
    A4 = A3 * A

    c1 = [0.0] * A
    c2 = [0.0] * A2
    c3 = [0.0] * A3
    c4 = [0.0] * A4

    # Track context totals & unique followers for Witten-Bell style adaptive backoff
    tot1 = 0.0
    for seq, weight in sequences:
        n = len(seq)
        if n == 0 or weight <= 0.0:
            continue
        for i in range(n):
            a = seq[i]
            c1[a] += weight
            tot1 += weight
            if i >= 1:
                c2[seq[i - 1] * A + a] += weight
            if i >= 2:
                c3[(seq[i - 2] * A + seq[i - 1]) * A + a] += weight
            if i >= 3:
                c4[((seq[i - 3] * A + seq[i - 2]) * A + seq[i - 1]) * A + a] += weight

    # Canonical unigram prior stabilization (stronger weight only when corpus is small)
    canon = CANONICAL_UNIGRAMS.get(lang[:2].lower())
    prior1 = [1.0 / A] * A
    if canon is not None:
        raw = list(canon)
        if A == 25:
            raw[8] += raw[9]  # merge J into I
            raw.pop(9)
        elif A == 27:
            raw.append(16.0)  # space frequency ~14-16%
        s = sum(raw)
        prior1 = [x / s for x in raw]

    # Add gentle canonical prior pseudo-counts (adaptive: fades automatically for large corpora)
    prior_strength = max(20.0, min(600.0, tot1 * 0.08))
    p1 = [0.0] * A
    denom1 = tot1 + prior_strength
    for a in range(A):
        p1[a] = max(1e-7, (c1[a] + prior_strength * prior1[a]) / denom1)

    # Canonical bigram gentle reinforcement for small starter corpora (<50k chars)
    if tot1 < 50000 and lang[:2].lower() in CANONICAL_BIGRAMS:
        bg_tokens = CANONICAL_BIGRAMS[lang[:2].lower()].split()
        boost = max(0.5, min(6.0, 2500.0 / max(500.0, tot1)))
        for tok in bg_tokens:
            seq_b = normalize_text(tok, alpha_size=A, fold_ij=fold_ij, fold_uv=fold_uv)
            for i in range(len(seq_b) - 1):
                c2[seq_b[i] * A + seq_b[i + 1]] += boost
            for i in range(len(seq_b) - 2):
                c3[(seq_b[i] * A + seq_b[i + 1]) * A + seq_b[i + 2]] += boost * 0.5

    # Order 2: conditional P(b | a) interpolated with P1(b)
    p2 = [0.0] * A2
    for a in range(A):
        base = a * A
        ctx_tot = 0.0
        uniq = 0
        for b in range(A):
            v = c2[base + b]
            if v > 0.0:
                ctx_tot += v
                uniq += 1
        if ctx_tot <= 0.0:
            for b in range(A):
                p2[base + b] = p1[b]
        else:
            lam = ctx_tot / (ctx_tot + 2.0 * uniq + 5.0)
            inv_tot = 1.0 / ctx_tot
            for b in range(A):
                p2[base + b] = lam * (c2[base + b] * inv_tot) + (1.0 - lam) * p1[b]

    # Order 3: conditional P(c | a, b) interpolated with P2(c | b)
    p3 = [0.0] * A3
    for a in range(A):
        for b in range(A):
            ab = a * A + b
            base = ab * A
            b_base = b * A
            ctx_tot = 0.0
            uniq = 0
            for c in range(A):
                v = c3[base + c]
                if v > 0.0:
                    ctx_tot += v
                    uniq += 1
            if ctx_tot <= 0.0:
                for c in range(A):
                    p3[base + c] = p2[b_base + c]
            else:
                lam = ctx_tot / (ctx_tot + 2.5 * uniq + 6.0)
                inv_tot = 1.0 / ctx_tot
                for c in range(A):
                    p3[base + c] = lam * (c3[base + c] * inv_tot) + (1.0 - lam) * p2[b_base + c]

    # Order 4: conditional P(d | a, b, c) interpolated with P3(d | b, c)
    # Build log-probabilities directly into float32 arrays
    lp1 = array.array("f", (math.log(max(1e-8, x)) for x in p1))
    lp2 = array.array("f", (math.log(max(1e-8, x)) for x in p2))
    lp3 = array.array("f", (math.log(max(1e-8, x)) for x in p3))
    lp4 = array.array("f", [0.0]) * A4

    min_lp = 0.0
    for a in range(A):
        for b in range(A):
            for c in range(A):
                abc = (a * A + b) * A + c
                base = abc * A
                bc_base = (b * A + c) * A
                ctx_tot = 0.0
                uniq = 0
                for d in range(A):
                    v = c4[base + d]
                    if v > 0.0:
                        ctx_tot += v
                        uniq += 1
                if ctx_tot <= 0.0:
                    for d in range(A):
                        val = lp3[bc_base + d]
                        lp4[base + d] = val
                        if val < min_lp:
                            min_lp = val
                else:
                    lam = ctx_tot / (ctx_tot + 3.0 * uniq + 8.0)
                    inv_tot = 1.0 / ctx_tot
                    one_minus = 1.0 - lam
                    for d in range(A):
                        prob = lam * (c4[base + d] * inv_tot) + one_minus * p3[bc_base + d]
                        val = math.log(max(1e-8, prob))
                        lp4[base + d] = val
                        if val < min_lp:
                            min_lp = val

    # Calibrate expected per-character log-prob on primary sequence (held-out style cross-entropy estimate)
    primary_seq = sequences[0][0]
    chunk_scores: List[float] = []
    # Leave-small-discount empirical calibration using 100-char chunks + slight generalization offset
    chunk_len = 100
    for start in range(0, max(1, len(primary_seq) - chunk_len + 1), chunk_len):
        sub = primary_seq[start : start + chunk_len]
        if len(sub) < 20:
            continue
        s = lp1[sub[0]] + lp2[sub[0] * A + sub[1]] + lp3[(sub[0] * A + sub[1]) * A + sub[2]]
        for i in range(3, len(sub)):
            s += lp4[((sub[i - 3] * A + sub[i - 2]) * A + sub[i - 1]) * A + sub[i]]
        chunk_scores.append(s / len(sub))

    if chunk_scores:
        raw_mean = sum(chunk_scores) / len(chunk_scores)
        var = sum((x - raw_mean) ** 2 for x in chunk_scores) / max(1, len(chunk_scores) - 1)
        std_lp = max(0.08, math.sqrt(var))
        # Apply gentle unseen-text generalization shift when corpus < 200k chars
        gen_shift = -0.32 if tot1 < 25000 else (-0.15 if tot1 < 150000 else -0.05)
        mean_lp = raw_mean + gen_shift
    else:
        mean_lp = -2.25
        std_lp = 0.18

    flags = 0
    if fold_ij or A == 25:
        flags |= FLAG_FOLD_IJ
    if fold_uv:
        flags |= FLAG_FOLD_UV
    if A == 27:
        flags |= FLAG_HAS_SPACE

    lang_bytes = lang.encode("ascii", errors="ignore")[:15].ljust(16, b"\x00")
    header = struct.pack(
        "<8sIII16sfff4I",
        MAGIC,
        VERSION,
        A,
        flags,
        lang_bytes,
        float(mean_lp),
        float(std_lp),
        float(min_lp),
        0, 0, 0, 0,
    )
    assert len(header) == 64

    blob = header + lp1.tobytes() + lp2.tobytes() + lp3.tobytes() + lp4.tobytes()
    meta = {
        "lang": lang,
        "alpha_size": A,
        "flags": flags,
        "tokens_trained": int(tot1),
        "mean_char_lp": round(mean_lp, 4),
        "std_char_lp": round(std_lp, 4),
        "floor_lp": round(min_lp, 4),
        "size_bytes": len(blob),
    }
    return blob, meta


def build_from_file(
    corpus_path: Path,
    out_path: Path,
    lang: str,
    alpha_size: int = 26,
    fold_ij: bool = False,
    fold_uv: bool = False,
    use_dict_supplement: bool = False,
) -> dict:
    text = corpus_path.read_text(encoding="utf-8", errors="ignore")
    main_seq = normalize_text(text, alpha_size=alpha_size, fold_ij=fold_ij, fold_uv=fold_uv)
    seqs: List[Tuple[List[int], float]] = [(main_seq, 1.0)]
    if use_dict_supplement and lang.startswith("en"):
        for dseq in _english_dict_supplement(alpha_size, fold_ij, fold_uv):
            # Keep dictionary blend modest (~18% total weight) so running-prose cross-word stats dominate
            w = min(0.25, max(0.05, (len(main_seq) * 0.22) / max(1, len(dseq))))
            seqs.append((dseq, w))
    blob, meta = build_ngram_model(seqs, alpha_size=alpha_size, lang=lang, fold_ij=fold_ij, fold_uv=fold_uv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(blob)
    return meta


def build_defaults(corpora_dir: Path, out_dir: Path) -> List[dict]:
    specs = [
        ("en", "en.txt", 26, False, False, True, "en_26.ngm"),
        ("en", "en.txt", 25, True, False, True, "en_25.ngm"),
        ("fr", "fr.txt", 26, False, False, False, "fr_26.ngm"),
        ("it", "it.txt", 26, False, False, False, "it_26.ngm"),
        ("la", "la.txt", 26, False, False, False, "la_26.ngm"),
        ("la", "la.txt", 25, True, False, False, "la_25.ngm"),
        ("de", "de.txt", 26, False, False, False, "de_26.ngm"),
        ("es", "es.txt", 26, False, False, False, "es_26.ngm"),
    ]
    results = []
    for lang, fname, alpha, fij, fuv, use_dict, out_name in specs:
        cpath = corpora_dir / fname
        if not cpath.exists():
            continue
        meta = build_from_file(
            cpath,
            out_dir / out_name,
            lang=lang,
            alpha_size=alpha,
            fold_ij=fij,
            fold_uv=fuv,
            use_dict_supplement=use_dict,
        )
        meta["file"] = str(out_dir / out_name)
        results.append(meta)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Build binary .ngm n-gram models for CodeBreaker.")
    parser.add_argument("--build-defaults", action="store_true", help="Compile all built-in language models")
    parser.add_argument("--corpora-dir", type=Path, default=Path("models/corpora"))
    parser.add_argument("--out-dir", type=Path, default=Path("models"))
    parser.add_argument("--corpus", type=Path, help="Single input UTF-8 corpus file")
    parser.add_argument("--lang", type=str, default="en")
    parser.add_argument("--alpha", type=int, default=26, choices=[25, 26, 27])
    parser.add_argument("--fold-ij", action="store_true")
    parser.add_argument("--fold-uv", action="store_true")
    parser.add_argument("--out", type=Path, help="Output .ngm path (with --corpus)")
    args = parser.parse_args()

    if args.build_defaults:
        res = build_defaults(args.corpora_dir, args.out_dir)
        for m in res:
            print(
                f"Built {m['file']}: lang={m['lang']} A={m['alpha_size']} "
                f"tokens={m['tokens_trained']} mean_lp={m['mean_char_lp']:.3f} "
                f"({m['size_bytes']/1e6:.2f} MB)"
            )
    elif args.corpus and args.out:
        m = build_from_file(
            args.corpus,
            args.out,
            lang=args.lang,
            alpha_size=args.alpha,
            fold_ij=args.fold_ij,
            fold_uv=args.fold_uv,
            use_dict_supplement=False,
        )
        print(f"Built {args.out}: {m}")
    else:
        parser.error("Specify --build-defaults or both --corpus and --out.")


if __name__ == "__main__":
    main()
