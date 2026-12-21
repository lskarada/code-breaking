#!/usr/bin/env python3
"""Standalone Zenodo-safe deterministic reproduction & verification script for:
Wave-7 Forensic Enigma Refutation Study (v2 — Gate-5 Remediated):
  1) Heinrich Himmler's 10 Jan 1945 'KR-Blitz' (#6206) across 6 reading variants
     — Primary test: strictly enciphered 92-letter body (body_92, 91 steps; unenciphered HIQ & HITLU excluded)
     — Secondary test: strictly within-field 95-letter enciphered fields (RST + body_92, 93 steps; zero cross-field bridge)
  2) Sept 29-30, 1941 'Ultimate Enigma Challenge' (#6229 BYQMZ, #6230 FKQLZ, #6231 XFEDT + QTXMA)
  3) Sept 29-30, 1941 Batch C '*3' 7-Message Pool (N = 577 letters, 568 contiguous pairs)

Resolves ALL bundled files strictly via Path(__file__).resolve().parent (zero hardcoded repo paths).
Never requires external/copyrighted scans; optionally verifies them if --scan-dir <dir> is supplied.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Primary-scan verified transcripts: (grundstellung_unenc, enc_ind, kenngruppe_unenc, body_92)
HIMMLER_VARIANTS = {
    "canonical_scan": (
        "HIQ", "RST", "HITLU",
        "TSUNQRTLIABFTQRMUWLQVNITRSETNQIPKLMAHEEFDCABCUWORUHSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPQRTUVSWM",
    ),
    "variant_2019_schmeh_blog": (
        "HIQ", "RST", "HITLU",
        "TSUNQRTLIARFTQRMUWLIVNITRSETNQIPKLMAHEEFDCABCUWORUBSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPGRTUVSWM",
    ),
    "variant_2023_thesis_alt": (
        "HIQ", "RST", "HITLU",
        "TSUNQRTLIABFTQRMUWLGVNITRSETNQIPKLMAHEEFDCABCNWORUBSWYEBGZFDTXCBXDVDUCEZGFRKYILXOWUPQRTUVSWM",
    ),
    "variant_hiqrst_g_and_hitln": (
        "HIQ", "RSG", "HITLN",
        "TSUNQRTLIABFTQRMUWLGVNITRSETNQIPKLMAHEEFDCABCUWORUBSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPGRTUVSWM",
    ),
    "variant_adversarial_antigap": (
        "HIQ", "RSG", "HITLN",
        "TSUNQRTIIABFTQRMUWLGVNITRSETNGIPKIMAHECFDCABCNWORUBSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWNPGRTNVSWM",
    ),
    "variant_with_hypothetical_J": (
        "HIQ", "RST", "HITLU",
        "TSUNQRTLIABFTQRMUWLQVNITRSETNQJPKLMAHEEFDCABCUWORUHSWYEBGZFDTXCBXDVDUCEZGFBKYILXOWUPQRTUVSWM",
    ),
}

SEPT_MSGS = {
    # BYQMZ (#6229): 167 grid positions with 1 blank box at pos 28 inside group 6 (HIF-Y) -> 166 letters, 326 within-5 pairs
    "BYQMZ_6229": "NYZKYDOEMGPSDUHMLHJATWMYCHIF-YMAESTAVLCGCNLGMZIQUSQNRAIKYJDETUEXOJQPGXQSCEXENOSFASJVTGBHXTVGQTWKEWPPRIVYJEHEWNGPFUEAZTUWZUQBLNBYETZVSUAJSEASZXYFTUMOSHURQESSTQMPAOPBFTY",
    "FKQLZ_6230": "DNXLIAGVIQBUWMHYCAMDFBAEQVGXMRCEPGARIHRKRTDLNYVCSWUFHIXLXPUCESNOLNAHZDKPNVBFSOKBPCTGDKOFMTWGSYOUTQRMPWWZORK",
    "XFEDT_6231": "ZYOQHTSAFRLQCHZURCWOILRXGMCBFZKAPYDUMHVCATDPSEAKYSZEGFKGINXWRNQVOIDFANGLRXNUHGTVFCNEXBPWYMZFBXOAU",
    "QTXMA_2909": "JIMOYEZAYMRVLEBSOGXYKATSXJBGLAEJKYTYXJOEMYBLOEMZOKSRMTAVLBEXJAMOESRXYTVAOEYARYXKCJIEMEISHTKAYVXXAJWCZQCYPXMEHABLKYJYASOEIJYXOGXZTLBASZEESTAGXJVNWCBJZBYQYTM",
}

# Batch C *3: BCSSF explicitly preserves the 2 blank boxes on 29091941-004-out-grey.pdf (OL-ED, IPG-Z)
BATCH_C_STAR3 = {
    "2909_001_CSBTR": "CSBTRYZUZACBDXYEIKFGSRQPOATBSNVRDPMHIXLNVXVQPOUVABUDCEFGHLMCBTMOMAYAZYDHWXEBCDHIKSLPIQVERUFVGEFGKLMNAUVAXDRSTOP",
    "2909_002_FTBCO": "FTBCOLMNNOBATMSPMDFHCAQZHHILAKVCUXENORSHQMEBCEFGYZBADFHNQEULFGADHFHICGEDCBZOGDILOLTUNVCHHMPMPYOQUNTVOSNAU",
    "2909_003_SSRAC": "SSRACZWEOGNUDLOBOHTAVGXWPBXYPFREMZKZAI",
    "2909_004_BCSSF": "BCSSFOPQRNLHMTMPEWCCRADUTEDIKKWNVSOUHNLFOL-EDIPG-ZMGGNBELADYNFUIMKCQLHHSXQRTAWSXYYGRHDBVUHASS",
    "2909_005_AOKAX": "AOKAXCYNXGENSMVEBFGHQRMTEONMZYSEOXYTWCZXBSLZCPEXYTZBSALDEFYTGHIZLAEMQSOTLKXMLFLZBRSQEVALTMIESHQXTKAQTH",
    "3009_014_YDFZS": "YDFZSWENOKIVAWYUTKWOXMPKEABHENGCBVXLNEBFQLGYOUVUISAGOQKEUFXOZFQMDTXDLZCDLSTMXIBPE",
    "3009_014a_SDPLM": "SDPLMQTGSAPXANDLOVDTXYDNARTQPVLMGADCYFINRTYDVLANT",
}

OPTIONAL_SCAN_SHA256 = {
    "Enigma-Himmler.jpg": "594e2a5d3b37abaa020c3a4c3611963ca6d3ad82e7a726076614815d88eb69d7",
    "byqmz_p01.jpg": "71c77edd9de2440bceaf636678c00a27ad920f77b073600326ab3354ee866287",
    "grey_29091941-006_p01.jpg": "a386bda6a10e4542b3fa2ac3343742518cc81f1d934bf5c49859a35ed74cfa65",
    "30091941-011-out-grey.pdf": "6000a31d91c666a72061a5dbf1e0e777b4d0eb216c0eccd071160d3b03b72aef",
    "30091941-012-out-grey.pdf": "bb1d891b7eba57e2e950451c7f8878ffde7ae359a3acc7464993b4467bffd258",
}

BUNDLED_REQUIRED = [
    "mc_100k_results.json",
    "mc_enigma_refutations.cpp",
    "plate1_himmler_6206.png",
    "plate2_sept41_refractory.png",
    "plate3_batchc_star3.png",
    "prior_art_himmler_6206.json",
    "prior_art_6229.json",
    "prior_art_6230.json",
    "prior_art_6231.json",
]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def binom_tail_ge(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(k, n + 1))


def binom_tail_le(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(0, k + 1))


def exact_block_conv_le(k_max: int, n_five: int, n_four: int) -> float:
    n5 = 26 ** 5
    p5 = {
        0: 26 * 25 * 24 * 23 * 22 / n5,
        1: 10 * 26 * 25 * 24 * 23 / n5,
        2: 15 * 26 * 25 * 24 / n5,
        3: 10 * 26 * 25 * 24 / n5,
        4: 10 * 26 * 25 / n5,
        6: 5 * 26 * 25 / n5,
        10: 26 / n5,
    }
    n4 = 26 ** 4
    p4 = {
        0: 26 * 25 * 24 * 23 / n4,
        1: 6 * 26 * 25 * 24 / n4,
        2: 3 * 26 * 25 / n4,
        3: 4 * 26 * 25 / n4,
        6: 26 / n4,
    }
    def conv(a, b):
        out = {}
        for k1, v1 in a.items():
            for k2, v2 in b.items():
                out[k1 + k2] = out.get(k1 + k2, 0.0) + v1 * v2
        return out
    d = {0: 1.0}
    for _ in range(n_four):
        d = conv(d, p4)
    for _ in range(n_five):
        d = conv(d, p5)
    return sum(v for k, v in d.items() if k <= k_max)


def within5_pairs(raw: str, offset: int = 0):
    rep = pairs = 0
    for b in range(offset, len(raw) - 4, 5):
        blk = raw[b : b + 5]
        for i in range(5):
            if not blk[i].isalpha():
                continue
            for j in range(i + 1, 5):
                if not blk[j].isalpha():
                    continue
                pairs += 1
                if blk[i] == blk[j]:
                    rep += 1
    return rep, pairs


def count_raw_adj(raw: str):
    letters = pairs = j_cnt = adj1 = 0
    prev = None
    for ch in raw:
        if "A" <= ch <= "Z":
            letters += 1
            if ch == "J":
                j_cnt += 1
            if prev is not None:
                pairs += 1
                if abs(ord(ch) - ord(prev)) == 1:
                    adj1 += 1
            prev = ch
        else:
            prev = None
    return letters, pairs, j_cnt, adj1


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify Wave-7 Enigma Refutation Launch Kit (v2)")
    ap.add_argument("--scan-dir", type=str, default=None, help="Optional directory containing external archive scans for SHA-256 verification")
    args = ap.parse_args()

    print("=== Wave-7 Standalone Enigma Refutation Verification (v2) ===")
    print(f"Bundle directory: {BASE_DIR.name}")

    for fn in BUNDLED_REQUIRED:
        p = BASE_DIR / fn
        if not p.is_file():
            print(f"FAIL: missing bundled file {fn}")
            return 1
        print(f"  [ASSET OK] {fn:32s} ({p.stat().st_size:7d} B) sha256={sha256_file(p)[:16]}")

    if args.scan_dir:
        sdir = Path(args.scan_dir)
        for fn, exp in OPTIONAL_SCAN_SHA256.items():
            cand = sdir / fn
            if cand.is_file():
                got = sha256_file(cand)
                if got != exp:
                    print(f"FAIL: external scan SHA-256 mismatch for {fn}: got {got} expected {exp}")
                    return 1
                print(f"  [EXT SCAN SHA-256 OK] {fn} ({got[:16]})")
            else:
                print(f"  [EXT SCAN SKIPPED] {fn} not found in {sdir}")

    mc = json.loads((BASE_DIR / "mc_100k_results.json").read_text())
    assert mc["schema_version"] == "wave7_loop2_v2_gate5_remediated"
    assert mc["self_tests_passed"] is True
    assert mc["trials_per_model"] == 100000
    assert mc["total_enigma_trials"] == 400000
    models = mc["models"]
    assert models == ["Enigma_I", "Enigma_M3", "Enigma_M4", "Enigma_G312"]

    # Verify histograms sum to exactly 100,000
    for hk, arr in mc["histograms_enigma_i"].items():
        assert sum(arr) == 100000, f"Histogram {hk} sum != 100000"

    print(f"\n[1] Himmler #6206 (10.01.1945 KR-Blitz) — Strictly Enciphered Fields ({mc['total_enigma_trials']:,} Enigma trials):")
    msum = mc["himmler_6206"]["model_null_summaries"]
    print("  Null body_92 max_sim across models:", ", ".join(f"{m}={msum[m]['body92_diff_p1_max_sim']}" for m in models))
    print("  Null enc_95  max_sim across models:", ", ".join(f"{m}={msum[m]['enc95_diff_p1_max_sim']}" for m in models))

    by_name = {v["name"]: v for v in mc["himmler_6206"]["variants"]}
    for name, (gs, eind, kg, body) in HIMMLER_VARIANTS.items():
        assert len(gs) == 3 and len(eind) == 3 and len(kg) == 5 and len(body) == 92
        d1_b = sum(1 for i in range(91) if ord(body[i + 1]) - ord(body[i]) == 1)
        a1_b = sum(1 for i in range(91) if abs(ord(body[i + 1]) - ord(body[i])) == 1)
        j0_b = 1 if ("J" not in body) else 0
        d1_i = sum(1 for i in range(2) if ord(eind[i + 1]) - ord(eind[i]) == 1)
        d1_e95 = d1_b + d1_i
        j0_e95 = 1 if ("J" not in (eind + body)) else 0

        p_b_d1 = binom_tail_ge(d1_b, 91, 25.0 / 676.0)
        p_b_j0 = ((25.0 / 26.0) ** 92) if j0_b else 1.0
        p_b_cond = (binom_tail_ge(d1_b, 91, 23.0 / 625.0) * p_b_j0) if j0_b else p_b_d1
        p_e_d1 = binom_tail_ge(d1_e95, 93, 25.0 / 676.0)
        p_e_j0 = ((25.0 / 26.0) ** 95) if j0_e95 else 1.0
        p_e_cond = (binom_tail_ge(d1_e95, 93, 23.0 / 625.0) * p_e_j0) if j0_e95 else p_e_d1

        rec = by_name[name]
        assert rec["obs_body_92"]["diff_p1"] == d1_b
        assert rec["obs_body_92"]["adj1"] == a1_b
        assert rec["obs_body_92"]["j_zero"] == j0_b
        assert abs(rec["obs_body_92"]["binom_p_diff_p1"] - p_b_d1) / p_b_d1 < 1e-5
        assert abs(rec["obs_body_92"]["exact_cond_p_diff_p1_and_j0"] - p_b_cond) / p_b_cond < 1e-5
        assert rec["obs_enc_95"]["diff_p1"] == d1_e95
        assert rec["obs_enc_95"]["j_zero"] == j0_e95
        assert abs(rec["obs_enc_95"]["exact_cond_p_diff_p1_and_j0"] - p_e_cond) / p_e_cond < 1e-5

        mc_b_d1 = sum(rec["mc_exceedances"][m]["body92_diff_p1"] for m in models)
        mc_b_bj = sum(rec["mc_exceedances"][m]["body92_diff_p1_and_j0"] for m in models)
        mc_e_d1 = sum(rec["mc_exceedances"][m]["enc95_diff_p1"] for m in models)
        mc_e_bj = sum(rec["mc_exceedances"][m]["enc95_diff_p1_and_j0"] for m in models)
        print(f"  {name:28s}: body92={d1_b:2d}/91 (p={p_b_d1:.3e}, mc={mc_b_d1:5d}/400k; +J0: p={p_b_cond:.3e}, mc={mc_b_bj:4d}/400k) | enc95={d1_e95:2d}/93 (mc={mc_e_d1:5d}/400k, +J0={mc_e_bj:4d}/400k)")
    assert sum(by_name["canonical_scan"]["mc_exceedances"][m]["body92_diff_p1_and_j0"] for m in models) == 0
    assert sum(by_name["canonical_scan"]["mc_exceedances"][m]["enc95_diff_p1"] for m in models) == 0

    print("\n[2] Sept 29-30, 1941 'Ultimate Enigma Challenge' (#6229 BYQMZ, #6230 FKQLZ, #6231 XFEDT + QTXMA):")
    sobs = mc["sept29_30_ultimate_challenge"]["observed"]
    trio_rep = trio_pairs = 0
    for k in ("BYQMZ_6229", "FKQLZ_6230", "XFEDT_6231"):
        r, p = within5_pairs(SEPT_MSGS[k], 0)
        assert sobs[k]["within5_rep"] == r and sobs[k]["within5_pairs"] == p
        trio_rep += r
        trio_pairs += p
    qr, qp = within5_pairs(SEPT_MSGS["QTXMA_2909"], 0)
    assert sobs["QTXMA_2909"]["within5_rep"] == qr and sobs["QTXMA_2909"]["within5_pairs"] == qp
    quad_rep, quad_pairs = trio_rep + qr, trio_pairs + qp
    p_trio_bin = binom_tail_le(trio_rep, trio_pairs, 1.0 / 26.0)
    p_quad_bin = binom_tail_le(quad_rep, quad_pairs, 1.0 / 26.0)
    p_trio_conv = exact_block_conv_le(trio_rep, 72, 1)
    p_quad_conv = exact_block_conv_le(quad_rep, 103, 1)
    assert sobs["trio_within5"]["rep"] == trio_rep and sobs["trio_within5"]["pairs"] == trio_pairs
    assert sobs["quad_within5"]["rep"] == quad_rep and sobs["quad_within5"]["pairs"] == quad_pairs
    assert abs(sobs["trio_within5"]["exact_block_conv_p"] - p_trio_conv) / p_trio_conv < 1e-5
    assert abs(sobs["quad_within5"]["exact_block_conv_p"] - p_quad_conv) / p_quad_conv < 1e-5
    tot_quad_mc = sum(mc["sept29_30_ultimate_challenge"]["mc_exceedances"][m]["quad_w5_le"] for m in models)
    assert tot_quad_mc == 0

    same_r = same_p = cross_r = cross_p = 0
    for s in SEPT_MSGS.values():
        for i, a in enumerate(s):
            if not a.isalpha():
                continue
            for lag in range(1, 5):
                j = i + lag
                if j < len(s) and s[j].isalpha():
                    if (i // 5) == (j // 5):
                        same_p += 1
                        if a == s[j]:
                            same_r += 1
                    else:
                        cross_p += 1
                        if a == s[j]:
                            cross_r += 1
    assert sobs["quad_lag14_same_vs_cross"]["same_5group_rep"] == same_r
    assert sobs["quad_lag14_same_vs_cross"]["same_5group_pairs"] == same_p
    assert sobs["quad_lag14_same_vs_cross"]["cross_5group_rep"] == cross_r
    assert sobs["quad_lag14_same_vs_cross"]["cross_5group_pairs"] == cross_p

    print(f"  Trio (#6229-#6231): {trio_rep}/{trio_pairs} within-5 repeats (exact conv p={p_trio_conv:.3e}, binom p={p_trio_bin:.3e})")
    print(f"  Quad (+QTXMA):      {quad_rep}/{quad_pairs} within-5 repeats (exact conv p={p_quad_conv:.3e}, binom p={p_quad_bin:.3e}, MC={tot_quad_mc}/400k)")
    print(f"  Model-free lag 1..4 split: same-5-group={same_r}/{same_p} ({100.0*same_r/same_p:.3f}%) vs cross-5-group={cross_r}/{cross_p} ({100.0*cross_r/cross_p:.3f}%)")
    for off in range(5):
        r_sum = sum(within5_pairs(SEPT_MSGS[k], off)[0] for k in SEPT_MSGS)
        p_sum = sum(within5_pairs(SEPT_MSGS[k], off)[1] for k in SEPT_MSGS)
        j_off = sobs["phase_shift_quad_mod5"][f"offset_{off}"]
        assert j_off["rep"] == r_sum and j_off["pairs"] == p_sum
        print(f"  Phase offset {off} mod 5: {r_sum:2d}/{p_sum} ({100.0*r_sum/p_sum:.2f}%)")

    print("\n[3] Sept 29-30, 1941 Batch C '*3' 7-Message Pool:")
    b_obs = mc["batch_c_star3"]["observed"]
    n_tot = pairs_tot = j_cnt = adj1_tot = 0
    for s in BATCH_C_STAR3.values():
        l, pr, jc, a1 = count_raw_adj(s)
        n_tot += l
        pairs_tot += pr
        j_cnt += jc
        adj1_tot += a1
    p_j0_s3 = (25.0 / 26.0) ** n_tot
    p_adj_s3 = binom_tail_ge(adj1_tot, pairs_tot, 50.0 / 676.0)
    assert n_tot == b_obs["N_total"] == 577
    assert pairs_tot == b_obs["n_contiguous_pairs"] == 568
    assert j_cnt == b_obs["J_count"] == 0
    assert adj1_tot == b_obs["adj1_26"] == 93
    assert abs(b_obs["p_J_zero"] - p_j0_s3) / p_j0_s3 < 1e-5
    assert abs(b_obs["binom_p_adj1_26"] - p_adj_s3) / p_adj_s3 < 1e-5
    tot_s3_j = sum(mc["batch_c_star3"]["mc_exceedances"][m]["j_zero"] for m in models)
    tot_s3_a = sum(mc["batch_c_star3"]["mc_exceedances"][m]["adj1_ge"] for m in models)
    assert tot_s3_j == 0 and tot_s3_a == 0
    print(f"  N={n_tot}, pairs={pairs_tot} (BCSSF 2 blanks preserved), J={j_cnt} (p={p_j0_s3:.3e}, MC={tot_s3_j}/400k) | adj1={adj1_tot}/{pairs_tot} (p={p_adj_s3:.3e}, MC={tot_s3_a}/400k)")

    print("\n[4] Gate-0 Prior-Art Receipts:")
    for fn, exp_id in [
        ("prior_art_himmler_6206.json", "6206"),
        ("prior_art_6229.json", "6229"),
        ("prior_art_6230.json", "6230"),
        ("prior_art_6231.json", "6231"),
    ]:
        pa = json.loads((BASE_DIR / fn).read_text())
        assert str(pa["catalogue_id"]) == exp_id
        assert pa["solve_page"]["page_state"] == "OPEN_CHALLENGE"
        assert pa["targets_matches"] == []
        print(f"  [GATE-0 OK] #{exp_id}: page_state={pa['solve_page']['page_state']} | targets_matches=[] | raw_verdict={pa['verdict']} | checked={pa['checked_at_utc']}")

    print("\nALL ENIGMA REFUTATION KIT CHECKS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
