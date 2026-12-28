#!/usr/bin/env python3
"""Deterministic replay and self-check script for CEHM XXI.27.2889.1 (Serapio Aguirre, 15 Feb 1915).

Zero external dependencies. Reads key.json, key.tsv, transcription.txt, and cert_metrics.json
from this directory, deterministically replays all 3 verbatim cipher passages (62/62 letters,
0 unmapped) with zero manual post-editing, prints both raw output and annotated editorial
reading, and verifies all checksums and invariants under `--check`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]

EXPECTED_PASSAGES: List[Tuple[str, str, str, str, str]] = [
    (
        "P1",
        "Asylks Pśhqts",
        "Santoa Dávila",
        "Santos Dávila",
        "1 typist slip: final 's' of Asylks left unenciphered (expected Asylka -> Santos); acute accent on 'ś' maps directly to 'á' in Dávila.",
    ),
    (
        "P2",
        "puameqpspka n xersypk s ts wsgsxs wkggsmvka",
        "descuidados y jugando a la baraja borrachos",
        "descuidados y jugando a la baraja borrachos",
        "0 errors (37/37 letters, 7/7 words verbatim).",
    ),
    (
        "P3",
        "ut tkmk Mkhkyut",
        "el loco Covonel",
        "el loco Coronel",
        "1 typist slip: QWERTY-adjacent 'h' struck instead of 'g' in Mkhkyut (expected Mkgkyut -> Coronel).",
    ),
]

EXPECTED_SCAN_SHA256 = {
    "data/wave10/lane3/barragan11454/XXI.27.2889.1.0001.jpg": "ab65e19d398d4da299df44078b42454cd0d85eb9ac367a26405eec30a1188b18",
    "data/wave10/lane3/barragan11454/XXI.27.2889.1.0002.jpg": "5b5b1238241de991fc630a0fadae5c2c35312377c5af52fca4d4a4fad4c1d436",
}


def load_key_json(path: Path) -> Dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    mp: Dict[str, str] = data["mapping"]
    assert len(mp) == 26, f"Expected 26 entries in key.json, got {len(mp)}"
    for c, p in mp.items():
        assert mp[p] == c, f"Key is not reciprocal on {c}->{p}->{mp[p]}"
        assert c != p, f"Fixed point found at {c}"
    return mp


def load_key_tsv(path: Path) -> Dict[str, str]:
    mp: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or line.startswith("cipher\t"):
            continue
        parts = line.split("\t")
        mp[parts[0]] = parts[1]
    return mp


def parse_passages_from_transcription(path: Path) -> List[Tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    out: List[Tuple[str, str]] = []
    for line in text.splitlines():
        m = re.match(r"^(P[123]):\s+(.+)$", line.strip())
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def decrypt_verbatim(text: str, key: Dict[str, str]) -> Tuple[str, int, int]:
    """Deterministically decrypt preserving case, whitespace, and combining diacritics."""
    out_chars: List[str] = []
    mapped_letters = 0
    unmapped_letters = 0
    for ch in text:
        decomp = unicodedata.normalize("NFD", ch)
        base = decomp[0]
        comb = decomp[1:]
        low = base.lower()
        if "a" <= low <= "z":
            if low in key:
                mapped_letters += 1
                m = key[low].upper() if base.isupper() else key[low]
                out_chars.append(unicodedata.normalize("NFC", m + comb))
            else:
                unmapped_letters += 1
                out_chars.append("?")
        else:
            out_chars.append(ch)
    return "".join(out_chars), mapped_letters, unmapped_letters


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic replay for CEHM XXI.27.2889.1")
    parser.add_argument("--check", action="store_true", help="Assert all invariants and checksums")
    args = parser.parse_args()

    key_json = load_key_json(HERE / "key.json")
    key_tsv = load_key_tsv(HERE / "key.tsv")
    assert key_json == key_tsv, "Mismatch between key.json and key.tsv"

    passages = parse_passages_from_transcription(HERE / "transcription.txt")
    assert len(passages) == 3, f"Expected 3 passages in transcription.txt, found {len(passages)}"

    print("=== CEHM-Carso XXI.27.2889.1 (Serapio Aguirre -> Venustiano Carranza, 15 Feb 1915) ===")
    print("Cipher: 13-pair fixed-point-free reciprocal involution (6 bidir, 6 unidir, 1 closure f<->z)\n")

    total_letters = 0
    total_unmapped = 0
    all_ct_letters: List[str] = []
    exact_letter_matches = 0

    for (pid, ct_str), (exp_id, exp_ct, exp_raw, exp_ed, note) in zip(passages, EXPECTED_PASSAGES):
        assert pid == exp_id and ct_str == exp_ct, f"Transcription mismatch on {pid}: {ct_str!r} != {exp_ct!r}"
        raw_pt, n_map, n_unmap = decrypt_verbatim(ct_str, key_json)
        total_letters += n_map
        total_unmapped += n_unmap

        ct_clean = "".join(
            c for c in unicodedata.normalize("NFD", ct_str).lower() if "a" <= c <= "z"
        )
        raw_clean = "".join(
            c for c in unicodedata.normalize("NFD", raw_pt).lower() if "a" <= c <= "z"
        )
        ed_clean = "".join(
            c for c in unicodedata.normalize("NFD", exp_ed).lower() if "a" <= c <= "z"
        )
        all_ct_letters.extend(ct_clean)
        exact_letter_matches += sum(1 for a, b in zip(raw_clean, ed_clean) if a == b)

        print(f"[{pid}] Verbatim CT     : {ct_str}")
        print(f"     Raw deterministic: {raw_pt}")
        print(f"     Editorial reading: {exp_ed}")
        print(f"     Audit note       : {note}\n")

        if args.check:
            assert raw_pt == exp_raw, f"{pid} raw output mismatch: {raw_pt!r} != {exp_raw!r}"
            assert n_unmap == 0, f"{pid} had {n_unmap} unmapped letters"

    ct_counts = Counter(all_ct_letters)
    print(f"Total cipher letters mapped : {total_letters}/{total_letters} (unmapped={total_unmapped})")
    print(f"Distinct cipher letter types: {len(ct_counts)}/26")
    print(f"Exact raw letter agreement  : {exact_letter_matches}/{total_letters} ({100.0 * exact_letter_matches / total_letters:.2f}%)")

    if args.check:
        assert total_letters == 62, f"Expected 62 cipher letters, got {total_letters}"
        assert total_unmapped == 0
        assert len(ct_counts) == 18, f"Expected 18 distinct cipher types, got {len(ct_counts)}"
        assert exact_letter_matches == 60, f"Expected 60/62 exact letters, got {exact_letter_matches}"

        # Verify key.json per-letter CT counts match actual transcription
        kj = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
        for item in kj["pairs"]:
            for letter, exp_cnt in item["ct_counts"].items():
                assert ct_counts[letter] == exp_cnt, (
                    f"CT count mismatch for '{letter}': actual {ct_counts[letter]} != key.json {exp_cnt}"
                )

        # Verify cert_metrics.json consistency
        cm = json.loads((HERE / "cert_metrics.json").read_text(encoding="utf-8"))
        assert cm["transcription_summary"]["cipher_letters"] == 62
        assert cm["transcription_summary"]["distinct_cipher_types"] == 18
        assert cm["transcription_summary"]["exact_letter_matches_raw"] == 60
        assert cm["scoring_es_26_ngm"]["null_1a_500_random_involutions"]["wins"] == "500/500"
        assert cm["scoring_es_26_ngm"]["null_1b_500_random_permutations"]["wins"] == "500/500"
        assert cm["scoring_es_26_ngm"]["null_1c_500_shuffled_ciphertext_under_K"]["wins"] == "500/500"
        assert cm["scoring_es_26_ngm"]["null_1d_50_equal_budget_blind_SA"]["blind_sa_real_wins"] == "50/50"
        assert cm["six_language_control"]["spanish_rank_raw62"] == 1

        # Verify local scan SHA-256 checksums if present
        scans_verified = 0
        for rel, exp_hash in EXPECTED_SCAN_SHA256.items():
            p = REPO_ROOT / rel
            if p.exists():
                actual = sha256_file(p)
                assert actual == exp_hash, f"SHA-256 mismatch for {rel}: {actual} != {exp_hash}"
                scans_verified += 1
        print(f"Primary scan SHA-256 verified: {scans_verified}/2")
        print("CHECK PASS: all deterministic replay, key, and certification invariants verified.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
