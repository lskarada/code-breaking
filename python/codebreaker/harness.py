"""Autonomous outer-loop cryptanalysis harness orchestrating the C++20 engine."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from .profiler import FamilyHypothesis, route_hypotheses
from .runner import DEFAULT_MODELS_DIR, model_path_for, run_profile, run_solve
from .tokenizer import TokenizedCipher, tokenize_ciphertext
from .verifier import segment_language, verify_solution

SUPPORTED_LANGS = ("en", "fr", "it", "la", "de", "es")


def _build_job(
    tok: TokenizedCipher,
    family: str,
    model_path: Path,
    *,
    steps: int = 120000,
    islands: int = 12,
    replicas: int = 4,
    threads: int = 0,
    seed: int = 42,
    pinned_map: Optional[Dict[str, int]] = None,
    ocr_alts: Optional[Dict[str, List[Dict[str, Any]]]] = None,
    extra_params: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    job: Dict[str, Any] = {
        "tokens": tok.tokens,
        "vocab_size": tok.vocab_size,
        "vocab_labels": tok.vocab_labels,
        "family": family,
        "model_path": str(model_path),
        "steps": steps,
        "islands": islands,
        "replicas": replicas,
        "threads": threads,
        "seed": seed,
        "top_k": 5,
        "trace_points": 40,
        "polish": True,
    }
    if pinned_map:
        job["pinned_map"] = pinned_map
    if ocr_alts:
        job["ocr_alts"] = ocr_alts
    if extra_params:
        job.update(extra_params)
    return job


def detect_residual_anomalies(residuals: List[float], threshold: float = -2.2) -> List[Dict[str, Any]]:
    """Flag localized negative log-prob spikes (likely unmapped nomenclators, nulls, or OCR typos)."""
    spikes = []
    for i, r in enumerate(residuals):
        if r <= threshold:
            spikes.append({"pos": i, "residual": round(float(r), 3)})
    return spikes


def auto_crack(
    raw_ciphertext: str,
    *,
    family: str = "auto",
    lang: str = "auto",
    tokenize_mode: str = "auto",
    chunk_width: int = 2,
    pinned_labels: Optional[Dict[str, str]] = None,
    ocr_alts: Optional[Dict[str, List[Dict[str, Any]]]] = None,
    allow_nulls: Optional[bool] = None,
    max_null_fraction: float = 0.16,
    screen_steps: int = 40000,
    deep_steps: int = 180000,
    islands: int = 12,
    replicas: int = 4,
    threads: int = 0,
    n_nulls: int = 20,
    verify: bool = True,
    seed: int = 42,
    models_dir: Optional[Path] = None,
    binary: Optional[Path] = None,
    extra_params: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run full Profile -> Route -> Screen -> Iterative Refine -> Null-Verify autonomous loop."""
    mdir = Path(models_dir) if models_dir else DEFAULT_MODELS_DIR
    alpha_25_hint = family in ("playfair", "doppelkasten")
    tok = tokenize_ciphertext(raw_ciphertext, mode=tokenize_mode, chunk_width=chunk_width, alpha_25=alpha_25_hint)

    if not tok.tokens or all(t < 0 for t in tok.tokens):
        return {
            "status": "empty",
            "verdict": "NO_SIGNAL",
            "plaintext": "",
            "profile": {},
            "attempts": [],
        }

    # Stage 1: Profile
    prof_job = {"tokens": tok.tokens, "vocab_size": tok.vocab_size, "vocab_labels": tok.vocab_labels}
    prof = run_profile(prof_job, binary=binary)
    hyps, prof_extra = route_hypotheses(tok, prof)

    # Build candidate (family, params) list
    candidates: List[FamilyHypothesis] = []
    if family != "auto":
        params = dict(extra_params or {})
        if allow_nulls is not None:
            params["allow_nulls"] = allow_nulls
            params["max_null_fraction"] = max_null_fraction
        candidates.append(FamilyHypothesis(family=family, confidence=1.0, rationale="User-specified family.", params=params))
    else:
        candidates = hyps[:3]
        for h in candidates:
            if allow_nulls is not None and h.family in ("mono", "homophonic", "syllabary"):
                h.params["allow_nulls"] = allow_nulls
                h.params["max_null_fraction"] = max_null_fraction
            if extra_params:
                h.params.update(extra_params)

    langs_to_try: Sequence[str] = SUPPORTED_LANGS if lang == "auto" else (lang,)

    # Convert label-based pins (e.g. {"042": "E", "099": "NULL"}) to symbol_id -> pt_idx
    def resolve_pins(alpha_size: int) -> Dict[str, int]:
        if not pinned_labels:
            return {}
        out: Dict[str, int] = {}
        for lbl, ch in pinned_labels.items():
            sid = tok.label_to_id.get(lbl)
            if sid is None:
                continue
            if ch.upper() == "NULL":
                out[str(sid)] = -2
            else:
                up = ch.upper()[0]
                if alpha_size == 25:
                    if up == "J":
                        up = "I"
                    idx = ord(up) - ord("A")
                    if idx > 9:
                        idx -= 1
                    out[str(sid)] = idx
                else:
                    out[str(sid)] = ord(up) - ord("A")
        return out

    # Stage 2: Fast Multi-Family / Multi-Language Screen
    attempts: List[Dict[str, Any]] = []
    best_attempt: Optional[Dict[str, Any]] = None
    best_norm_score = -1e18

    for h_idx, hyp in enumerate(candidates):
        alpha_req = 25 if hyp.family in ("playfair", "doppelkasten") else 26
        # Re-tokenize for 25-letter alphabet if needed
        tok_use = tok
        if alpha_req == 25 and not alpha_25_hint and tok.format_detected == "chars":
            tok_use = tokenize_ciphertext(raw_ciphertext, mode="chars", alpha_25=True)

        for lg in langs_to_try:
            try:
                mpath = model_path_for(lg, alpha=alpha_req, models_dir=mdir)
            except FileNotFoundError:
                continue

            # If only 1 candidate & 1 language, skip short screen and run deep directly
            is_single = (len(candidates) == 1 and len(langs_to_try) == 1)
            use_steps = deep_steps if is_single else screen_steps
            use_islands = islands if is_single else max(4, min(8, islands))

            job = _build_job(
                tok_use,
                hyp.family,
                mpath,
                steps=use_steps,
                islands=use_islands,
                replicas=replicas,
                threads=threads,
                seed=seed + h_idx * 101,
                pinned_map=resolve_pins(alpha_req),
                ocr_alts=ocr_alts,
                extra_params=hyp.params,
            )
            res = run_solve(job, binary=binary)
            # Normalize relative to language's expected char log-prob so EN/FR/DE/IT/LA/ES compare fairly!
            norm_gap = float(res["best_score_per_char"]) - float(res["expected_char_lp"])
            rec = {
                "stage": "deep" if is_single else "screen",
                "family": hyp.family,
                "lang": lg,
                "rationale": hyp.rationale,
                "params": dict(hyp.params),
                "score_per_char": round(float(res["best_score_per_char"]), 4),
                "expected_char_lp": round(float(res["expected_char_lp"]), 4),
                "norm_gap": round(norm_gap, 4),
                "evals_per_sec": round(float(res["evals_per_sec"]), 1),
                "elapsed_ms": round(float(res["elapsed_ms"]), 1),
                "job": job,
                "result": res,
            }
            attempts.append(rec)
            if norm_gap > best_norm_score:
                best_norm_score = norm_gap
                best_attempt = rec

    assert best_attempt is not None

    # Stage 3: Deep Exploitation & Outer-Loop Refinement on the Winning Hypothesis
    if best_attempt["stage"] == "screen":
        deep_job = dict(best_attempt["job"])
        deep_job["steps"] = deep_steps
        deep_job["islands"] = islands
        deep_job["seed"] = seed + 777
        deep_res = run_solve(deep_job, binary=binary)
        deep_gap = float(deep_res["best_score_per_char"]) - float(deep_res["expected_char_lp"])
        deep_rec = {
            "stage": "deep",
            "family": best_attempt["family"],
            "lang": best_attempt["lang"],
            "rationale": "Deep refinement of top screened hypothesis.",
            "params": dict(best_attempt["params"]),
            "score_per_char": round(float(deep_res["best_score_per_char"]), 4),
            "expected_char_lp": round(float(deep_res["expected_char_lp"]), 4),
            "norm_gap": round(deep_gap, 4),
            "evals_per_sec": round(float(deep_res["evals_per_sec"]), 1),
            "elapsed_ms": round(float(deep_res["elapsed_ms"]), 1),
            "job": deep_job,
            "result": deep_res,
        }
        attempts.append(deep_rec)
        if deep_res["best_score"] >= best_attempt["result"]["best_score"]:
            best_attempt = deep_rec

    # Outer-loop refinement: if homophonic has severe anomaly spikes and nulls weren't enabled, probe allow_nulls=True
    best_res = best_attempt["result"]
    best_job = best_attempt["job"]
    anomalies = detect_residual_anomalies(best_res.get("position_residuals", []))

    if (
        best_attempt["family"] == "homophonic"
        and allow_nulls is None
        and not best_job.get("allow_nulls", False)
        and len(anomalies) >= max(8, int(0.04 * len(tok.tokens)))
    ):
        null_job = dict(best_job)
        null_job["allow_nulls"] = True
        null_job["max_null_fraction"] = max_null_fraction
        null_job["seed"] = seed + 1337
        null_res = run_solve(null_job, binary=binary)
        if float(null_res["best_score"]) > float(best_res["best_score"]) + 2.0:
            null_gap = float(null_res["best_score_per_char"]) - float(null_res["expected_char_lp"])
            null_rec = {
                "stage": "refine_nulls",
                "family": "homophonic",
                "lang": best_attempt["lang"],
                "rationale": f"Detected {len(anomalies)} residual spikes; auto-enabled NULL/nomenclator absorption.",
                "params": {"allow_nulls": True, "max_null_fraction": max_null_fraction},
                "score_per_char": round(float(null_res["best_score_per_char"]), 4),
                "expected_char_lp": round(float(null_res["expected_char_lp"]), 4),
                "norm_gap": round(null_gap, 4),
                "evals_per_sec": round(float(null_res["evals_per_sec"]), 1),
                "elapsed_ms": round(float(null_res["elapsed_ms"]), 1),
                "job": null_job,
                "result": null_res,
            }
            attempts.append(null_rec)
            best_attempt = null_rec
            best_res = null_res
            best_job = null_job
            anomalies = detect_residual_anomalies(best_res.get("position_residuals", []))

    # Outer-loop stability anchor polish for homophonic when partial consensus exists
    if best_attempt["family"] == "homophonic" and not pinned_labels:
        stab = best_res.get("symbol_stability", [])
        anchors: Dict[str, int] = {}
        for item in stab:
            if item["agreement"] >= 0.90 and item["count"] >= 6:
                c = item["consensus_char"]
                if c == "NULL":
                    anchors[str(item["sym_id"])] = -2
                elif len(c) == 1 and "A" <= c <= "Z":
                    anchors[str(item["sym_id"])] = ord(c) - ord("A")
        # Only launch anchor refinement if between 15% and 80% of symbols are locked (leaving uncertain tail to solve!)
        if 3 <= len(anchors) <= int(0.85 * max(1, len(stab))):
            anc_job = dict(best_job)
            anc_job["pinned_map"] = anchors
            anc_job["steps"] = max(60000, deep_steps // 2)
            anc_job["t_max"] = 4.0
            anc_job["seed"] = seed + 2027
            anc_res = run_solve(anc_job, binary=binary)
            if float(anc_res["best_score"]) > float(best_res["best_score"]) + 0.5:
                anc_gap = float(anc_res["best_score_per_char"]) - float(anc_res["expected_char_lp"])
                anc_rec = {
                    "stage": "refine_anchors",
                    "family": "homophonic",
                    "lang": best_attempt["lang"],
                    "rationale": f"Locked {len(anchors)} high-consensus symbols (>=90% island agreement) to resolve low-frequency tail.",
                    "params": {"n_anchors": len(anchors)},
                    "score_per_char": round(float(anc_res["best_score_per_char"]), 4),
                    "expected_char_lp": round(float(anc_res["expected_char_lp"]), 4),
                    "norm_gap": round(anc_gap, 4),
                    "evals_per_sec": round(float(anc_res["evals_per_sec"]), 1),
                    "elapsed_ms": round(float(anc_res["elapsed_ms"]), 1),
                    "job": anc_job,
                    "result": anc_res,
                }
                attempts.append(anc_rec)
                best_attempt = anc_rec
                best_res = anc_res
                best_job = anc_job
                anomalies = detect_residual_anomalies(best_res.get("position_residuals", []))

    # Stage 4: Anti-Hallucination Monte Carlo Shuffle-Null Verification
    verification: Dict[str, Any] = {"verdict": "UNVERIFIED", "reason": "Verification disabled."}
    if verify:
        verification = verify_solution(
            best_job,
            best_res,
            n_nulls=n_nulls,
            verify_steps=min(int(best_job["steps"]), 45000),
            verify_islands=min(int(best_job["islands"]), 8),
            binary=binary,
            seed=seed + 5000,
        )

    # Clean summary without huge internal job arrays in attempt log
    attempt_summaries = [
        {k: v for k, v in a.items() if k not in ("job", "result")}
        for a in attempts
    ]

    segmented = None
    if best_attempt["lang"][:2].lower() in SUPPORTED_LANGS:
        segmented, _ = segment_language(best_res["plaintext"], best_attempt["lang"])

    return {
        "status": "ok",
        "verdict": verification["verdict"],
        "family": best_attempt["family"],
        "lang": best_attempt["lang"],
        "plaintext": best_res["plaintext"],
        "segmented_plaintext": segmented,
        "best_score": best_res["best_score"],
        "best_score_per_char": best_res["best_score_per_char"],
        "expected_char_lp": best_res["expected_char_lp"],
        "null_fraction": best_res.get("null_fraction", 0.0),
        "ocr_repairs": best_res.get("ocr_repairs", []),
        "key_info": best_res.get("key_info", {}),
        "symbol_stability": best_res.get("symbol_stability", []),
        "residual_anomalies": anomalies[:50],
        "top_k": best_res.get("top_k", []),
        "trace": best_res.get("trace", []),
        "performance": {
            "total_evals": best_res["total_evals"],
            "elapsed_ms": best_res["elapsed_ms"],
            "evals_per_sec": best_res["evals_per_sec"],
            "threads_used": best_res["threads_used"],
            "islands_used": best_res["islands_used"],
        },
        "profile": {**prof, **prof_extra},
        "verification": verification,
        "attempts": attempt_summaries,
    }


def export_html_report(report: Dict[str, Any], out_path: Path) -> None:
    """Export a clean, zero-dependency interactive HTML convergence & residual visualizer."""
    pt = html.escape(str(report.get("plaintext", "")))
    seg = html.escape(str(report.get("segmented_plaintext") or report.get("plaintext", "")))
    verdict = html.escape(str(report.get("verdict", "UNKNOWN")))
    fam = html.escape(str(report.get("family", "")))
    lang = html.escape(str(report.get("lang", "")))
    ver = report.get("verification", {})
    perf = report.get("performance", {})
    trace_json = json.dumps(report.get("trace", []))
    stab_json = json.dumps(report.get("symbol_stability", [])[:60])

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>CodeBreaker Report — {fam} ({verdict})</title>
<style>
  body {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: #0d1117; color: #e6edf3; max-width: 1000px; margin: 2rem auto; padding: 0 1.2rem; line-height: 1.5; }}
  h1, h2 {{ color: #58a6ff; }}
  .badge {{ display: inline-block; padding: 0.25rem 0.7rem; border-radius: 999px; font-weight: bold; font-size: 0.9rem; }}
  .CONFIRMED_CRACK {{ background: #238636; color: #fff; }}
  .PARTIAL_SIGNAL {{ background: #9e6a03; color: #fff; }}
  .NO_SIGNAL {{ background: #da3633; color: #fff; }}
  .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1rem 1.2rem; margin: 1rem 0; }}
  .pt {{ white-space: pre-wrap; word-break: break-word; font-size: 1.02rem; color: #aff5b4; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 0.8rem; }}
  .stat {{ background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 0.6rem 0.8rem; }}
  .stat b {{ display: block; font-size: 1.2rem; color: #79c0ff; }}
  canvas {{ width: 100%; height: 220px; background: #0d1117; border: 1px solid #30363d; border-radius: 6px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th, td {{ border-bottom: 1px solid #30363d; padding: 0.35rem 0.5rem; text-align: left; }}
</style>
</head>
<body>
<h1>CodeBreaker Cryptanalysis Report <span class="badge {verdict}">{verdict}</span></h1>
<div class="grid">
  <div class="stat">Family / Lang<b>{fam} / {lang}</b></div>
  <div class="stat">Score / Char<b>{report.get("best_score_per_char", 0):.4f}</b></div>
  <div class="stat">Shuffle-Null Z<b>{ver.get("z_score", 0):.2f}</b></div>
  <div class="stat">Throughput<b>{perf.get("evals_per_sec", 0)/1e6:.2f} M evals/s</b></div>
</div>
<div class="card">
  <h2>Decoded Plaintext</h2>
  <div class="pt">{seg}</div>
  <details style="margin-top:0.8rem;"><summary>Raw unsegmented stream</summary><div class="pt" style="color:#8b949e;margin-top:0.4rem;">{pt}</div></details>
</div>
<div class="card">
  <h2>Convergence Trace (Island 0)</h2>
  <canvas id="chart" width="940" height="220"></canvas>
</div>
<div class="card">
  <h2>Per-Symbol Consensus Stability (Top Symbols)</h2>
  <table id="stab"><thead><tr><th>Symbol</th><th>Count</th><th>Consensus</th><th>Island Agreement</th></tr></thead><tbody></tbody></table>
</div>
<script>
const trace = {trace_json};
const c = document.getElementById('chart');
const ctx = c.getContext('2d');
if (trace.length > 1) {{
  const ys = trace.map(t => t.score_per_char);
  const minY = Math.min(...ys), maxY = Math.max(...ys);
  const pad = 28, W = c.width - pad*2, H = c.height - pad*2;
  ctx.strokeStyle = '#58a6ff'; ctx.lineWidth = 2.5; ctx.beginPath();
  trace.forEach((t, i) => {{
    const x = pad + (i / (trace.length - 1)) * W;
    const y = pad + H - ((t.score_per_char - minY) / Math.max(1e-6, maxY - minY)) * H;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }});
  ctx.stroke();
  ctx.fillStyle = '#8b949e'; ctx.font = '12px monospace';
  ctx.fillText(maxY.toFixed(3) + ' nats/ch', 8, 18);
  ctx.fillText(minY.toFixed(3) + ' nats/ch', 8, c.height - 8);
}}
const stab = {stab_json};
const tbody = document.querySelector('#stab tbody');
stab.sort((a,b) => b.count - a.count).slice(0, 30).forEach(s => {{
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${{s.label}}</td><td>${{s.count}}</td><td><b>${{s.consensus_char}}</b></td><td>${{(s.agreement*100).toFixed(0)}}%</td>`;
  tbody.appendChild(tr);
}});
</script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
