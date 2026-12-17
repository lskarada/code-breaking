"""Single-core vs. multi-core throughput scaling benchmark for CodeBreaker C++20 engine."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "build" / "codebreaker"
MODEL = ROOT / "models" / "en_26.ngm"


def run_bench(threads: int, steps: int, length: int, vocab: int) -> dict:
    proc = subprocess.run(
        [
            str(BIN),
            "bench",
            "--model",
            str(MODEL),
            "--threads",
            str(threads),
            "--steps",
            str(steps),
            "--len",
            str(length),
            "--vocab",
            str(vocab),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def main() -> None:
    ncpu = os.cpu_count() or 4
    thread_counts = sorted({1, 2, 4, min(8, ncpu), ncpu})

    print(f"=== CodeBreaker C++20 Throughput Scaling (detected {ncpu} CPU cores) ===")
    for label, length, vocab, steps in [
        ("Homophonic-500 (L=500, V=50)", 500, 50, 250000),
        ("Large-Nomenclator-2000 (L=2000, V=90)", 2000, 90, 120000),
    ]:
        print(f"\n-- {label} --")
        base_rate = None
        for th in thread_counts:
            r = run_bench(th, steps, length, vocab)
            rate = r["m_evals_per_sec"]
            if base_rate is None:
                base_rate = rate
            speedup = rate / max(1e-9, base_rate)
            print(
                f"  threads={th:2d} | {rate:7.2f} M evals/s | "
                f"speedup={speedup:5.2f}x | total={r['total_evals']/1e6:6.2f}M in {r['elapsed_ms']:6.1f} ms"
            )


if __name__ == "__main__":
    main()
