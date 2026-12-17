"""Live sweep script over the 4 transcribed unsolved diplomatic ciphers currently on disk:
r7707 (1728), fleury1585 (1585), leopold1680 (1680), catinat1702 (1702).
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from codebreaker.harness import auto_crack
from codebreaker.profiler import route_hypotheses
from codebreaker.runner import DEFAULT_MODELS_DIR, run_profile
from codebreaker.tokenizer import tokenize_ciphertext


def load_r7707(p: Path) -> str:
    # 205 signs (A-Z + '%' for double-L)
    toks = []
    for ln in p.read_text(errors="ignore").splitlines():
        for t in ln.strip().split():
            if t == "%":
                toks.append("LL")
            else:
                toks.append(f"S_{t}")
    return " ".join(toks)


def load_r7707_chars(p: Path) -> str:
    # Treat '%' as gap so pure A-Z polyalpha/playfair/transposition can also probe it!
    chars = []
    for ln in p.read_text(errors="ignore").splitlines():
        for t in ln.strip().split():
            if t == "%":
                chars.append("|")
            elif len(t) == 1 and t.isalpha():
                chars.append(t.upper())
    return "".join(chars)


def load_fleury(p: Path, strip_dividers: bool = True) -> str:
    dividers = {"/", "///", "o", "·:", "∴"}
    toks = []
    for ln in p.read_text(errors="ignore").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        for t in ln.split():
            if t == "Do.":
                continue
            if strip_dividers and t in dividers:
                continue
            toks.append(f"F_{t}")
    return " ".join(toks)


def load_leopold(p: Path) -> str:
    toks = []
    for ln in p.read_text(errors="ignore").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or ":" not in ln:
            continue
        body = ln.split(":", 1)[1]
        for t in body.split():
            clean = t.rstrip("?")
            if clean.isdigit():
                toks.append(clean)
    return " ".join(toks)


def load_catinat(p: Path) -> str:
    arr = json.loads(p.read_text())
    return " ".join(str(x) for x in arr)


def show_profile(name: str, raw: str, mode: str = "whitespace") -> None:
    tok = tokenize_ciphertext(raw, mode=mode)
    prof = run_profile({"tokens": tok.tokens, "vocab_size": tok.vocab_size, "vocab_labels": tok.vocab_labels})
    hyps, ext = route_hypotheses(tok, prof)
    print(
        f"PROFILE [{name}]: len={prof['active_tokens']} vocab={prof['vocab_size']} "
        f"ioc={prof['ioc']:.4f} H1={prof['h1_bits']:.2f} H2={prof['h2_bits']:.2f} "
        f"gini={prof['gini_freq']:.2f} singletons={prof['singleton_fraction']:.2f} "
        f"best_p={ext['best_period']}({ext['best_period_ioc']:.4f}) even_dioc={prof['even_digraph_ioc']:.4f} "
        f"even_dbl={prof['even_double_rate']:.4f}"
    )
    print("  top hyps:", [(h.family, h.confidence) for h in hyps[:4]])


def main() -> None:
    tdir = ROOT / "data" / "cyphersolver" / "targets"

    r7_toks = load_r7707(tdir / "r7707/ct.txt")
    r7_chars = load_r7707_chars(tdir / "r7707/ct.txt")
    fl_nodiv = load_fleury(tdir / "fleury1585/f325r_transcription.txt", strip_dividers=True)
    fl_all = load_fleury(tdir / "fleury1585/f325r_transcription.txt", strip_dividers=False)
    leo = load_leopold(tdir / "leopold1680/transcription.txt")
    cat = load_catinat(tdir / "catinat1702/tokens.json")

    print("=== STAGE 1: STATISTICAL PROFILES OF 4 UNSOLVED DIPLOMATIC CIPHERS ===")
    show_profile("r7707 (205 signs)", r7_chars, mode="chars")
    show_profile("fleury1585 (no dividers)", fl_nodiv, mode="whitespace")
    show_profile("fleury1585 (with dividers)", fl_all, mode="whitespace")
    show_profile("leopold1680 (Spanish)", leo, mode="whitespace")
    show_profile("catinat1702 (French)", cat, mode="whitespace")

    print("\n=== STAGE 2: DEEP MULTI-FAMILY SWEEP ===")
    probes = [
        # Test r7707 across families never/weakly tested (Playfair, Doppelkasten, Compound, Transposition, Homophonic+Nulls) in EN & FR & LA
        ("r7707 | playfair EN", r7_chars, "playfair", "en", "chars", None, 220000),
        ("r7707 | playfair FR", r7_chars, "playfair", "fr", "chars", None, 220000),
        ("r7707 | compound EN", r7_chars, "compound", "en", "chars", None, 250000),
        ("r7707 | homoph+null EN", r7_toks, "homophonic", "en", "whitespace", True, 250000),
        ("r7707 | homoph+null FR", r7_toks, "homophonic", "fr", "whitespace", True, 250000),
        ("r7707 | homoph+null LA", r7_toks, "homophonic", "la", "whitespace", True, 250000),
        # Fleury 1585 (French, ~240 tokens, 36 symbols — ideal size for 18-core Jeffreys-regularized PT!)
        ("fleury1585 (nodiv) | homoph FR", fl_nodiv, "homophonic", "fr", "whitespace", False, 350000),
        ("fleury1585 (nodiv) | homoph+null FR", fl_nodiv, "homophonic", "fr", "whitespace", True, 350000),
        ("fleury1585 (all) | homoph+null FR", fl_all, "homophonic", "fr", "whitespace", True, 350000),
        # Leopold 1680 (Spanish, ~250 tokens, numeric)
        ("leopold1680 | homoph+null ES", leo, "homophonic", "es", "whitespace", True, 300000),
        ("leopold1680 | homoph+null LA", leo, "homophonic", "la", "whitespace", True, 300000),
        # Catinat 1702 (French, ~600 tokens, big numeric nomenclator)
        ("catinat1702 | homoph+null FR", cat, "homophonic", "fr", "whitespace", True, 300000),
    ]

    for label, raw, fam, lang, tmode, nulls, steps in probes:
        t0 = time.perf_counter()
        rep = auto_crack(
            raw,
            family=fam,
            lang=lang,
            tokenize_mode=tmode,
            allow_nulls=nulls,
            max_null_fraction=0.22,
            deep_steps=steps,
            islands=18,
            replicas=6,
            n_nulls=8,
            seed=77,
            models_dir=DEFAULT_MODELS_DIR,
        )
        dt = time.perf_counter() - t0
        ver = rep["verification"]
        print(
            f"[{rep['verdict']:15s}] {label:36s} ({dt:5.2f}s) | "
            f"spc={rep['best_score_per_char']:.3f} Z={ver['z_score']:6.2f} "
            f"null_f={rep['null_fraction']:.2f} kl={ver.get('pt_unigram_kl')} div={ver.get('quadgram_diversity')}"
        )
        print(f"   PT: {(rep.get('segmented_plaintext') or rep['plaintext'])[:125]}")


if __name__ == "__main__":
    main()
