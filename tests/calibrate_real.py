"""Blind real-world calibration benchmark on 6 real solved historical ciphers (1573-1836)
from dbourdeau/cyphersolver (keys and decryptions NEVER loaded during solving).
"""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from codebreaker.harness import auto_crack
from codebreaker.runner import DEFAULT_MODELS_DIR


def parse_bazin1573(path: Path, max_tokens: int = 1200) -> str:
    """Extract G## tokens from bazin1573, turning <...> and ? into gap sentinels."""
    out = []
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        for tok in ln.split():
            if tok.startswith("<") or tok == "?":
                if out and out[-1] != "|":
                    out.append("|")
            else:
                out.append(tok)
            if len(out) >= max_tokens:
                return " ".join(out)
    return " ".join(out)


def parse_burr1808(paths: list[Path]) -> str:
    """Extract 1..26 numeric stream -> A..Z letters (Aaron Burr 1808)."""
    chars = []
    for p in paths:
        for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            parts = ln.split()[1:]  # skip img1.B.01 line label
            for tok in parts:
                if tok.isdigit():
                    v = int(tok)
                    if 1 <= v <= 26:
                        chars.append(chr(ord("A") + v - 1))
        chars.append("|")
    return "".join(chars)


def parse_geleen1633(path: Path) -> str:
    """Extract two-digit cipher numbers from Geleen 1633, marking [clear text] & ?? as gaps."""
    out = []
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or "|" not in ln:
            continue
        body = ln.split("|", 1)[1]
        # Replace bracketed clear German spans with gap sentinel
        body = re.sub(r"\[[^\]]*\]", " | ", body)
        for tok in body.split():
            if tok == "|" or "?" in tok or "…" in tok:
                if out and out[-1] != "|":
                    out.append("|")
            elif re.fullmatch(r"\d{2}", tok):
                out.append(tok)
    return " ".join(out)


def parse_portales1836(path: Path) -> str:
    """Extract {...} Spanish cipher spans from Portales 1836 separated by gap sentinels."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    spans = re.findall(r"\{([^}]+)\}", text)
    out = []
    for sp in spans:
        cleaned = []
        for ch in sp:
            if ch.isalpha() and ch.isascii():
                cleaned.append(ch.upper())
            elif ch == "?":
                cleaned.append("|")
        if cleaned:
            out.append("".join(cleaned))
    return "|".join(out)


def parse_morier1808(path: Path) -> str:
    """Extract comma/period-delimited homophonic numbers from Morier 1808."""
    out = []
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or ln.startswith("@"):
            continue
        # Remove bracketed deletions
        ln = re.sub(r"\[[^\]]*\]", " | ", ln)
        # Split on whitespace, commas, periods
        for tok in re.split(r"[\s,\.]+", ln):
            if not tok:
                continue
            if tok == "|" or "?" in tok:
                # Strip trailing ? if numeric, else treat as gap
                m = re.fullmatch(r"(\d+)\?", tok)
                if m:
                    out.append(m.group(1))
                elif out and out[-1] != "|":
                    out.append("|")
            elif tok.isdigit():
                out.append(tok)
    return " ".join(out)


def parse_delcarretto1576(path: Path) -> str:
    """Extract cipher lines L01..L11 from Del Carretto 1576 (case-sensitive glyph symbols!)."""
    out = []
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ln = ln.strip()
        if not re.match(r"^L\d+:", ln):
            continue
        body = ln.split(":", 1)[1]
        body = re.sub(r"\[[^\]]*\]", " | ", body)
        body = body.replace("^", "").replace(".", "")
        for tok in body.split():
            if tok == "|":
                if out and out[-1] != "|":
                    out.append("|")
            else:
                for ch in tok:
                    if ch == "?":
                        if out and out[-1] != "|":
                            out.append("|")
                    elif ch.isalnum():
                        # Prefix with 'S_' so case-sensitive single chars don't fold to A-Z!
                        out.append(f"S_{ch}")
    return " ".join(out)


def main() -> None:
    tdir = ROOT / "data" / "cyphersolver" / "targets"
    cases = [
        (
            "burr1808 (1808 EN Vigenere p=6)",
            parse_burr1808([tdir / "burr1808/numbers_31jan1808.txt"]),
            "auto",
            "en",
            "chars",
            None,
            100000,
        ),
        (
            "geleen1633 (1633 DE 22-num sub)",
            parse_geleen1633(tdir / "geleen1633/transcription.txt"),
            "mono",
            "de",
            "whitespace",
            False,
            120000,
        ),
        (
            "portales1836 (1836 ES sub)",
            parse_portales1836(tdir / "portales1836/transcription_prefit.txt"),
            "mono",
            "es",
            "chars",
            False,
            120000,
        ),
        (
            "bazin1573 (1573 FR 51-sign homoph+nulls)",
            parse_bazin1573(tdir / "bazin1573/pp191_198_cipher_tokens.txt", max_tokens=1400),
            "homophonic",
            "fr",
            "whitespace",
            True,
            300000,
        ),
        (
            "morier1808 (1808 EN 2-99 homophonic)",
            parse_morier1808(tdir / "morier1808/transcription_20.txt"),
            "homophonic",
            "en",
            "whitespace",
            True,
            300000,
        ),
        (
            "delcarretto1576 (1576 IT homophonic)",
            parse_delcarretto1576(tdir / "delcarretto1576/transcription.txt"),
            "homophonic",
            "it",
            "whitespace",
            False,
            260000,
        ),
    ]

    print("=== BLIND REAL-WORLD HISTORICAL CALIBRATION (6 ARCHIVAL CIPHERS, 1573–1836) ===\n")
    for name, raw, fam, lang, tmode, nulls, steps in cases:
        t0 = time.perf_counter()
        rep = auto_crack(
            raw,
            family=fam,
            lang=lang,
            tokenize_mode=tmode,
            allow_nulls=nulls,
            max_null_fraction=0.18,
            deep_steps=steps,
            islands=18,
            replicas=6,
            n_nulls=6,
            seed=42,
            models_dir=DEFAULT_MODELS_DIR,
        )
        dt = time.perf_counter() - t0
        ver = rep["verification"]
        perf = rep["performance"]
        preview = (rep.get("segmented_plaintext") or rep["plaintext"])[:140]
        print(
            f"[{rep['verdict']:15s}] {name:42s} ({dt:5.2f}s | {perf['evals_per_sec']/1e6:5.1f}M/s)\n"
            f"   fam={rep['family']} lang={rep['lang']} spc={rep['best_score_per_char']:.3f} (exp={rep['expected_char_lp']:.3f}) "
            f"Z={ver['z_score']:.1f} null_f={rep['null_fraction']:.2f} kl={ver.get('pt_unigram_kl')} div={ver.get('quadgram_diversity')}\n"
            f"   PT: {preview}\n"
        )


if __name__ == "__main__":
    main()
