#!/usr/bin/env python3
"""Standalone deterministic reproduction & statistical verification script for
1575 Viceregal Naples Cipher Letter to King Philip II (ES/FHB - CD/ALCORT/D/0056, #2861).

Uses Python 3.9+ stdlib only. Runs standalone from inside this publication folder or
Zenodo archive (no gitignored scratch dependencies). Pass --pdf <path> to also verify
the external DARA Aragon PDF (https://dara.aragon.es/opac/app/item?i=764906).
"""
import argparse
import collections
import hashlib
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EXPECTED_PDF_BYTES = 1903106
EXPECTED_PDF_SHA256 = "05cb0f906708182483efb94682574142efaace91ecf30dba88f7b750878afe5f"
EXPECTED_FOLIO4_SHA256 = "cbd2d3a18a88af8a3bce2379bb2f62a81e7e064f770195df785f2282c30a9e84"
M_T2 = 485
M_ALL = 1800


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stats_from_list(xs):
    n = len(xs)
    mn = sum(xs) / n
    sd_pop = math.sqrt(sum((x - mn) ** 2 for x in xs) / n)
    sd_samp = math.sqrt(sum((x - mn) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    return mn, sd_samp, sd_pop


def replay_decode(trans_path: pathlib.Path, key_path: pathlib.Path):
    key_doc = json.loads(key_path.read_text(encoding="utf-8"))
    exact_map = key_doc["exact_token_map"]
    nom_map = key_doc["nomenclators_unresolved_external_sheet"]

    lines = []
    total_tokens = 0
    decoded_tokens = 0
    unresolved_tokens = []
    unmapped_tokens = []
    tok_freq = collections.Counter()

    for line in trans_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        ltag, body = line.split(":", 1)
        toks = body.split()
        flat_parts = []
        for t in toks:
            if t in ("[", "]"):
                flat_parts.append(t)
                continue
            total_tokens += 1
            tok_freq[t] += 1
            if t in exact_map:
                decoded_tokens += 1
                flat_parts.append(exact_map[t])
            elif t in nom_map:
                unresolved_tokens.append((ltag, t))
                flat_parts.append(nom_map[t])
            else:
                unmapped_tokens.append((ltag, t))
                flat_parts.append("<?%s?>" % t)
        lines.append((ltag, "".join(flat_parts)))

    return {
        "total_tokens": total_tokens,
        "decoded_tokens": decoded_tokens,
        "coverage_pct": round(100.0 * decoded_tokens / total_tokens, 2),
        "unique_types": len(tok_freq),
        "unresolved_tokens": unresolved_tokens,
        "unmapped_tokens": unmapped_tokens,
        "lines": lines,
    }


def main():
    ap = argparse.ArgumentParser(description="Verify 1575 King Philip II (#2861) publication bundle.")
    ap.add_argument("--pdf", type=pathlib.Path, default=None, help="Optional path to DARA PDF FHB_CD_ALCORT_D_0056.pdf")
    args = ap.parse_args()

    errors = []
    ver_path = HERE / "verification.json"
    trans_path = HERE / "transcript_v3_final.txt"
    key_path = HERE / "key_table_2861.json"
    dec_path = HERE / "decoded_2861.json"
    g1_path = HERE / "gate1_500nulls.json"
    g2_path = HERE / "gate2_split_half.json"
    g3_path = HERE / "gate3_4lang.json"
    g4_path = HERE / "gate4_replay.json"
    pa_path = HERE / "prior_art_philip2_2861_clean.json"

    for p in [ver_path, trans_path, key_path, dec_path, g1_path, g2_path, g3_path, g4_path, pa_path]:
        if not p.exists():
            errors.append("Missing required bundle artifact: %s" % p)
    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit(1)

    ver_doc = json.loads(ver_path.read_text(encoding="utf-8"))
    trans_sha = sha256_file(trans_path)
    key_sha = sha256_file(key_path)
    dec_sha = sha256_file(dec_path)

    # Optional external PDF verification (copyrighted archive PDF not redistributed)
    pdf_candidates = [args.pdf] if args.pdf else [
        HERE / "FHB_CD_ALCORT_D_0056.pdf",
        HERE.parent.parent / "results/local_audit/incident_2861/recovered/FHB_CD_ALCORT_D_0056.pdf",
    ]
    pdf_path = next((p for p in pdf_candidates if p and p.exists()), None)
    if pdf_path:
        pdf_sha = sha256_file(pdf_path)
        pdf_bytes = pdf_path.stat().st_size
        if pdf_bytes != EXPECTED_PDF_BYTES or pdf_sha != EXPECTED_PDF_SHA256:
            errors.append("External DARA PDF byte/SHA-256 mismatch")
        pdf_status = "VERIFIED (%d bytes | sha256=%s)" % (pdf_bytes, pdf_sha)
    else:
        pdf_status = "NOT BUNDLED (download https://dara.aragon.es/opac/app/item?i=764906 ; expected %d bytes, sha256=%s)" % (
            EXPECTED_PDF_BYTES, EXPECTED_PDF_SHA256)

    assert ver_doc["source_comparison"]["observed_sha256"] == EXPECTED_PDF_SHA256
    assert ver_doc["pages"][0]["regenerated_sha256"] == EXPECTED_FOLIO4_SHA256

    dec_saved = json.loads(dec_path.read_text(encoding="utf-8"))
    replayed = replay_decode(trans_path, key_path)
    if replayed["unmapped_tokens"]:
        errors.append("Unmapped tokens present: %s" % (replayed["unmapped_tokens"],))
    if replayed["decoded_tokens"] != dec_saved["decoded_tokens"] or replayed["total_tokens"] != dec_saved["total_cipher_tokens"]:
        errors.append("Replayed token counts differ from saved decoded_2861.json")
    for (ltag, flat), saved_item in zip(replayed["lines"], dec_saved["lines"]):
        if ltag != saved_item["line"] or flat != saved_item["decoded_flat"]:
            errors.append("Line mismatch at %s" % ltag)

    g1 = json.loads(g1_path.read_text(encoding="utf-8"))
    g2 = json.loads(g2_path.read_text(encoding="utf-8"))
    g3 = json.loads(g3_path.read_text(encoding="utf-8"))
    g4 = json.loads(g4_path.read_text(encoding="utf-8"))
    pa = json.loads(pa_path.read_text(encoding="utf-8"))

    ns = g1["null_scores"]
    if len(ns) != 500:
        errors.append("Expected 500 nulls in Gate 1, found %d" % len(ns))
    mn, sd_samp, sd_pop = stats_from_list(ns)
    z_samp = (g1["real_score"] - mn) / sd_samp
    z_pop = (g1["real_score"] - mn) / sd_pop
    beats = sum(1 for x in ns if g1["real_score"] > x)
    emp_p = (len(ns) - beats + 1) / (len(ns) + 1)
    p_param_samp = 0.5 * math.erfc(z_samp / math.sqrt(2.0))
    bonf_t2 = p_param_samp * M_T2
    bonf_all = p_param_samp * M_ALL

    if beats != 500 or z_samp < 5.0 or bonf_all >= 1e-4:
        errors.append("Gate 1 statistical threshold failed")
    if not g4["exact_bitwise_match"]:
        errors.append("Gate 4 bitwise replay flag is False")
    if dec_saved["transcript_sha256"] != trans_sha or dec_saved["key_table_sha256"] != key_sha:
        errors.append("Saved decoded_2861.json hash mismatch")
    if g4["provenance_chain"]["folio_4_jpg_sha256"] != EXPECTED_FOLIO4_SHA256:
        errors.append("Gate 4 folio_4_jpg_sha256 mismatch")

    print("=== DETERMINISTIC REPRODUCTION & VERIFICATION: 1575 KING PHILIP II (#2861) ===")
    print("Archive Reference     : ES/FHB - CD/ALCORT/D/0056 (DARA i=764906)")
    print("External DARA PDF     :", pdf_status)
    print("transcript_v3_final   : sha256=%s" % trans_sha)
    print("key_table_2861.json   : sha256=%s" % key_sha)
    print("decoded_2861.json     : sha256=%s" % dec_sha)
    print()
    print("--- LIVE GATE-0 RECEIPT ---")
    print("Checked UTC           : %s | targets_tree=%d | targets_matches=%s | page=%s" % (
        pa["checked_at_utc"], pa["targets_tree_count"], pa["targets_matches"], pa["solve_page"]["page_state"]))
    print()
    print("--- DETERMINISTIC TOKEN DECODE ---")
    print("Coverage              : %d/%d (%.2f%%) | unique_types=%d | unresolved=%d" % (
        replayed["decoded_tokens"], replayed["total_tokens"], replayed["coverage_pct"],
        replayed["unique_types"], len(replayed["unresolved_tokens"])))
    for ltag, flat in replayed["lines"]:
        print("  %s: %s" % (ltag, flat))
    print()
    print("--- FIVE-GATE BLIND STATISTICAL VERIFICATION ---")
    print("Gate 1 (n=500, es_26) : N=%d, V=%d, real=%.4f (%.4f/atom) | null=%.4f+/-%.4f | max_null=%.4f" % (
        g1["N_atoms"], g1["V_atoms"], g1["real_score"], g1["real_score"] / g1["N_atoms"], mn, sd_samp, max(ns)))
    print("                        Z_samp=%+.4f (Z_pop=%+.4f) | beats=%d/500 | emp_p=%.6f | p_param=%.3e | bonf(m=%d)=%.3e" % (
        z_samp, z_pop, beats, emp_p, p_param_samp, M_ALL, bonf_all))
    for sn, sv in g2["splits"].items():
        print("Gate 2 (%s): heldout=%.4f | within_class_Z=%+.4f (%d/%d) | unrestricted_Z=%+.4f" % (
            sn, sv["heldout_score"], sv["within_class_z"], sv["within_class_beats"], sv["n_perms"], sv["unrestricted_z"]))
    for ln, lv in g3["languages"].items():
        print("Gate 3 (%-8s)     : real=%.4f | Z=%+.4f (%d/%d)" % (ln, lv["real_score"], lv["z"], lv["beats"], lv["n_nulls"]))
    print("Gate 4 (replay)       : orig=%s rep1=%s rep2=%s exact_match=%s" % (
        g4["orig_score"], g4["replay1_score"], g4["replay2_score"], g4["exact_bitwise_match"]))

    if errors:
        print("\nVERIFICATION FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nALL PHILIP II (#2861) REPRODUCTION & INTEGRITY CHECKS PASSED (EXIT 0).")


if __name__ == "__main__":
    main()
