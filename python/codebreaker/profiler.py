"""Statistical ciphertext profiler & cipher-family hypothesis router."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

from .ngram_builder import CANONICAL_UNIGRAMS
from .tokenizer import TokenizedCipher


@dataclass
class FamilyHypothesis:
    family: str
    confidence: float
    rationale: str
    params: Dict[str, object]


def _identity_unigram_kl(tokens: List[int], vocab_size: int) -> Tuple[float, str]:
    """Minimum KL divergence of unpermuted A-Z frequencies vs. canonical European languages.

    Low KL (< 0.12) strongly indicates a pure transposition cipher (letters were NOT substituted).
    """
    if vocab_size > 26:
        return 9.9, "unknown"
    counts = [0] * 26
    n = 0
    for t in tokens:
        if 0 <= t < 26:
            counts[t] += 1
            n += 1
    if n < 25:
        return 9.9, "unknown"

    best_kl = 9.9
    best_lang = "en"
    for lang, raw in CANONICAL_UNIGRAMS.items():
        s = sum(raw)
        kl = 0.0
        for i in range(26):
            p = (counts[i] + 0.2) / (n + 5.2)
            q = max(1e-5, raw[i] / s)
            kl += p * math.log(p / q)
        if kl < best_kl:
            best_kl = kl
            best_lang = lang
    return best_kl, best_lang


def route_hypotheses(tok: TokenizedCipher, prof: Dict[str, object]) -> Tuple[List[FamilyHypothesis], Dict[str, object]]:
    """Rank candidate cipher families & parameters from a diagnostic profile."""
    vocab = int(prof.get("vocab_size", 0))
    active = int(prof.get("active_tokens", 0))
    ioc = float(prof.get("ioc", 0.0))
    even_dioc = float(prof.get("even_digraph_ioc", 0.0))
    odd_dioc = float(prof.get("odd_digraph_ioc", 0.0))
    even_dbl = float(prof.get("even_double_rate", 0.0))
    singleton_frac = float(prof.get("singleton_fraction", 0.0))
    gini = float(prof.get("gini_freq", 0.0))
    per_list = prof.get("periodic_ioc", [])

    # Inspect periodic IoC peaks (periods 2..20)
    per_scores: List[Tuple[float, int]] = []
    for item in per_list:
        p = int(item["period"])
        if 2 <= p <= 20:
            per_scores.append((float(item["ioc"]), p))
    per_scores.sort(reverse=True)
    best_per_ioc, best_per = per_scores[0] if per_scores else (0.0, 1)
    med_per_ioc = sorted(x[0] for x in per_scores)[len(per_scores) // 2] if per_scores else 0.04

    id_kl, kl_lang = _identity_unigram_kl(tok.tokens, tok.vocab_size)
    gap_count = int(prof.get("gap_count", 0))
    h1_bits = float(prof.get("h1_bits", 0.0))
    h2_bits = float(prof.get("h2_bits", 0.0))
    has_superscripts = any("^" in lbl for lbl in tok.vocab_labels)

    # Honest cryptanalytic structural taxonomy (prevents mislabeling 19-sign reduced-alphabet ciphers as 'homophonic'!)
    if vocab > 26:
        if has_superscripts or (h1_bits >= 4.4 and h2_bits >= 3.2 and vocab >= 32):
            structure_hint = "syllabary_or_homophonic_nomenclator"
        else:
            structure_hint = "homophonic_or_nomenclator"
    elif id_kl < 0.16 and ioc >= 0.052:
        structure_hint = "transposition"
    elif ioc >= 0.054:
        if 14 <= vocab <= 21:
            structure_hint = "reduced_mono_or_polyphonic"
        else:
            structure_hint = "mono_alphabetic"
    elif vocab <= 25 and active % 2 == 0 and even_dbl < 0.008 and even_dioc > odd_dioc * 1.15:
        structure_hint = "digraph_playfair"
    else:
        structure_hint = "polyalphabetic_or_flat_substitution"

    extra = {
        "cipher_structure_hint": structure_hint,
        "has_superscripts": has_superscripts,
        "identity_unigram_kl": round(id_kl, 4),
        "identity_best_lang": kl_lang,
        "best_period": best_per,
        "best_period_ioc": round(best_per_ioc, 5),
        "period_peak_ratio": round(best_per_ioc / max(1e-6, med_per_ioc), 3),
    }

    hyps: List[FamilyHypothesis] = []

    if active == 0:
        return hyps, extra

    # Case 1: Expanded vocabulary (> 26 distinct symbols) => Homophonic / Nomenclator / Syllabary
    if vocab > 26:
        likely_nulls = (singleton_frac >= 0.06) or (vocab >= 45)
        hyps.append(
            FamilyHypothesis(
                family="homophonic",
                confidence=0.92,
                rationale=f"Vocab size {vocab} > 26 (gini={gini:.2f}, singletons={singleton_frac:.2f}); classic homophonic/nomenclator profile.",
                params={"allow_nulls": likely_nulls, "max_null_fraction": 0.18 if likely_nulls else 0.08},
            )
        )
        if has_superscripts or (h1_bits >= 4.35 and vocab >= 28):
            hyps.append(
                FamilyHypothesis(
                    family="syllabary",
                    confidence=0.78 if has_superscripts else 0.68,
                    rationale=f"High symbol entropy/superscripts (V={vocab}, H1={h1_bits:.2f}, sup={has_superscripts}); candidate Renaissance syllabary/nomenclator.",
                    params={"allow_nulls": likely_nulls, "max_null_fraction": 0.18, "max_syllables": 64},
                )
            )
        if likely_nulls:
            hyps.append(
                FamilyHypothesis(
                    family="homophonic",
                    confidence=0.65,
                    rationale="Fallback strict homophonic without nulls in case tail symbols are rare letters.",
                    params={"allow_nulls": False},
                )
            )
        return hyps, extra

    # Case 2: <= 26 symbols (alphabetic / classical)
    if id_kl < 0.16 and ioc >= 0.052:
        hyps.append(
            FamilyHypothesis(
                family="transposition",
                confidence=0.88,
                rationale=f"Unpermuted letter frequencies closely match natural language (KL={id_kl:.3f} vs {kl_lang}, IoC={ioc:.4f}).",
                params={"min_key_len": 4, "max_key_len": 14},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="double_transposition",
                confidence=0.62,
                rationale="Unpermuted letter frequencies also consistent with double columnar transposition.",
                params={"min_key_len": 5, "max_key_len": 10},
            )
        )

    if ioc >= 0.054:
        hyps.append(
            FamilyHypothesis(
                family="mono",
                confidence=0.86 if id_kl >= 0.16 else 0.55,
                rationale=f"High single-alphabet IoC ({ioc:.4f}) with permuted frequencies (KL={id_kl:.3f}).",
                params={"allow_nulls": False},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="compound",
                confidence=0.52,
                rationale="High IoC can also arise from substitution + columnar transposition.",
                params={"min_key_len": 5, "max_key_len": 10},
            )
        )

    # Polyalphabetic detection via periodic IoC spike OR flattened single-alphabet IoC (<= 26 symbols)
    gap_reset_hint = gap_count >= 2
    if ioc < 0.058 and best_per_ioc >= 0.053 and (best_per_ioc / max(1e-6, med_per_ioc)) >= 1.18:
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.85,
                rationale=f"Flattened IoC ({ioc:.4f}) with strong periodic IoC spike at p={best_per} ({best_per_ioc:.4f}).",
                params={"poly_mode": "vigenere", "poly_reset_on_gap": False, "period": 0, "min_period": 2, "max_period": 20},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.64,
                rationale="Alternative Della Porta reciprocal mode for detected periodic spike.",
                params={"poly_mode": "porta", "poly_reset_on_gap": False, "period": 0, "min_period": 2, "max_period": 20},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.58,
                rationale="Alternative Beaufort mode for detected periodic spike.",
                params={"poly_mode": "beaufort", "poly_reset_on_gap": False, "period": 0, "min_period": 2, "max_period": 20},
            )
        )
    elif vocab <= 26 and ioc < 0.054:
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.72,
                rationale=f"Flattened <=26-symbol IoC ({ioc:.4f}); polyalphabetic prioritized over homophonic.",
                params={"poly_mode": "vigenere", "poly_reset_on_gap": gap_reset_hint, "period": 0, "min_period": 2, "max_period": 20},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.64,
                rationale="Alternative Della Porta mode for flattened <=26-symbol IoC (common in 18th-c. correspondence).",
                params={"poly_mode": "porta", "poly_reset_on_gap": gap_reset_hint, "period": 0, "min_period": 2, "max_period": 20},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.55,
                rationale="Alternative Beaufort mode for flattened <=26-symbol IoC.",
                params={"poly_mode": "beaufort", "poly_reset_on_gap": gap_reset_hint, "period": 0, "min_period": 2, "max_period": 20},
            )
        )

    # Playfair / Doppelkasten digraph detection
    if vocab <= 25 and active % 2 == 0 and ioc < 0.060:
        if even_dbl < 0.008 and even_dioc > odd_dioc * 1.15:
            hyps.append(
                FamilyHypothesis(
                    family="playfair",
                    confidence=0.84,
                    rationale=f"25-letter alphabet, near-zero even doubles ({even_dbl:.4f}), and elevated even digraph IoC ({even_dioc:.4f} vs odd {odd_dioc:.4f}).",
                    params={},
                )
            )
        if even_dioc >= odd_dioc * 1.05 or ioc < 0.052:
            hyps.append(
                FamilyHypothesis(
                    family="doppelkasten",
                    confidence=0.68 if even_dbl >= 0.005 else 0.60,
                    rationale=f"Flat 25-letter digraph stream (IoC={ioc:.4f}, even_dioc={even_dioc:.4f}) consistent with Double Playfair (Doppelkasten).",
                    params={},
                )
            )

    # Fallback coverage if nothing scored high
    if not hyps:
        hyps.append(
            FamilyHypothesis(
                family="homophonic",
                confidence=0.50,
                rationale="Generic fallback substitution/homophonic probe.",
                params={"allow_nulls": False},
            )
        )
        hyps.append(
            FamilyHypothesis(
                family="polyalpha",
                confidence=0.45,
                rationale="Generic fallback polyalphabetic probe.",
                params={"poly_mode": "vigenere"},
            )
        )

    hyps.sort(key=lambda h: h.confidence, reverse=True)
    return hyps, extra
