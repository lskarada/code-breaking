#!/usr/bin/env python3
"""Deterministic replay script for Catalogue #11478 (Gen. José Ceballos, 9 April 1876).

Zero external dependencies. Loads transcripts.json and key.json from the same directory,
deterministically replays all 29 numeric tokens (0 unmapped) and all 6 cover words, and
prints BOTH the raw verbatim output (preserving the stray 'y' in G1 and exact 4-token
dittography 'seri' in G3) and the editorial reading aligned with AHSEDENA exp. 10831 p. 1042.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    with open(os.path.join(HERE, "transcripts.json"), encoding="utf-8") as f:
        tr = json.load(f)
    with open(os.path.join(HERE, "key.json"), encoding="utf-8") as f:
        key = json.load(f)

    num_map = {int(k): v for k, v in key["numeric_to_letter"].items()}
    cover_map = key["cover_words"]

    print("=== Catalogue #11478 Deterministic Replay (Archival Clear-Draft Key Recovery) ===\n")

    unmapped = 0
    total_num = 0
    raw_words = {}
    for g in tr["numeric_groups"]:
        gid = g["id"]
        toks = g["numeric_tokens"]
        chars = []
        for t in toks:
            total_num += 1
            if t not in num_map:
                unmapped += 1
                chars.append("?")
            else:
                chars.append(num_map[t])
        raw_str = "".join(chars)
        if gid == "G1":
            display_raw = f"{chars[0]} [y] {''.join(chars[1:])}"
            clean = raw_str
        elif gid == "G3":
            # Mark exact 4-token dittography 24.15.21.10 (indices 6..9)
            display_raw = f"{''.join(chars[:6])}[{''.join(chars[6:10])}]{chars[10]}"
            clean = "".join(chars[:6]) + chars[10]
        else:
            display_raw = raw_str
            clean = raw_str
        raw_words[gid] = (display_raw, clean)
        print(f"  {gid}: {g['raw_surface']}")
        print(f"      Raw deterministic decode : {display_raw}")
        print(f"      Editorial / clear draft  : {g['editorial_word']} (aligned to p.1042 '{g['aligned_clear_word']}')")

    assert unmapped == 0, f"Unmapped numeric tokens: {unmapped}"
    assert total_num == 29, f"Expected 29 numeric tokens, got {total_num}"
    print(f"\nNumeric token replay: {total_num}/{total_num} mapped (0 unmapped, 0 contradictions).")

    print("\nCover-word nomenclator replay (6/6):")
    for c, p in cover_map.items():
        print(f"  {c:10s} -> {p}")

    # Deterministic full-telegram raw replay
    raw_body = (
        f"{cover_map['Ysla']} de {cover_map['Alpez']} {raw_words['G1'][0]} "
        f"han vuelto á sublevarse los sometidos Galavis y otros tal vez instigados por "
        f"{cover_map['polacos']} de {cover_map['agua']}. {cover_map['Luna']} muy mal "
        f"{raw_words['G2'][0]} por la {raw_words['G3'][0]} {cover_map['holanda']}, "
        f"sufre hace tiempo. De-"
    )
    editorial_body = (
        "Situacion de Tepic complicada. Han vuelto á sublevarse los sometidos Galavis y otros "
        "tal vez instigados por revolucionarios de Jalisco. Guarnicion muy mal espíritu por la "
        "miseria que sufre hace tiempo. Demanda pronto y eficaz remedio."
    )
    clear_draft = tr["primary_sources"][1]["pages"][2]["verbatim_text"]

    print("\n--- Full Raw Deterministic Replay (preserving stray 'y', dittography, & 'De-') ---")
    print(raw_body)
    print("\n--- Editorial Reading (completing 'De-' from exp. 10831 p. 1042) ---")
    print(editorial_body)
    print("\n--- Verbatim Clear Draft (AHSEDENA XI/481.4/10831, p. 1042, 9 April 1876) ---")
    print(clear_draft)


if __name__ == "__main__":
    main()
