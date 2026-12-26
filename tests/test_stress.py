"""Comprehensive cryptanalytic recovery, OCR-noise, anti-hallucination, and edge-case stress suite.

All test passages below are strictly UNSEEN (disjoint from models/corpora/*.txt).
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from codebreaker.campaign import audit_catalogue_entry
from codebreaker.harness import auto_crack, export_html_report
from codebreaker.runner import DEFAULT_BINARY, DEFAULT_MODELS_DIR, model_path_for, run_solve
from codebreaker.syllabary import align_parallel_syllabary
from codebreaker.tokenizer import (
    clean_az,
    encrypt_autokey,
    encrypt_columnar,
    encrypt_doppelkasten,
    encrypt_double_columnar,
    encrypt_homophonic,
    encrypt_mono,
    encrypt_playfair,
    encrypt_porta,
    encrypt_syllabary,
    encrypt_vigenere,
    generate_digit_tokenizations,
    tokenize_ciphertext,
)

# Strictly UNSEEN passages (zero sentences shared with models/corpora/*.txt)
UNSEEN_EN_LONG = (
    "When the winter frost broke along the eastern border, the captain rode across the frozen bridge "
    "with sealed orders hidden inside his saddlebag. Every outpost between the harbor and the mountain "
    "pass had reported strange fires burning on the opposite ridge throughout the previous week. "
    "The council feared that mercenary troops hired by the northern league would strike before our "
    "supply ships could unload fresh powder, salted beef, and silver coins at the lower quay. "
    "Therefore the commander instructed every watchtower to keep double guards until the full moon "
    "passed and to send immediate word by fast rider whenever a foreign banner appeared along the coast."
)

UNSEEN_EN_SHORT = (
    "Before midnight the messenger slipped past the outer wall carrying a small leather pouch "
    "addressed to the merchant guild near the river bridge with urgent news about the fleet."
)

UNSEEN_FR = (
    "Pendant que les navires quittaient le port sous un vent favorable, le capitaine remit une lettre "
    "cachetee au secretaire afin d avertir le gouverneur que les troupes etrangeres approchaient de la "
    "vallee. Les habitants des villages voisins ont deja transporte leurs recoltes et leurs troupeaux "
    "derriere les murailles anciennes pour attendre les secours promis par la cour avant la fin du mois."
)

UNSEEN_IT = (
    "Mentre le navi lasciavano il porto con vento favorevole, il capitano consegno una lettera "
    "sigillata al messaggero per avvisare il governatore che le truppe straniere avanzavano verso la "
    "valle. Gli abitanti dei borghi vicini hanno gia portato il grano e gli armenti dentro le mura "
    "antiche aspettando i rinforzi promessi dal senato prima della fine della settimana."
)

UNSEEN_LA = (
    "Dum naves e portu vento secundo proficiscebantur, praefectus epistulam signatam nuntio dedit "
    "ut legatum certiorem faceret hostes cum magnis copiis ad vallem appropinquare. Incolae vicorum "
    "proximorum frumentum atque pecora intra moenia vetera iam portaverunt atque auxilia a senatu "
    "promissa ante finem mensis cum magna spe exspectant."
)

UNSEEN_DE = (
    "Waehrend die Schiffe bei guenstigem Wind den Hafen verliessen, uebergab der Hauptmann dem Boten "
    "einen versiegelten Brief, um den Statthalter zu warnen, dass fremde Truppen sich dem Tal naeherten. "
    "Die Bewohner der nahen Doerfer haben ihr Getreide und ihr Vieh bereits hinter die alten Mauern "
    "gebracht und warten nun auf die versprochene Hilfe aus der Hauptstadt."
)

UNSEEN_ES = (
    "Mientras los navios salian del puerto con viento favorable, el capitan entrego una carta sellada "
    "al mensajero para avisar al gobernador de que las tropas extranjeras avanzaban hacia el valle. "
    "Los vecinos de las aldeas cercanas ya han guardado el trigo y el ganado detras de las murallas "
    "antiguas esperando los refuerzos prometidos por la corte antes del final del mes."
)


def char_accuracy(pred: str, truth: str) -> float:
    n = min(len(pred), len(truth))
    if n == 0:
        return 0.0
    matches = sum(1 for i in range(n) if pred[i] == truth[i])
    return matches / max(len(pred), len(truth))


def lcs_similarity(a: str, b: str) -> float:
    """Fast length-normalized LCS ratio for comparing null-stripped plaintexts."""
    # Banded DP for speed when lengths ~500-800
    n, m = len(a), len(b)
    if n == 0 or m == 0:
        return 0.0
    prev = [0] * (m + 1)
    for i in range(1, n + 1):
        cur = [0] * (m + 1)
        ai = a[i - 1]
        for j in range(1, m + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = prev[j] if prev[j] >= cur[j - 1] else cur[j - 1]
        prev = cur
    return prev[m] / max(n, m)


def generate_voynich_like(length: int = 500, seed: int = 1234) -> str:
    """Synthetic Voynich-style rigid slot grammar (low H2 conditional entropy, ZERO linguistic plaintext!)."""
    rng = random.Random(seed)
    prefixes = ["qo", "ch", "sh", "ok", "ot", "ol", "da", ""]
    cores = ["ke", "te", "ee", "e", "o", "a", "k", "t"]
    suffixes = ["dy", "ey", "in", "ain", "aiin", "ol", "ar", "or", "y"]
    toks = []
    # Map synthetic Voynich glyphs onto 35 distinct numeric symbols
    glyph_pool = {}
    out = []
    while len(out) < length:
        w = rng.choice(prefixes) + rng.choice(cores) + rng.choice(suffixes)
        for ch in w:
            if ch not in glyph_pool:
                glyph_pool[ch] = f"{len(glyph_pool):02d}"
            out.append(glyph_pool[ch])
        # Word-space token
        out.append("99")
    return " ".join(out[:length])


class StressRunner:
    def __init__(self) -> None:
        self.results: List[Dict[str, object]] = []

    def record(self, name: str, passed: bool, detail: str, elapsed: float) -> None:
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {name:42s} ({elapsed:5.2f}s) | {detail}")
        self.results.append({"name": name, "passed": passed, "detail": detail, "elapsed": round(elapsed, 2)})

    def run_all(self) -> int:
        # T1a: Monoalphabetic (medium, unseen EN)
        t0 = time.perf_counter()
        ct, _ = encrypt_mono(UNSEEN_EN_LONG, seed=101)
        truth = clean_az(UNSEEN_EN_LONG)
        rep = auto_crack(ct, family="auto", lang="en", deep_steps=80000, islands=12, n_nulls=6, seed=11)
        acc = char_accuracy(rep["plaintext"], truth)
        ok = acc >= 0.95 and rep["verdict"] == "CONFIRMED_CRACK"
        self.record("T1a Monoalphabetic (auto, L=525)", ok, f"fam={rep['family']} acc={acc:.3f} Z={rep['verification']['z_score']:.1f} verdict={rep['verdict']}", time.perf_counter() - t0)

        # T1b: Short Monoalphabetic (L~155)
        t0 = time.perf_counter()
        ct_s, _ = encrypt_mono(UNSEEN_EN_SHORT, seed=102)
        truth_s = clean_az(UNSEEN_EN_SHORT)
        rep_s = auto_crack(ct_s, family="mono", lang="en", deep_steps=100000, islands=16, n_nulls=6, seed=12)
        acc_s = char_accuracy(rep_s["plaintext"], truth_s)
        ok_s = acc_s >= 0.88 and rep_s["verdict"] in ("CONFIRMED_CRACK", "PARTIAL_SIGNAL")
        self.record("T1b Short Monoalphabetic (L=155)", ok_s, f"acc={acc_s:.3f} Z={rep_s['verification']['z_score']:.1f} verdict={rep_s['verdict']}", time.perf_counter() - t0)

        # T2: Hard Homophonic (55 flattened symbols, unseen EN)
        t0 = time.perf_counter()
        toks_h, _, _ = encrypt_homophonic(UNSEEN_EN_LONG, total_symbols=55, seed=201)
        rep_h = auto_crack(" ".join(toks_h), family="homophonic", lang="en", allow_nulls=False, deep_steps=350000, islands=18, replicas=6, n_nulls=6, seed=21)
        acc_h = char_accuracy(rep_h["plaintext"], truth)
        ok_h = acc_h >= 0.85 and rep_h["verdict"] == "CONFIRMED_CRACK"
        self.record("T2 Hard Homophonic (55 syms, L=525)", ok_h, f"acc={acc_h:.3f} Z={rep_h['verification']['z_score']:.1f} speed={rep_h['performance']['evals_per_sec']/1e6:.1f}M/s", time.perf_counter() - t0)

        # T3: Tier-2 Nomenclator (42 homophones + 8% nulls + 4% rare word-codes)
        t0 = time.perf_counter()
        toks_n, true_map_n, _ = encrypt_homophonic(
            UNSEEN_EN_LONG,
            total_symbols=42,
            seed=301,
            null_rate=0.08,
            n_null_syms=4,
            codeword_rate=0.04,
            n_codewords=8,
        )
        rep_n = auto_crack(
            " ".join(toks_n),
            family="homophonic",
            lang="en",
            allow_nulls=True,
            max_null_fraction=0.22,
            deep_steps=300000,
            islands=18,
            replicas=6,
            n_nulls=6,
            seed=31,
        )
        sim_n = lcs_similarity(rep_n["plaintext"], truth)
        found_nulls = set(rep_n["key_info"].get("null_symbols", []))
        true_nulls = {k for k, v in true_map_n.items() if v == "NULL" and k in toks_n}
        null_recall = len(found_nulls & true_nulls) / max(1, len(true_nulls))
        ok_n = sim_n >= 0.80 and rep_n["verdict"] == "CONFIRMED_CRACK"
        self.record(
            "T3 Tier-2 Nomenclator (+8% nulls+4% cw)",
            ok_n,
            f"lcs={sim_n:.3f} null_rec={null_recall:.2f} ({len(found_nulls & true_nulls)}/{len(true_nulls)}) null_f={rep_n['null_fraction']:.2f} Z={rep_n['verification']['z_score']:.1f}",
            time.perf_counter() - t0,
        )

        # T4: Noisy OCR Homophonic (3% corrupted positions + 2-candidate soft OCR alternatives)
        t0 = time.perf_counter()
        rng = random.Random(401)
        toks_o, _, _ = encrypt_homophonic(UNSEEN_EN_LONG, total_symbols=42, seed=402)
        vocab_o = sorted(set(toks_o))
        corrupted_toks = list(toks_o)
        corrupted_pos = rng.sample(range(len(corrupted_toks)), k=max(10, int(0.03 * len(corrupted_toks))))
        tok_obj_clean = tokenize_ciphertext(" ".join(corrupted_toks), mode="whitespace")
        # Build soft OCR alternatives containing the true symbol as alt candidate
        ocr_alts: Dict[str, List[Dict[str, object]]] = {}
        # Ensure all original labels exist in vocab before mapping
        all_labels = list(dict.fromkeys(toks_o))
        l2i = {lbl: i for i, lbl in enumerate(all_labels)}
        corrupted_ids = [l2i[t] for t in toks_o]
        for p in corrupted_pos:
            true_id = corrupted_ids[p]
            wrong_id = rng.choice([i for i in range(len(all_labels)) if i != true_id])
            corrupted_ids[p] = wrong_id
            ocr_alts[str(p)] = [{"sym": true_id, "log_prior": -0.8}]

        base_ocr_job = {
            "tokens": corrupted_ids,
            "vocab_size": len(all_labels),
            "vocab_labels": all_labels,
            "family": "homophonic",
            "model_path": str(model_path_for("en", 26)),
            "steps": 220000,
            "islands": 16,
            "replicas": 5,
            "seed": 41,
        }
        res_rigid = run_solve(base_ocr_job)
        soft_job = dict(base_ocr_job)
        soft_job["ocr_alts"] = ocr_alts
        res_soft = run_solve(soft_job)
        acc_rigid = char_accuracy(res_rigid["plaintext"], truth)
        acc_soft = char_accuracy(res_soft["plaintext"], truth)
        repaired = {r["pos"] for r in res_soft["ocr_repairs"]}
        repair_hit = len(repaired & set(corrupted_pos))
        ok_o = acc_soft >= acc_rigid and acc_soft >= 0.88 and repair_hit >= len(corrupted_pos) // 2
        self.record(
            "T4 Noisy OCR Homophonic (3% corrupt)",
            ok_o,
            f"rigid_acc={acc_rigid:.3f} -> soft_acc={acc_soft:.3f} repaired={repair_hit}/{len(corrupted_pos)}",
            time.perf_counter() - t0,
        )

        # T5: Polyalphabetic Vigenere (unknown period p=7) & Beaufort (p=6)
        t0 = time.perf_counter()
        ct_v = encrypt_vigenere(UNSEEN_EN_LONG, "CHANCERY", beaufort=False)
        rep_v = auto_crack(ct_v, family="auto", lang="en", deep_steps=40000, islands=12, n_nulls=6, seed=51)
        acc_v = char_accuracy(rep_v["plaintext"], truth)
        ok_v = acc_v >= 0.98 and rep_v["family"] == "polyalpha" and rep_v["verdict"] == "CONFIRMED_CRACK"
        self.record("T5a Vigenere Auto-Period (p=8)", ok_v, f"fam={rep_v['family']} key={rep_v['key_info'].get('key_string')} acc={acc_v:.3f} Z={rep_v['verification']['z_score']:.1f}", time.perf_counter() - t0)

        t0 = time.perf_counter()
        ct_b = encrypt_vigenere(UNSEEN_EN_LONG, "VENICE", beaufort=True)
        rep_b = auto_crack(ct_b, family="polyalpha", lang="en", extra_params={"poly_mode": "beaufort"}, deep_steps=40000, islands=12, n_nulls=6, seed=52)
        acc_b = char_accuracy(rep_b["plaintext"], truth)
        ok_b = acc_b >= 0.98 and rep_b["verdict"] == "CONFIRMED_CRACK"
        self.record("T5b Beaufort Auto-Period (p=6)", ok_b, f"key={rep_b['key_info'].get('key_string')} acc={acc_b:.3f} Z={rep_b['verification']['z_score']:.1f}", time.perf_counter() - t0)

        # T5c: Native C++ Della Porta (period 9, unseen DE!)
        t0 = time.perf_counter()
        truth_de = clean_az(UNSEEN_DE + " " + UNSEEN_DE[:180])
        ct_p = encrypt_porta(truth_de, "DARMSTADT")
        rep_p = auto_crack(ct_p, family="polyalpha", lang="de", extra_params={"poly_mode": "porta", "min_period": 2, "max_period": 14}, deep_steps=40000, islands=12, n_nulls=8, seed=53)
        acc_p = char_accuracy(rep_p["plaintext"], truth_de)
        ok_p = acc_p >= 0.98 and rep_p["verdict"] == "CONFIRMED_CRACK"
        self.record("T5c Della Porta Auto-Period (DE p=9)", ok_p, f"p={rep_p['key_info'].get('period')} acc={acc_p:.3f} Z={rep_p['verification']['z_score']:.1f} cov={rep_p['verification'].get('word_coverage')}", time.perf_counter() - t0)

        # T5d: Multi-Passage Gap-Reset Della Porta (directly fixes #2030 Jaehring failure mode!)
        t0 = time.perf_counter()
        segs_de = [truth_de[0:105], truth_de[105:210], truth_de[210:315], truth_de[315:420]]
        ct_pr = "|".join(encrypt_porta(s, "FLORENCE") for s in segs_de)
        rep_pr = auto_crack(
            ct_pr,
            family="polyalpha",
            lang="de",
            tokenize_mode="chars",
            extra_params={"poly_mode": "porta", "poly_reset_on_gap": True, "min_period": 2, "max_period": 14},
            deep_steps=50000,
            islands=14,
            n_nulls=8,
            seed=54,
        )
        acc_pr = char_accuracy(rep_pr["plaintext"].replace("|", ""), "".join(segs_de))
        ok_pr = acc_pr >= 0.95 and rep_pr["verdict"] == "CONFIRMED_CRACK"
        self.record("T5d Gap-Reset Della Porta (4 runs, p=8)", ok_pr, f"p={rep_pr['key_info'].get('period')} acc={acc_pr:.3f} Z={rep_pr['verification']['z_score']:.1f}", time.perf_counter() - t0)

        # T5e: Native C++ Autokey Vigenere (primer length 6)
        t0 = time.perf_counter()
        ct_ak = encrypt_autokey(UNSEEN_EN_LONG, "SIGNAL", beaufort=False)
        rep_ak = auto_crack(ct_ak, family="polyalpha", lang="en", extra_params={"poly_mode": "autokey_vig", "min_period": 2, "max_period": 10}, deep_steps=20000, islands=12, n_nulls=8, seed=55)
        acc_ak = char_accuracy(rep_ak["plaintext"], truth)
        ok_ak = acc_ak >= 0.98 and rep_ak["verdict"] == "CONFIRMED_CRACK"
        self.record("T5e Autokey Vigenere (primer=SIGNAL)", ok_ak, f"key={rep_ak['key_info'].get('key_string')} acc={acc_ak:.3f} Z={rep_ak['verification']['z_score']:.1f}", time.perf_counter() - t0)

        # T6: Columnar Transposition (W=8, auto-width detection!)
        t0 = time.perf_counter()
        ct_t = encrypt_columnar(UNSEEN_EN_LONG, [5, 1, 7, 3, 0, 6, 2, 4])
        rep_t = auto_crack(ct_t, family="auto", lang="en", deep_steps=160000, islands=16, n_nulls=6, seed=61)
        acc_t = char_accuracy(rep_t["plaintext"], truth)
        ok_t = acc_t >= 0.95 and rep_t["family"] == "transposition" and rep_t["verdict"] == "CONFIRMED_CRACK"
        self.record("T6 Columnar Transposition (auto W=8)", ok_t, f"fam={rep_t['family']} W={rep_t['key_info'].get('width')} acc={acc_t:.3f} Z={rep_t['verification']['z_score']:.1f}", time.perf_counter() - t0)

        # T7a: Playfair (unseen EN)
        t0 = time.perf_counter()
        ct_pf, pt_pf, _ = encrypt_playfair(UNSEEN_EN_LONG, seed=71)
        rep_pf = auto_crack(ct_pf, family="playfair", lang="en", deep_steps=200000, islands=18, replicas=6, n_nulls=6, seed=72)
        acc_pf = char_accuracy(rep_pf["plaintext"], pt_pf)
        ok_pf = acc_pf >= 0.85 and rep_pf["verdict"] == "CONFIRMED_CRACK"
        self.record("T7a Playfair (5x5 grid, L=530)", ok_pf, f"acc={acc_pf:.3f} Z={rep_pf['verification']['z_score']:.1f}", time.perf_counter() - t0)

        # T7b: WWII Double Playfair (Doppelkasten, 2x 5x5 grids!)
        t0 = time.perf_counter()
        ct_dk, pt_dk, _, _ = encrypt_doppelkasten(UNSEEN_EN_LONG + " " + UNSEEN_EN_SHORT, seed1=81, seed2=82)
        rep_dk = auto_crack(ct_dk, family="doppelkasten", lang="en", deep_steps=300000, islands=18, replicas=6, n_nulls=6, seed=83)
        acc_dk = char_accuracy(rep_dk["plaintext"], pt_dk)
        ok_dk = acc_dk >= 0.75 and rep_dk["verdict"] in ("CONFIRMED_CRACK", "PARTIAL_SIGNAL")
        self.record("T7b WWII Doppelkasten (2x5x5, L=680)", ok_dk, f"acc={acc_dk:.3f} Z={rep_dk['verification']['z_score']:.1f} verdict={rep_dk['verdict']}", time.perf_counter() - t0)

        # T8: Compound Cipher (Mono Substitution + Columnar Transposition W=6)
        t0 = time.perf_counter()
        sub_ct, _ = encrypt_mono(UNSEEN_EN_LONG, seed=91)
        comp_ct = encrypt_columnar(sub_ct, [3, 0, 5, 1, 4, 2])
        rep_c = auto_crack(comp_ct, family="compound", lang="en", extra_params={"min_key_len": 5, "max_key_len": 8}, deep_steps=260000, islands=18, replicas=5, n_nulls=6, seed=92)
        acc_c = char_accuracy(rep_c["plaintext"], truth)
        ok_c = acc_c >= 0.85 and rep_c["verdict"] == "CONFIRMED_CRACK"
        self.record("T8 Compound (Mono + Columnar W=6)", ok_c, f"W={rep_c['key_info'].get('width')} acc={acc_c:.3f} Z={rep_c['verification']['z_score']:.1f}", time.perf_counter() - t0)

        # T9: Multi-Language Auto-Detection & Recovery (FR, IT, LA, DE, ES — all unseen!)
        for lang_code, passage in [
            ("fr", UNSEEN_FR),
            ("it", UNSEEN_IT),
            ("la", UNSEEN_LA),
            ("de", UNSEEN_DE),
            ("es", UNSEEN_ES),
        ]:
            t0 = time.perf_counter()
            ct_l, _ = encrypt_mono(passage, seed=500 + ord(lang_code[0]))
            tr_l = clean_az(passage)
            rep_l = auto_crack(ct_l, family="mono", lang="auto", screen_steps=25000, deep_steps=80000, islands=12, n_nulls=6, seed=55)
            acc_l = char_accuracy(rep_l["plaintext"], tr_l)
            ok_l = rep_l["lang"] == lang_code and acc_l >= 0.85 and rep_l["verdict"] == "CONFIRMED_CRACK"
            self.record(
                f"T9 Multi-Lang Auto ({lang_code.upper()}, L={len(tr_l)})",
                ok_l,
                f"detected={rep_l['lang']} acc={acc_l:.3f} Z={rep_l['verification']['z_score']:.1f} verdict={rep_l['verdict']}",
                time.perf_counter() - t0,
            )

        # T10: Adversarial False-Positive / Crank-Trap Controls (MUST ALL BE 0% CONFIRMED_CRACK!)
        t0 = time.perf_counter()
        rng_fp = random.Random(9001)
        rand_toks = " ".join(f"{rng_fp.randint(0, 44):02d}" for _ in range(500))
        rep_fp1 = auto_crack(rand_toks, family="homophonic", lang="en", allow_nulls=False, deep_steps=80000, islands=10, n_nulls=8, seed=901)
        ok_fp1 = rep_fp1["verdict"] == "NO_SIGNAL"
        self.record("T10a Negative Control: Random Noise", ok_fp1, f"verdict={rep_fp1['verdict']} Z={rep_fp1['verification']['z_score']:.2f} spc={rep_fp1['best_score_per_char']:.3f}", time.perf_counter() - t0)

        t0 = time.perf_counter()
        shuf = list(toks_h)
        rng_fp.shuffle(shuf)
        rep_fp2 = auto_crack(" ".join(shuf), family="homophonic", lang="en", allow_nulls=False, deep_steps=80000, islands=10, n_nulls=8, seed=902)
        ok_fp2 = rep_fp2["verdict"] == "NO_SIGNAL"
        self.record("T10b Negative Control: Shuffled Homoph", ok_fp2, f"verdict={rep_fp2['verdict']} Z={rep_fp2['verification']['z_score']:.2f} spc={rep_fp2['best_score_per_char']:.3f}", time.perf_counter() - t0)

        t0 = time.perf_counter()
        voy = generate_voynich_like(500, seed=903)
        rep_fp3 = auto_crack(voy, family="homophonic", lang="en", allow_nulls=False, deep_steps=80000, islands=10, n_nulls=8, seed=903)
        # Voynich-like slot grammar has artificial low entropy vs shuffled null, so it MUST NOT trigger CONFIRMED_CRACK!
        ok_fp3 = rep_fp3["verdict"] != "CONFIRMED_CRACK"
        self.record(
            "T10c Negative Control: Voynich-Like",
            ok_fp3,
            f"verdict={rep_fp3['verdict']} Z={rep_fp3['verification']['z_score']:.2f} spc={rep_fp3['best_score_per_char']:.3f} cov={rep_fp3['verification'].get('english_word_coverage')}",
            time.perf_counter() - t0,
        )

        # T11: Edge Cases, Malformed JSON & HTML Export
        t0 = time.perf_counter()
        rep_empty = auto_crack("", family="auto", lang="en")
        rep_one = auto_crack("A", family="mono", lang="en", deep_steps=500, islands=2, verify=True)
        # 10,000-token stress test
        big_ct = " ".join(toks_h * 19)
        rep_big = auto_crack(big_ct, family="homophonic", lang="en", allow_nulls=False, deep_steps=10000, islands=4, verify=False)
        # Malformed JSON must exit non-zero cleanly (no crash)
        with tempfile.TemporaryDirectory() as td:
            bad_j = Path(td) / "bad.json"
            bad_j.write_text("{not valid json", encoding="utf-8")
            p_bad = subprocess.run([str(DEFAULT_BINARY), "solve", "--job", str(bad_j)], capture_output=True, text=True)
            html_out = Path(td) / "report.html"
            export_html_report(rep, html_out)
            html_ok = html_out.exists() and "CONFIRMED_CRACK" in html_out.read_text(encoding="utf-8")
        ok_edge = (
            rep_empty["status"] == "empty"
            and rep_one["verdict"] == "NO_SIGNAL"
            and len(rep_big["plaintext"]) >= 9000
            and p_bad.returncode == 2
            and html_ok
        )
        self.record(
            "T11 Edge Cases + 10k-Tok + BadJSON + HTML",
            ok_edge,
            f"empty={rep_empty['status']} big_len={len(rep_big['plaintext'])} bad_rc={p_bad.returncode} html={html_ok}",
            time.perf_counter() - t0,
        )

        # T12a: Native C++ Renaissance Syllabary + Nulls (26 letters + 6 frequent bigrams + 2 nulls)
        t0 = time.perf_counter()
        en_long2 = UNSEEN_EN_LONG + " " + UNSEEN_EN_SHORT
        truth_syl = clean_az(en_long2)
        syl_list = ["TH", "HE", "IN", "ER", "AN", "RE"]
        toks_syl, true_syl_map = encrypt_syllabary(en_long2, syl_list, seed=1201, null_rate=0.04, n_null_syms=2, syl_use_prob=0.90)
        rep_syl = auto_crack(
            " ".join(toks_syl),
            family="syllabary",
            lang="en",
            allow_nulls=True,
            max_null_fraction=0.14,
            deep_steps=25000,
            islands=18,
            replicas=5,
            n_nulls=8,
            seed=121,
            extra_params={"max_syllables": 48},
        )
        sim_syl = lcs_similarity(rep_syl["plaintext"], truth_syl)
        rec_syls = set(rep_syl["key_info"].get("syllable_symbols", {}).values())
        syl_hits = len(rec_syls & set(syl_list))
        ok_syl = sim_syl >= 0.78 and syl_hits >= 3 and rep_syl["verdict"] == "CONFIRMED_CRACK"
        self.record(
            "T12a Native C++ Syllabary (+6 syl, 2 null)",
            ok_syl,
            f"lcs={sim_syl:.3f} syl_hits={syl_hits}/6 exp={rep_syl['key_info'].get('expansion_ratio', 1.0):.2f}x Z={rep_syl['verification']['z_score']:.1f} cov={rep_syl['verification'].get('word_coverage')}",
            time.perf_counter() - t0,
        )

        # T12b: Syllabary Anti-Cheat Negative Control (shuffled syllabary MUST NOT confirm!)
        t0 = time.perf_counter()
        rng_s = random.Random(1202)
        shuf_syl = list(toks_syl)
        rng_s.shuffle(shuf_syl)
        rep_syl_fp = auto_crack(
            " ".join(shuf_syl),
            family="syllabary",
            lang="en",
            allow_nulls=True,
            max_null_fraction=0.14,
            deep_steps=15000,
            islands=10,
            replicas=4,
            n_nulls=8,
            seed=122,
            extra_params={"max_syllables": 48},
        )
        ok_syl_fp = rep_syl_fp["verdict"] == "NO_SIGNAL"
        self.record(
            "T12b Syllabary Neg Control (Shuffled)",
            ok_syl_fp,
            f"verdict={rep_syl_fp['verdict']} Z={rep_syl_fp['verification']['z_score']:.2f} cov={rep_syl_fp['verification'].get('word_coverage')}",
            time.perf_counter() - t0,
        )

        # T13: Rosetta-Stone EM Syllabary Aligner + Anchor-Strip Digit Tokenizer + Catalogue Pre-Flight Auditor
        t0 = time.perf_counter()
        # 13a: Parallel EM alignment on Renaissance Italian syllabary + nulls
        it_long = UNSEEN_IT + " " + UNSEEN_IT
        it_syls = ["CH", "RE", "TO", "DI", "LA", "NO", "PER"]
        it_toks, it_true = encrypt_syllabary(it_long, it_syls, seed=1301, null_rate=0.05, n_null_syms=2, syl_use_prob=0.92)
        em_res = align_parallel_syllabary(it_toks, clean_az(it_long), max_sym_len=3, allow_nulls=True, n_iters=14)
        em_map = em_res["mapping"]
        eval_syms = [s for s in set(it_toks) if it_toks.count(s) >= 2]
        em_acc = sum(1 for s in eval_syms if em_map.get(s) == it_true.get(s)) / max(1, len(eval_syms))
        # 13b: Null-interrupted continuous-digit stream parity recovery
        rng_d = random.Random(1302)
        # 2-digit cipher over digits 0..8, with '9' inserted randomly as single-digit null breaking parity!
        d_pool = [f"{a}{b}" for a in "012345678" for b in "012345678"]
        rng_d.shuffle(d_pool)
        pt_d = clean_az(UNSEEN_EN_LONG)
        d_map = {chr(ord("A") + i): d_pool[i] for i in range(26)}
        d_stream_parts = []
        for ch in pt_d:
            if rng_d.random() < 0.08:
                d_stream_parts.append("9")
            d_stream_parts.append(d_map[ch])
        d_toks = dict(generate_digit_tokenizations("".join(d_stream_parts)))
        anchor_ok = "anchor_strip_pairs" in d_toks and d_toks["anchor_strip_pairs"].format_detected == "anchor_strip_pairs:9"
        # 13c: Fail-closed catalogue pre-flight auditor catches #3811, #2838, missing live gate, live collisions, and offline print caveats
        aud_3811 = audit_catalogue_entry({"id": 3811, "outcome": None, "reserved": None, "correction_note": "reading by contributor (dot-vowel rule), sign table passes"})
        aud_2838 = audit_catalogue_entry({"id": 2838, "outcome": None, "reserved": None, "vetting": {"verdict": "open", "key_held": "Tomokiyo Matignon Cipher-1"}})
        aud_offline = audit_catalogue_entry({"id": 2836, "outcome": None, "reserved": None, "vetting": {"verdict": "open"}})
        aud_live_hit = audit_catalogue_entry(
            {"id": 2393, "outcome": None, "reserved": None, "vetting": {"verdict": "open"}},
            live_check={"verdict": "BLOCKED_PRIOR_ART", "targets_matches": ["pandolfini1515"]},
        )
        aud_print = audit_catalogue_entry(
            {"id": 99998, "outcome": None, "reserved": None, "vetting": {"verdict": "open", "prior_art": {"edition": "Bernhart 1956 not opened"}}},
            live_check={"verdict": "CLEAR"},
        )
        aud_clear = audit_catalogue_entry(
            {"id": 99999, "outcome": None, "reserved": None, "vetting": {"verdict": "open"}},
            live_check={"verdict": "CLEAR", "solve_page_200": True, "solve_page_collision": False, "solve_page_state": "OPEN_CHALLENGE"},
        )
        from codebreaker.prior_art_gate import classify_solve_page_html
        sp_open = classify_solve_page_html(
            200,
            "<title>No. 2310: Test cipher — help solve it</title><main>Hand this page to your AI agent. TASK: help read Unsolved Catalogue no. 2310 of the cyphersolver project. WHAT IS KNOWN Outcome so far: not yet attempted by the project</main>",
            "https://cyphersolver.com/solve/2310.html",
        )
        sp_inprog = classify_solve_page_html(
            200,
            "<title>No. 2532: Test — help solve it</title><main>In progress here. targets/malen1615 is working on this cipher. TASK: help read Unsolved Catalogue no. 2532</main>",
            "https://cyphersolver.com/solve/2532.html",
        )
        sp_left = classify_solve_page_html(
            200,
            "<title>No. 5814 has left the catalogue</title><main>Read from existing decipherment</main>",
            "https://cyphersolver.com/solve/5814.html",
        )
        sp_prop = classify_solve_page_html(
            200,
            "<title>No. 5730: Anbie — help solve it</title><main>TASK: help read Unsolved Catalogue no. 5730 WHAT IS KNOWN A partial proposal only: Navarro Leiva</main>",
            "https://cyphersolver.com/solve/5730.html",
        )
        sp_claimed = classify_solve_page_html(
            200,
            "<title>No. 2911: Machiavelli — help solve it</title><main>Being worked on. Someone has said they are working on this cipher. @BenHammersley, since 2026-12-17</main>",
            "https://cyphersolver.com/solve/2911.html",
        )
        sp_wwi = classify_solve_page_html(
            200,
            "<title>No. 3117: PAAA Apr 5 — help solve it</title><main>George Lasry's Undeciphered list showed this message as unsolved when checked on 13 Dec 2026. Report a result</main>",
            "https://cyphersolver.com/solve/3117.html",
        )
        sp_404 = classify_solve_page_html(404, "", "https://cyphersolver.com/solve/99999.html")
        sp_prop_ext = classify_solve_page_html(
            200,
            "<title>No. 8424: MI — help solve it</title><main>TASK: help read Unsolved Catalogue no. 8424 WHAT IS KNOWN A proposed reading, not checked here: Navarro Leiva (Dani-Navarr0/Ciphers)</main>",
            "https://cyphersolver.com/solve/8424.html",
        )
        aud_8424 = audit_catalogue_entry(
            {"id": 8424, "outcome": None, "known": "A proposed reading: Navarro Leiva (Dani-Navarr0/Ciphers)"},
            live_check={"verdict": "CLEAR", "solve_page_collision": False, "solve_page_state": "OPEN_CHALLENGE"},
        )
        aud_11855 = audit_catalogue_entry(
            {"id": 11855, "outcome": "read elsewhere: Hungarian hymn verses, not a cipher"},
            live_check={"verdict": "CLEAR", "solve_page_collision": False, "solve_page_state": "OPEN_CHALLENGE"},
        )
        aud_ok = (
            aud_3811["clearance"] == "ALREADY_SOLVED_IN_CORRECTION_NOTE"
            and not aud_3811["safe_for_blind_claim"]
            and aud_2838["clearance"] == "KEY_ALREADY_KNOWN"
            and not aud_2838["safe_for_blind_claim"]
            and aud_offline["clearance"] == "UNVERIFIED_OFFLINE_CACHE"
            and not aud_offline["safe_for_blind_claim"]
            and aud_live_hit["clearance"] == "BLOCKED_LIVE_PRIOR_ART"
            and not aud_live_hit["safe_for_blind_claim"]
            and aud_print["clearance"] == "BLOCKED_OFFLINE_PRINT"
            and not aud_print["safe_for_blind_claim"]
            and aud_clear["clearance"] == "OPEN_BLIND"
            and aud_clear["safe_for_blind_claim"]
            and aud_8424["clearance"] == "ALREADY_PUBLISHED" and not aud_8424["safe_for_blind_claim"]
            and aud_11855["clearance"] == "ALREADY_SOLVED_ELSEWHERE" and not aud_11855["safe_for_blind_claim"]
            and sp_open["page_state"] == "OPEN_CHALLENGE" and not sp_open["is_solved_collision"]
            and sp_inprog["page_state"] == "IN_PROGRESS_TARGET" and sp_inprog["is_solved_collision"]
            and sp_left["page_state"] == "LEFT_CATALOGUE_OR_SOLVED" and sp_left["is_solved_collision"]
            and sp_prop["page_state"] == "PRIOR_PROPOSAL_OR_SOLVED" and sp_prop["is_solved_collision"]
            and sp_prop_ext["page_state"] == "PRIOR_PROPOSAL_OR_SOLVED" and sp_prop_ext["is_solved_collision"]
            and sp_claimed["page_state"] == "CLAIMED_ON_PAGE" and sp_claimed["is_solved_collision"]
            and sp_wwi["page_state"] == "OPEN_CHALLENGE" and not sp_wwi["is_solved_collision"]
            and sp_404["page_state"] == "NOT_FOUND" and not sp_404["is_solved_collision"]
        )
        ok_13 = em_acc >= 0.85 and anchor_ok and aud_ok
        self.record(
            "T13 EM-Syllabary + AnchorDigit + PreAudit",
            ok_13,
            f"em_acc={em_acc:.3f} ({len(eval_syms)} syms) anchor_ok={anchor_ok} aud_ok={aud_ok}",
            time.perf_counter() - t0,
        )

        n_pass = sum(1 for r in self.results if r["passed"])
        n_tot = len(self.results)
        print(f"\n=== STRESS SUITE SUMMARY: {n_pass}/{n_tot} PASSED ===")
        return 0 if n_pass == n_tot else 1


if __name__ == "__main__":
    sys.exit(StressRunner().run_all())
