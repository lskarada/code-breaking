#!/usr/bin/env python3
"""Standalone deterministic reproduction & verification script for:
  Gen. Manuel Garcia Vigil -> Gen. Alvaro Obregon 9 Oct 1920 "Indescifrable" Telegram
  (UNM FAPECFT id/2768, ff. 28-29, Cyphersolver #5520, 4-row table F-G-U-P)

Stdlib Python 3.9+ only. Runs standalone from inside this publication directory or Zenodo archive.
Pass --pdf <path> to also verify the external UNM FAPECFT PDF SHA-256.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHIFTS = (5, 6, 20, 15)  # F-G-U-P
EXPECTED_PDF_SHA256 = "563685a5c0642303772e501b1d52370800307d043c73e01b67103b457e5703d5"
EXPECTED_PDF_BYTES = 7325855
EXPECTED_CERT_SHA256 = "4ace66f2d904135763b63db7efe27a20b632b79b67f9a13d359966bc768ca600"

RAW_WORDS = [
    ("B1", [7, 51]),
    ("B1", [38, 51, 49, 53, 63, 13, 50]),
    ("B1", [32, 35]),
    ("B1", [12, 41, 26]),
    ("B1", [71, 51]),
    ("B1", [40, 4, 26, 72, 94]),
    ("B1", [73, 95, 76, 94, 92, 98, 25, 35]),
    ("B1", [76, 51, 77, 74, 63, 24, 78, 73]),
    ("B1", [22, 7]),
    ("B1", [65, 13, 22, 32]),
    ("B1", [29, 21, 73, 72, 50, 35]),
    ("B2", [15, 26, 9, 2, 10]),
    ("B2", [51, 9]),
    ("B2", [33, 4]),
    ("B2", [11, 35, 25, 51, 38]),
    ("B2", [25, 10, 49, 41, 33, 51, 34, 40, 10, 39]),
    ("B2", [24, 35, 33, 36, 38, 10, 23, 47, 40, 35, 38, 4, 73, 77]),
    ("B2", [50, 26]),
    ("B2", [14, 41]),
    ("B2", [29, 9, 40, 51, 38, 24, 63, 9, 49, 67, 73, 72]),
    ("B2", [34, 1, 29, 61, 67, 22, 70]),
    ("B2", [63, 34]),
    ("B2", [1, 22, 14]),
    ("B2", [26, 70, 51, 24, 49, 67, 10, 34, 63, 39]),
    ("B2", [50, 63]),
    ("B2", [50, 4, 14, 16, 40, 22, 50, 35, 14]),
    ("B2", [47, 7]),
    ("B2", [49]),
    ("B2", [62, 26]),
    ("B2", [32, 22]),
    ("B2", [53, 34, 67, 73, 72]),
    ("B2", [51, 34]),
    ("B2", [52, 47, 17, 35, 76]),
    ("B2", [50, 26]),
    ("B2", [34, 16, 51, 39, 78, 76, 73, 77]),
    ("B2", [51, 34, 63, 71, 98, 27, 73, 77]),
]


def decode_num(n, shifts=SHIFTS):
    if 1 <= n <= 26:
        idx = (n - 1 + shifts[0]) % 26
    elif 27 <= n <= 52:
        idx = (n - 27 + shifts[1]) % 26
    elif 53 <= n <= 78:
        idx = (n - 53 + shifts[2]) % 26
    elif 79 <= n <= 99:
        idx = (n - 79 + shifts[3]) % 26
    else:
        raise ValueError("Token out of range: %d" % n)
    return chr(ord("a") + idx)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Verify Obregon #5520 publication bundle.")
    ap.add_argument("--pdf", type=Path, default=None, help="Optional path to UNM PDF fapecft_2768.pdf")
    args = ap.parse_args()

    tokens = [n for _, nums in RAW_WORDS for n in nums]
    decoded = " ".join("".join(decode_num(n) for n in nums) for _, nums in RAW_WORDS)
    row4_tokens = [(n, decode_num(n)) for n in tokens if n >= 79]
    print("Obregon #5520 Deterministic Replay (Table F-G-U-P, shifts=%s)" % (list(SHIFTS),))
    print("  N_tokens=%d | n_words=%d | row4_count=%d (%s)" % (len(tokens), len(RAW_WORDS), len(row4_tokens), row4_tokens))
    print("  Decoded (raw ink verbatim):")
    print("   ", decoded)

    cert_path = HERE / "cert_5520.json"
    cert_sha = sha256_file(cert_path)
    assert cert_sha == EXPECTED_CERT_SHA256, "cert_5520.json SHA mismatch: %s" % cert_sha
    print("  SHA-256 OK: cert_5520.json (%s)" % cert_sha[:16])

    pdf_candidates = [args.pdf] if args.pdf else [
        HERE / "fapecft_2768.pdf",
        HERE.parent.parent / "data/wave6/obregon_5520/fapecft_2768.pdf",
    ]
    pdf_path = next((p for p in pdf_candidates if p and p.exists()), None)
    if pdf_path:
        pdf_sha = sha256_file(pdf_path)
        assert pdf_sha == EXPECTED_PDF_SHA256 and pdf_path.stat().st_size == EXPECTED_PDF_BYTES
        print("  SHA-256 OK: External UNM PDF %s (%s)" % (pdf_path.name, pdf_sha[:16]))
    else:
        print("  [INFO] External UNM PDF not bundled (download https://digitalrepository.unm.edu/fapecft/2768/ ; expected %d bytes, sha256=%s)" % (
            EXPECTED_PDF_BYTES, EXPECTED_PDF_SHA256))

    cert = json.loads(cert_path.read_text(encoding="utf-8"))
    assert cert["N_tokens"] == len(tokens) == 173
    assert cert["n_words"] == len(RAW_WORDS) == 36
    assert tuple(cert["recovered_shifts"]) == SHIFTS
    assert cert["decoded_raw_ink"] == decoded

    g1 = cert["gate1"]
    nulls = g1["null_scores"]
    assert len(nulls) == g1["n_nulls"] == 500
    mu = sum(nulls) / len(nulls)
    sd = math.sqrt(sum((x - mu) ** 2 for x in nulls) / (len(nulls) - 1))
    mx = max(nulls)
    beats = sum(1 for x in nulls if g1["real_q4"] > x)
    z_recomp = (g1["real_q4"] - mu) / sd
    gap_over_max = (g1["real_q4"] - mx) / sd
    emp_p = (len(nulls) - beats + 1.0) / (len(nulls) + 1.0)
    assert beats == g1["beats"] == 500 and abs(z_recomp - g1["Z"]) < 1e-3 and abs(emp_p - g1["emp_p"]) < 1e-5
    print("  Gate 1 verified: real_q4=%.6f | null=%.6f+-%.6f | max_null=%.6f | beats=%d/%d | emp_p=%.6f | gap_above_max=+%.2f SD | Z=+%.4f" % (
        g1["real_q4"], mu, sd, mx, beats, len(nulls), emp_p, gap_over_max, z_recomp))

    g2 = cert["gate2_loo"]
    assert tuple(g2["fitA_shifts"]) == SHIFTS and tuple(g2["fitB_shifts"]) == SHIFTS
    assert g2["eval_A_on_B_Z"] >= 4.0 and g2["eval_B_on_A_Z"] >= 4.0
    print("  Gate 2 LOO verified: A->B Z=+%.4f (q4=%.6f) | B->A Z=+%.4f (q4=%.6f)" % (
        g2["eval_A_on_B_Z"], g2["eval_A_on_B_q4"], g2["eval_B_on_A_Z"], g2["eval_B_on_A_q4"]))

    g3 = cert["gate3_multilang"]
    es_q = g3["es"]["real_q4"]
    best_other = max(v["real_q4"] for k, v in g3.items() if k != "es")
    assert es_q > best_other + 0.5
    print("  Gate 3 Multi-Lang verified: es q4=%.6f (Z=+%.4f) beats closest distractor by +%.4f nats" % (
        es_q, g3["es"]["Z"], es_q - best_other))

    pa = json.loads((HERE / "prior_art_obregon_5520_verified.json").read_text(encoding="utf-8"))
    pr = json.loads((HERE / "pr2494_audit.json").read_text(encoding="utf-8"))
    assert pa["solve_page"]["page_state"] == "OPEN_CHALLENGE" and pa["solve_page"]["page_targets"] == []
    assert pr["solves_5520"] is False and pr["publishes_FGUP"] is False
    print("  Gate 0 + PR #2494 audit verified: #5520 OPEN_CHALLENGE, PR #2494 explicitly marks #5520 unresolved.")
    print("ALL CHECKS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
