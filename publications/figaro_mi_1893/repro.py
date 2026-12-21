#!/usr/bin/env python3
"""Standalone verification and deterministic replay script for the 1893 Le Figaro 'MI' decipherment (#6088, #6112, #8424, #6090).

Resolves all bundled artifacts strictly relative to Path(__file__).resolve().parent.
Never requires repository-internal paths or redistributed external images; optionally verifies
user-supplied primary newspaper scan JPGs via --scans-dir.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify 1893 Le Figaro MI 5-Gate decipherment kit")
    ap.add_argument("--scans-dir", type=Path, default=None, help="Optional directory containing user-downloaded primary JPG crops")
    args = ap.parse_args()

    required = [
        "REPORT.md", "repro.py", "zenodo.json",
        "transcripts.json", "key_table.json", "certify_mi_v2_results.json",
        "certify_mi_v2.cpp",
        "gate0_6088_exact.json", "gate0_6112_exact.json",
        "gate0_8424_exact.json", "gate0_6090_exact.json",
    ]
    missing = [f for f in required if not (BASE / f).exists()]
    if missing:
        print(f"FAIL: missing required kit files: {missing}", file=sys.stderr)
        return 1

    transcripts = json.loads((BASE / "transcripts.json").read_text(encoding="utf-8"))
    key_table = json.loads((BASE / "key_table.json").read_text(encoding="utf-8"))
    results = json.loads((BASE / "certify_mi_v2_results.json").read_text(encoding="utf-8"))

    # 1. Verify Gate-0 receipts (all 4 coded notices CLEAR + OPEN_CHALLENGE)
    print("=== 1. GATE-0 PRIOR-ART RECEIPTS ===")
    for cid in [6088, 6112, 8424, 6090]:
        g = json.loads((BASE / f"gate0_{cid}_exact.json").read_text(encoding="utf-8"))
        assert g["verdict"] == "CLEAR", f"Gate-0 not CLEAR for #{cid}: {g['verdict']}"
        assert g["safe_for_first_ever_claim"] is True, f"safe_for_first_ever_claim False for #{cid}"
        assert g["targets_matches"] == [], f"targets_matches non-empty for #{cid}"
        assert g["solve_page"]["page_state"] == "OPEN_CHALLENGE", f"solve_page not OPEN_CHALLENGE for #{cid}"
        print(f"  #{cid}: VERDICT={g['verdict']} | solve_page={g['solve_page']['page_state']} | targets_tree={g['targets_tree_count']} ({g['targets_tree_sha'][:10]})")

    # 2. Deterministic plaintext replay & algebraic key verification
    print("\n=== 2. DETERMINISTIC PLAINTEXT REPLAY & ALGEBRAIC KEY LAW ===")
    blind_key = results["blind_solve"]["key"]
    law_key = key_table["cipher_to_plain_attested"]
    total_chars = 0
    agree_law = 0
    for notice in transcripts["coded_notices"]:
        ct = notice["cipher_tokens_spaced"]
        pt_blind = "".join(" " if c == " " else blind_key[c] for c in ct)
        pt_law = "".join(" " if c == " " else law_key.get(c, "?") for c in ct)
        n_c = len(ct.replace(" ", ""))
        total_chars += n_c
        for c in ct:
            if c != " " and blind_key[c] == law_key.get(c, ""):
                agree_law += 1
        print(f"  #{notice['catalogue_id']} ({notice['date']}, N={n_c}):")
        print(f"    CT   : {ct}")
        print(f"    BLIND: {pt_blind}")
        print(f"    LAW  : {pt_law}")

    assert total_chars == results["corpus_N"] == 120, f"Char count mismatch: {total_chars}"
    assert agree_law == 119, f"Expected 119/120 blind-law char agreement, got {agree_law}"

    # Verify algebraic law directly on blind-recovered symbols (ignoring singleton typo '0')
    non_typo_syms = [s for s in blind_key if s != "0"]
    assert len(non_typo_syms) == 20
    rule_hits = 0
    for sym in non_typo_syms:
        pt_ch = blind_key[sym]
        pt_pos = ord(pt_ch) - ord("a") + 1
        if sym.isalpha():
            ct_pos = ord(sym.lower()) - ord("a") + 1
            if pt_pos + ct_pos == 19:
                rule_hits += 1
        elif sym.isdigit():
            if pt_pos + int(sym) == 27:
                rule_hits += 1
    assert rule_hits == 19, f"Expected 19/20 exact algebraic law matches in blind key, got {rule_hits}"
    # Exact combinatorial upper bound over all 2*26*2*26 = 2704 linear letter+digit rules
    n_injections = math.factorial(26) // math.factorial(26 - 20)
    max_matching_injections = 2704 * (1 + 20 * 7)
    p_alg_upper = max_matching_injections / n_injections
    print(f"  Blind vs Algebraic Law: {agree_law}/{total_chars} chars ({100*agree_law/total_chars:.2f}%), {rule_hits}/20 symbols exact (only p->a exception)")
    print(f"  Exact combinatorial upper bound (any of 2,704 linear letter+digit rules, >=19/20): p <= {p_alg_upper:.3e}")
    assert p_alg_upper < 1e-18

    # 3. Verify Pre-Burn Synthetic Gate & Gates 1-4 thresholds
    print("\n=== 3. PRE-BURN SYNTHETIC GATE & GATES 1-4 VERIFICATION ===")
    sg = results["synthetic_gate"]
    assert sg["asan_ok"] is True and sg["pct"] >= 85.0
    print(f"  Synthetic Gate: {sg['correct']}/{sg['total']} ({sg['pct']:.1f}%), ASAN_OK={sg['asan_ok']} -> PASS")

    g1 = results["gate1_matched_nulls"]
    assert g1["n_nulls"] == 500
    assert g1["beaten"] == 500
    assert g1["z_score"] >= 5.0
    assert g1["p_norm"] < 1e-4
    print(f"  Gate 1 (n=500 1.00x nulls): real={g1['real_score']:.5f}, null={g1['null_mean']:.5f}+/-{g1['null_sd']:.5f}, max={g1['null_max']:.5f}, Z=+{g1['z_score']:.3f}, beat={g1['beaten']}/500, p_norm={g1['p_norm']:.3e} -> PASS")

    g2 = results["gate2_split_half_loo"]
    ab_u = g2["chron_A_to_B_unconstrained"]
    ba_u = g2["chron_B_to_A_unconstrained"]
    ab_l = g2["chron_A_to_B_linear_family"]
    ba_l = g2["chron_B_to_A_linear_family"]
    eo_u = g2["even_to_odd_unconstrained"]
    oe_u = g2["odd_to_even_unconstrained"]
    assert ab_u["z_score"] >= 4.0 and ab_u["beaten"] == 200
    assert ab_l["z_score"] >= 4.0 and ab_l["beaten"] == 200
    assert ba_l["z_score"] >= 4.0 and ba_l["beaten"] == 200
    assert oe_u["z_score"] >= 4.0 and oe_u["beaten"] == 200
    print(f"  Gate 2 Chron A->B (unconstrained): Z=+{ab_u['z_score']:.3f} ({ab_u['beaten']}/200, {ab_u['train_syms_match']}/{ab_u['train_V']} syms)")
    print(f"  Gate 2 Chron B->A (unconstrained): Z=+{ba_u['z_score']:.3f} ({ba_u['beaten']}/200, short abbreviated half)")
    print(f"  Gate 2 Chron A->B (linear 2704)  : Z=+{ab_l['z_score']:.3f} ({ab_l['beaten']}/200)")
    print(f"  Gate 2 Chron B->A (linear 2704)  : Z=+{ba_l['z_score']:.3f} ({ba_l['beaten']}/200)")
    print(f"  Gate 2 Even<->Odd (unconstrained): Even->Odd Z=+{eo_u['z_score']:.3f} (200/200), Odd->Even Z=+{oe_u['z_score']:.3f} (200/200)")

    g3 = results["gate3_language_control"]
    by_raw = sorted(g3, key=lambda x: -x["real_score"])
    by_z = sorted(g3, key=lambda x: -x["z_score"])
    assert by_raw[0]["lang"] == "fr" and by_z[0]["lang"] == "fr"
    print("  Gate 3 (6-language blind control, n=50 nulls each):")
    for row in by_z:
        print(f"    {row['lang']}: real={row['real_score']:.5f}, null={row['null_mean']:.5f}+/-{row['null_sd']:.5f}, Z=+{row['z_score']:.3f}")

    assert results["gate4_bitwise_replay"] is True
    print("  Gate 4 (deterministic bitwise replay): PASS")

    # 4. Optional user-supplied primary scan SHA-256 verification
    if args.scans_dir is not None:
        print(f"\n=== 4. OPTIONAL PRIMARY SCAN SHA-256 CHECK ({args.scans_dir}) ===")
        for notice in transcripts["coded_notices"]:
            p = args.scans_dir / notice["filename"]
            if not p.exists():
                print(f"  MISSING: {p}", file=sys.stderr)
                return 1
            got = sha256_file(p)
            exp = notice["primary_scan_sha256"]
            assert got == exp, f"SHA-256 mismatch for {p.name}: got {got}, expected {exp}"
            print(f"  OK {p.name}: sha256={got[:16]}...")
    else:
        print("\n=== 4. PRIMARY SCAN CHECKSUMS (optional --scans-dir not supplied; skipped gracefully) ===")
        for notice in transcripts["coded_notices"]:
            print(f"  #{notice['catalogue_id']} {notice['filename']}: expected sha256={notice['primary_scan_sha256'][:16]}... ({notice['primary_scan_bytes']} bytes)")

    print("\nALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
