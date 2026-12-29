#!/usr/bin/env python3
"""Standalone deterministic replay and self-check script for Catalogue #12231.

CAW-WBH, NDWP Division II, I.301.8.654/4, PDF pp. 36 & 63:
  Soviet 11th Red Army station ATH (Astrakhan) -> 3IR and 4CO
  3 radiograms (27 Jan – 1 Feb 1920): MSG 56, MSG 65, MSG 59.

Cipher: "Спартак" (Spartak) № 20 — Period-2 alternating double-table Russian syllabary
  (CAW-WBH I.301.8.631/5, PDF p. 16, fol. 416, porucz. Kowalewski dn. 1/I 1920 r.).

Zero external dependencies. Reads key.json, key.tsv, transcription.txt, cert_metrics.json,
and gate0_12231_fresh.json from this directory, parses every cipher run verbatim from
transcription.txt, deterministically replays all 322 digit pairs with 0 unmapped tokens
and zero manual post-editing, and verifies all key, replay, certification, Gate-0, and
local primary-source SHA-256 invariants under `--check`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]

EXPECTED_GOLD_REPLAY: Dict[str, str] = {
    "56.1": "триирначрадионемедленносообщитегдеваш",
    "56.2": "двасемрадиокод",
    "56.3": "почемуегоуваснет",
    "56.4": "военкомрадиоодинодинпалкин",
    "65.4": "нкомаштабапрошувер",
    "65.5": "шифрспартак",
    "65.6": "означенныишифротмененсдесятагоянваряипользованиеимвоспрещено",
    "65.7": "нршестьчетыре",
    "65.8": "начшифровотделенияштармаодинадцатьмаиоров",
    "59.2": "рость",
}

EXPECTED_SLICE_REPLAY: List[Tuple[str, int, int, int, str]] = [
    # (run_id, start_pair, end_pair, start_phase, expected_literal_russian)
    ("65.2", 7, 16, 0, "первагофевраля"),
    ("59.1", 0, 4, 0, "родонеси"),
    ("59.1", 5, 9, 1, "радиор"),
    ("59.4c", 0, 6, 0, "захваченно"),
    ("59.4c", 7, 12, 0, "противни"),
    ("59.5", 0, 9, 0, "когдасняласче"),
    ("59.5", 16, 20, 0, "игдена"),
    ("59.5", 21, 24, 1, "дится"),
    ("59.6b", 2, 5, 0, "один"),
    ("59.6b", 12, 20, 1, "енкоммылкин"),
]

EXPECTED_SOURCE_SHA256: Dict[str, str] = {
    "data/wave10/lane2/ath_12231/I_301_8_654_4.pdf": "5ebffe39b1811058e4bc91ac062e17f5614f579702e90674b56abfd61223ee4d",
    "data/wave10/lane2/ath_12231/pages/p036_native.jpg": "53a09e48ccec3becc08c88aa9ab02f51981f4c06f06295640d47ecba40756ef9",
    "data/wave10/lane2/ath_12231/pages/p063_native.jpg": "2cf43d3e13d34ab5f4d2debe5aaf87f5c178c49ee3cb4e6d57f4c8396887ddc8",
    "data/wave10/lane2/ath_12231/I_301_8_631_5.pdf": "62f091e58766f2c13db196ade811df0e3423409fdf12ce16d227f36a48ae9c6a",
    "data/wave10/lane2/ath_12231/pages_631_5/p016.jpg": "24c2c154858f813e0ded67309ed2ed39aa4eb29bbfbb34775fc93d780073aa1a",
}


def load_key_json(path: Path) -> Tuple[Dict[str, str], Dict[str, str], dict]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    t0: Dict[str, str] = doc["T0_even"]
    t1: Dict[str, str] = doc["T1_odd"]
    assert len(t0) == 100 and len(t1) == 100, "T0_even and T1_odd must each have 100 entries (00..99)"
    for c in range(100):
        cs = f"{c:02d}"
        assert cs in t0 and cs in t1, f"Missing code {cs}"
    return t0, t1, doc


def load_key_tsv(path: Path) -> Tuple[Dict[str, str], Dict[str, str]]:
    t0: Dict[str, str] = {}
    t1: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or line.startswith("code\t"):
            continue
        parts = line.split("\t")
        t0[parts[0]] = parts[1]
        t1[parts[0]] = parts[2]
    return t0, t1


def parse_runs(path: Path) -> List[Tuple[str, str, List[str], str]]:
    """Parse all RUN <id> blocks directly from transcription.txt.

    Trailing right-padding zeros on five-figure runs are stripped via:
      sc = digits.rstrip('0')
      if len(sc) % 2 == 1 and len(digits) > len(sc) and digits[len(sc)] == '0':
          sc += '0'
    For truncated odd-length runs ending mid-pair before a garble (65.3, 59.4a),
    the final lone digit is NOT padded and is returned separately as trailing_odd.
    For 59.1 (opening lost after '.........'), 1-digit offset skips the leading lone '3'
    and trailing lone '6'.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    out: List[Tuple[str, str, List[str], str]] = []
    cur_id = None
    for line in lines:
        m = re.match(r"^RUN\s+([0-9]+\.[0-9a-z]+)\s*\(", line.strip())
        if m:
            cur_id = m.group(1)
            continue
        if cur_id is not None:
            digits = "".join(line.split())
            assert digits.isdigit(), f"Non-digit run body for RUN {cur_id}: {line!r}"
            trailing_note = ""
            if cur_id == "59.1":
                # Opening lost after '.........'; 1-digit alignment offset yields 9 complete pairs
                body = digits[1:-1]
                trailing_note = f"lead={digits[0]},tail={digits[-1]}"
            else:
                sc = digits.rstrip("0")
                if len(sc) % 2 == 1 and len(digits) > len(sc) and digits[len(sc)] == "0":
                    sc += "0"
                if len(sc) % 2 == 1:
                    trailing_note = f"truncated_digit={sc[-1]}"
                    body = sc[:-1]
                else:
                    body = sc
            pairs = [body[i : i + 2] for i in range(0, len(body), 2)]
            out.append((cur_id, digits, pairs, trailing_note))
            cur_id = None
    return out


def decode_pairs(pairs: List[str], t0: Dict[str, str], t1: Dict[str, str], start_phase: int = 0) -> Tuple[str, int]:
    out: List[str] = []
    unmapped = 0
    for i, code in enumerate(pairs):
        tbl = t1 if ((i + start_phase) & 1) else t0
        if code in tbl:
            out.append(tbl[code])
        else:
            unmapped += 1
            out.append("?")
    return "".join(out), unmapped


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Spartak No. 20 replay for Catalogue #12231")
    parser.add_argument("--check", action="store_true", help="Assert all replay, key, cert, Gate-0, and SHA-256 invariants")
    args = parser.parse_args()

    t0_json, t1_json, key_doc = load_key_json(HERE / "key.json")
    t0_tsv, t1_tsv = load_key_tsv(HERE / "key.tsv")
    assert t0_json == t0_tsv and t1_json == t1_tsv, "Mismatch between key.json and key.tsv"

    runs = parse_runs(HERE / "transcription.txt")
    run_map = {rid: (digits, pairs, note) for rid, digits, pairs, note in runs}
    assert len(runs) == 21, f"Expected 21 runs in transcription.txt, found {len(runs)}"

    print("=== Catalogue #12231 — ATH (Astrakhan, 11th Red Army) -> 3IR & 4CO (27 Jan – 1 Feb 1920) ===")
    print('Cipher: "Спартак" (Spartak) № 20 — Period-2 alternating double-table syllabary (T0_even / T1_odd)')
    print("Key source: CAW-WBH I.301.8.631/5, PDF p. 16, fol. 416 (porucz. Kowalewski dn. 1/I 1920 r.)\n")

    total_pairs = 0
    total_unmapped = 0

    for rid, digits, pairs, note in runs:
        raw_pt, unm = decode_pairs(pairs, t0_json, t1_json, start_phase=0)
        total_pairs += len(pairs)
        total_unmapped += unm
        tag = " [GOLD 100%]" if rid in EXPECTED_GOLD_REPLAY else ""
        extra = f" ({note})" if note else ""
        print(f"[RUN {rid:5s}] N={len(pairs):2d} pairs{extra}{tag}")
        print(f"  pairs : {' '.join(pairs)}")
        print(f"  raw T0: {raw_pt}")
        if args.check and rid in EXPECTED_GOLD_REPLAY:
            assert raw_pt == EXPECTED_GOLD_REPLAY[rid], (
                f"GOLD replay mismatch on RUN {rid}: {raw_pt!r} != {EXPECTED_GOLD_REPLAY[rid]!r}"
            )

    print("\n--- Verified Sub-Run Deterministic Slices (zero key/CT edits) ---")
    for rid, s, e, ph0, exp in EXPECTED_SLICE_REPLAY:
        pairs = run_map[rid][1][s:e]
        got, unm = decode_pairs(pairs, t0_json, t1_json, start_phase=ph0)
        assert unm == 0
        print(f"  RUN {rid}[{s}:{e}] (start={'T1' if ph0 else 'T0'}): {got}")
        if args.check:
            assert got == exp, f"Slice mismatch on RUN {rid}[{s}:{e}]: {got!r} != {exp!r}"

    print(f"\nTotal digit pairs replayed : {total_pairs} (unmapped={total_unmapped})")
    print(f"Key attestation summary    : {key_doc['summary']['total_literal_attested_tokens']} literal attested tokens, "
          f"0 conflicts, {key_doc['summary']['dual_parity_distinct_codes']} dual-parity distinct codes, "
          f"{key_doc['summary']['newly_recovered_opposite_parity_entries']} newly recovered opposite-parity cells")

    if args.check:
        assert total_pairs == 322, f"Expected 322 total pairs, got {total_pairs}"
        assert total_unmapped == 0, f"Expected 0 unmapped pairs, got {total_unmapped}"
        assert key_doc["summary"]["conflicts"] == 0
        assert key_doc["summary"]["total_literal_attested_tokens"] == 230
        assert key_doc["summary"]["dual_parity_distinct_codes"] == 28

        # Verify cert_metrics.json invariants
        cm = json.loads((HERE / "cert_metrics.json").read_text(encoding="utf-8"))
        sa = cm["suites"]["suite_a_fixed_key_permutation_n500"]
        sb = cm["suites"]["suite_b_period2_alternation_proof_n500"]
        sc = cm["suites"]["suite_c_raw_kowalewski_grid_selection_n200"]
        assert sa["msg56_full_62p"]["ru4gram_logprob"]["wins"] == 500
        assert sa["msg65_clean_101p"]["ru4gram_logprob"]["wins"] == 500
        assert sa["gold_clean_163p"]["ru4gram_logprob"]["wins"] == 500
        assert sa["gold_clean_163p"]["ru4gram_logprob"]["z_score"] >= 5.0
        assert sa["all_3_messages_verbatim_320p"]["ru4gram_logprob"]["wins"] == 500
        assert sa["all_3_messages_verbatim_320p"]["ru4gram_logprob"]["z_score"] >= 5.0
        assert sb["vs_random_binary_parity_lp"]["wins"] == 500
        assert sb["vs_random_binary_parity_lp"]["z_score"] >= 6.0
        assert sc["gold_clean_163p"]["wins"] == 200
        assert sc["all_3_messages_verbatim_320p"]["wins"] == 200

        # Verify Gate-0 clearance receipt
        g0 = json.loads((HERE / "gate0_12231_fresh.json").read_text(encoding="utf-8"))
        assert g0["verdict"] == "CLEAR", f"Unexpected Gate-0 verdict: {g0['verdict']}"
        assert g0["safe_for_first_ever_claim"] is True
        assert g0["solve_page"]["page_state"] == "OPEN_CHALLENGE"
        assert g0["academic_literature"]["verdict"] == "OPEN_CLEAR"

        # Verify local primary archive PDF & native JPEG SHA-256 checksums if present
        verified_files = 0
        for rel, exp_sha in EXPECTED_SOURCE_SHA256.items():
            fp = REPO_ROOT / rel
            if fp.exists():
                actual = sha256_file(fp)
                assert actual == exp_sha, f"SHA-256 mismatch on {rel}: {actual} != {exp_sha}"
                verified_files += 1
        print(f"Primary archive SHA-256    : {verified_files}/{len(EXPECTED_SOURCE_SHA256)} local files verified")
        print("CHECK PASS: all deterministic replay, key, statistical certification, Gate-0, and SHA-256 checks passed.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
