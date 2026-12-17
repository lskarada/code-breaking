"""Unified CLI entrypoint for CodeBreaker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict

from codebreaker.harness import auto_crack, export_html_report
from codebreaker.ngram_builder import build_defaults, build_from_file
from codebreaker.profiler import route_hypotheses
from codebreaker.runner import DEFAULT_MODELS_DIR, run_profile
from codebreaker.tokenizer import tokenize_ciphertext


def _parse_pins(pin_args: list[str]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for item in pin_args:
        if "=" not in item:
            raise ValueError(f"Invalid --pin '{item}'; expected SYMBOL=LETTER or SYMBOL=NULL")
        k, v = item.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def main() -> None:
    parser = argparse.ArgumentParser(prog="codebreaker", description="High-throughput historical cryptanalysis harness.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prof = sub.add_parser("profile", help="Profile a ciphertext and rank candidate cipher families.")
    p_prof.add_argument("--input", type=Path, required=True, help="Path to ciphertext file")
    p_prof.add_argument("--mode", default="auto", choices=["auto", "chars", "whitespace", "fixed_digits"])
    p_prof.add_argument("--chunk-width", type=int, default=2)

    p_auto = sub.add_parser("crack", help="Run full autonomous profile -> solve -> refine -> null-verify loop.")
    p_auto.add_argument("--input", type=Path, required=True, help="Path to ciphertext file")
    p_auto.add_argument("--family", default="auto", choices=["auto", "mono", "homophonic", "polyalpha", "transposition", "double_transposition", "playfair", "doppelkasten", "compound"])
    p_auto.add_argument("--lang", default="auto", help="Language code (en/fr/it/la/de/es) or 'auto'")
    p_auto.add_argument("--mode", default="auto", choices=["auto", "chars", "whitespace", "fixed_digits"])
    p_auto.add_argument("--chunk-width", type=int, default=2)
    p_auto.add_argument("--allow-nulls", action="store_true", default=None)
    p_auto.add_argument("--no-nulls", dest="allow_nulls", action="store_false")
    p_auto.add_argument("--max-null-fraction", type=float, default=0.16)
    p_auto.add_argument("--pin", action="append", default=[], help="Lock symbol mapping e.g. --pin 042=E --pin 099=NULL")
    p_auto.add_argument("--steps", type=int, default=180000)
    p_auto.add_argument("--islands", type=int, default=12)
    p_auto.add_argument("--replicas", type=int, default=4)
    p_auto.add_argument("--threads", type=int, default=0)
    p_auto.add_argument("--nulls", type=int, default=8, help="Monte Carlo shuffle-null surrogates")
    p_auto.add_argument("--no-verify", action="store_true")
    p_auto.add_argument("--seed", type=int, default=42)
    p_auto.add_argument("--out-json", type=Path)
    p_auto.add_argument("--out-html", type=Path)

    p_mod = sub.add_parser("build-model", help="Compile a UTF-8 historical corpus into a binary .ngm model.")
    p_mod.add_argument("--corpus", type=Path, required=True)
    p_mod.add_argument("--lang", required=True)
    p_mod.add_argument("--alpha", type=int, default=26, choices=[25, 26, 27])
    p_mod.add_argument("--fold-ij", action="store_true")
    p_mod.add_argument("--fold-uv", action="store_true")
    p_mod.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()

    if args.cmd == "profile":
        raw = args.input.read_text(encoding="utf-8")
        tok = tokenize_ciphertext(raw, mode=args.mode, chunk_width=args.chunk_width)
        prof = run_profile({"tokens": tok.tokens, "vocab_size": tok.vocab_size, "vocab_labels": tok.vocab_labels})
        hyps, extra = route_hypotheses(tok, prof)
        out = {
            "format_detected": tok.format_detected,
            "profile": {**prof, **extra},
            "hypotheses": [
                {"family": h.family, "confidence": h.confidence, "rationale": h.rationale, "params": h.params}
                for h in hyps
            ],
        }
        print(json.dumps(out, indent=2))
    elif args.cmd == "crack":
        raw = args.input.read_text(encoding="utf-8")
        pins = _parse_pins(args.pin) if args.pin else None
        report = auto_crack(
            raw,
            family=args.family,
            lang=args.lang,
            tokenize_mode=args.mode,
            chunk_width=args.chunk_width,
            pinned_labels=pins,
            allow_nulls=args.allow_nulls,
            max_null_fraction=args.max_null_fraction,
            deep_steps=args.steps,
            islands=args.islands,
            replicas=args.replicas,
            threads=args.threads,
            n_nulls=args.nulls,
            verify=not args.no_verify,
            seed=args.seed,
            models_dir=DEFAULT_MODELS_DIR,
        )
        if args.out_json:
            args.out_json.parent.mkdir(parents=True, exist_ok=True)
            args.out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if args.out_html:
            export_html_report(report, args.out_html)

        print(f"VERDICT: {report['verdict']} | family={report.get('family')} lang={report.get('lang')}")
        ver = report.get("verification", {})
        print(f"SCORE/CH: {report.get('best_score_per_char', 0):.4f} (expected {report.get('expected_char_lp', 0):.4f}) | Z={ver.get('z_score', 'N/A')}")
        perf = report.get("performance", {})
        print(f"SPEED: {perf.get('evals_per_sec', 0)/1e6:.2f} M evals/s ({perf.get('elapsed_ms', 0):.0f} ms on {perf.get('threads_used', 0)} threads)")
        print("PLAINTEXT:", (report.get("segmented_plaintext") or report.get("plaintext", ""))[:300])
    elif args.cmd == "build-model":
        meta = build_from_file(
            args.corpus,
            args.out,
            lang=args.lang,
            alpha_size=args.alpha,
            fold_ij=args.fold_ij,
            fold_uv=args.fold_uv,
        )
        print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
