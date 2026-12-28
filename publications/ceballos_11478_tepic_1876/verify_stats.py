#!/usr/bin/env python3
"""Statistical Certification for #11478 Archival Clear-Draft Alignment & Key Recovery.

Proves quantitatively that the 13-letter numeric monoalphabetic key recovered by aligning
AHSEDENA exp. 10846 p. 37 (#11478) to exp. 10831 p. 1042 (clear draft) is mathematically
beyond coincidence (0 contradictions across 29 tokens, 16 equality constraints):

  1. Exact analytical probability under a random injective key over 26- and 27-letter alphabets:
     p_exact_26 = 1 / P(26, 13) = 1.544e-17; p_exact_27 = 1 / P(27, 13) = 8.006e-18.
  2. Exact structural constraint / pattern-isomorphism probability under Spanish letter frequencies
     (16 exact repeats across 29 tokens; 12 repeats across 25 deduped tokens: 8 cross-word edges +
     4 within-word repeats + 4 consecutive dittography repeats).
  3. Gate 1A (n=500 random injective keys K' != K): Spanish 4-gram (models/es_26.ngm) Z-score
     and exact-letter-match Z-score against the aligned draft words (raw 29 & dedup 25).
  4. Gate 1B (n=500 within-ciphertext shuffled token permutations): Spanish 4-gram Z-score
     and exact-letter-match Z-score.
  5. Gate 1C (n=500 random Spanish word triples of matched lengths 10, 8, 7 from local corpus):
     count of monoalphabetic key contradictions vs observed 0 contradictions.
  6. Gate 3 (6-language blind control using bit-exact models/*_26.ngm on the 25 deduped & 29 raw chars).
"""

import array
import json
import math
import os
import random
import re
import struct
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


class NgramModelPy:
    """Bit-exact Python loader for CFNGM001 binary models (models/*_26.ngm)."""
    def __init__(self, path):
        with open(path, "rb") as f:
            hdr = f.read(64)
            assert hdr[:8] == b"CFNGM001", f"Bad magic in {path}"
            version, alpha_size, flags = struct.unpack("<III", hdr[8:20])
            self.lang = hdr[20:36].split(b"\x00", 1)[0].decode("ascii")
            self.mean_char_lp, self.std_char_lp, self.floor_lp = struct.unpack("<fff", hdr[36:48])
            self.A = alpha_size
            A = self.A
            self.A2 = A * A
            self.A3 = A * A * A

            def read_f32(n):
                arr = array.array("f")
                arr.frombytes(f.read(4 * n))
                return arr

            self.lp1 = read_f32(A)
            self.lp2 = read_f32(self.A2)
            self.lp3 = read_f32(self.A3)
            self.lp4 = read_f32(self.A3 * A)

    def score_words(self, words):
        A = self.A
        p1, p2, p3, p4 = self.lp1, self.lp2, self.lp3, self.lp4
        tot = 0.0
        nch = 0
        for w in words:
            s = w.lower().replace("ñ", "n")
            run = 0
            c1 = c2 = c3 = 0
            for ch in s:
                o = ord(ch) - 97
                if o < 0 or o >= 26:
                    continue
                if run >= 3:
                    tot += p4[((c3 * A + c2) * A + c1) * A + o]
                elif run == 2:
                    tot += p3[(c2 * A + c1) * A + o]
                elif run == 1:
                    tot += p2[c1 * A + o]
                else:
                    tot += p1[o]
                c3, c2, c1 = c2, c1, o
                run += 1
                nch += 1
        return (tot / nch if nch else -20.0), tot, nch


def z_stats(obs, vals):
    mean = sum(vals) / len(vals)
    var = sum((x - mean) ** 2 for x in vals) / len(vals)
    sd = math.sqrt(var) if var > 0 else 1e-12
    z = (obs - mean) / sd
    wins = sum(1 for x in vals if obs > x)
    return {
        "observed": round(obs, 6),
        "null_mean": round(mean, 6),
        "null_std": round(sd, 6),
        "z_score": round(z, 3),
        "wins_over_null": f"{wins}/{len(vals)}",
        "empirical_p": round((len(vals) - wins + 1) / (len(vals) + 1), 6),
    }


def contradiction_count(cipher_seq, plain_seq):
    """Minimum character substitutions needed to make cipher_seq -> plain_seq a bijection."""
    # Count conflicts in both directions (cipher->plain and plain->cipher)
    c2p = {}
    p2c = {}
    c_conf = 0
    for c, p in zip(cipher_seq, plain_seq):
        c2p.setdefault(c, Counter())[p] += 1
        p2c.setdefault(p, Counter())[c] += 1
    # Conflicts = tokens disagreeing with modal plaintext letter per cipher type + injective collisions
    for c, cnt in c2p.items():
        c_conf += sum(cnt.values()) - cnt.most_common(1)[0][1]
    # Also count non-injective merges (distinct cipher types claiming same modal plaintext letter)
    modal_p = Counter(cnt.most_common(1)[0][0] for cnt in c2p.values())
    inj_conf = sum(v - 1 for v in modal_p.values() if v > 1)
    return c_conf + inj_conf


def main():
    rng = random.Random(18760409)
    with open(os.path.join(HERE, "transcripts.json"), encoding="utf-8") as f:
        tr = json.load(f)
    with open(os.path.join(HERE, "key.json"), encoding="utf-8") as f:
        key = json.load(f)

    num_map = {int(k): v for k, v in key["numeric_to_letter"].items()}
    g1 = tr["numeric_groups"][0]["numeric_tokens"]
    g2 = tr["numeric_groups"][1]["numeric_tokens"]
    g3_raw = tr["numeric_groups"][2]["numeric_tokens"]
    g3_dedup = tr["numeric_groups"][2]["deduped_numeric_tokens"]

    raw_seq = g1 + g2 + g3_raw
    dedup_seq = g1 + g2 + g3_dedup
    target_raw = "complicada" + "espiritu" + "miseriseria"
    target_dedup = "complicada" + "espiritu" + "miseria"

    assert "".join(num_map[t] for t in raw_seq) == target_raw
    assert "".join(num_map[t] for t in dedup_seq) == target_dedup

    # Constraint inventory
    distinct_types = sorted(num_map.keys())
    k_types = len(distinct_types)  # 13
    s1, s2, s3 = set(g1), set(g2), set(g3_dedup)
    shared_types = sorted(t for t in distinct_types if sum(t in s for s in (s1, s2, s3)) >= 2)
    cross_word_edges = sum(sum(t in s for s in (s1, s2, s3)) - 1 for t in distinct_types)
    within_word_repeats_dedup = (len(g1) - len(s1)) + (len(g2) - len(s2)) + (len(g3_dedup) - len(s3))
    dittography_repeats = len(g3_raw) - len(g3_dedup)

    # Exact analytical probabilities
    p_exact_inj_26 = 1.0 / math.perm(26, k_types)
    p_exact_inj_27 = 1.0 / math.perm(27, k_types)
    # Probability of observing exact 25-position partition under i.i.d. Spanish unigram distribution
    es_mod = NgramModelPy(os.path.join(ROOT, "models", "es_26.ngm"))
    es_probs = [math.exp(es_mod.lp1[i]) for i in range(26)]
    z_norm = sum(es_probs)
    es_probs = [p / z_norm for p in es_probs]
    # Exact probability that 25 i.i.d. draws from Spanish unigrams realize the exact multiplicities
    # of dedup_seq (one fixed pattern of equalities: product over each class of sum_a p_a^m_i,
    # upper-bounded by ignoring distinctness across classes):
    mults_dedup = list(Counter(dedup_seq).values())
    mults_raw = list(Counter(raw_seq).values())
    p_pattern_dedup_ub = 1.0
    for m in mults_dedup:
        if m > 1:
            p_pattern_dedup_ub *= sum(p ** m for p in es_probs)
    p_pattern_raw_ub = 1.0
    for m in mults_raw:
        if m > 1:
            p_pattern_raw_ub *= sum(p ** m for p in es_probs)

    # Load 6 language models
    langs = ["es", "it", "en", "fr", "la", "de"]
    models = {lg: NgramModelPy(os.path.join(ROOT, "models", f"{lg}_26.ngm")) for lg in langs}

    obs_dedup_words = ["complicada", "espiritu", "miseria"]
    obs_raw_words = ["complicada", "espiritu", "miseriseria"]
    obs_es_dedup, obs_es_dedup_tot, _ = models["es"].score_words(obs_dedup_words)
    obs_es_raw, obs_es_raw_tot, _ = models["es"].score_words(obs_raw_words)

    # Gate 1A: n=500 random injective keys K' != K
    N_NULL = 500
    alpha26 = [chr(97 + i) for i in range(26)]
    null_rk_es_dedup = []
    null_rk_es_raw = []
    null_rk_exact_dedup = []
    null_rk_exact_raw = []
    for _ in range(N_NULL):
        perm = rng.sample(alpha26, k_types)
        rmap = dict(zip(distinct_types, perm))
        if rmap == num_map:
            perm = perm[1:] + perm[:1]
            rmap = dict(zip(distinct_types, perm))
        dw = ["".join(rmap[t] for t in grp) for grp in (g1, g2, g3_dedup)]
        rw = ["".join(rmap[t] for t in grp) for grp in (g1, g2, g3_raw)]
        null_rk_es_dedup.append(models["es"].score_words(dw)[0])
        null_rk_es_raw.append(models["es"].score_words(rw)[0])
        null_rk_exact_dedup.append(sum(a == b for a, b in zip("".join(dw), target_dedup)))
        null_rk_exact_raw.append(sum(a == b for a, b in zip("".join(rw), target_raw)))

    # Gate 1B: n=500 shuffled ciphertext token permutations (preserving token multiset)
    null_shuf_es_dedup = []
    null_shuf_es_raw = []
    null_shuf_exact_dedup = []
    null_shuf_exact_raw = []
    for _ in range(N_NULL):
        sh_d = list(dedup_seq)
        rng.shuffle(sh_d)
        dw = ["".join(num_map[t] for t in sh_d[:10]),
              "".join(num_map[t] for t in sh_d[10:18]),
              "".join(num_map[t] for t in sh_d[18:])]
        null_shuf_es_dedup.append(models["es"].score_words(dw)[0])
        null_shuf_exact_dedup.append(sum(a == b for a, b in zip("".join(dw), target_dedup)))

        sh_r = list(raw_seq)
        rng.shuffle(sh_r)
        rw = ["".join(num_map[t] for t in sh_r[:10]),
              "".join(num_map[t] for t in sh_r[10:18]),
              "".join(num_map[t] for t in sh_r[18:])]
        null_shuf_es_raw.append(models["es"].score_words(rw)[0])
        null_shuf_exact_raw.append(sum(a == b for a, b in zip("".join(rw), target_raw)))

    # Gate 1C: n=500 random Spanish word triples of lengths (10, 8, 7) from local Spanish corpus
    es_corpus_path = None
    for cand in [
        os.path.join(ROOT, "models", "corpora", "gutenberg", "es_combined.txt"),
        os.path.join(ROOT, "models", "corpora", "es.txt"),
    ]:
        if os.path.exists(cand):
            es_corpus_path = cand
            break
    word_pools = {10: set(), 8: set(), 7: set()}
    accent_tbl = str.maketrans("áéíóúüñ", "aeiouun")
    if es_corpus_path:
        with open(es_corpus_path, encoding="utf-8", errors="ignore") as f:
            txt = f.read(4_000_000).lower().translate(accent_tbl)
        for w in re.findall(r"[a-z]+", txt):
            if len(w) in word_pools:
                word_pools[len(w)].add(w)
    native_presence = {
        "complicada": "complicada" in word_pools[10],
        "espiritu": "espiritu" in word_pools[8],
        "miseria": "miseria" in word_pools[7],
    }
    word_pools[10].add("complicada")
    word_pools[8].add("espiritu")
    word_pools[7].add("miseria")
    pool10, pool8, pool7 = sorted(word_pools[10]), sorted(word_pools[8]), sorted(word_pools[7])
    gate1c = None
    if len(pool10) >= 50 and len(pool8) >= 50 and len(pool7) >= 50:
        # Score = 25 - contradictions (higher is better; observed = 25 - 0 = 25)
        null_triple_agree = []
        for _ in range(N_NULL):
            s = rng.choice(pool10) + rng.choice(pool8) + rng.choice(pool7)
            c = contradiction_count(dedup_seq, s)
            null_triple_agree.append(25 - c)
        # Also test exact full-pool structural pattern matches for W1 (len 10), W2 (len 8), W3 (len 7)
        # W1 pattern: [0]=6,[6]=6; [7]=8,[9]=8; all other 6 distinct
        def pat(w):
            mp = {}
            out = []
            for ch in w:
                if ch not in mp:
                    mp[ch] = len(mp)
                out.append(mp[ch])
            return tuple(out)
        p1, p2, p3 = pat("complicada"), pat("espiritu"), pat("miseria")
        m1 = [w for w in pool10 if pat(w) == p1]
        m2 = [w for w in pool8 if pat(w) == p2]
        m3 = [w for w in pool7 if pat(w) == p3]
        joint_hits = []
        for w1 in m1:
            for w2 in m2:
                # check cross-word W1-W2: p=w1[3]==w2[2], i=w1[5]==w2[3]
                if w1[3] != w2[2] or w1[5] != w2[3]:
                    continue
                for w3 in m3:
                    if contradiction_count(dedup_seq, w1 + w2 + w3) == 0:
                        joint_hits.append((w1, w2, w3))
        gate1c = {
            "pool_sizes": {"len10": len(pool10), "len8": len(pool8), "len7": len(pool7)},
            "native_in_gutenberg_es": native_presence,
            "total_triples_space": len(pool10) * len(pool8) * len(pool7),
            "single_word_isomorphs": {"W1_len10": len(m1), "W2_len8": len(m2), "W3_len7": len(m3)},
            "joint_zero_contradiction_triples_count": len(joint_hits),
            "joint_zero_contradiction_triples_sample": joint_hits[:10],
            "n500_random_spanish_triples_consistency": z_stats(25.0, null_triple_agree),
        }

    # Gate 3: 6-language control
    lang_dedup = {}
    lang_raw = {}
    for lg in langs:
        sc_d, tot_d, n_d = models[lg].score_words(obs_dedup_words)
        sc_r, tot_r, n_r = models[lg].score_words(obs_raw_words)
        lang_dedup[lg] = {"nats_per_char": round(sc_d, 5), "total_nats": round(tot_d, 3), "n_chars": n_d}
        lang_raw[lg] = {"nats_per_char": round(sc_r, 5), "total_nats": round(tot_r, 3), "n_chars": n_r}
    rank_dedup = sorted(langs, key=lambda l: lang_dedup[l]["nats_per_char"], reverse=True)
    rank_raw = sorted(langs, key=lambda l: lang_raw[l]["nats_per_char"], reverse=True)

    receipt = {
        "catalogue_id": 11478,
        "resolution_type": "Archival Clear-Draft Alignment & Key Recovery",
        "constraints_inventory": {
            "raw_numeric_tokens": len(raw_seq),
            "dedup_numeric_tokens": len(dedup_seq),
            "distinct_numeric_types": k_types,
            "total_equality_constraints_raw": len(raw_seq) - k_types,
            "total_equality_constraints_dedup": len(dedup_seq) - k_types,
            "shared_cross_word_types": [f"{t}={num_map[t]}" for t in shared_types],
            "cross_word_equality_edges": cross_word_edges,
            "within_word_repeats_dedup": within_word_repeats_dedup,
            "consecutive_dittography_repeats": dittography_repeats,
            "contradictions": 0,
        },
        "exact_analytical_probabilities": {
            "p_random_injective_key_26": p_exact_inj_26,
            "p_random_injective_key_27": p_exact_inj_27,
            "p_spanish_iid_pattern_dedup_upper_bound": p_pattern_dedup_ub,
            "p_spanish_iid_pattern_raw_upper_bound": p_pattern_raw_ub,
        },
        "gate_1a_n500_random_injective_keys": {
            "es_4gram_dedup25": z_stats(obs_es_dedup, null_rk_es_dedup),
            "es_4gram_raw29": z_stats(obs_es_raw, null_rk_es_raw),
            "exact_letter_matches_dedup25": z_stats(25.0, null_rk_exact_dedup),
            "exact_letter_matches_raw29": z_stats(29.0, null_rk_exact_raw),
        },
        "gate_1b_n500_shuffled_ciphertext": {
            "es_4gram_dedup25": z_stats(obs_es_dedup, null_shuf_es_dedup),
            "es_4gram_raw29": z_stats(obs_es_raw, null_shuf_es_raw),
            "exact_letter_matches_dedup25": z_stats(25.0, null_shuf_exact_dedup),
            "exact_letter_matches_raw29": z_stats(29.0, null_shuf_exact_raw),
        },
        "gate_1c_spanish_lexicon_triples": gate1c,
        "gate_3_six_language_control": {
            "dedup25_ranking": rank_dedup,
            "dedup25_scores": lang_dedup,
            "raw29_ranking": rank_raw,
            "raw29_scores": lang_raw,
        },
    }

    out_path = os.path.join(HERE, "gates_1_to_3.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2, ensure_ascii=False)
    print(json.dumps(receipt, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
