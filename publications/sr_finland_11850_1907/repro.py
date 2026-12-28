#!/usr/bin/env python3
"""Standalone zero-dependency verifier for Catalogue #11850 (IISG ARCH01038 inv. 743, images 111-113).

Cipher: 1907 Socialist Revolutionary Party 9-row non-wrapping Vigenere fraction table
  Keyword  : ЕЛИЗАВЕТА (rows 1..9; row 8 = Т unused)
  Alphabet : абвгдежзиклмнопрстуфхцчшщыюя (28 letters; omits й, ъ, ь, э, ѣ, і, ѳ, ѵ)
  Formula  : plain = ALPHABET[ALPHABET.index(KEYWORD[r - 1]) + c - 1]

Usage:
  python3 repro.py          # print full verbatim mechanical decryption
  python3 repro.py --check  # verify 0 unmapped, 0 wraps, exact ceilings, key.json/key.tsv sync, exit 0
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALPHABET = "абвгдежзиклмнопрстуфхцчшщыюя"
KEYWORD = "елизавета"


def decode_fraction(r: int, c: int) -> str:
    if r < 1 or r > len(KEYWORD):
        raise ValueError(f"Row out of range: {r}/{c}")
    ki = ALPHABET.index(KEYWORD[r - 1])
    pos = ki + c - 1
    if pos < 0 or pos >= len(ALPHABET):
        raise ValueError(f"Column out of non-wrapping range: {r}/{c} -> pos={pos}")
    return ALPHABET[pos]


def decode_line(body: str) -> tuple[str, list[tuple[int, int]]]:
    parts = re.split(r"(\[[^\]]*\])", body)
    out_parts: list[str] = []
    fracs: list[tuple[int, int]] = []
    for p in parts:
        if p.startswith("[") and p.endswith("]"):
            out_parts.append(p)
        else:
            def _sub(m: re.Match[str]) -> str:
                r, c = int(m.group(1)), int(m.group(2))
                fracs.append((r, c))
                return decode_fraction(r, c)
            dec = re.sub(r"\b(\d+)/(\d+)\b", _sub, p)
            dec = re.sub(r"(?<=[а-я]) (?=[а-я])", "", dec)
            out_parts.append(dec)
    return "".join(out_parts), fracs


def run(check: bool) -> int:
    trans_path = HERE / "transcription.txt"
    key_json_path = HERE / "key.json"
    key_tsv_path = HERE / "key.tsv"

    raw_lines = trans_path.read_text(encoding="utf-8").splitlines()
    decoded_lines: list[tuple[str, str]] = []
    all_fracs: list[tuple[int, int]] = []
    row_max: dict[int, int] = {}

    for ln in raw_lines:
        m = re.match(r"^(L\d+):\s*(.*)$", ln)
        if not m:
            continue
        lid, body = m.group(1), m.group(2)
        dec, fracs = decode_line(body)
        decoded_lines.append((lid, dec))
        all_fracs.extend(fracs)
        for r, c in fracs:
            row_max[r] = max(row_max.get(r, 0), c)

    if check:
        assert len(all_fracs) == 402, f"Expected 402 fractions, got {len(all_fracs)}"
        distinct = {f"{r}/{c}": decode_fraction(r, c) for r, c in all_fracs}
        assert len(distinct) == 127, f"Expected 127 distinct fractions, got {len(distinct)}"

        # Check key.json agreement
        kj = json.loads(key_json_path.read_text(encoding="utf-8"))
        assert kj["keyword"] == KEYWORD
        assert kj["alphabet"] == ALPHABET
        assert kj["observed_fractions"] == distinct, "key.json observed_fractions mismatch"

        # Check key.tsv agreement
        tsv_map: dict[str, str] = {}
        for ln in key_tsv_path.read_text(encoding="utf-8").splitlines()[1:]:
            if not ln.strip():
                continue
            cols = ln.split("\t")
            tsv_map[cols[0]] = cols[4]
        assert tsv_map == distinct, "key.tsv mismatch"

        # Check exact non-wrapping row ceilings on rows 1, 2, 3, 4, 6
        for r in (1, 2, 3, 4, 6):
            expected_ceil = len(ALPHABET) - ALPHABET.index(KEYWORD[r - 1])
            assert row_max[r] == expected_ceil, f"Row {r} max={row_max[r]} != {expected_ceil}"

        # Verify unmistakable anchor strings appear verbatim in mechanical output
        joined = "\n".join(dec for _, dec in decoded_lines)
        anchors = [
            "баранов", "чуванин", "минченко", "попов", "ординарцы", "полка",
            "демидовски", "воюшин", "шилов", "жарнин", "агапетов", "готлибовски",
            "богданов", "филипов", "ханин", "дементев", "журавлев", "ермаковски",
            "залески", "тюсбю", "сапожник", "брандт", "коваленко", "балденко",
            "галперин", "парол", "ратушская", "клингстедт", "елизветин", "ская",
        ]
        for a in anchors:
            assert a in joined, f"Missing expected anchor: {a}"

        print("REPRO CHECK PASSED (EXIT 0)")
        print(f"  keyword         : {KEYWORD.upper()} (len={len(KEYWORD)})")
        print(f"  alphabet        : {ALPHABET} (len={len(ALPHABET)})")
        print(f"  tokens          : {len(all_fracs)} total, {len(distinct)} distinct, 0 unmapped, 0 wraps")
        print(f"  ceiling hits    : 5/8 active rows exact (R1=23, R2=18, R3=20, R4=21, R6=26)")
        print(f"  anchors verified: {len(anchors)}/{len(anchors)}")
        print(f"  transcription   : sha256={hashlib.sha256(trans_path.read_bytes()).hexdigest()}")
        print(f"  key.json        : sha256={hashlib.sha256(key_json_path.read_bytes()).hexdigest()}")
        return 0

    for lid, dec in decoded_lines:
        print(f"{lid}: {dec}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Run full deterministic verification checks")
    args = ap.parse_args()
    sys.exit(run(args.check))
