#!/usr/bin/env python3
"""Crash-proof chunked runner and checkpointer for CodeBreaker-LP sweeps."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from typing import Any, Dict, List

STATE_PATH = "results/liber_primus/state.json"
LOG_PATH = "results/liber_primus/experiment_log.md"
SWEEP_DIR = "results/liber_primus/sweeps"
os.makedirs(SWEEP_DIR, exist_ok=True)

RANKED_SECTIONS = [
    "LP2_S09_SPIRAL_BR",
    "LP2_S03_BRANCHES",
    "LP2_S05_MOBIUS",
    "LP2_S02_SPIRALS",
    "LP2_S08_CUNEIFORM",
    "LP2_S04_MOBIUS_SQ",
    "LP2_S07_WING_TREE",
    "LP2_S11_DEAD_TREE",
    "LP2_S06_MAYFLY",
    "LP2_S01_CROSSES",
    "LP2_S10_RSA_RUNES",
]


def load_state() -> Dict[str, Any]:
    with open(STATE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(st: Dict[str, Any]) -> None:
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2)
    os.replace(tmp, STATE_PATH)


def append_log(line: str) -> None:
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run_one_sweep(
    stream_cmd: str,
    target: str,
    model_tag: str = "cicada",
    extra_args: List[str] | None = None,
    threads: int = 16,
    timeout_sec: int = 900,
) -> Dict[str, Any]:
    model_path = f"data/liber_primus/models/lp29_{model_tag}.ngm"
    dict_path = f"data/liber_primus/models/lp29_dict_{model_tag}.bin"
    out_file = os.path.join(SWEEP_DIR, f"{stream_cmd}_{model_tag}_{target}.json")

    cmd = [
        "./build/codebreaker_lp",
        stream_cmd,
        "--model", model_path,
        "--dict", dict_path,
        "--target", target,
        "--threads", str(threads),
        "--out", out_file,
    ]
    if extra_args:
        cmd.extend(extra_args)

    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec)
    dt = time.time() - t0
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSTDERR: {proc.stderr}")

    with open(out_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["model_tag"] = model_tag
    data["wall_sec"] = round(dt, 2)
    data["completed_at"] = datetime.now().isoformat(timespec="seconds")
    data["extra_args"] = extra_args or []

    # Check escalation criterion (potential breakthrough or strong anomaly!)
    best = data["best"]
    flagged = (
        best["word_hit_rate"] >= 0.40
        or best["avg_4gram"] >= -2.55
        or (data["n_nulls"] >= 5 and data["z_score"] >= 3.0)
    )
    data["flagged_for_phase3"] = flagged

    # Immediately checkpoint to state.json and experiment_log.md!
    st = load_state()
    st["phase"] = f"phase2_{stream_cmd}"
    rec = {
        "key": f"{stream_cmd}:{model_tag}:{target}",
        "stream": data["stream"],
        "model_tag": model_tag,
        "target_id": target,
        "evals": data["evals"],
        "elapsed_sec": data["elapsed_sec"],
        "best_combined": best["combined"],
        "best_4gram": best["avg_4gram"],
        "best_word_hit": best["word_hit_rate"],
        "best_family": best["family"],
        "best_params": best["params"],
        "best_preview": best["preview"][:110],
        "n_nulls": data["n_nulls"],
        "null_mean": data["null_mean"],
        "null_std": data["null_std"],
        "null_max": data["null_max"],
        "z_score": data["z_score"],
        "p_val": data["p_val"],
        "flagged_for_phase3": flagged,
        "out_file": out_file,
        "completed_at": data["completed_at"],
    }
    # Replace existing entry with same key if re-run, else append
    st["sweeps_completed"] = [x for x in st["sweeps_completed"] if x["key"] != rec["key"]]
    st["sweeps_completed"].append(rec)
    save_state(st)

    flag_str = " **[FLAGGED FOR PHASE 3!]**" if flagged else ""
    null_str = f" | nulls={data['n_nulls']} mean={data['null_mean']:.3f} Z={data['z_score']:+.2f} p={data['p_val']:.4f}" if data["n_nulls"] > 0 else ""
    append_log(
        f"- `{rec['key']}`: evals=`{rec['evals']:,}`, t=`{rec['elapsed_sec']:.1f}s`, "
        f"best=`{best['combined']:.4f}` (4g=`{best['avg_4gram']:.3f}`, wh=`{best['word_hit_rate']:.2f}`, "
        f"`{best['family']}`: `{best['params']}`){null_str}{flag_str}\n  - Preview: `{best['preview'][:100]}`"
    )
    print(
        f"[{rec['key']}] evals={rec['evals']:,} t={rec['elapsed_sec']:.1f}s "
        f"comb={best['combined']:.4f} 4g={best['avg_4gram']:.3f} wh={best['word_hit_rate']:.2f} "
        f"Z={data['z_score']:+.2f} ({best['family']} {best['params']}){flag_str}",
        flush=True,
    )
    return data


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stream", choices=["stream1", "stream2", "stream3", "stream4"])
    ap.add_argument("--targets", default=",".join(RANKED_SECTIONS))
    ap.add_argument("--model", default="cicada", choices=["cicada", "nodigraph"])
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--nulls", type=int, default=5)
    ap.add_argument("--max-len", type=int, default=320)
    ap.add_argument("--steps", type=int, default=1600)
    ap.add_argument("--periods", default="2-36,39,43,53,56,60")
    ap.add_argument("--no-char-scan", action="store_true")
    ap.add_argument("--no-dp-scan", action="store_true")
    ap.add_argument("--header", default="")
    args = ap.parse_args()

    if args.header:
        append_log(f"\n### {args.header}")

    extra = ["--nulls", str(args.nulls), "--max-len", str(args.max_len)]
    if args.stream == "stream3":
        extra += ["--steps", str(args.steps), "--periods", args.periods]
    if args.no_char_scan:
        extra.append("--no-char-scan")
    if args.no_dp_scan:
        extra.append("--no-dp-scan")

    targets = [t.strip() for t in args.targets.split(",") if t.strip()]
    for t in targets:
        run_one_sweep(args.stream, t, model_tag=args.model, extra_args=extra, threads=args.threads)


if __name__ == "__main__":
    main()
