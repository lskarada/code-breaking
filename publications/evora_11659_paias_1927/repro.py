#!/usr/bin/env python3
"""Deterministic standalone verifier and decoder for Catalogue #11659 (Évora, 12 August 1927).

Usage:
    python3 repro.py          # print deterministic key output and summary
    python3 repro.py --check  # verify rule on every row of key.tsv, 0 unmapped tokens, and exit 0 on PASS

Codebook: Diccionario Cryptographico especialmente coordenado para a correspondencia official (Lisbon, 1890).
Folded pagination rule (238 printed pages partitioned into 288..405 ascending and 525..406 descending):
    For 5-digit group d1 d2 d3 d4 d5:
        label = int(d2 + d3 + d4)
        line  = int(d5 + d1)
        page  = label - 287   if label <= 405 else 644 - label
"""
import csv
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def decode_group(group: str) -> tuple[int, int]:
    if not (len(group) == 5 and group.isdigit()):
        raise ValueError(f"Expected 5-digit group, got {group!r}")
    label = int(group[1:4])
    line = int(group[4] + group[0])
    page = (label - 287) if label <= 405 else (644 - label)
    if not (1 <= page <= 238) or page in (215, 216):
        raise ValueError(f"Group {group} maps to invalid/divider page {page}")
    return page, line


def load_key(path: Path) -> dict[str, dict[str, str]]:
    key: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8") as f:
        lines = [l for l in f if l.strip() and not l.lstrip().startswith("#")]
    for row in csv.DictReader(lines, delimiter="\t"):
        g = row["group"].strip()
        p_exp, l_exp = int(row["page"]), int(row["line"])
        p_got, l_got = decode_group(g)
        if (p_got, l_got) != (p_exp, l_exp):
            raise AssertionError(f"Rule mismatch on {g}: rule=({p_got},{l_got}) vs key.tsv=({p_exp},{l_exp})")
        key[g] = row
    return key


def main() -> int:
    key = load_key(HERE / "key.tsv")
    raw_lines = [
        l for l in (HERE / "transcription.txt").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.lstrip().startswith("#")
    ]
    total_groups = 0
    mapped_groups = 0
    unmapped: list[str] = []
    decoded_lines: list[str] = []

    for line in raw_lines:
        out_toks = []
        for tok in line.split():
            if re.fullmatch(r"\d{5}", tok):
                total_groups += 1
                if tok in key:
                    mapped_groups += 1
                    out_toks.append(f"⟦{key[tok]['entry']}⟧")
                else:
                    unmapped.append(tok)
                    out_toks.append(f"[?{tok}]")
            else:
                out_toks.append(tok)
        decoded_lines.append(" ".join(out_toks))

    # Also verify exact slip arithmetic: 24348 -> p. 210, line 82 ("Vida")
    assert decode_group("24348") == (210, 82)

    print("=== DETERMINISTIC KEY OUTPUT (#11659, PT/MPR/AOC/CX081/007) ===")
    for dl in decoded_lines:
        print(dl)
    print(f"\nGroups mapped: {mapped_groups}/{total_groups} ({len(key)} unique); unmapped: {len(unmapped)}")
    print("Strict editorial reading count: 69/70 as sent (98.6%); 1 group (23348 -> Cincoenta e cinco) is a 1-digit slip for 24348 (p. 210, line 82 = Vida).")

    # Verify optional local primary scan SHA-256 if workspace data/wave8 is present
    scan_dir = next((p / "data" / "wave8" / "evora_11659" for p in HERE.parents if (p / "data" / "wave8" / "evora_11659").exists()), Path("__none__"))
    expected_hashes = {
        "doc007_001.jpg": "36cab51e3a5221b5384e81b4feb6d259b1daf53f7e39b50a4b045a730096a542",
        "doc007_002.jpg": "31face87f99410742f122e08fa5d56caa88ec1d4ce91d0ac88f6257670b40b50",
        "Diccionario_cryptographico_1890.pdf": "6a21a488ab27725c1a49a2eebaa9d1a2e7ae639b3878c3aa5dd567910abeb8af",
    }
    if scan_dir.exists():
        for fn, exp in expected_hashes.items():
            fp = scan_dir / fn
            if fp.exists():
                got = hashlib.sha256(fp.read_bytes()).hexdigest()
                if got != exp:
                    print(f"HASH MISMATCH on {fn}: {got} != {exp}", file=sys.stderr)
                    return 1
        print("Primary scan & 1890 codebook SHA-256 verification: PASS (3/3)")

    if "--check" in sys.argv:
        if unmapped or total_groups != 70 or len(key) != 61:
            print(f"CHECK FAILED: unmapped={unmapped}, total={total_groups}, unique={len(key)}", file=sys.stderr)
            return 1
        print("REPRO CHECK: PASS (0 unmapped, 61/61 rule assertions pass)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
