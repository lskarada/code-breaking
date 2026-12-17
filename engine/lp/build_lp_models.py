#!/usr/bin/env python3
"""Build L2-cache-resident 29-rune 4-gram models, exact 29-rune word dictionary,
serialized LP sections, and Stream 1/2 binary corpora for build/codebreaker_lp."""

from __future__ import annotations

import json
import math
import os
import re
import struct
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

MODEL_DIR = "data/liber_primus/models"
os.makedirs(MODEL_DIR, exist_ok=True)


def strip_gutenberg_header(text: str) -> str:
    m1 = re.search(r"\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", text, re.IGNORECASE)
    if m1:
        text = text[m1.end() :]
    m2 = re.search(r"\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*", text, re.IGNORECASE)
    if m2:
        text = text[: m2.start()]
    return text


def english_to_runes_nodigraph(text: str) -> List[int]:
    """26-letter-in-29-rune encoding (no digraph contraction; Q->C, K->C, V->U, Z->S)."""
    lut = {
        "F": 0, "U": 1, "V": 1, "O": 3, "R": 4, "C": 5, "K": 5, "Q": 5,
        "G": 6, "W": 7, "H": 8, "N": 9, "I": 10, "J": 11, "P": 13, "X": 14,
        "S": 15, "Z": 15, "T": 16, "B": 17, "E": 18, "M": 19, "L": 20, "D": 23,
        "A": 24, "Y": 26,
    }
    s = text.upper()
    out: List[int] = []
    for ch in s:
        if ch in lut:
            out.append(lut[ch])
        else:
            if out and out[-1] != -1:
                out.append(-1)
    return out


def build_4gram_model(seq: Sequence[int], out_path: str, tag: str) -> Dict[str, float]:
    """Build Kneser-Ney / Witten-Bell smoothed 29-rune 1..4-gram log-prob tables.
    Binary format:
      magic[8] = 'LPNGM029'
      uint32 alpha=29, float mean_lp, float std_lp, float floor_lp
      float lp1[29], lp_start[29], lp2[29*29], lp3[29^3], lp4[29^4]
    Total size: ~2.93 MB (fits completely inside Apple Silicon 12-16 MB L2 cache!).
    """
    A = 29
    A2 = A * A
    A3 = A2 * A
    A4 = A3 * A

    c1 = [0] * A
    c_start = [0] * A
    c2 = [0] * A2
    c3 = [0] * A3
    c4 = [0] * A4

    # Track context window resetting across -1 (word boundary) for clean word-respecting n-grams
    # ALSO track continuous stream n-grams? Wait: in Cicada LP, word boundaries are KNOWN!
    # Wait: cross-word 4-grams STILL carry huge English signal (e.g. "OF THE", "IN THE", "TO THE", "THAT IS")!
    # Let's build BOTH: continuous 4-gram (ignoring -1) for maximum signal across short words like "A", "OF", "THE",
    # PLUS word-start unigram `lp_start`!
    run = 0
    ctx1 = 0
    ctx2 = 0
    ctx3 = 0
    prev_sep = True
    n_tok = 0
    for x in seq:
        if x < 0:
            prev_sep = True
            continue
        n_tok += 1
        c1[x] += 1
        if prev_sep:
            c_start[x] += 1
            prev_sep = False
        if run >= 1:
            c2[ctx1 * A + x] += 1
        if run >= 2:
            c3[ctx2 * A + x] += 1
        if run >= 3:
            c4[ctx3 * A + x] += 1
        ctx3 = (ctx2 * A + x) % A3
        ctx2 = (ctx1 * A + x) % A2
        ctx1 = x
        if run < 3:
            run += 1

    # Interpolated add-delta / Jelinek-Mercer smoothed probabilities
    tot1 = sum(c1) + A * 1.0
    p1 = [(c1[i] + 1.0) / tot1 for i in range(A)]
    tot_s = sum(c_start) + A * 1.0
    p_start = [(c_start[i] + 1.0) / tot_s for i in range(A)]

    p2 = [0.0] * A2
    for a in range(A):
        base = a * A
        denom = sum(c2[base : base + A])
        w = denom / (denom + 5.0)
        for b in range(A):
            mle = c2[base + b] / denom if denom > 0 else 0.0
            p2[base + b] = w * mle + (1.0 - w) * p1[b]

    p3 = [0.0] * A3
    for ab in range(A2):
        base = ab * A
        b_idx = ab % A
        denom = sum(c3[base : base + A])
        w = denom / (denom + 8.0)
        p2_off = b_idx * A
        for c in range(A):
            mle = c3[base + c] / denom if denom > 0 else 0.0
            p3[base + c] = w * mle + (1.0 - w) * p2[p2_off + c]

    lp4 = [0.0] * A4
    for abc in range(A3):
        base = abc * A
        bc_idx = abc % A2
        denom = sum(c4[base : base + A])
        w = denom / (denom + 12.0)
        p3_off = bc_idx * A
        for d in range(A):
            mle = c4[base + d] / denom if denom > 0 else 0.0
            prob = w * mle + (1.0 - w) * p3[p3_off + d]
            lp4[base + d] = math.log(max(prob, 1e-9))

    lp1 = [math.log(max(x, 1e-9)) for x in p1]
    lp_start = [math.log(max(x, 1e-9)) for x in p_start]
    lp2 = [math.log(max(x, 1e-9)) for x in p2]
    lp3 = [math.log(max(x, 1e-9)) for x in p3]

    # Calibrate mean/std per char on a held-out chunk (last 20k tokens)
    sample = [x for x in seq[-30000:] if x >= 0]
    vals = []
    for i in range(3, len(sample)):
        idx = ((sample[i - 3] * A + sample[i - 2]) * A + sample[i - 1]) * A + sample[i]
        vals.append(lp4[idx])
    mean_lp = sum(vals) / max(len(vals), 1)
    # Chunk-level std for 200-rune windows
    win_means = []
    for i in range(0, len(vals) - 200, 200):
        win_means.append(sum(vals[i : i + 200]) / 200.0)
    std_lp = math.sqrt(sum((x - mean_lp) ** 2 for x in win_means) / max(len(win_means), 1)) if win_means else 0.2
    floor_lp = min(lp4)

    with open(out_path, "wb") as f:
        f.write(b"LPNGM029")
        f.write(struct.pack("<Ifff", A, mean_lp, std_lp, floor_lp))
        f.write(struct.pack(f"<{A}f", *lp1))
        f.write(struct.pack(f"<{A}f", *lp_start))
        f.write(struct.pack(f"<{A2}f", *lp2))
        f.write(struct.pack(f"<{A3}f", *lp3))
        f.write(struct.pack(f"<{A4}f", *lp4))

    print(f"[model {tag}] tokens={n_tok:,} mean_4g={mean_lp:.4f} std200={std_lp:.4f} floor={floor_lp:.2f} -> {out_path} ({os.path.getsize(out_path)/1e6:.2f} MB)")
    return {"tokens": n_tok, "mean_4g": mean_lp, "std200": std_lp, "floor": floor_lp}


def pack_word_hash(runes: Sequence[int]) -> int:
    """64-bit FNV-1a hash of rune sequence (with length mixed in)."""
    h = 14695981039346656037
    h ^= len(runes)
    h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    for r in runes:
        h ^= (r + 1)
        h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    if h == 0:
        h = 1
    return h


def build_word_dictionary(raw_texts: Sequence[str], out_path: str, mode: str = "cicada") -> int:
    """Build open-addressing 64-bit hash table of 29-rune words with log-freq weights."""
    word_counts: Counter = Counter()
    word_re = re.compile(r"[A-Za-z]+")
    for txt in raw_texts:
        for m in word_re.finditer(txt):
            w = m.group(0)
            if len(w) > 20:
                continue
            r = english_to_runes_29(w) if mode == "cicada" else english_to_runes_nodigraph(w)
            r = [x for x in r if x >= 0]
            if 1 <= len(r) <= 16:
                word_counts[tuple(r)] += 1

    # Add common Cicada 3301 / Liber Primus solved words with extra weight
    if os.path.exists("data/liber_primus/solved_plaintext.txt"):
        with open("data/liber_primus/solved_plaintext.txt", "r", encoding="utf-8") as f:
            slp = f.read()
        for m in word_re.finditer(slp):
            w = m.group(0)
            r = english_to_runes_29(w) if mode == "cicada" else english_to_runes_nodigraph(w)
            r = [x for x in r if x >= 0]
            if 1 <= len(r) <= 16:
                word_counts[tuple(r)] += 50

    # Keep all words appearing >= 2 times (plus all length 1-2 valid English words)
    valid_len1 = {(24,), (10,)}  # A, I
    entries: List[Tuple[int, float]] = []
    tot = sum(word_counts.values())
    for w, cnt in word_counts.items():
        if len(w) == 1 and w not in valid_len1:
            continue
        if cnt < 2 and len(w) <= 3:
            continue
        # Score bonus: positive log-odds over uniform 29^-len
        p_w = cnt / tot
        log_odds = math.log(p_w) + len(w) * math.log(29.0)
        if log_odds > 0.0:
            entries.append((pack_word_hash(w), min(log_odds, 20.0)))

    # Choose power-of-2 table size with load factor <= 0.5
    cap = 1
    while cap < len(entries) * 2 + 16:
        cap <<= 1
    mask = cap - 1
    keys = [0] * cap
    vals = [0.0] * cap
    for h, v in entries:
        slot = h & mask
        while keys[slot] != 0 and keys[slot] != h:
            slot = (slot + 1) & mask
        if keys[slot] == 0:
            keys[slot] = h
            vals[slot] = v
        else:
            vals[slot] = max(vals[slot], v)

    with open(out_path, "wb") as f:
        f.write(b"LPDCT029")
        f.write(struct.pack("<II", cap, len(entries)))
        f.write(struct.pack(f"<{cap}Q", *keys))
        f.write(struct.pack(f"<{cap}f", *vals))

    print(f"[dict {mode}] entries={len(entries):,} cap={cap:,} -> {out_path} ({os.path.getsize(out_path)/1e6:.2f} MB)")
    return len(entries)


def export_lp_binary_and_keywords(raw_texts: Sequence[str]) -> None:
    """Export parsed LP pages & sections to compact JSON/binary for C++20, plus keyword list."""
    pages = parse_master_transcription()
    secs = get_sections(pages)
    # Export clean JSON that our C++20 binary can read trivially (using simple parser or binary format!)
    # Binary format 'LPDAT029':
    #   uint32 n_sections
    #   for each section:
    #     uint32 id_len, char[id_len], uint8 is_solved, uint32 n_runes, uint32 n_pages
    #     int8 runes[n_runes]
    #     uint8 flags[n_runes] (bit0=word_start, bit1=clause_start, bit2=line_start, bit3=para_start, bit4=page_start)
    # Also export individual unsolved pages as targets!
    out_path = os.path.join(MODEL_DIR, "lp_targets.bin")
    targets = []
    # Add all sections
    for sid, _name, _sp, _ep, is_solved in SECTION_DEFS:
        ps = secs.get(sid, [])
        runes: List[int] = []
        flags: List[int] = []
        for p in ps:
            for i, r in enumerate(p.runes):
                f_byte = 0
                if p.word_starts[i]: f_byte |= 1
                if p.clause_starts[i]: f_byte |= 2
                if p.line_starts[i]: f_byte |= 4
                if p.para_starts[i]: f_byte |= 8
                if i == 0: f_byte |= 16
                runes.append(r)
                flags.append(f_byte)
        if runes:
            targets.append((sid, 1 if is_solved else 0, runes, flags))

    # Also add individual pages (LP2 00..55 + solved P00, P71) for per-page sweeps
    for p in pages:
        if not p.runes:
            continue
        pid = f"PAGE_P{p.page_idx:02d}_LP2_{p.lp2_idx:02d}" if p.lp2_idx is not None else f"PAGE_P{p.page_idx:02d}_LP1"
        flags = []
        for i in range(len(p.runes)):
            f_byte = 0
            if p.word_starts[i]: f_byte |= 1
            if p.clause_starts[i]: f_byte |= 2
            if p.line_starts[i]: f_byte |= 4
            if p.para_starts[i]: f_byte |= 8
            if i == 0: f_byte |= 16
            flags.append(f_byte)
        targets.append((pid, 1 if p.is_solved else 0, p.runes, flags))

    # Also add full concatenated unsolved LP2 stream
    all_u_r: List[int] = []
    all_u_f: List[int] = []
    for p in pages:
        if p.is_solved or not p.runes:
            continue
        for i, r in enumerate(p.runes):
            f_byte = (1 if p.word_starts[i] else 0) | (2 if p.clause_starts[i] else 0) | (4 if p.line_starts[i] else 0) | (8 if p.para_starts[i] else 0) | (16 if i == 0 else 0)
            all_u_r.append(r)
            all_u_f.append(f_byte)
    targets.append(("LP2_ALL_UNSOLVED", 0, all_u_r, all_u_f))

    with open(out_path, "wb") as f:
        f.write(b"LPDAT029")
        f.write(struct.pack("<I", len(targets)))
        for name, solved, runes, flags in targets:
            nb = name.encode("ascii")
            f.write(struct.pack("<IBI", len(nb), solved, len(runes)))
            f.write(nb)
            f.write(bytes(runes))
            f.write(bytes(flags))
    print(f"[targets] wrote {len(targets)} sections/pages -> {out_path}")

    # Build curated + top-frequency English & Cicada keyword list (for Stream 2 Vigenere/Autokey/Playfair)
    wc: Counter = Counter()
    word_re = re.compile(r"[A-Za-z]+")
    for txt in raw_texts:
        for m in word_re.finditer(txt):
            w = m.group(0).upper()
            if 2 <= len(w) <= 18:
                wc[w] += 1

    # Add Cicada-specific terms, Latin/Greek/Norse/Runic/Crypto terms, solved LP words, primes spelled out
    cicada_terms = [
        "DIVINITY", "DIUINITY", "CIRCUMFERENCE", "FIRFUMFERENFE", "YAHEOOPYJ", "CICADA",
        "PRIMUS", "LIBER", "LIBERPRIMUS", "INSTAR", "EMERGENCE", "EMERGE", "PILGRIM",
        "TOTIENT", "EULER", "PRIME", "PRIMES", "SACRED", "ENCRYPTED", "WISDOM", "WIDSOM",
        "WARNING", "WELCOME", "KOAN", "COAN", "PARABLE", "INSTRUCTION", "INSTRUCTIAN",
        "SHADOWS", "AETHEREAL", "BUFFERS", "VOID", "UOID", "CARNAL", "OBSCURA", "FORM",
        "MOBIUS", "ANALOG", "MOURNFUL", "CABAL", "INTUS", "CONSUMPTION", "PRESERVATION",
        "ADHERENCE", "DECEPTION", "PRIMALITY", "ENLIGHTENED", "MASTER", "STUDENT",
        "VOICE", "UOICE", "REALITY", "PROGRAM", "TRUTH", "DEATH", "SURFACE", "TUNNELING",
        "JOURNEY", "ILLUSIONS", "CERTAINTY", "STRUGGLE", "SUFFERING", "INNOCENCE",
        "BLAKE", "WILLIAM", "WILLIAMBLAKE", "MABINOGION", "EMERSON", "SELFRELIANCE",
        "NIETZSCHE", "ZARATHUSTRA", "PLATO", "REPUBLIC", "DAODEJING", "TAOTECHING",
        "FUTHORC", "FUTHARK", "GEMATRIA", "GEMATRIAPRIMUS", "RUNES", "ANGLOSAXON",
        "ATBASH", "VIGENERE", "AUTOKEY", "BEAUFORT", "PLAYFAIR", "CAESAR", "CIPHER",
        "CROSSES", "SPIRALS", "BRANCHES", "MAYFLY", "WINGTREE", "CUNEIFORM", "DEADTREE",
        "DEEPWEB", "ONION", "HASH", "SHA512", "PGP", "3301", "1033", "761", "1303",
        "ANEND", "KNOWTHIS", "CNOWTHIS", "QUESTION", "CWESTIAN", "COMMAND", "HOLY",
        "INTELLIGENCE", "DOGMA", "REASON", "WEALTH", "ATTACHED", "DESTROY", "CONSCIOUSNESS",
        "ARBITRARY", "PROFESSOR", "SPECIES", "UNREASONABLE", "UNTO", "YOURSELF",
        "MARRIAGE", "HEAVEN", "HELL", "PROVERBS", "TYGER", "LAMB", "URIZEN", "ALBION",
        "ORION", "TIBERIUS", "AGRIPPA", "TRITHEMIUS", "KYBALION", "HERMES", "GNOSIS",
        "GNOSTIC", "DEMIURGE", "PLENOMA", "PLEROMA", "SOPHIA", "LOGOS", "AEON", "NOUS",
        "MATHEMATICS", "FIBONACCI", "LUCAS", "GOLDEN", "PHI", "PI", "INFINITY",
        "EXPERIENCE", "KNOWLEDGE", "CNOWLEDGE", "BELIEVE", "NOTHING", "CONTAINED",
        "MESSAGE", "NUMBERS", "WORDS", "CHANGE", "EDIT", "IMPOSE", "OTHERS",
    ]
    top_words = list(dict.fromkeys(cicada_terms + [w for w, _ in wc.most_common(12000)]))

    # Encode keywords in BOTH cicada 29-rune AND nodigraph 29-rune (deduplicated)
    kw_set = []
    seen = set()
    for w in top_words:
        for mode_fn in (english_to_runes_29, english_to_runes_nodigraph):
            r = tuple(x for x in mode_fn(w) if x >= 0)
            if 2 <= len(r) <= 20 and r not in seen:
                seen.add(r)
                kw_set.append((w, r))
    kw_path = os.path.join(MODEL_DIR, "keywords_29.bin")
    with open(kw_path, "wb") as f:
        f.write(b"LPKWD029")
        f.write(struct.pack("<I", len(kw_set)))
        for _w, r in kw_set:
            f.write(struct.pack("<B", len(r)))
            f.write(bytes(r))
    print(f"[keywords] wrote {len(kw_set):,} unique 29-rune keywords -> {kw_path}")


def export_running_key_corpora() -> None:
    """Pack all thematic corpora + Cicada solved text + prime sums into binary for Stream 1."""
    corp_dir = "data/liber_primus/corpora"
    sources: List[Tuple[str, str]] = []

    # 1. Cicada solved LP plaintext (both with and without punctuation)
    if os.path.exists("data/liber_primus/solved_plaintext.txt"):
        with open("data/liber_primus/solved_plaintext.txt", "r", encoding="utf-8") as f:
            sources.append(("cicada_solved_lp", f.read()))

    # 2. Downloaded thematic Gutenberg texts
    if os.path.isdir(corp_dir):
        for fn in sorted(os.listdir(corp_dir)):
            if fn.endswith(".txt"):
                with open(os.path.join(corp_dir, fn), "r", encoding="utf-8", errors="ignore") as f:
                    sources.append((fn[:-4], strip_gutenberg_header(f.read())))

    # 3. Existing Gutenberg English texts in models/corpora/gutenberg/en/
    en_dir = "models/corpora/gutenberg/en"
    if os.path.isdir(en_dir):
        for fn in sorted(os.listdir(en_dir)):
            if fn.endswith(".txt"):
                with open(os.path.join(en_dir, fn), "r", encoding="utf-8", errors="ignore") as f:
                    sources.append((fn[:-4], strip_gutenberg_header(f.read())))

    # Pack each source as: (name, runes_cicada[], word_starts[], runes_nodig[], word_starts_nodig[])
    # Plus special numeric streams from Cicada solved LP (word prime sums mod 29, rune primes mod 29, LP1 raw ciphertext runes!)
    streams: List[Tuple[str, List[int], List[int]]] = []  # (name, runes, word_start_positions)
    for name, txt in sources:
        for suffix, fn in (("cic29", english_to_runes_29), ("nodig", english_to_runes_nodigraph)):
            seq = fn(txt)
            runes: List[int] = []
            wstarts: List[int] = []
            prev_sep = True
            for x in seq:
                if x < 0:
                    prev_sep = True
                else:
                    if prev_sep:
                        wstarts.append(len(runes))
                        prev_sep = False
                    runes.append(x)
            if len(runes) >= 100:
                streams.append((f"{name}__{suffix}", runes, wstarts))

    # Special Cicada streams: solved LP raw ciphertext runes, solved LP prime weights mod 29, solved LP word prime sums mod 29
    pages = parse_master_transcription()
    solved_ct = [r for p in pages if p.is_solved for r in p.runes]
    solved_ws = []
    pos = 0
    for p in pages:
        if not p.is_solved:
            continue
        for w in p.words:
            solved_ws.append(pos)
            pos += len(w)
    streams.append(("cicada_solved_raw_ct", solved_ct, solved_ws))
    streams.append(("cicada_solved_ct_primes_mod29", [PRIMES[r] % 29 for r in solved_ct], solved_ws))
    solved_w_psums = [sum(PRIMES[r] for r in w) % 29 for p in pages if p.is_solved for w in p.words]
    streams.append(("cicada_solved_word_psums_mod29", solved_w_psums, list(range(len(solved_w_psums)))))

    # Also solved plaintext rune primes mod 29
    with open("data/liber_primus/solved_plaintext.txt", "r", encoding="utf-8") as f:
        slp_r = [x for x in english_to_runes_29(f.read()) if x >= 0]
    streams.append(("cicada_solved_pt_primes_mod29", [PRIMES[r] % 29 for r in slp_r], list(range(0, len(slp_r), 4))))

    out_path = os.path.join(MODEL_DIR, "running_keys.bin")
    tot_r = 0
    with open(out_path, "wb") as f:
        f.write(b"LPRKY029")
        f.write(struct.pack("<I", len(streams)))
        for name, runes, wstarts in streams:
            nb = name.encode("ascii", errors="ignore")
            f.write(struct.pack("<III", len(nb), len(runes), len(wstarts)))
            f.write(nb)
            f.write(bytes(runes))
            f.write(struct.pack(f"<{len(wstarts)}I", *wstarts))
            tot_r += len(runes)
    print(f"[running_keys] packed {len(streams)} streams ({tot_r:,} total runes) -> {out_path} ({os.path.getsize(out_path)/1e6:.2f} MB)")


def main() -> None:
    raw_texts: List[str] = []
    with open("models/corpora/gutenberg/en_combined.txt", "r", encoding="utf-8", errors="ignore") as f:
        raw_texts.append(f.read())
    corp_dir = "data/liber_primus/corpora"
    if os.path.isdir(corp_dir):
        for fn in sorted(os.listdir(corp_dir)):
            if fn.endswith(".txt"):
                with open(os.path.join(corp_dir, fn), "r", encoding="utf-8", errors="ignore") as f:
                    raw_texts.append(strip_gutenberg_header(f.read()))
    if os.path.exists("data/liber_primus/solved_plaintext.txt"):
        with open("data/liber_primus/solved_plaintext.txt", "r", encoding="utf-8") as f:
            # Upweight Cicada's own philosophical prose slightly (20x ~ 180 KB out of ~15 MB)
            raw_texts.append((f.read() + "\n") * 20)

    combined = "\n".join(raw_texts)
    print(f"Total corpus text for 29-rune models: {len(combined)/1e6:.2f} MB across {len(raw_texts)} sources")

    seq_cic = english_to_runes_29(combined)
    seq_nodig = english_to_runes_nodigraph(combined)

    build_4gram_model(seq_cic, os.path.join(MODEL_DIR, "lp29_cicada.ngm"), "cicada29")
    build_4gram_model(seq_nodig, os.path.join(MODEL_DIR, "lp29_nodigraph.ngm"), "nodigraph29")
    build_word_dictionary(raw_texts, os.path.join(MODEL_DIR, "lp29_dict_cicada.bin"), "cicada")
    build_word_dictionary(raw_texts, os.path.join(MODEL_DIR, "lp29_dict_nodigraph.bin"), "nodigraph")
    export_lp_binary_and_keywords(raw_texts)
    export_running_key_corpora()


if __name__ == "__main__":
    main()
