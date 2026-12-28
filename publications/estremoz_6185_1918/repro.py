#!/usr/bin/env python3
"""Deterministic standalone verifier and decoder for Catalogue #6185 (Estremoz, c. October 1918).

Usage:
    python3 repro.py          # print deterministic raw key output and editorial summary
    python3 repro.py --check  # verify exact 5-block Army pagination law on all 34 groups, 0 unmapped tokens, exit 0 on PASS

Codebook:
    Diccionario Cryptographico especialmente coordenado para a correspondencia official (Lisbon, 1890).
    Digit layout for #6185 (5-digit group d1 d2 d3 d4 d5): L1 P1 P2 P3 L2
        label = int(d2 + d3 + d4)
        line  = int(d1 + d5)

Exact 5-block Portuguese Army pagination bijection (content page n in 1..236 -> 3-digit label in 101..699;
printed page p = n for words n <= 214, and p = n + 2 for geography n >= 215 skipping divider leaves pp. 215-216):
    Block 1 (n =   1.. 50): label = 2*n +  99  (101..199, step 2, odd)
    Block 2 (n =  51..100): label = 3*n +  55  (208..355, step 3, == 1 mod 3)
    Block 3 (n = 101..150): label = 2*n + 163  (365..463, step 2, odd)
    Block 4 (n = 151..200): label = 3*n +  19  (472..619, step 3, == 1 mod 3)
    Block 5 (n = 201..236): label = 2*n + 227  (629..699, step 2, odd)

Independent out-of-sample verification:
    MPR 101541 (PT/MPR/AOC/CX030/040, 2 June 1926, Portuguese Army telegram with contemporary black-ink glosses)
    uses the IDENTICAL 5-block pagination bijection (with digit layout P1 L2 L1 P2 P3), verifying 21/21 glosses
    across all 5 blocks.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def encode_army_n(n: int) -> tuple[int, int]:
    """Return (label, block_id) for content page n in 1..236."""
    if 1 <= n <= 50:
        return 2 * n + 99, 1
    if 51 <= n <= 100:
        return 3 * n + 55, 2
    if 101 <= n <= 150:
        return 2 * n + 163, 3
    if 151 <= n <= 200:
        return 3 * n + 19, 4
    if 201 <= n <= 236:
        return 2 * n + 227, 5
    raise ValueError(f"Content page out of range: {n}")


LBL_TO_META: dict[int, tuple[int, int, int]] = {}
for _n in range(1, 237):
    _lbl, _blk = encode_army_n(_n)
    _page = _n if _n <= 214 else _n + 2
    assert _lbl not in LBL_TO_META, f"Duplicate label {_lbl}"
    LBL_TO_META[_lbl] = (_blk, _n, _page)


def decode_group_6185(group: str) -> tuple[int | None, int | None, int | None, int]:
    """Decode a 5-digit #6185 group (layout L1 P1 P2 P3 L2) -> (block, content_n, printed_page, line).
    Returns (None, None, None, line) if the 3-digit label is outside the 236-element 5-block bijection."""
    if not (len(group) == 5 and group.isdigit()):
        raise ValueError(f"Expected 5-digit group, got {group!r}")
    label = int(group[1:4])
    line = int(group[0] + group[4])
    meta = LBL_TO_META.get(label)
    if meta is None:
        return None, None, None, line
    blk, n, page = meta
    return blk, n, page, line


def decode_group_101541(group: str) -> tuple[int, int]:
    """Decode a 5-digit MPR 101541 (1926 Army control) group (layout P1 L2 L1 P2 P3) -> (printed_page, line)."""
    label = int(group[0] + group[3] + group[4])
    line = int(group[2] + group[1])
    if label not in LBL_TO_META:
        raise ValueError(f"Invalid label {label} for control group {group}")
    return LBL_TO_META[label][2], line


def load_key(path: Path) -> dict[str, dict[str, str]]:
    key: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8") as f:
        lines = [l for l in f if l.strip() and not l.lstrip().startswith("#")]
    for row in csv.DictReader(lines, delimiter="\t"):
        g = row["group"].strip()
        blk, n, page, line = decode_group_6185(g)
        if row["status"].strip() == "copyist_slip":
            assert blk is None and page is None, f"Expected invalid label for slip row {g}, got p.{page}"
            assert int(row["line"]) == line
        else:
            assert (blk, n, page, line) == (
                int(row["block"]),
                int(row["content_n"]),
                int(row["page"]),
                int(row["line"]),
            ), f"Rule mismatch on {g}: rule=({blk},{n},{page},{line}) vs key.tsv={row}"
        key[g] = row
    return key


def verify_control_101541() -> int:
    """Verify all 21 eye-verified glossed groups of independent 1926 Army control MPR 101541."""
    ctrl = [
        ("36122", 89, 16, "Entroncamento"),
        ("64867", 222, 84, "* Coimbra"),
        ("55038", 173, 5, "Provocar. Provocação"),
        ("21365", 70, 31, "des (syllaba)"),
        ("18381", 41, 38, "Carril"),
        ("26608", 51, 66, "Comboio"),
        ("30483", 110, 40, "General"),
        ("34685", 111, 64, "Gomes"),
        ("30504", 83, 50, "Elemento"),
        ("18437", 19, 48, "Arma"),
        ("26395", 80, 36, "Distribuir. Distribuição"),
        ("23659", 68, 63, "Delegado"),
        ("65007", 196, 5, "Sul"),
        ("61804", 195, 81, "Sueste"),
        ("61049", 211, 1, "Vigilancia"),
        ("53868", 183, 83, "Rigoroso"),
        ("49633", 135, 69, "Linha"),
        ("31637", 94, 61, "Esta"),
        ("49309", 123, 39, "Informar. Informação"),
        ("64977", 227, 94, "* Lisboa"),
        ("55814", 165, 85, "Policia"),
    ]
    for g, exp_p, exp_ln, _entry in ctrl:
        got_p, got_ln = decode_group_101541(g)
        assert (got_p, got_ln) == (exp_p, exp_ln), f"Control 101541 mismatch on {g}: ({got_p},{got_ln}) != ({exp_p},{exp_ln})"
    return len(ctrl)


def main() -> int:
    key = load_key(HERE / "key.tsv")
    # Also cross-check key.json if present
    key_json_path = HERE / "key.json"
    if key_json_path.exists():
        kj = json.loads(key_json_path.read_text(encoding="utf-8"))
        assert len(kj["entries"]) == len(key), "key.json entry count mismatch"

    raw_lines = [
        l for l in (HERE / "transcription.txt").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.lstrip().startswith("#")
    ]
    total_groups = 0
    valid_groups = 0
    slip_groups = 0
    unmapped: list[str] = []
    decoded_lines: list[str] = []

    for line in raw_lines:
        out_toks = []
        for tok in line.split():
            m = re.fullmatch(r"(\d{5})([a-zA-Z.]*)", tok)
            if m:
                g, tail = m.group(1), m.group(2)
                total_groups += 1
                if g in key:
                    row = key[g]
                    if row["status"] == "copyist_slip":
                        slip_groups += 1
                        out_toks.append(f"⟦{row['entry']}⟧{tail}")
                    else:
                        valid_groups += 1
                        out_toks.append(f"⟦{row['entry']}⟧{tail}")
                else:
                    unmapped.append(g)
                    out_toks.append(f"[?{tok}]")
            else:
                out_toks.append(tok)
        decoded_lines.append(" ".join(out_toks))

    # Verify exact 1-digit copyist slip arithmetic: 81671 -> Block 1, n=34, p. 34, line 81 ("ca (syllaba)")
    assert decode_group_6185("81671") == (1, 34, 34, 81)
    assert decode_group_6185("81641") == (None, None, None, 81)
    # Verify editorial neighbor arithmetic (73738 -> p. 105.78 "foi"; 24334 -> p. 135.24 "Ligado"; 24231 -> p. 130.21 "Junto")
    assert decode_group_6185("73738") == (3, 105, 105, 78)
    assert decode_group_6185("24334") == (3, 135, 135, 24)
    assert decode_group_6185("24231") == (3, 130, 130, 21)

    ctrl_n = verify_control_101541()

    print("=== DETERMINISTIC RAW KEY OUTPUT (#6185, PT/MPR/ASP/CX028/0032) ===")
    for dl in decoded_lines:
        print(dl)
    print(
        f"\nGroups mapped: {valid_groups + slip_groups}/{total_groups} "
        f"({valid_groups} valid under 5-block law + {slip_groups} explicit invalid-label slip 81641->81671); "
        f"unmapped: {len(unmapped)}"
    )
    print(f"Independent 1926 Army control (MPR 101541) rule check: PASS ({ctrl_n}/{ctrl_n} exact across all 5 blocks)")

    # Verify optional local primary scan & 1890 codebook SHA-256 if workspace data directories are present
    repo_root = next((p for p in HERE.parents if (p / "data").exists()), None)
    if repo_root is not None:
        checks = [
            (
                repo_root / "data/wave10/lane1/estremoz_6185/file_207104.jpg",
                "1bf5d01e55e8ff8237d8f17d8bedcd7bb7c4daa7349754397115e1f4d7f6e168",
            ),
            (
                repo_root / "data/wave8/evora_11659/Diccionario_cryptographico_1890.pdf",
                "6a21a488ab27725c1a49a2eebaa9d1a2e7ae639b3878c3aa5dd567910abeb8af",
            ),
        ]
        verified = 0
        for fp, exp in checks:
            if fp.exists():
                got = hashlib.sha256(fp.read_bytes()).hexdigest()
                if got != exp:
                    print(f"HASH MISMATCH on {fp}: {got} != {exp}", file=sys.stderr)
                    return 1
                verified += 1
        if verified:
            print(f"Primary scan & 1890 codebook SHA-256 verification: PASS ({verified}/{len(checks)})")

    if "--check" in sys.argv:
        if unmapped or total_groups != 34 or valid_groups != 33 or slip_groups != 1 or len(key) != 34:
            print(
                f"CHECK FAILED: unmapped={unmapped}, total={total_groups}, valid={valid_groups}, "
                f"slips={slip_groups}, key_rows={len(key)}",
                file=sys.stderr,
            )
            return 1
        print("REPRO CHECK: PASS (0 unmapped, 33/34 valid + 1 explicit slip 81641->81671, 21/21 control 101541 pass)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
