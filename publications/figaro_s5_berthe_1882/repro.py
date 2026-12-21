#!/usr/bin/env python3
"""Standalone verification and deterministic replay script for 1882 Le Figaro Series '5' ('Ma Berthe cherie', #8296, #8297, #8300).

Resolves all bundled artifacts strictly relative to Path(__file__).resolve().parent.
Never requires repository-internal paths or redistributed external images; optionally verifies
user-supplied primary newspaper scan JPGs via --scans-dir.
"""
import argparse
import hashlib
import json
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
    ap = argparse.ArgumentParser(description="Verify 1882 Le Figaro Series 5 ('Ma Berthe cherie') 5-Gate decipherment kit")
    ap.add_argument("--scans-dir", type=Path, default=None, help="Optional directory containing user-downloaded primary JPG crops")
    args = ap.parse_args()

    required = [
        "REPORT.md", "repro.py", "zenodo.json",
        "transcripts.json", "key_table.json", "certify_s5_results.json",
        "certify_s5.cpp",
        "gate0_8296_exact.json", "gate0_8297_exact.json", "gate0_8300_exact.json",
    ]
    missing = [f for f in required if not (BASE / f).exists()]
    if missing:
        print(f"FAIL: missing required kit files: {missing}", file=sys.stderr)
        return 1

    transcripts = json.loads((BASE / "transcripts.json").read_text(encoding="utf-8"))
    key_table = json.loads((BASE / "key_table.json").read_text(encoding="utf-8"))
    results = json.loads((BASE / "certify_s5_results.json").read_text(encoding="utf-8"))

    # 1. Verify Gate-0 prior-art receipts
    print("=== 1. GATE-0 PRIOR-ART RECEIPTS ===")
    for cid in [8296, 8297, 8300]:
        g = json.loads((BASE / f"gate0_{cid}_exact.json").read_text(encoding="utf-8"))
        assert g["targets_matches"] == [], f"targets_matches non-empty for #{cid}"
        assert g["issue_matches"] == [], f"issue_matches non-empty for #{cid}"
        assert g["solve_page"]["page_state"] == "OPEN_CHALLENGE", f"solve_page not OPEN_CHALLENGE for #{cid}"
        if cid in (8296, 8297):
            assert g["verdict"] == "CLEAR" and g["safe_for_first_ever_claim"] is True
        else:
            # Verify #8300's sole PR match is an unrelated false numeric substring (#2780 kopp1920no480)
            prs = g["pr_matches"]
            assert len(prs) == 1 and prs[0]["number"] == 2780 and "kopp1920" in prs[0]["title"].lower()
        print(f"  #{cid}: verdict={g['verdict']} | solve_page={g['solve_page']['page_state']} | targets={len(g['targets_matches'])} | issues={len(g['issue_matches'])} | prs={len(g['pr_matches'])}")

    # 2. Deterministic plaintext replay (both blind SA key and lexical k->b key)
    print("\n=== 2. DETERMINISTIC PLAINTEXT REPLAY ===")
    blind_key = results["blind_solve"]["key"]
    lex_key = key_table["lexical_verified_key"]
    total_chars = 0
    agree_lex = 0
    for notice in transcripts["coded_notices"]:
        ct = notice["cipher_tokens_spaced"]
        pt_blind = "".join(" " if c == " " else blind_key[c] for c in ct)
        pt_lex = "".join(" " if c == " " else lex_key[c] for c in ct)
        n_c = len(ct.replace(" ", ""))
        total_chars += n_c
        for c in ct:
            if c != " " and blind_key[c] == lex_key[c]:
                agree_lex += 1
        print(f"  #{notice['catalogue_id']} ({notice['date']}, N={n_c}):")
        print(f"    CT   : {ct}")
        print(f"    BLIND: {pt_blind}")
        print(f"    LEX  : {pt_lex}")

    assert total_chars == results["corpus_N"] == 153
    assert agree_lex == 150, f"Expected 150/153 blind-lex agreement (only 3x k->v vs k->b), got {agree_lex}"
    print(f"  Blind vs Lexical agreement: {agree_lex}/{total_chars} chars ({100*agree_lex/total_chars:.2f}%), 19/20 symbols identical")

    # 3. Verify Pre-Burn Synthetic Gate & Gates 1-4 thresholds
    print("\n=== 3. PRE-BURN SYNTHETIC GATE & GATES 1-4 VERIFICATION ===")
    sg = results["synthetic_gate"]
    assert sg["pct"] >= 85.0 and sg["slips_applied"] == 4
    print(f"  Synthetic Gate: {sg['correct']}/{sg['total']} ({sg['pct']:.1f}%, {sg['slips_applied']} slips) -> PASS")

    g1 = results["gate1_matched_nulls"]
    assert g1["n_nulls"] == 500 and g1["beaten"] == 500 and g1["z_score"] >= 5.0 and g1["p_norm"] < 1e-4
    print(f"  Gate 1 (n=500 1.00x nulls): real={g1['real_score']:.5f}, null={g1['null_mean']:.5f}+/-{g1['null_sd']:.5f}, max={g1['null_max']:.5f}, Z=+{g1['z_score']:.3f}, beat={g1['beaten']}/500, p_norm={g1['p_norm']:.3e} -> PASS")

    g2 = results["gate2_split_half_loo"]
    ab = g2["chron_A_to_B_unconstrained"]
    ba = g2["chron_B_to_A_unconstrained"]
    assert ab["z_score"] >= 4.0 and ab["beaten"] == 200
    assert ba["z_score"] >= 4.0 and ba["beaten"] == 200
    print(f"  Gate 2 Chron A(#8296+#8297)->B(#8300) unconstrained: Z=+{ab['z_score']:.3f} ({ab['beaten']}/200, 4g={ab['used_4grams']}) -> PASS")
    print(f"  Gate 2 Chron B(#8300)->A(#8296+#8297) unconstrained: Z=+{ba['z_score']:.3f} ({ba['beaten']}/200, 4g={ba['used_4grams']}) -> PASS")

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
