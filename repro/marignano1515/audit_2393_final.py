"""Publication-grade 100% BLIND cryptanalysis & statistical verification suite for
Catalogue #2393: Francesco Pandolfini (Vercelli, 6 & 8 Sept 1515 — 5 days before
the Battle of Marignano) -> Otto di Pratica / Lorenzo de' Medici, Duke of Urbino.
Archivio di Stato di Firenze, Mediceo avanti il Principato, filza CXXXVII, doc. 666
(cc. 674r - 674 bis v).

ZERO-LEAKAGE & MATCHED-COMPUTE GUARANTEE:
  - ZERO archival keys, ZERO Rosetta Stones, ZERO pinned symbols, ZERO cribs.
  - Operates strictly on neutral visual ink tokens from `corpus_2393.py`.
  - STRICT 1.00x COMPUTE PARITY: Every null replicate uses the EXACT SAME
    (islands, replicas, steps) MCMC budget as the real ciphertext solve.

AUDIT PROTOCOL:
  1. Full 4-folio 100% blind solves (`homophonic` 16x4x150k, `syllabary` 16x4x80k)
     paired with n_nulls=50 structure-preserving ITEM-LEVEL shuffles at identical
     1.00x compute budget (shuffles whole atomic `BASE^SUP` glyphs BEFORE splitting).
  2. Zero-refit Cross-Folio Leave-One-Out (LOO) transfer (50 partitioned random key
     permutations preserving `^sup` vs `base` partition!) across 10 train/test pairs.
  3. 4-Language Blind Control (`it_uv`, `la_uv`, `fr`, `en`) at identical 1.00x
     matched compute budget (`16x4x150k`) for real + 15 item-level nulls per language.
"""

import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus_2393 import ALL_FOLIOS, FOLIO_1_LINES, FOLIO_2_LINES, FOLIO_3_LINES, FOLIO_4_LINES
from codebreaker.campaign import _load_ngram_scorer
from codebreaker.runner import run_profile, run_solve
from codebreaker.verifier import segment_language

GAP_TOKENS = {"N_2", "N_4", "N_15", "N_20", "N_22", "STOP", "X"}

# Strictly matched compute budgets (exact 1.00x parity between real & nulls)
HOM_ISLANDS, HOM_REPLICAS, HOM_STEPS = 16, 4, 150000
SYL_ISLANDS, SYL_REPLICAS, SYL_STEPS = 16, 4, 80000

def expand_raw_items(raw_items):
    """Expand raw visual items into distinct CV stream ([BASE_S, ^SUP] vs BARE_B)
    preserving gap sentinels (None)."""
    out = []
    for it in raw_items:
        if it in GAP_TOKENS:
            out.append(None)
        elif "^" in it:
            b, s = it.split("^", 1)
            if s in ("1", "2", "3", "4", "5"):
                out.append(f"{b}_S")
                out.append(f"^{s}")
            else:
                out.append(it)
        else:
            out.append(f"{it}_B")
    return out

def lines_to_raw(lines):
    return [tok for ln in lines for tok in ln.split()]

def stream_to_ids(stream, vocab=None):
    if vocab is None:
        vocab = sorted({t for t in stream if t is not None})
    v2i = {s: i for i, s in enumerate(vocab)}
    ids = [-1 if t is None else v2i.get(t, -1) for t in stream]
    return ids, vocab

def shuffle_raw_preserving_gaps(raw_items, rng):
    """Shuffle non-gap raw visual items in place (keeping BASE^SUP atomic & gaps fixed)."""
    non_gap_idx = [i for i, t in enumerate(raw_items) if t not in GAP_TOKENS]
    vals = [raw_items[i] for i in non_gap_idx]
    rng.shuffle(vals)
    out = list(raw_items)
    for i, v in zip(non_gap_idx, vals):
        out[i] = v
    return out

def decode_stream_with_mapping(stream, mapping):
    """Apply frozen mapping to a CV stream, preserving gap sentinels for scorer."""
    segs = []
    cur = []
    for t in stream:
        if t is None:
            if cur:
                segs.append("".join(cur))
                cur = []
        else:
            val = mapping.get(t, "")
            if val and val != "NULL":
                cur.append(val)
    if cur:
        segs.append("".join(cur))
    return segs

def score_segments(scorer, segs):
    total_lp = 0.0
    total_chars = 0
    for s in segs:
        if len(s) >= 1:
            lp, n = scorer.score_plaintext(s)
            total_lp += lp
            total_chars += n
    spc = total_lp / max(1, total_chars)
    return spc, total_lp, total_chars

def transfer_eval(train_mapping, test_stream, scorer, lang_code="it", n_perms=50, seed=777):
    """Zero-refit held-out transfer evaluation with structure-preserving key permutations
    (permutes ^sup values among ^sup, CV_S values among CV_S, and bare values among bare!)."""
    segs = decode_stream_with_mapping(test_stream, train_mapping)
    real_spc, real_lp, real_chars = score_segments(scorer, segs)
    flat_pt = "".join(segs)
    _, cov = segment_language(flat_pt, lang_code)

    rng = random.Random(seed)
    sup_keys = [k for k in train_mapping if k.startswith("^")]
    cvs_keys = [k for k in train_mapping if k.endswith("_S")]
    bare_keys = [k for k in train_mapping if not k.startswith("^") and not k.endswith("_S")]

    perm_spcs = []
    for _ in range(n_perms):
        pmap = {}
        for group in (sup_keys, cvs_keys, bare_keys):
            vals = [train_mapping[k] for k in group]
            rng.shuffle(vals)
            for k, v in zip(group, vals):
                pmap[k] = v
        psegs = decode_stream_with_mapping(test_stream, pmap)
        pspc, _, _ = score_segments(scorer, psegs)
        perm_spcs.append(pspc)

    mu = statistics.mean(perm_spcs)
    sd = statistics.stdev(perm_spcs) if len(perm_spcs) > 1 else 1e-6
    z_tr = (real_spc - mu) / max(sd, 1e-6)
    p_emp = (1 + sum(1 for x in perm_spcs if x >= real_spc)) / (n_perms + 1)
    gain_bits = (real_spc - mu) * real_chars / math.log(2.0)
    return {
        "spc": round(real_spc, 4),
        "perm_mean_spc": round(mu, 4),
        "perm_std_spc": round(sd, 4),
        "z_transfer": round(z_tr, 2),
        "p_empirical": round(p_emp, 4),
        "gain_bits": round(gain_bits, 1),
        "chars": real_chars,
        "word_coverage": round(cov, 4),
        "preview": flat_pt[:220],
    }

def run_matched_item_null_calibration(raw_items, real_spc, job_template, n_nulls=50, seed0=1000):
    """Run n_nulls structure-preserving item-level shuffle nulls at EXACT 1.00x
    identical compute budget (same islands, replicas, steps as real solve)."""
    null_spcs = []
    for k in range(n_nulls):
        rng = random.Random(seed0 + k)
        shuf_raw = shuffle_raw_preserving_gaps(raw_items, rng)
        shuf_stream = expand_raw_items(shuf_raw)
        ids, _ = stream_to_ids(shuf_stream, job_template["vocab_labels"])
        njob = dict(job_template)
        njob["tokens"] = ids
        njob["seed"] = seed0 + k
        njob["trace_points"] = 0
        nres = run_solve(njob)
        null_spcs.append(nres["best_score_per_char"])
    mu = statistics.mean(null_spcs)
    sd = statistics.stdev(null_spcs) if len(null_spcs) > 1 else 1e-6
    z = (real_spc - mu) / max(sd, 1e-6)
    n_ge = sum(1 for x in null_spcs if x >= real_spc)
    p_emp = (1 + n_ge) / (n_nulls + 1)
    total_steps = job_template["islands"] * job_template["replicas"] * job_template["steps"]
    return {
        "n_nulls": n_nulls,
        "budget": {
            "islands": job_template["islands"],
            "replicas": job_template["replicas"],
            "steps": job_template["steps"],
            "total_mcmc_steps": total_steps,
            "real_to_null_compute_ratio": 1.0,
        },
        "null_mean_spc": round(mu, 4),
        "null_std_spc": round(sd, 4),
        "null_max_spc": round(max(null_spcs), 4),
        "null_min_spc": round(min(null_spcs), 4),
        "z_score": round(z, 2),
        "n_nulls_ge_real": n_ge,
        "p_empirical": round(p_emp, 4),
    }

def main():
    t0 = time.time()
    all_lines = FOLIO_1_LINES + FOLIO_2_LINES + FOLIO_3_LINES + FOLIO_4_LINES
    raw_all = lines_to_raw(all_lines)
    stream_all = expand_raw_items(raw_all)
    ids_all, vocab_all = stream_to_ids(stream_all)

    prof = run_profile({"tokens": [x for x in ids_all if x >= 0], "vocab_size": len(vocab_all), "vocab_labels": vocab_all})
    print("=== #2393 MARIGNANO 1515 STRICT MATCHED-BUDGET AUDIT (1.00x PARITY) ===", flush=True)
    print(f"Lines={len(all_lines)} | Raw glyphs={len(raw_all)} | CV tokens={sum(x>=0 for x in ids_all)} | V={len(vocab_all)} | IoC={prof['ioc']:.4f} | H1={prof['h1_bits']:.3f} | H2={prof['h2_bits']:.3f}", flush=True)

    mpath_it = str(REPO_ROOT / "models/it_uv_26.ngm")
    scorer_it = _load_ngram_scorer(mpath_it)

    results = {"corpus": {
        "lines": len(all_lines),
        "raw_glyphs": len(raw_all),
        "cv_tokens": sum(x >= 0 for x in ids_all),
        "vocab_size": len(vocab_all),
        "compute_parity": "strict 1.00x matched MCMC budget across real and all null replicates",
        "profile": {k: round(v, 4) if isinstance(v, float) else v for k, v in prof.items() if k in ("ioc", "h1_bits", "h2_bits")},
    }}

    # ------------------------------------------------------------------
    # 1. FULL 4-FOLIO BLIND SOLVES + STRICT 1.00x MATCHED 50-NULL AUDITS
    # ------------------------------------------------------------------
    hom_job = {
        "tokens": ids_all, "vocab_size": len(vocab_all), "vocab_labels": vocab_all,
        "model_path": mpath_it, "family": "homophonic", "uni_kl_weight": 0.35,
        "allow_nulls": True, "max_null_fraction": 0.06,
        "islands": HOM_ISLANDS, "replicas": HOM_REPLICAS, "steps": HOM_STEPS,
        "threads": 20, "seed": 42, "trace_points": 20, "top_k": 1,
    }
    print(f"\n[1a] Full 4-folio 100% blind HOMOPHONIC ({HOM_ISLANDS}x{HOM_REPLICAS}x{HOM_STEPS})...", flush=True)
    hom_res = run_solve(hom_job)
    hom_mp = hom_res["key_info"]["mapping"]
    _, hom_cov = segment_language(hom_res["plaintext"], "it")
    print(f"  HOMOPHONIC: spc={hom_res['best_score_per_char']:.4f} | len={len(hom_res['plaintext'])} | it_cov={hom_cov:.4f}", flush=True)
    print("  SUP:", {k: hom_mp[k] for k in sorted(hom_mp) if k.startswith("^")}, flush=True)

    print("\n[1b] Matched-budget (1.00x) ITEM-LEVEL n_nulls=50 calibration (HOMOPHONIC)...", flush=True)
    hom_null = run_matched_item_null_calibration(raw_all, hom_res["best_score_per_char"], hom_job, n_nulls=50, seed0=1000)
    hom_gain_bits = (hom_res["best_score_per_char"] - hom_null["null_mean_spc"]) * len(hom_res["plaintext"]) / math.log(2.0)
    hom_null["gain_bits"] = round(hom_gain_bits, 1)
    print(f"  HOMOPHONIC 50-NULL (1.00x): Z={hom_null['z_score']:.2f} | p={hom_null['p_empirical']:.4f} | +{hom_gain_bits:.0f}b | null_mean={hom_null['null_mean_spc']:.4f} (range {hom_null['null_min_spc']:.4f}..{hom_null['null_max_spc']:.4f})", flush=True)

    syl_job = {
        "tokens": ids_all, "vocab_size": len(vocab_all), "vocab_labels": vocab_all,
        "model_path": mpath_it, "family": "syllabary", "uni_kl_weight": 0.35,
        "allow_nulls": True, "max_null_fraction": 0.04,
        "max_syllable_fraction": 0.14, "expand_credit_margin": 1.12, "syllable_type_penalty": 2.6,
        "islands": SYL_ISLANDS, "replicas": SYL_REPLICAS, "steps": SYL_STEPS,
        "threads": 20, "seed": 42, "trace_points": 20, "top_k": 1,
    }
    print(f"\n[1c] Full 4-folio 100% blind SYLLABARY ({SYL_ISLANDS}x{SYL_REPLICAS}x{SYL_STEPS})...", flush=True)
    syl_res = run_solve(syl_job)
    syl_mp = syl_res["key_info"]["mapping"]
    _, syl_cov = segment_language(syl_res["plaintext"], "it")
    print(f"  SYLLABARY: spc={syl_res['best_score_per_char']:.4f} | len={len(syl_res['plaintext'])} | it_cov={syl_cov:.4f}", flush=True)
    print("  SUP:", {k: syl_mp[k] for k in sorted(syl_mp) if k.startswith("^")}, flush=True)
    print("  MULTI:", {k: v for k, v in sorted(syl_mp.items()) if len(v) >= 2 and v != "NULL"}, flush=True)

    print("\n[1d] Matched-budget (1.00x) ITEM-LEVEL n_nulls=50 calibration (SYLLABARY)...", flush=True)
    syl_null = run_matched_item_null_calibration(raw_all, syl_res["best_score_per_char"], syl_job, n_nulls=50, seed0=2000)
    syl_gain_bits = (syl_res["best_score_per_char"] - syl_null["null_mean_spc"]) * len(syl_res["plaintext"]) / math.log(2.0)
    syl_null["gain_bits"] = round(syl_gain_bits, 1)
    print(f"  SYLLABARY 50-NULL (1.00x): Z={syl_null['z_score']:.2f} | p={syl_null['p_empirical']:.4f} | +{syl_gain_bits:.0f}b | null_mean={syl_null['null_mean_spc']:.4f} (range {syl_null['null_min_spc']:.4f}..{syl_null['null_max_spc']:.4f})", flush=True)

    results["full_homophonic"] = {
        "spc": round(hom_res["best_score_per_char"], 4),
        "chars": len(hom_res["plaintext"]),
        "word_coverage": round(hom_cov, 4),
        "mapping": hom_mp,
        "item_null_50": hom_null,
    }
    results["full_syllabary"] = {
        "spc": round(syl_res["best_score_per_char"], 4),
        "chars": len(syl_res["plaintext"]),
        "word_coverage": round(syl_cov, 4),
        "mapping": syl_mp,
        "item_null_50": syl_null,
    }

    # ------------------------------------------------------------------
    # 2. ZERO-REFIT CROSS-FOLIO LOO TRANSFER (50 PARTITIONED PERMS EACH)
    # ------------------------------------------------------------------
    print("\n[2] Running ZERO-REFIT Cross-Folio LOO Transfer (homophonic + syllabary)...", flush=True)
    splits = {
        "Sept6_F1F2": lines_to_raw(FOLIO_1_LINES + FOLIO_2_LINES),
        "Sept8_F3F4": lines_to_raw(FOLIO_3_LINES + FOLIO_4_LINES),
        "F1_674r": lines_to_raw(FOLIO_1_LINES),
        "F2_674v": lines_to_raw(FOLIO_2_LINES),
        "F3_674bis_r": lines_to_raw(FOLIO_3_LINES),
        "F4_674bis_v": lines_to_raw(FOLIO_4_LINES),
    }
    streams = {k: expand_raw_items(v) for k, v in splits.items()}

    def train_blind(split_name, fam):
        st = streams[split_name]
        ids, voc = stream_to_ids(st)
        jb = {
            "tokens": ids, "vocab_size": len(voc), "vocab_labels": voc,
            "model_path": mpath_it, "family": fam, "uni_kl_weight": 0.35,
            "allow_nulls": True,
            "max_null_fraction": 0.06 if fam == "homophonic" else 0.04,
            "islands": HOM_ISLANDS if fam == "homophonic" else SYL_ISLANDS,
            "replicas": HOM_REPLICAS if fam == "homophonic" else SYL_REPLICAS,
            "steps": HOM_STEPS if fam == "homophonic" else SYL_STEPS,
            "threads": 20, "seed": 42, "trace_points": 0, "top_k": 1,
        }
        if fam == "syllabary":
            jb.update({"max_syllable_fraction": 0.14, "expand_credit_margin": 1.12, "syllable_type_penalty": 2.6})
        r = run_solve(jb)
        return r["key_info"]["mapping"], r["best_score_per_char"]

    transfers = {}
    for fam in ("homophonic", "syllabary"):
        tr_fam = {}
        mp_s6, spc_s6 = train_blind("Sept6_F1F2", fam)
        mp_s8, spc_s8 = train_blind("Sept8_F3F4", fam)
        mp_f1, spc_f1 = train_blind("F1_674r", fam)
        pairs = [
            ("Sept6_F1F2->Sept8_F3F4", mp_s6, spc_s6, "Sept8_F3F4"),
            ("Sept8_F3F4->Sept6_F1F2", mp_s8, spc_s8, "Sept6_F1F2"),
            ("F1_674r->F2_674v",       mp_f1, spc_f1, "F2_674v"),
            ("F1_674r->F3_674bis_r",   mp_f1, spc_f1, "F3_674bis_r"),
            ("F1_674r->F4_674bis_v",   mp_f1, spc_f1, "F4_674bis_v"),
        ]
        for label, mp_tr, train_spc, tgt in pairs:
            ev = transfer_eval(mp_tr, streams[tgt], scorer_it, "it", n_perms=50, seed=777)
            ev["train_spc"] = round(train_spc, 4)
            tr_fam[label] = ev
            print(f"  [{fam:10s}] {label:25s}: train={train_spc:.4f} -> heldout={ev['spc']:.4f} (perm_mean={ev['perm_mean_spc']:.4f}) | Z_tr={ev['z_transfer']:6.2f} (p={ev['p_empirical']:.4f}) | +{ev['gain_bits']:5.0f}b | cov={ev['word_coverage']:.4f}", flush=True)
        transfers[fam] = tr_fam
    results["cross_folio_transfer"] = transfers

    # ------------------------------------------------------------------
    # 3. 4-LANGUAGE BLIND CONTROL (STRICT 1.00x MATCHED 15 NULLS EACH)
    # ------------------------------------------------------------------
    print("\n[3] Running 4-Language Blind Control (strict 1.00x matched 15 item-level nulls each)...", flush=True)
    lang_controls = {}
    for ltag, mfile, seg_lang in [
        ("it_uv", "it_uv_26.ngm", "it"),
        ("la_uv", "la_uv_26.ngm", "la"),
        ("fr",    "fr_26.ngm",    "fr"),
        ("en",    "en_26.ngm",    "en"),
    ]:
        mp_lang = str(REPO_ROOT / "models" / mfile)
        ljob = dict(hom_job)
        ljob["model_path"] = mp_lang
        lres = run_solve(ljob)
        _, lcov = segment_language(lres["plaintext"], seg_lang)
        lnull = run_matched_item_null_calibration(raw_all, lres["best_score_per_char"], ljob, n_nulls=15, seed0=3000)
        lgain = (lres["best_score_per_char"] - lnull["null_mean_spc"]) * len(lres["plaintext"]) / math.log(2.0)
        lang_controls[ltag] = {
            "spc": round(lres["best_score_per_char"], 4),
            "null_mean_spc": lnull["null_mean_spc"],
            "null_std_spc": lnull["null_std_spc"],
            "null_max_spc": lnull["null_max_spc"],
            "z_score": lnull["z_score"],
            "p_empirical": lnull["p_empirical"],
            "gain_bits": round(lgain, 1),
            "word_coverage": round(lcov, 4),
            "real_to_null_compute_ratio": 1.0,
            "preview": lres["plaintext"][:120],
        }
        print(f"  [{ltag:5s}] spc={lres['best_score_per_char']:.4f} | null={lnull['null_mean_spc']:.4f} (max={lnull['null_max_spc']:.4f}) | Z={lnull['z_score']:6.2f} | +{lgain:5.0f}b | cov={lcov:.4f} | PT={lres['plaintext'][:70]}", flush=True)
    results["language_controls"] = lang_controls

    # ------------------------------------------------------------------
    # 4. LINE-BY-LINE BLIND OUTPUT (BOTH HOMOPHONIC & SYLLABARY)
    # ------------------------------------------------------------------
    folio_lines_decoded = {}
    for fname, lines in ALL_FOLIOS.items():
        dec_list = []
        for lno, ln in enumerate(lines, 1):
            raw_ln = ln.split()
            h_parts, s_parts = [], []
            for it in raw_ln:
                if it in GAP_TOKENS:
                    h_parts.append(f" [{it}] ")
                    s_parts.append(f" [{it}] ")
                else:
                    sub = expand_raw_items([it])
                    hs = "".join(hom_mp.get(x, "") for x in sub if hom_mp.get(x, "") != "NULL")
                    ss = "".join(syl_mp.get(x, "") for x in sub if syl_mp.get(x, "") != "NULL")
                    h_parts.append(hs)
                    s_parts.append(ss)
            dec_list.append({
                "line": lno,
                "raw": ln,
                "homophonic": "".join(h_parts),
                "syllabary": "".join(s_parts),
            })
        folio_lines_decoded[fname] = dec_list
    results["decoded_lines"] = folio_lines_decoded
    results["elapsed_sec"] = round(time.time() - t0, 1)

    out_path = REPO_ROOT / "results/marignano1515_summary.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE in {results['elapsed_sec']}s! Saved strict 1.00x matched-budget audit to {out_path}", flush=True)

if __name__ == "__main__":
    main()
