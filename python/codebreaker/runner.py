"""Subprocess bridge invoking the compiled C++20 codebreaker engine."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BINARY = REPO_ROOT / "build" / "codebreaker"
DEFAULT_MODELS_DIR = REPO_ROOT / "models"


def find_binary(binary: Optional[Path] = None) -> Path:
    cand = Path(binary) if binary else DEFAULT_BINARY
    if not cand.exists():
        raise FileNotFoundError(
            f"Compiled C++ engine not found at {cand}. Run `make release` first."
        )
    return cand


def model_path_for(lang: str, alpha: int = 26, models_dir: Optional[Path] = None) -> Path:
    mdir = Path(models_dir) if models_dir else DEFAULT_MODELS_DIR
    p = mdir / f"{lang}_{alpha}.ngm"
    if p.exists():
        return p
    # Fallback to 26-letter model if 25-letter not built for this language
    p26 = mdir / f"{lang}_26.ngm"
    if p26.exists():
        return p26
    raise FileNotFoundError(f"No compiled .ngm model found for lang={lang}, alpha={alpha} in {mdir}")


def run_profile(job_dict: Dict[str, Any], binary: Optional[Path] = None) -> Dict[str, Any]:
    exe = find_binary(binary)
    with tempfile.TemporaryDirectory(prefix="cf_prof_") as td:
        jpath = Path(td) / "job.json"
        opath = Path(td) / "profile.json"
        jpath.write_text(json.dumps(job_dict), encoding="utf-8")
        proc = subprocess.run(
            [str(exe), "profile", "--job", str(jpath), "--out", str(opath)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"codebreaker profile failed ({proc.returncode}): {proc.stderr.strip()}")
        return json.loads(opath.read_text(encoding="utf-8"))


def run_solve(
    job_dict: Dict[str, Any],
    binary: Optional[Path] = None,
    timeout_sec: Optional[float] = None,
) -> Dict[str, Any]:
    exe = find_binary(binary)
    with tempfile.TemporaryDirectory(prefix="cf_solve_") as td:
        jpath = Path(td) / "job.json"
        opath = Path(td) / "result.json"
        jpath.write_text(json.dumps(job_dict), encoding="utf-8")
        proc = subprocess.run(
            [str(exe), "solve", "--job", str(jpath), "--out", str(opath)],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"codebreaker solve failed ({proc.returncode}): {proc.stderr.strip()}")
        return json.loads(opath.read_text(encoding="utf-8"))
