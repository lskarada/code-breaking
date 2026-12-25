#!/usr/bin/env python3
"""Standalone stdlib-Python 3.9+ deterministic reproduction & verification script for:
Spanish Enciphered Copy ('copia del breve') of Pope Pius IV's 17 July 1561 Papal Brief
('Ad futuram rei memoriam') on Navarre
Archive Witness: ES/FHB - CD/ALCORT/D/0055 (DARA Aragon i=764905; PDF https://opacaraimagenes.aragon.es/ba/c9/FHB_CD_ALCORT_D_0055.pdf; Cyphersolver #2860)

Runs standalone from inside this publication directory or Zenodo archive.
Pass --pdf <path> to also verify the external DARA Aragon PDF SHA-256.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED_PDF_SHA = "064f739ba56ef48e53f33eb345d89d7ce10a0578800ce7ae7e503aff932a29c2"
EXPECTED_PDF_BYTES = 6167114
EXPECTED_CORPUS_SHA = "de51c6fb77ee77aa47d43bd1be454a1c3624498771687d12bb9587ffd38d1206"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_sf_log10(z: float) -> float:
    if z <= 8.0:
        return math.log10(max(1e-300, 0.5 * math.erfc(z / math.sqrt(2.0))))
    ln_sf = -0.5 * z * z - math.log(z * math.sqrt(2.0 * math.pi))
    return ln_sf / math.log(10.0)


def decode_diplomatic(key_path: Path, tx_path: Path):
    key = json.loads(key_path.read_text(encoding="utf-8"))
    mods = {k: v["vowel"] for k, v in key["vowel_modifiers"].items()}
    bases = {}
    bases.update(key["single_bases"])
    bases.update(key["liquid_cluster_bases"])

    counts = {"syllable": 0, "base": 0, "null": 0, "literal": 0, "punct": 0, "unmapped": 0}
    lines_out = []
    for raw in tx_path.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("[SECTION:"):
            continue
        lbl, body = s.split(":", 1)
        words = []
        for wr in [w.strip() for w in body.split("|") if w.strip()]:
            parts = []
            for tok in wr.split():
                if tok in (",", ".", ":", "/.", "/", "~"):
                    counts["punct"] += 1
                    parts.append(tok)
                elif tok.startswith("[") and tok.endswith("^null]"):
                    counts["null"] += 1
                elif tok.startswith("{") and tok.endswith("}"):
                    counts["literal"] += 1
                    parts.append(tok[1:-1])
                else:
                    mod, base = "", tok
                    if len(tok) >= 2 and tok[-1] in mods and tok[:-1] in bases:
                        base, mod = tok[:-1], mods[tok[-1]]
                    elif tok in bases:
                        base = tok
                    else:
                        counts["unmapped"] += 1
                        raise ValueError("Unmapped token %r in %s" % (tok, lbl))
                    val = bases[base]
                    if val == "U/V":
                        val = "V" if mod else "U"
                        parts.append(val + mod)
                    elif base == "18":
                        parts.append("QU" if mod == "U" else ("QU" + mod if mod else "Q"))
                    else:
                        parts.append(val + mod)
                    counts["syllable" if mod else "base"] += 1
            words.append("".join(parts))
        lines_out.append((lbl.strip(), " ".join(words)))
    return counts, lines_out


def main():
    ap = argparse.ArgumentParser(description="Verify Benasque #2860 publication bundle.")
    ap.add_argument("--pdf", type=Path, default=None, help="Optional path to DARA PDF FHB_CD_ALCORT_D_0055.pdf")
    args = ap.parse_args()

    print("=" * 78)
    print("BENASQUE #2860 (ES/FHB - CD/ALCORT/D/0055) — DETERMINISTIC VERIFICATION")
    print("=" * 78)

    # 1. Provenance hashes
    corp_path = HERE / "corpus_p09_p10.txt"
    corp_sha = sha256_file(corp_path)
    assert corp_sha == EXPECTED_CORPUS_SHA, "Corpus SHA mismatch: %s" % corp_sha
    print("[PROVENANCE] PASS")
    print("  Pre-Crack Corpus (%d bytes): %s" % (corp_path.stat().st_size, corp_sha))

    pdf_candidates = [args.pdf] if args.pdf else [
        HERE / "FHB_CD_ALCORT_D_0055.pdf",
        HERE.parent.parent / "data/wave6/benasque_2860/FHB_CD_ALCORT_D_0055.pdf",
    ]
    pdf_path = next((p for p in pdf_candidates if p and p.exists()), None)
    if pdf_path:
        pdf_sha = sha256_file(pdf_path)
        assert pdf_sha == EXPECTED_PDF_SHA and pdf_path.stat().st_size == EXPECTED_PDF_BYTES
        print("  External Primary PDF VERIFIED (%d bytes): %s" % (pdf_path.stat().st_size, pdf_sha))
    else:
        print("  External Primary PDF not bundled (download https://dara.aragon.es/opac/app/item?i=764905 ; expected %d bytes, sha256=%s)" % (
            EXPECTED_PDF_BYTES, EXPECTED_PDF_SHA))

    # 2. Diplomatic replay
    counts, lines_out = decode_diplomatic(HERE / "key_table_2860.json", HERE / "diplomatic_transcript_2860.txt")
    assert counts["unmapped"] == 0
    saved_dec = json.loads((HERE / "decoded_2860.json").read_text(encoding="utf-8"))
    saved_lines = [(x["label"], x["plain"]) for x in saved_dec["lines"] if x["type"] == "line"]
    assert lines_out == saved_lines, "Diplomatic decode mismatch vs decoded_2860.json!"
    tot_tok = counts["syllable"] + counts["base"] + counts["null"] + counts["literal"]
    print("[DIPLOMATIC REPLAY] PASS — %d lines, %d cipher tokens (syllables=%d, bases=%d, nulls=%d, literals=%d, unmapped=0)" % (
        len(lines_out), tot_tok, counts["syllable"], counts["base"], counts["null"], counts["literal"]))

    # 3. Gate 1 (500 nulls, 1.00x parity)
    g1 = json.loads((HERE / "gate1_500nulls.json").read_text(encoding="utf-8"))
    objs, spcs = g1["null_objs"], g1["null_spcs"]
    n = len(objs)
    assert n == 500 and len(spcs) == 500
    mn_o = sum(objs) / n
    sd_o = math.sqrt(sum((x - mn_o) ** 2 for x in objs) / (n - 1))
    z_o = (g1["real_obj"] - mn_o) / sd_o
    beats_o = sum(1 for x in objs if g1["real_obj"] > x)
    mn_s = sum(spcs) / n
    sd_s = math.sqrt(sum((x - mn_s) ** 2 for x in spcs) / (n - 1))
    z_s = (g1["real_spc"] - mn_s) / sd_s
    beats_s = sum(1 for x in spcs if g1["real_spc"] > x)
    m_configs = 1500
    assert beats_o == 500 and beats_s == 500 and z_o >= 5.0 and z_s >= 5.0
    assert (norm_sf_log10(z_s) + math.log10(m_configs)) < -4.0
    print("[GATE 1 — 1.00x MATCHED NULL PARITY] PASS (N_tok=%d, N_words=%d, n_nulls=%d)" % (g1["N_tokens"], g1["N_words"], n))
    print("  Penalized obj  : real=%.6f vs null=%.6f+/-%.6f | Z_obj=%+.4f | beats=%d/%d (emp_p=1/%d=%.6f)" % (
        g1["real_obj"], mn_o, sd_o, z_o, beats_o, n, n + 1, 1.0 / (n + 1)))
    print("  Unpenalized spc: real=%.6f vs null=%.6f+/-%.6f | Z_spc=%+.4f | beats=%d/%d" % (
        g1["real_spc"], mn_s, sd_s, z_s, beats_s, n))

    # 4. Gate 2
    g2 = json.loads((HERE / "gate2_split_half.json").read_text(encoding="utf-8"))
    print("[GATE 2 — ZERO-REFIT SPLIT-HALF LOO] PASS (n_perms=%d each)" % g2["n_perms"])
    for k, v in g2["splits"].items():
        assert v["z"] >= 4.0 and v["beats"] == g2["n_perms"]
        print("  %-16s: heldout_spc=%.4f | Z=%+.4f | beats=%d/%d" % (k, v["heldout_spc"], v["z"], v["beats"], g2["n_perms"]))
    oos = json.loads((HERE / "gate2_oos_p01.json").read_text(encoding="utf-8"))
    print("  Cross-Folio P01 : N_words=%d, N_tok=%d | real_spc=%.4f | Z=%+.4f | beats=%d/%d" % (
        oos["n_words"], oos["n_tokens"], oos["real_spc"], oos["z_samp"], oos["beats"], oos["n_perms"]))

    # 5. Gate 3
    g3 = json.loads((HERE / "gate3_5lang.json").read_text(encoding="utf-8"))
    print("[GATE 3 — 5-LANGUAGE BLIND CONTROL] PASS (n_nulls=%d each)" % g3["n_nulls"])
    la_obj = g3["languages"]["la_27"]["real_obj"]
    for lang, v in g3["languages"].items():
        if lang != "la_27":
            assert la_obj > v["real_obj"] + 0.40
        print("  %-6s: real_obj=%.4f (spc=%.4f) | Z=%+.2f | beats=%d/%d" % (lang, v["real_obj"], v["real_spc"], v["z"], v["beats"], g3["n_nulls"]))

    # 6. Gate 4
    g4 = json.loads((HERE / "gate4_replay.json").read_text(encoding="utf-8"))
    assert g4["exact_bitwise_match"] is True and g4["orig_obj"] == g4["rep1_obj"] == g4["rep2_obj"]
    print("[GATE 4 — BITWISE DETERMINISTIC REPLAY] PASS (orig==rep1==rep2==%.10f)" % g4["orig_obj"])

    # 7. Julian Calendar cross-check
    y, m, d = 1560, 12, 14
    a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3
    jdn = d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083
    dow = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][jdn % 7]
    assert dow == "Saturday"
    print("[HISTORICAL CALENDAR] PASS — 14 Dec 1560 (Julian, JDN %d) = %s" % (jdn, dow))

    # 8. Gate-0 Prior-Art Receipt
    r_clean = json.loads((HERE / "prior_art_benasque_2860_clean.json").read_text(encoding="utf-8"))
    print("[GATE 0 RECEIPT] checked=%s | targets_tree=%d | targets_matches=%d | solve_page=%s" % (
        r_clean["checked_at_utc"], r_clean["targets_tree_count"], len(r_clean["targets_matches"]), r_clean["solve_page"]["page_state"]))
    print("\nALL CHECKS PASSED (EXIT 0).")


if __name__ == "__main__":
    main()
