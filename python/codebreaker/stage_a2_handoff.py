#!/usr/bin/env python3
"""Stage A2 Orthogonal-Strategist Handoff Builder for Stalled Cipher Campaigns (stdlib-only).

Consumes ONLY:
  1. Raw ciphertext (or file) + statistical invariants (N, V, IoC, top frequencies, metadata header)
  2. Matching target entry from `falsified_ledger.json` (`prongs_falsified`, `pre_burn_synthetic_gates`,
     `observed_stats`, `verdict`)

Strictly strips `evidence_files`, log paths, solver source code, and prior worker narrative,
and explicitly bans repeating any refuted cipher paradigm. Does NOT launch solver campaigns.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Sequence


def est_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4)


def compute_ciphertext_invariants(raw_ciphertext: str) -> dict[str, Any]:
    """Compute basic model-agnostic ciphertext invariants from raw text."""
    stripped = raw_ciphertext.strip()
    # Detect token-delimited (space-separated symbols/numbers) vs character stream
    words = stripped.split()
    if len(words) >= 15 and sum(1 for w in words if len(w) <= 6) / len(words) >= 0.8:
        tokens = words
        mode = "whitespace_tokens"
    else:
        tokens = [ch for ch in re.sub(r"\s+", "", stripped)]
        mode = "char_stream"

    n = len(tokens)
    counts = Counter(tokens)
    v = len(counts)
    ioc = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1)) if n > 1 else 0.0
    top_10 = [{"symbol": sym, "count": cnt} for sym, cnt in counts.most_common(10)]
    return {
        "tokenization_mode": mode,
        "N": n,
        "V": v,
        "ioc": round(ioc, 5),
        "top_10_symbols": top_10,
    }


def _iter_ledger_entries(ledger_data: Any) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if isinstance(ledger_data, list):
        return [x for x in ledger_data if isinstance(x, dict)]
    if not isinstance(ledger_data, dict):
        return entries
    for key in ("track2_moonshots_falsified", "track1_triaged_and_falsified_targets", "targets", "entries"):
        val = ledger_data.get(key)
        if isinstance(val, list):
            entries.extend(x for x in val if isinstance(x, dict))
    return entries


def extract_falsified_ledger_entry(
    ledger_path: Path,
    *,
    target_id: str | None = None,
    catalogue_id: int | str | None = None,
) -> dict[str, Any]:
    """Load and sanitize a matching target from `falsified_ledger.json`.

    Explicitly strips `evidence_files`, log paths, and freeform prose narrative.
    """
    data = json.loads(ledger_path.read_text(encoding="utf-8"))
    entries = _iter_ledger_entries(data)
    wanted_cid = str(catalogue_id).strip() if catalogue_id is not None else None
    wanted_tid = target_id.strip().lower() if target_id else None

    matched: dict[str, Any] | None = None
    for row in entries:
        rid = str(row.get("id") or "").strip().lower()
        if wanted_tid and rid == wanted_tid:
            matched = row
            break
        if wanted_cid is not None:
            cid = row.get("catalogue_id")
            cids = row.get("catalogue_ids") or []
            if (cid is not None and str(cid) == wanted_cid) or any(str(c) == wanted_cid for c in cids):
                matched = row
                break

    if matched is None:
        raise KeyError(f"No matching target (id={target_id!r}, catalogue_id={catalogue_id!r}) in {ledger_path}")

    raw_prongs = matched.get("prongs_falsified") or matched.get("falsified_prongs") or []
    clean_prongs: list[str] = []
    for p in raw_prongs:
        txt = re.sub(r"\s+", " ", str(p)).strip()
        # Strip accidental file/log paths if embedded inside a prong string
        txt = re.sub(r"\b(?:data|results)/[\w./-]+\.(?:log|json|txt|cpp|py)\b", "[redacted-path]", txt)
        if txt:
            clean_prongs.append(txt[:280])

    synth = matched.get("pre_burn_synthetic_gates") or matched.get("pre_burn_synthetic_gate")
    return {
        "id": matched.get("id") or (f"cat_{wanted_cid}" if wanted_cid else "unknown"),
        "catalogue_id": matched.get("catalogue_id"),
        "catalogue_ids": matched.get("catalogue_ids"),
        "title": str(matched.get("title") or "").strip(),
        "verdict": str(matched.get("verdict") or "").strip(),
        "gate0_verdict": matched.get("gate0_verdict"),
        "asan_ok": matched.get("asan_ok"),
        "observed_stats": matched.get("observed_stats") or {},
        "pre_burn_synthetic_gates": synth,
        "prongs_falsified": clean_prongs,
    }


def should_escalate_cipher_a2(
    ledger_entry: dict[str, Any],
    enable_stage_a2: bool = False,
) -> tuple[bool, str]:
    """Opt-in gate deciding if a stalled cipher target is eligible for Stage A2 orthogonal escalation."""
    if not enable_stage_a2:
        return False, "stage_a2_disabled"

    verdict = str(ledger_entry.get("verdict") or "").strip().upper()
    if verdict in ("BLOCKED_PRIOR_ART", "BLOCKED_OFFLINE_PRINT", "BLOCKED_UNVERIFIED_NETWORK"):
        return False, f"gate0_{verdict.lower()}"
    if verdict in ("CONFIRMED_CRACK", "SOLVED"):
        return False, "already_solved"
    if "TIMEOUT" in verdict:
        return False, "killed_timeout_not_eligible"
    if "PREBURN" in verdict or "UNDERDETERMINED" in verdict:
        return False, "failed_preburn_synthetic_recoverability_gate"

    prongs = ledger_entry.get("prongs_falsified") or []
    if not isinstance(prongs, list) or len(prongs) < 1:
        return False, "missing_refuted_prongs"

    return True, "eligible"


def build_cipher_stage_a2_prompt(
    *,
    target_name: str,
    raw_ciphertext: str,
    ledger_entry: dict[str, Any],
    extra_invariants: dict[str, Any] | None = None,
    catalogue_id: int | str | None = None,
) -> dict[str, Any]:
    """Build a zero-narrative Stage A2 orthogonal-strategist prompt for a stalled cipher target."""
    if not raw_ciphertext.strip():
        raise ValueError("raw_ciphertext must be non-empty")
    prongs = ledger_entry.get("prongs_falsified") or []
    if not prongs:
        raise ValueError("ledger_entry must contain at least one falsified prong")

    invariants = compute_ciphertext_invariants(raw_ciphertext)
    if ledger_entry.get("observed_stats"):
        invariants["ledger_observed_stats"] = ledger_entry["observed_stats"]
    if extra_invariants:
        invariants.update(extra_invariants)

    cid = catalogue_id if catalogue_id is not None else ledger_entry.get("catalogue_id")
    label = f"{target_name} (#{cid})" if cid is not None else target_name
    refuted_bullets = "\n".join(f"- {p}" for p in prongs)

    # Cap raw ciphertext excerpt safely while keeping full short ciphers intact
    ct_display = raw_ciphertext.strip()
    if len(ct_display) > 2500:
        ct_display = ct_display[:2500].rstrip() + "\n... [truncated; full ciphertext remains in blind input]"

    prompt = (
        f"Orthogonal Cryptanalysis Strategist (Stage A2) — {label}\n\n"
        f"RAW CIPHERTEXT:\n{ct_display}\n\n"
        f"VERIFIED STATISTICAL INVARIANTS:\n{json.dumps(invariants, indent=2)}\n\n"
        f"VERIFIED REFUTED PARADIGMS FROM falsified_ledger.json (STRICTLY FORBIDDEN TO REPEAT):\n"
        f"{refuted_bullets}\n\n"
        "RULES (STRICT ORTHOGONAL ESCALATION — ZERO PRIOR SOLVER NARRATIVE):\n"
        "1. You are STRICTLY FORBIDDEN from repeating, parameter-tweaking, or re-scoring any cipher family "
        "or refuted prong listed above. Do NOT inspect prior solver logs or worker writeups.\n"
        "2. Propose a genuinely ORTHOGONAL cipher hypothesis consistent with the raw ciphertext and "
        "statistical invariants above (e.g., different cipher class, transcription/symbol-segmentation model, "
        "non-periodic/running/codebook/syllabary/fractionated/transposition-order inversion, or historical language).\n"
        "3. Define a concrete pre-burn synthetic-twin benchmark (>= 80% recovery on matched-N synthetic twin "
        "compiled with ASan/UBSan) and matched-null statistical test before any real-ciphertext burn.\n"
        "4. If no orthogonal cipher model survives structural invariant compatibility, return "
        "`KILLED_NO_MECHANISM` naming the exact invariant obstruction."
    )

    return {
        "schema_version": "codebreaker_stage_a2_v1",
        "target_name": target_name,
        "catalogue_id": cid,
        "invariants": invariants,
        "refuted_prongs_count": len(prongs),
        "prompt_chars": len(prompt),
        "est_prompt_tokens": est_tokens(prompt),
        "prompt": prompt,
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build clean-context Stage A2 orthogonal cryptanalysis handoff")
    ap.add_argument("--ledger", type=Path, required=True, help="Path to falsified_ledger.json")
    ap.add_argument("--id", dest="target_id", default=None, help="Target ID in falsified_ledger.json")
    ap.add_argument("--catalogue-id", default=None, help="Catalogue ID in falsified_ledger.json")
    ap.add_argument("--ciphertext-file", type=Path, default=None, help="File containing raw ciphertext")
    ap.add_argument("--ciphertext", default="", help="Inline raw ciphertext")
    ap.add_argument("--name", default="", help="Human-readable target name (defaults to ledger title)")
    ap.add_argument("--enable-stage-a2", action="store_true", help="Opt in to Stage A2 eligibility check")
    ap.add_argument("--out", type=Path, default=None, help="Optional output path")
    ap.add_argument("--json", dest="as_json", action="store_true")
    args = ap.parse_args(argv)

    entry = extract_falsified_ledger_entry(args.ledger, target_id=args.target_id, catalogue_id=args.catalogue_id)
    ok, reason = should_escalate_cipher_a2(entry, enable_stage_a2=args.enable_stage_a2)
    if not ok:
        print(f"[SKIPPED_STAGE_A2] {entry['id']}: {reason}", file=sys.stderr)
        return 2

    raw_ct = args.ciphertext_file.read_text(encoding="utf-8") if args.ciphertext_file else args.ciphertext
    packet = build_cipher_stage_a2_prompt(
        target_name=args.name or entry["title"] or str(entry["id"]),
        raw_ciphertext=raw_ct,
        ledger_entry=entry,
        catalogue_id=args.catalogue_id or entry.get("catalogue_id"),
    )
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps(packet, indent=2, ensure_ascii=False) if args.as_json else packet["prompt"] + "\n",
            encoding="utf-8",
        )
    print(json.dumps(packet, indent=2, ensure_ascii=False) if args.as_json else packet["prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
