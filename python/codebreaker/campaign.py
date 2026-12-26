"""Autonomous multi-document cryptanalysis campaign runner & dark-mode HTML dashboard."""

from __future__ import annotations

import array
import datetime
import html
import json
import math
import random
import re
import struct
import time
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from .profiler import route_hypotheses
from .runner import DEFAULT_MODELS_DIR, model_path_for, run_profile, run_solve
from .tokenizer import GAP_MARKERS, TokenizedCipher, tokenize_ciphertext
from .verifier import plaintext_linguistic_sanity, segment_language, verify_solution

DEFAULT_LANGS: Tuple[str, ...] = ("en", "fr", "it", "la", "de", "es")
SUBSTITUTION_FAMILIES = {"mono", "homophonic", "syllabary"}
VERDICT_RANK = {"CONFIRMED_CRACK": 3, "PARTIAL_SIGNAL": 2, "NO_SIGNAL": 1, "UNVERIFIED": 0}

_EXT_PRIOR_ART_RE = re.compile(
    r"("
    r"dani-navarr0|aureleindicia|navarro\s+leiva|"
    r"\ba\s+proposed\s+reading\b|\bproposed\s+reading\b|"
    r"\bread\s+elsewhere\b|\balready\s+(?:solved|deciphered|read)\b|"
    r"\bpublished\s+decipherment\b|\bdeciphered\s+in\s+print\b|"
    r"(?<!no\s)\bcontemporary\s+decipherment\b|"
    r"(?<!no\s)\binterlinear\s+decipherment\b|"
    r"\btargets/[a-z0-9_.-]+|"
    r"github\.com/(?!dbourdeau/cyphersolver\b)[^\s)\"'>]+/(?:ciphers|figaro|decrypt|solv)"
    r")",
    re.IGNORECASE,
)


def audit_catalogue_entry(
    entry: Dict[str, Any],
    live_check: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """FAIL-CLOSED pre-flight clearance auditor for historical cipher targets.

    NEVER clears a target from cached `catalogue.json` `open` status alone.
    Requires a passing `live_check` receipt (from `codebreaker.prior_art_gate`)
    verifying the full live `targets/` Git tree, all PRs, all issues, and live
    solve pages. Also hard-blocks on:
      - `reserved`, `claimed_by`/`claim`, `target`/`targets`, `outcome`, `known`, or disqualified `status`,
      - `open` set to False or containing a prior-proposal note,
      - external solver repos / prior-solution notes in any metadata field (`known`, `why`, `score_note`, `status`, etc.),
      - `correction_note` showing a prior contributor already read/solved it,
      - `vetting.key_held` indicating a reconstructed key table already exists,
      - `vetting.seen.cipher` indicating clear gloss or written keyword on the leaf,
      - `vetting.prior_art` flagging unchecked offline print editions.
    """
    flags: List[str] = []
    clearance = "OPEN_BLIND"

    if entry.get("reserved"):
        flags.append(f"RESERVED: {entry.get('reserved')}")
        clearance = "DO_NOT_TOUCH_RESERVED"

    claimed_val = entry.get("claimed_by") or entry.get("claim")
    if claimed_val:
        flags.append(f"CLAIMED_IN_CATALOGUE: {str(claimed_val)[:140]}")
        if clearance == "OPEN_BLIND":
            clearance = "DO_NOT_TOUCH_RESERVED"

    linked_target = entry.get("target") or entry.get("targets")
    if linked_target:
        flags.append(f"TARGET_LINKED_IN_CATALOGUE: {str(linked_target)[:140]}")
        if clearance == "OPEN_BLIND":
            clearance = "ALREADY_ATTEMPTED"

    outcome_txt = str(entry.get("outcome") or "").strip()
    if outcome_txt:
        flags.append(f"OUTCOME_SET: {outcome_txt[:180]}")
        if clearance == "OPEN_BLIND":
            low_out = outcome_txt.lower()
            if any(w in low_out for w in ("read elsewhere", "not a cipher", "already ", "solved", "deciphered")):
                clearance = "ALREADY_SOLVED_ELSEWHERE"
            else:
                clearance = "ALREADY_ATTEMPTED"

    open_val = entry.get("open")
    if open_val is False:
        flags.append("OPEN_FALSE")
        if clearance == "OPEN_BLIND":
            clearance = "NOT_OPEN"
    elif isinstance(open_val, str) and open_val.strip():
        low_open = open_val.strip().lower()
        if any(w in low_open for w in ("proposal", "already", "solved", "deciphered", "read elsewhere")):
            flags.append(f"OPEN_NOTE_PRIOR_PROPOSAL: {open_val.strip()[:160]}")
            if clearance == "OPEN_BLIND":
                clearance = "ALREADY_PUBLISHED"

    known_txt = str(entry.get("known") or "").strip()
    if known_txt:
        flags.append(f"ALREADY_PUBLISHED_KNOWN: {known_txt[:180]}")
        if clearance == "OPEN_BLIND":
            clearance = "ALREADY_PUBLISHED"

    status_low = str(entry.get("status") or "").lower()
    if any(w in status_low for w in ("not a cipher", "no unread letter left", "superseded")):
        flags.append("STATUS_DISQUALIFIED_OR_SUPERSEDED")
        if clearance == "OPEN_BLIND":
            clearance = "ALREADY_SOLVED_OR_NONCIPHER"

    for fld in ("known", "why", "score_note", "status", "status_append", "folio_note", "notes", "summary"):
        val = str(entry.get(fld) or "").strip()
        if not val:
            continue
        m = _EXT_PRIOR_ART_RE.search(val)
        if m:
            flags.append(f"EXTERNAL_PRIOR_ART_IN_{fld.upper()}: {m.group(0)[:120]}")
            if clearance == "OPEN_BLIND":
                clearance = "ALREADY_PUBLISHED"

    corr = str(entry.get("correction_note") or "").strip()
    if corr:
        flags.append(f"CORRECTION_NOTE: {corr[:180]}")
        low_c = corr.lower()
        if any(w in low_c for w in ("reading by", "solved", "deciphered", "sign table passes", "plaintext")):
            if clearance == "OPEN_BLIND":
                clearance = "ALREADY_SOLVED_IN_CORRECTION_NOTE"

    vet = entry.get("vetting") or {}
    if isinstance(vet, dict):
        if str(vet.get("verdict") or "").lower() not in ("", "open"):
            flags.append(f"VETTING_VERDICT: {vet.get('verdict')}")
            if clearance == "OPEN_BLIND":
                clearance = "NOT_OPEN"
        kh = str(vet.get("key_held") or "").strip()
        if kh:
            flags.append(f"KEY_ALREADY_HELD: {kh[:160]}")
            if clearance == "OPEN_BLIND":
                clearance = "KEY_ALREADY_KNOWN"
        seen = vet.get("seen") or {}
        if isinstance(seen, dict):
            ciph_desc = str(seen.get("cipher") or "").lower()
            has_pos_interlinear = ("interlinear" in ciph_desc) and ("no interlinear" not in ciph_desc)
            if has_pos_interlinear or any(w in ciph_desc for w in ("wrote '", "key word written", "keyword written", "partial interlinear")):
                flags.append("PARTIAL_KEY_OR_GLOSS_ON_LEAF")
                if clearance == "OPEN_BLIND":
                    clearance = "PARTIAL_KEY_OR_GLOSS"
        pa = vet.get("prior_art") or {}
        if isinstance(pa, dict):
            ed = str(pa.get("edition") or "").lower()
            if any(w in ed for w in ("not opened", "to check", "not checked", "unindexed")):
                flags.append("OFFLINE_PRINT_CHECK_REQUIRED")
                if clearance == "OPEN_BLIND":
                    clearance = "BLOCKED_OFFLINE_PRINT"

    # Mandatory fail-closed live prior-art verification gate
    if live_check is None:
        flags.append("NO_LIVE_GATE_RECEIPT: cached catalogue.json open status is NEVER sufficient")
        if clearance == "OPEN_BLIND":
            clearance = "UNVERIFIED_OFFLINE_CACHE"
    else:
        live_verdict = str(live_check.get("verdict") or "").upper()
        if live_check.get("targets_matches"):
            flags.append(f"LIVE_TARGET_FOLDER_MATCH: {live_check['targets_matches'][:5]}")
        if live_check.get("pr_matches"):
            flags.append(f"LIVE_PR_MATCH: {len(live_check['pr_matches'])} PR(s)")
        if live_check.get("issue_matches"):
            flags.append(f"LIVE_ISSUE_MATCH: {len(live_check['issue_matches'])} issue(s)")
        solve_collision = live_check.get("solve_page_collision")
        if solve_collision is None:
            solve_collision = live_check.get("solve_page_200")
        if solve_collision:
            state = live_check.get("solve_page_state") or "HTTP_200"
            flags.append(f"LIVE_SOLVE_PAGE_COLLISION:{state}")
        if live_verdict != "CLEAR":
            if clearance == "OPEN_BLIND":
                clearance = "BLOCKED_LIVE_PRIOR_ART" if live_verdict == "BLOCKED_PRIOR_ART" else "UNVERIFIED_OFFLINE_CACHE"

    return {
        "id": entry.get("id"),
        "title": entry.get("title", ""),
        "clearance": clearance,
        "safe_for_blind_claim": clearance == "OPEN_BLIND" and len(flags) == 0,
        "flags": flags,
    }


# ---------------------------------------------------------------------------
# Exact CFNGM001 binary n-gram loader for zero-refit cross-folio scoring
# ---------------------------------------------------------------------------

class _NgramScorer:
    """Exact Python mirror of C++ cf::NgramModel::score_full on compiled .ngm files."""

    def __init__(self, path: Path) -> None:
        raw = path.read_bytes()
        if len(raw) < 64 or raw[:8] != b"CFNGM001":
            raise ValueError(f"Invalid CFNGM001 model file: {path}")
        version, alpha_size, flags = struct.unpack_from("<III", raw, 8)
        if version != 1 or alpha_size not in (25, 26, 27):
            raise ValueError(f"Unsupported CFNGM001 version/alpha ({version}/{alpha_size}): {path}")
        self.alpha_size = alpha_size
        self.flags = flags
        self.lang = raw[20:36].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        self.mean_char_lp, self.std_char_lp, self.floor_lp = struct.unpack_from("<fff", raw, 36)

        a = alpha_size
        a2 = a * a
        a3 = a2 * a
        a4 = a3 * a
        off = 64

        def _read_f32(n: int) -> array.array:
            nonlocal off
            arr = array.array("f")
            arr.frombytes(raw[off : off + 4 * n])
            off += 4 * n
            return arr

        self.lp1 = _read_f32(a)
        self.lp2 = _read_f32(a2)
        self.lp3 = _read_f32(a3)
        self.lp4 = _read_f32(a4)
        self.A = a
        self.A2 = a2

    def char_to_idx(self, ch: str) -> int:
        if ch == " " and self.A == 27:
            return 26
        up = ch.upper()
        if not ("A" <= up <= "Z"):
            return -1
        if self.A == 25:
            if up == "J":
                up = "I"
            idx = ord(up) - ord("A")
            return idx - 1 if idx > 9 else idx
        return ord(up) - ord("A")

    def score_indices(self, stream: Sequence[int]) -> Tuple[float, int]:
        """Score integer indices with -1 gaps (context reset); returns (total_lp, active_chars)."""
        total = 0.0
        active = 0
        run = 0
        ctx = 0
        a = self.A
        a2 = self.A2
        p1, p2, p3, p4 = self.lp1, self.lp2, self.lp3, self.lp4

        for c in stream:
            if c < 0 or c >= a:
                run = 0
                ctx = 0
                continue
            active += 1
            if run >= 3:
                total += p4[ctx * a + c]
                ctx = (ctx % a2) * a + c
            elif run == 2:
                total += p3[ctx * a + c]
                ctx = ctx * a + c
                run = 3
            elif run == 1:
                total += p2[ctx * a + c]
                ctx = ctx * a + c
                run = 2
            else:
                total += p1[c]
                ctx = c
                run = 1
        return total, active

    def score_plaintext(self, text: str) -> Tuple[float, int]:
        """Score decoded plaintext where '|' marks a gap boundary and A-Z are plaintext chars."""
        indices: List[int] = []
        for ch in text:
            if ch == "|":
                indices.append(-1)
            else:
                idx = self.char_to_idx(ch)
                if idx >= 0:
                    indices.append(idx)
        return self.score_indices(indices)


@lru_cache(maxsize=16)
def _load_ngram_scorer(path_str: str) -> _NgramScorer:
    return _NgramScorer(Path(path_str))


# ---------------------------------------------------------------------------
# Internal helpers for tokenization, key application, and job construction
# ---------------------------------------------------------------------------

def _normalize_vocab(tokens: Sequence[int], vocab: Union[int, Sequence[str]]) -> Tuple[List[int], int, List[str]]:
    tok_list = [int(t) for t in tokens]
    max_tok = max((t for t in tok_list if t >= 0), default=-1)
    if isinstance(vocab, int):
        vsize = max(vocab, max_tok + 1)
        vlabels = [str(i) for i in range(vsize)]
    else:
        vlabels = [str(x) for x in vocab]
        vsize = max(len(vlabels), max_tok + 1)
        while len(vlabels) < vsize:
            vlabels.append(str(len(vlabels)))
    return tok_list, vsize, vlabels


def _ciphertext_preview(tokens: Sequence[int], vocab_labels: Sequence[str], max_tokens: int = 2000) -> str:
    parts: List[str] = []
    for t in tokens[:max_tokens]:
        if t < 0:
            parts.append("|")
        elif t < len(vocab_labels):
            parts.append(vocab_labels[t])
        else:
            parts.append(str(t))
    suffix = " ..." if len(tokens) > max_tokens else ""
    return " ".join(parts) + suffix


def _doc_to_symbol_list(doc: Any, tokenize_mode: str = "auto", alpha_25: bool = False) -> List[str]:
    """Normalize a document (raw str, TokenizedCipher, str sequence, or int sequence) into symbol labels."""
    if isinstance(doc, TokenizedCipher):
        return ["|" if t < 0 else doc.vocab_labels[t] for t in doc.tokens]
    if isinstance(doc, str):
        tok = tokenize_ciphertext(doc, mode=tokenize_mode, alpha_25=alpha_25)
        return ["|" if t < 0 else tok.vocab_labels[t] for t in tok.tokens]
    out: List[str] = []
    for item in doc:
        if isinstance(item, int):
            out.append("|" if item < 0 else str(item))
        else:
            s = str(item).strip()
            if not s:
                continue
            out.append("|" if s.lower() in GAP_MARKERS else s)
    return out


def _apply_sub_map(
    tokens: Sequence[int],
    vocab_labels: Sequence[str],
    mapping: Dict[str, str],
) -> Tuple[str, float]:
    """Apply a symbol->char/'NULL' mapping to a token stream with zero refit.

    Unseen symbols become '|' gaps (resetting n-gram context); NULL symbols are omitted
    so adjacent non-null letters remain contiguous (matching C++ solver_sub.hpp).
    Returns (decoded_text_with_pipes, active_symbol_coverage_fraction).
    """
    out: List[str] = []
    active = 0
    covered = 0
    for t in tokens:
        if t < 0:
            if out and out[-1] != "|":
                out.append("|")
            continue
        active += 1
        lbl = vocab_labels[t] if 0 <= t < len(vocab_labels) else str(t)
        val = mapping.get(lbl)
        if val is None:
            if out and out[-1] != "|":
                out.append("|")
        elif val.upper() == "NULL":
            covered += 1
            continue
        else:
            covered += 1
            out.append(val.upper())
    return "".join(out), (covered / max(1, active))


def _apply_poly_key(
    tokens: Sequence[int],
    vocab_labels: Sequence[str],
    shifts: Sequence[int],
    poly_mode: str = "vigenere",
    reset_on_gap: bool = False,
) -> str:
    if not shifts:
        return ""
    p = len(shifts)
    out: List[str] = []
    pos = 0
    seg_pt: List[int] = []
    for t in tokens:
        if t < 0:
            if out and out[-1] != "|":
                out.append("|")
            if reset_on_gap or poly_mode in ("autokey", "autokey_vig", "autokey_beau"):
                pos = 0
                seg_pt.clear()
            continue
        lbl = vocab_labels[t] if 0 <= t < len(vocab_labels) else ""
        if len(lbl) == 1 and "A" <= lbl.upper() <= "Z":
            c = ord(lbl.upper()) - ord("A")
        else:
            c = t % 26
        if poly_mode in ("autokey", "autokey_vig", "autokey_beau"):
            k = int(shifts[pos]) % 26 if pos < p else seg_pt[pos - p]
            pt = (k - c) % 26 if poly_mode == "autokey_beau" else (c - k) % 26
            seg_pt.append(pt)
        elif poly_mode in ("porta", "della_porta"):
            k = int(shifts[pos % p]) % 13
            pt = (13 + (c + k) % 13) if c < 13 else ((c - 13 - k) % 13)
        elif poly_mode in ("variant", "variant_beaufort"):
            k = int(shifts[pos % p]) % 26
            pt = (c + k) % 26
        elif poly_mode == "beaufort":
            k = int(shifts[pos % p]) % 26
            pt = (k - c) % 26
        else:
            k = int(shifts[pos % p]) % 26
            pt = (c - k) % 26
        out.append(chr(ord("A") + pt))
        pos += 1
    return "".join(out)


def _apply_playfair_key(
    tokens: Sequence[int],
    vocab_labels: Sequence[str],
    grid1: str,
    grid2: Optional[str] = None,
) -> str:
    if len(grid1) != 25:
        return ""
    pos1 = {ch: i for i, ch in enumerate(grid1)}
    pos2 = {ch: i for i, ch in enumerate(grid2)} if (grid2 and len(grid2) == 25) else None
    chars: List[str] = []
    for t in tokens:
        if t < 0:
            continue
        lbl = vocab_labels[t] if 0 <= t < len(vocab_labels) else ""
        if len(lbl) == 1 and lbl.isalpha():
            ch = lbl.upper()
            if ch == "J":
                ch = "I"
            chars.append(ch)
    n = len(chars) & ~1
    out: List[str] = []
    for i in range(0, n, 2):
        c1, c2 = chars[i], chars[i + 1]
        if pos2 is None:
            p1, p2 = pos1.get(c1), pos1.get(c2)
            if p1 is None or p2 is None:
                continue
            r1, k1 = divmod(p1, 5)
            r2, k2 = divmod(p2, 5)
            if r1 == r2:
                out.append(grid1[r1 * 5 + (k1 + 4) % 5])
                out.append(grid1[r2 * 5 + (k2 + 4) % 5])
            elif k1 == k2:
                out.append(grid1[((r1 + 4) % 5) * 5 + k1])
                out.append(grid1[((r2 + 4) % 5) * 5 + k2])
            else:
                out.append(grid1[r1 * 5 + k2])
                out.append(grid1[r2 * 5 + k1])
        else:
            q1, q2 = pos2.get(c1), pos1.get(c2)
            if q1 is None or q2 is None:
                continue
            r1, ca = divmod(q1, 5)
            r2, cb = divmod(q2, 5)
            if r1 != r2:
                out.append(grid1[r1 * 5 + cb])
                out.append(grid2[r2 * 5 + ca])
            else:
                out.append(grid1[r1 * 5 + (ca + 4) % 5])
                out.append(grid2[r1 * 5 + (cb + 4) % 5])
    return "".join(out)


def _decode_with_key_info(
    tokens: Sequence[int],
    vocab_labels: Sequence[str],
    family: str,
    key_info: Dict[str, Any],
) -> Tuple[str, float]:
    """Apply a learned key_info to a held-out token sequence with zero refitting."""
    if family in SUBSTITUTION_FAMILIES:
        mapping = key_info.get("mapping", {})
        return _apply_sub_map(tokens, vocab_labels, mapping)
    if family == "polyalpha":
        shifts = key_info.get("shifts", [])
        pt = _apply_poly_key(
            tokens,
            vocab_labels,
            shifts,
            str(key_info.get("poly_mode", "vigenere")),
            bool(key_info.get("poly_reset_on_gap", False)),
        )
        return pt, 1.0 if pt else 0.0
    if family in ("playfair", "doppelkasten"):
        g1 = str(key_info.get("grid_1", ""))
        g2 = str(key_info.get("grid_2", "")) if family == "doppelkasten" else None
        pt = _apply_playfair_key(tokens, vocab_labels, g1, g2)
        return pt, 1.0 if pt else 0.0
    return "", 0.0


def _permute_key_info(family: str, key_info: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
    """Generate a frequency/multiplicity-preserving random key permutation for transfer null control."""
    if family in SUBSTITUTION_FAMILIES:
        mapping = dict(key_info.get("mapping", {}))
        keys = list(mapping.keys())
        vals = list(mapping.values())
        rng.shuffle(vals)
        return {"mapping": dict(zip(keys, vals))}
    if family == "polyalpha":
        shifts = list(key_info.get("shifts", []))
        pm = str(key_info.get("poly_mode", "vigenere"))
        dom = 13 if pm in ("porta", "della_porta") else 26
        perm_shifts = [rng.randrange(dom) for _ in shifts]
        return {
            "shifts": perm_shifts,
            "poly_mode": pm,
            "poly_reset_on_gap": bool(key_info.get("poly_reset_on_gap", False)),
        }
    if family in ("playfair", "doppelkasten"):
        g1 = list(str(key_info.get("grid_1", "")))
        rng.shuffle(g1)
        out: Dict[str, Any] = {"grid_1": "".join(g1)}
        if family == "doppelkasten" and "grid_2" in key_info:
            g2 = list(str(key_info["grid_2"]))
            rng.shuffle(g2)
            out["grid_2"] = "".join(g2)
        return out
    return dict(key_info)


# ---------------------------------------------------------------------------
# Deliverable 3A: Multi-Family / Multi-Language Single-Target Sweep
# ---------------------------------------------------------------------------

def sweep_target(
    name: str,
    tokens: Sequence[int],
    vocab: Union[int, Sequence[str]],
    langs: Union[str, Sequence[str]] = DEFAULT_LANGS,
    families: Optional[Union[str, Sequence[str]]] = None,
    allow_nulls_options: Sequence[bool] = (False, True),
    steps: int = 250000,
    islands: int = 18,
    n_nulls: int = 20,
    *,
    replicas: int = 6,
    threads: int = 0,
    verify_steps: Optional[int] = None,
    verify_islands: Optional[int] = None,
    verify_all: bool = False,
    max_null_fraction: float = 0.20,
    seed: int = 42,
    pinned_map: Optional[Dict[str, int]] = None,
    ocr_alts: Optional[Dict[str, List[Dict[str, Any]]]] = None,
    extra_params: Optional[Dict[str, Any]] = None,
    raw_ciphertext: Optional[str] = None,
    models_dir: Optional[Path] = None,
    binary: Optional[Path] = None,
) -> Dict[str, Any]:
    """Sweep candidate cipher families, languages, and null modes on all CPU cores.

    Computes matched-budget Monte Carlo shuffle-null Z-scores, unigram KL divergence,
    and 4-gram diversity, returning a structured JSON-serializable report + convergence trace.
    """
    t_sweep0 = time.perf_counter()
    mdir = Path(models_dir) if models_dir else DEFAULT_MODELS_DIR
    tok_list, vocab_size, vocab_labels = _normalize_vocab(tokens, vocab)
    active_tokens = sum(1 for t in tok_list if t >= 0)
    ct_prev = raw_ciphertext if raw_ciphertext is not None else _ciphertext_preview(tok_list, vocab_labels)

    if active_tokens == 0:
        return {
            "name": name,
            "kind": "single_sweep",
            "status": "empty",
            "verdict": "NO_SIGNAL",
            "family": "",
            "lang": "",
            "z_score": 0.0,
            "best_score": 0.0,
            "best_score_per_char": 0.0,
            "expected_char_lp": -2.2,
            "pt_unigram_kl": 0.0,
            "quadgram_diversity": 0.0,
            "plaintext": "",
            "ciphertext_preview": ct_prev,
            "key_info": {},
            "trace": [],
            "verification": {"verdict": "NO_SIGNAL", "z_score": 0.0, "reason": "Empty token stream."},
            "attempts": [],
        }

    # Profile ciphertext once
    prof = run_profile({"tokens": tok_list, "vocab_size": vocab_size, "vocab_labels": vocab_labels}, binary=binary)
    tok_obj = TokenizedCipher(
        tokens=tok_list,
        vocab_size=vocab_size,
        vocab_labels=vocab_labels,
        format_detected="pretokenized",
        label_to_id={lbl: i for i, lbl in enumerate(vocab_labels)},
    )
    routed_hyps, prof_extra = route_hypotheses(tok_obj, prof)

    lang_list = [langs] if isinstance(langs, str) else list(langs)
    if families is None:
        fam_list: List[str] = []
        for h in routed_hyps[:3]:
            if h.family not in fam_list:
                fam_list.append(h.family)
        if not fam_list:
            fam_list = ["homophonic" if vocab_size > 26 else "mono"]
    elif isinstance(families, str):
        fam_list = [families]
    else:
        fam_list = list(families)

    null_opts = list(allow_nulls_options) if allow_nulls_options else [False]

    raw_attempts: List[Dict[str, Any]] = []
    combo_idx = 0
    for fam in fam_list:
        alpha_req = 25 if fam in ("playfair", "doppelkasten") else 26
        eff_nulls = null_opts if fam in SUBSTITUTION_FAMILIES else [False]
        for lg in lang_list:
            try:
                mpath = model_path_for(lg, alpha=alpha_req, models_dir=mdir)
            except FileNotFoundError:
                continue
            for allow_nulls in eff_nulls:
                combo_idx += 1
                job: Dict[str, Any] = {
                    "tokens": tok_list,
                    "vocab_size": vocab_size,
                    "vocab_labels": vocab_labels,
                    "family": fam,
                    "model_path": str(mpath),
                    "steps": int(steps),
                    "islands": int(islands),
                    "replicas": int(replicas),
                    "threads": int(threads),
                    "seed": int(seed + combo_idx * 97),
                    "top_k": 5,
                    "trace_points": 40,
                    "polish": True,
                }
                if fam in SUBSTITUTION_FAMILIES:
                    job["allow_nulls"] = bool(allow_nulls)
                    job["max_null_fraction"] = float(max_null_fraction)
                if pinned_map:
                    job["pinned_map"] = pinned_map
                if ocr_alts:
                    job["ocr_alts"] = ocr_alts
                if extra_params:
                    job.update(extra_params)

                res = run_solve(job, binary=binary)
                spc = float(res["best_score_per_char"])
                exp_lp = float(res["expected_char_lp"])
                norm_gap = spc - exp_lp
                pt_kl, quad_div = plaintext_linguistic_sanity(str(res.get("plaintext", "")), lg)
                collapsed = len(str(res.get("plaintext", ""))) >= 120 and (pt_kl > 0.24 or quad_div < 0.52)
                rank_score = norm_gap - (0.60 if collapsed else 0.0)

                raw_attempts.append(
                    {
                        "family": fam,
                        "lang": lg,
                        "allow_nulls": bool(allow_nulls) if fam in SUBSTITUTION_FAMILIES else False,
                        "score_per_char": round(spc, 4),
                        "expected_char_lp": round(exp_lp, 4),
                        "norm_gap": round(norm_gap, 4),
                        "pt_unigram_kl": round(pt_kl, 4),
                        "quadgram_diversity": round(quad_div, 4),
                        "null_fraction": round(float(res.get("null_fraction", 0.0)), 4),
                        "evals_per_sec": round(float(res.get("evals_per_sec", 0.0)), 1),
                        "elapsed_ms": round(float(res.get("elapsed_ms", 0.0)), 1),
                        "rank_score": rank_score,
                        "job": job,
                        "result": res,
                    }
                )

    if not raw_attempts:
        raise RuntimeError(f"No valid (family, lang) models available for sweep_target('{name}') in {mdir}")

    raw_attempts.sort(key=lambda a: a["rank_score"], reverse=True)
    v_steps = verify_steps if verify_steps is not None else min(int(steps), 45000)
    v_islands = verify_islands if verify_islands is not None else min(int(islands), 8)

    # Verify top candidate (and any close distinct runner-up within 0.18 nats/char, or all if verify_all=True)
    to_verify_indices: List[int] = []
    if verify_all:
        to_verify_indices = list(range(len(raw_attempts)))
    else:
        to_verify_indices.append(0)
        best_rs = raw_attempts[0]["rank_score"]
        seen_fl = {(raw_attempts[0]["family"], raw_attempts[0]["lang"])}
        for idx in range(1, len(raw_attempts)):
            att = raw_attempts[idx]
            fl = (att["family"], att["lang"])
            if fl not in seen_fl and att["rank_score"] >= best_rs - 0.18 and len(to_verify_indices) < 2:
                to_verify_indices.append(idx)
                seen_fl.add(fl)

    for vi in to_verify_indices:
        att = raw_attempts[vi]
        ver = verify_solution(
            att["job"],
            att["result"],
            n_nulls=n_nulls,
            verify_steps=v_steps,
            verify_islands=v_islands,
            binary=binary,
            seed=seed + 7000 + vi * 131,
        )
        att["verification"] = ver

    # Pick overall winning verified attempt
    verified_atts = [raw_attempts[i] for i in to_verify_indices]
    verified_atts.sort(
        key=lambda a: (
            VERDICT_RANK.get(a["verification"]["verdict"], 0),
            float(a["verification"].get("z_score", -999.0)),
            a["rank_score"],
        ),
        reverse=True,
    )
    winner = verified_atts[0]
    w_res = winner["result"]
    w_ver = winner["verification"]

    segmented = None
    if winner["lang"][:2].lower() in DEFAULT_LANGS:
        segmented, _ = segment_language(str(w_res.get("plaintext", "")), winner["lang"])

    attempt_summaries = []
    for a in raw_attempts:
        rec: Dict[str, Any] = {k: v for k, v in a.items() if k not in ("job", "result", "rank_score", "verification")}
        if "verification" in a:
            rec["verdict"] = a["verification"]["verdict"]
            rec["z_score"] = a["verification"]["z_score"]
        attempt_summaries.append(rec)

    sweep_elapsed = time.perf_counter() - t_sweep0
    return {
        "name": name,
        "kind": "single_sweep",
        "status": "ok",
        "verdict": w_ver["verdict"],
        "family": winner["family"],
        "lang": winner["lang"],
        "allow_nulls": winner["allow_nulls"],
        "z_score": w_ver["z_score"],
        "z_score_full": w_ver.get("z_score_full", w_ver["z_score"]),
        "best_score": w_res["best_score"],
        "best_score_per_char": w_res["best_score_per_char"],
        "expected_char_lp": w_res["expected_char_lp"],
        "gap_to_expected": w_ver.get("gap_to_expected"),
        "pt_unigram_kl": w_ver.get("pt_unigram_kl", winner["pt_unigram_kl"]),
        "quadgram_diversity": w_ver.get("quadgram_diversity", winner["quadgram_diversity"]),
        "null_fraction": w_res.get("null_fraction", 0.0),
        "plaintext": w_res["plaintext"],
        "segmented_plaintext": segmented,
        "ciphertext_preview": ct_prev,
        "key_info": w_res.get("key_info", {}),
        "symbol_stability": w_res.get("symbol_stability", []),
        "top_k": w_res.get("top_k", []),
        "trace": w_res.get("trace", []),
        "profile": {**prof, **prof_extra},
        "verification": w_ver,
        "performance": {
            "total_evals": w_res["total_evals"],
            "elapsed_ms": w_res["elapsed_ms"],
            "evals_per_sec": w_res["evals_per_sec"],
            "sweep_elapsed_sec": round(sweep_elapsed, 2),
            "threads_used": w_res["threads_used"],
            "islands_used": w_res["islands_used"],
        },
        "attempts": attempt_summaries,
    }


# ---------------------------------------------------------------------------
# Deliverable 3B: Joint Multi-Document Solve + LOO Zero-Refit Cross-Folio Transfer
# ---------------------------------------------------------------------------

def joint_multidoc_solve(
    doc_dict: Dict[str, Any],
    lang: str,
    family: str = "homophonic",
    *,
    name: Optional[str] = None,
    tokenize_mode: str = "auto",
    allow_nulls: bool = False,
    max_null_fraction: float = 0.20,
    steps: int = 250000,
    loo_steps: Optional[int] = None,
    islands: int = 18,
    loo_islands: Optional[int] = None,
    replicas: int = 6,
    threads: int = 0,
    n_nulls: int = 20,
    n_transfer_perms: int = 20,
    seed: int = 42,
    extra_params: Optional[Dict[str, Any]] = None,
    models_dir: Optional[Path] = None,
    binary: Optional[Path] = None,
) -> Dict[str, Any]:
    """Pool multiple cipher documents sharing an alphabet (separated by -1 gap sentinels),
    solve jointly, and run automatic leave-one-out zero-refit cross-folio transfer checks
    (computing Z_transfer vs 20 frequency/multiplicity-preserving random key permutations).
    """
    t0 = time.perf_counter()
    mdir = Path(models_dir) if models_dir else DEFAULT_MODELS_DIR
    alpha_req = 25 if family in ("playfair", "doppelkasten") else 26
    mpath = model_path_for(lang, alpha=alpha_req, models_dir=mdir)
    scorer = _load_ngram_scorer(str(mpath))

    doc_ids = list(doc_dict.keys())
    if not doc_ids:
        raise ValueError("doc_dict must contain at least one document.")

    # Normalize every document to symbol labels and build a single unified vocabulary
    raw_doc_syms: Dict[str, List[str]] = {
        did: _doc_to_symbol_list(doc_dict[did], tokenize_mode=tokenize_mode, alpha_25=(alpha_req == 25))
        for did in doc_ids
    }

    # Check if all non-gap tokens across all docs are single A-Z letters (preserve canonical A-Z order!)
    all_non_gaps = [s for syms in raw_doc_syms.values() for s in syms if s != "|"]
    is_pure_az = bool(all_non_gaps) and all(len(s) == 1 and s.isalpha() and s.isascii() for s in all_non_gaps)
    if is_pure_az:
        vocab_labels = [chr(ord("A") + (i + 1 if (alpha_req == 25 and i >= 9) else i)) for i in range(alpha_req)]
        label_to_id = {ch: i for i, ch in enumerate(vocab_labels)}
    else:
        vocab_labels = []
        label_to_id = {}
        for did in doc_ids:
            for s in raw_doc_syms[did]:
                if s == "|":
                    continue
                if s not in label_to_id:
                    label_to_id[s] = len(vocab_labels)
                    vocab_labels.append(s)

    doc_tokens: Dict[str, List[int]] = {}
    for did in doc_ids:
        toks: List[int] = []
        for s in raw_doc_syms[did]:
            if s == "|":
                if toks and toks[-1] != -1:
                    toks.append(-1)
            else:
                key = s.upper() if is_pure_az else s
                if is_pure_az and alpha_req == 25 and key == "J":
                    key = "I"
                toks.append(label_to_id[key])
        doc_tokens[did] = toks

    def pool_docs(selected_ids: Sequence[str]) -> List[int]:
        pooled: List[int] = []
        for did in selected_ids:
            dtoks = doc_tokens[did]
            if not dtoks:
                continue
            if pooled and pooled[-1] != -1:
                pooled.append(-1)
            pooled.extend(dtoks)
        return pooled

    pooled_tokens = pool_docs(doc_ids)
    vocab_size = len(vocab_labels)
    target_name = name or f"joint_{len(doc_ids)}docs_{lang}_{family}"

    def make_job(tok_seq: List[int], use_steps: int, use_islands: int, use_seed: int, trace_pts: int = 40) -> Dict[str, Any]:
        j: Dict[str, Any] = {
            "tokens": tok_seq,
            "vocab_size": vocab_size,
            "vocab_labels": vocab_labels,
            "family": family,
            "model_path": str(mpath),
            "steps": int(use_steps),
            "islands": int(use_islands),
            "replicas": int(replicas),
            "threads": int(threads),
            "seed": int(use_seed),
            "top_k": 5 if trace_pts > 0 else 1,
            "trace_points": trace_pts,
            "polish": True,
        }
        if family in SUBSTITUTION_FAMILIES:
            j["allow_nulls"] = bool(allow_nulls)
            j["max_null_fraction"] = float(max_null_fraction)
        if extra_params:
            j.update(extra_params)
        return j

    # 1. Joint solve on all pooled documents
    prof = run_profile({"tokens": pooled_tokens, "vocab_size": vocab_size, "vocab_labels": vocab_labels}, binary=binary)
    joint_job = make_job(pooled_tokens, steps, islands, seed, trace_pts=40)
    joint_res = run_solve(joint_job, binary=binary)
    joint_ver = verify_solution(
        joint_job,
        joint_res,
        n_nulls=n_nulls,
        verify_steps=min(int(steps), 45000),
        verify_islands=min(int(islands), 8),
        binary=binary,
        seed=seed + 5000,
    )

    # Decode each individual document under the joint key
    joint_key = joint_res.get("key_info", {})
    per_doc_decoded: Dict[str, Dict[str, Any]] = {}
    for did in doc_ids:
        pt_doc, cov = _decode_with_key_info(doc_tokens[did], vocab_labels, family, joint_key)
        sc_tot, sc_n = scorer.score_plaintext(pt_doc)
        spc_doc = sc_tot / max(1, sc_n)
        kl_doc, div_doc = plaintext_linguistic_sanity(pt_doc, lang)
        per_doc_decoded[did] = {
            "active_tokens": sum(1 for t in doc_tokens[did] if t >= 0),
            "decoded_chars": sc_n,
            "coverage": round(cov, 4),
            "score_per_char": round(spc_doc, 4),
            "pt_unigram_kl": round(kl_doc, 4),
            "quadgram_diversity": round(div_doc, 4),
            "plaintext": pt_doc,
        }

    # 2. Automatic Leave-One-Out (LOO) Zero-Refit Cross-Folio Transfer Checks
    cross_folio_transfer: List[Dict[str, Any]] = []
    use_loo_steps = loo_steps if loo_steps is not None else min(int(steps), 160000)
    use_loo_islands = loo_islands if loo_islands is not None else min(int(islands), 12)

    if len(doc_ids) >= 2:
        for fold_idx, held_id in enumerate(doc_ids):
            train_ids = [d for d in doc_ids if d != held_id]
            train_toks = pool_docs(train_ids)
            held_toks = doc_tokens[held_id]
            held_active = sum(1 for t in held_toks if t >= 0)
            if held_active < 10 or sum(1 for t in train_toks if t >= 0) < 15:
                cross_folio_transfer.append(
                    {
                        "held_out_doc": held_id,
                        "train_docs": train_ids,
                        "held_active_tokens": held_active,
                        "status": "SKIPPED_TOO_SHORT",
                        "z_transfer": 0.0,
                    }
                )
                continue

            train_job = make_job(train_toks, use_loo_steps, use_loo_islands, seed + 10000 + fold_idx * 313, trace_pts=0)
            train_res = run_solve(train_job, binary=binary)
            train_key = train_res.get("key_info", {})

            # Zero-refit decryption & exact CFNGM001 scoring on held-out folio
            held_pt, cov = _decode_with_key_info(held_toks, vocab_labels, family, train_key)
            real_tot, real_n = scorer.score_plaintext(held_pt)
            real_spc = real_tot / max(1, real_n)
            kl_held, div_held = plaintext_linguistic_sanity(held_pt, lang)

            # Compare against n_transfer_perms (default 20) random key permutations on the EXACT same held-out folio
            perm_rng = random.Random(seed + 20000 + fold_idx * 997)
            perm_spcs: List[float] = []
            for _ in range(max(1, n_transfer_perms)):
                pkey = _permute_key_info(family, train_key, perm_rng)
                ppt, _ = _decode_with_key_info(held_toks, vocab_labels, family, pkey)
                ptot, pn = scorer.score_plaintext(ppt)
                perm_spcs.append(ptot / max(1, pn))

            perm_mean = sum(perm_spcs) / len(perm_spcs)
            perm_var = sum((x - perm_mean) ** 2 for x in perm_spcs) / max(1, len(perm_spcs) - 1)
            perm_std = math.sqrt(perm_var)
            # Conservative denominator floor (0.05 nats/char) guards against degenerate near-zero variance
            z_transfer = (real_spc - perm_mean) / max(0.05, perm_std)

            cross_folio_transfer.append(
                {
                    "held_out_doc": held_id,
                    "train_docs": train_ids,
                    "held_active_tokens": held_active,
                    "decoded_chars": real_n,
                    "symbol_overlap_coverage": round(cov, 4),
                    "real_transfer_spc": round(real_spc, 4),
                    "perm_null_mean": round(perm_mean, 4),
                    "perm_null_std": round(perm_std, 4),
                    "n_transfer_perms": len(perm_spcs),
                    "z_transfer": round(z_transfer, 3),
                    "pt_unigram_kl": round(kl_held, 4),
                    "quadgram_diversity": round(div_held, 4),
                    "transfer_pass": bool(z_transfer >= 3.0 and real_n >= 15),
                    "held_out_plaintext_preview": held_pt[:240],
                }
            )

    valid_z = [c["z_transfer"] for c in cross_folio_transfer if "real_transfer_spc" in c]
    mean_z_transfer = round(sum(valid_z) / len(valid_z), 3) if valid_z else None
    min_z_transfer = round(min(valid_z), 3) if valid_z else None
    max_z_transfer = round(max(valid_z), 3) if valid_z else None
    if not valid_z:
        transfer_status = "SINGLE_DOC" if len(doc_ids) < 2 else "INSUFFICIENT_OVERLAP"
    elif mean_z_transfer is not None and min_z_transfer is not None and mean_z_transfer >= 3.5 and min_z_transfer >= 2.0:
        transfer_status = "CONFIRMED_TRANSFER"
    elif mean_z_transfer is not None and mean_z_transfer >= 2.0:
        transfer_status = "PARTIAL_TRANSFER"
    else:
        transfer_status = "FAILED_TRANSFER"

    segmented = None
    if lang[:2].lower() in DEFAULT_LANGS:
        segmented, _ = segment_language(str(joint_res.get("plaintext", "")), lang)

    elapsed_sec = time.perf_counter() - t0
    return {
        "name": target_name,
        "kind": "joint_multidoc",
        "status": "ok",
        "verdict": joint_ver["verdict"],
        "family": family,
        "lang": lang,
        "allow_nulls": bool(allow_nulls) if family in SUBSTITUTION_FAMILIES else False,
        "doc_ids": doc_ids,
        "n_docs": len(doc_ids),
        "vocab_size": vocab_size,
        "pooled_active_tokens": sum(1 for t in pooled_tokens if t >= 0),
        "z_score": joint_ver["z_score"],
        "z_score_full": joint_ver.get("z_score_full", joint_ver["z_score"]),
        "best_score": joint_res["best_score"],
        "best_score_per_char": joint_res["best_score_per_char"],
        "expected_char_lp": joint_res["expected_char_lp"],
        "gap_to_expected": joint_ver.get("gap_to_expected"),
        "pt_unigram_kl": joint_ver.get("pt_unigram_kl"),
        "quadgram_diversity": joint_ver.get("quadgram_diversity"),
        "null_fraction": joint_res.get("null_fraction", 0.0),
        "plaintext": joint_res["plaintext"],
        "segmented_plaintext": segmented,
        "ciphertext_preview": _ciphertext_preview(pooled_tokens, vocab_labels),
        "key_info": joint_key,
        "symbol_stability": joint_res.get("symbol_stability", []),
        "top_k": joint_res.get("top_k", []),
        "trace": joint_res.get("trace", []),
        "profile": prof,
        "verification": joint_ver,
        "per_doc_decoded": per_doc_decoded,
        "cross_folio_transfer": cross_folio_transfer,
        "transfer_summary": {
            "status": transfer_status,
            "mean_z_transfer": mean_z_transfer,
            "min_z_transfer": min_z_transfer,
            "max_z_transfer": max_z_transfer,
            "n_folds": len(valid_z),
            "n_transfer_perms": n_transfer_perms,
        },
        "performance": {
            "total_evals": joint_res["total_evals"],
            "elapsed_ms": joint_res["elapsed_ms"],
            "evals_per_sec": joint_res["evals_per_sec"],
            "campaign_elapsed_sec": round(elapsed_sec, 2),
            "threads_used": joint_res["threads_used"],
            "islands_used": joint_res["islands_used"],
        },
    }


# ---------------------------------------------------------------------------
# Deliverable 3C: Zero-Dependency Dark-Mode Interactive Campaign HTML Dashboard
# ---------------------------------------------------------------------------

def _normalize_dashboard_entry(raw: Dict[str, Any], idx: int) -> Dict[str, Any]:
    """Normalize sweep_target, joint_multidoc_solve, or auto_crack dicts into a uniform dashboard row."""
    ver = raw.get("verification") or {}
    perf = raw.get("performance") or {}
    tsum = raw.get("transfer_summary") or {}
    verdict = str(raw.get("verdict") or ver.get("verdict") or "NO_SIGNAL")
    z_score = raw.get("z_score")
    if z_score is None:
        z_score = ver.get("z_score", 0.0)
    spc = raw.get("best_score_per_char")
    if spc is None:
        spc = ver.get("real_score_per_char", 0.0)
    exp_lp = raw.get("expected_char_lp")
    if exp_lp is None:
        exp_lp = ver.get("expected_char_lp", -2.2)

    return {
        "id": f"target-{idx}",
        "name": str(raw.get("name") or f"Target #{idx + 1}"),
        "kind": str(raw.get("kind") or ("joint_multidoc" if raw.get("cross_folio_transfer") else "single_sweep")),
        "verdict": verdict,
        "family": str(raw.get("family", "")),
        "lang": str(raw.get("lang", "")),
        "allow_nulls": bool(raw.get("allow_nulls", False)),
        "z_score": round(float(z_score or 0.0), 3),
        "z_score_full": round(float(raw.get("z_score_full", ver.get("z_score_full", z_score or 0.0))), 3),
        "best_score_per_char": round(float(spc or 0.0), 4),
        "expected_char_lp": round(float(exp_lp or -2.2), 4),
        "gap_to_expected": round(float(spc or 0.0) - float(exp_lp or -2.2), 4),
        "pt_unigram_kl": raw.get("pt_unigram_kl", ver.get("pt_unigram_kl")),
        "quadgram_diversity": raw.get("quadgram_diversity", ver.get("quadgram_diversity")),
        "null_fraction": round(float(raw.get("null_fraction", 0.0)), 4),
        "reason": str(ver.get("reason", "")),
        "plaintext": str(raw.get("plaintext", "")),
        "segmented_plaintext": raw.get("segmented_plaintext"),
        "ciphertext_preview": str(raw.get("ciphertext_preview", "")),
        "key_info": raw.get("key_info") or {},
        "symbol_stability": (raw.get("symbol_stability") or [])[:80],
        "trace": raw.get("trace") or [],
        "attempts": raw.get("attempts") or [],
        "cross_folio_transfer": raw.get("cross_folio_transfer") or [],
        "transfer_summary": tsum,
        "per_doc_decoded": raw.get("per_doc_decoded") or {},
        "evals_per_sec": float(perf.get("evals_per_sec", 0.0)),
        "elapsed_sec": float(
            perf.get("sweep_elapsed_sec")
            or perf.get("campaign_elapsed_sec")
            or (float(perf.get("elapsed_ms", 0.0)) / 1000.0)
        ),
        "profile": raw.get("profile") or {},
    }


def build_overnight_dashboard(
    entries: Sequence[Dict[str, Any]],
    out_html: Union[str, Path],
    *,
    title: str = "CodeBreaker — Overnight Cryptanalysis Campaign Dashboard",
) -> Path:
    """Render a sleek, zero-dependency, self-contained dark-mode interactive HTML dashboard.

    Displays all attempted targets, verdicts (CONFIRMED_CRACK / PARTIAL_SIGNAL / NO_SIGNAL),
    Z-scores, scores/char, key tables, cross-folio transfer controls, convergence traces,
    and expandable plaintext/ciphertext panels.
    """
    out_path = Path(out_html)
    norm_entries = [_normalize_dashboard_entry(e, i) for i, e in enumerate(entries)]

    n_total = len(norm_entries)
    n_confirmed = sum(1 for e in norm_entries if e["verdict"] == "CONFIRMED_CRACK")
    n_partial = sum(1 for e in norm_entries if e["verdict"] == "PARTIAL_SIGNAL")
    n_none = sum(1 for e in norm_entries if e["verdict"] not in ("CONFIRMED_CRACK", "PARTIAL_SIGNAL"))
    best_z = max((e["z_score"] for e in norm_entries), default=0.0)
    z_transfers = [
        e["transfer_summary"].get("mean_z_transfer")
        for e in norm_entries
        if e.get("transfer_summary") and e["transfer_summary"].get("mean_z_transfer") is not None
    ]
    best_zt_str = f"{max(z_transfers):.2f}" if z_transfers else "—"
    generated_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # Prevent any embedded </script> sequence inside ciphertext/plaintext payloads
    payload_json = json.dumps(norm_entries, ensure_ascii=False).replace("</", "<\\/")
    safe_title = html.escape(title)

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{safe_title}</title>
<style>
  :root {{
    --bg: #0b0f14;
    --panel: #111822;
    --panel-alt: #161f2c;
    --border: #263244;
    --text: #e6edf3;
    --muted: #8b9bb4;
    --accent: #58a6ff;
    --accent-soft: rgba(88,166,255,0.14);
    --green: #2ea043;
    --green-bg: rgba(46,160,67,0.18);
    --amber: #d29922;
    --amber-bg: rgba(210,153,34,0.18);
    --red: #f85149;
    --red-bg: rgba(248,81,73,0.16);
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 1.8rem 1.4rem 4rem;
    background: radial-gradient(circle at top right, #131d2b 0%, var(--bg) 52%);
    color: var(--text); font-family: var(--sans); line-height: 1.5;
  }}
  .wrap {{ max-width: 1280px; margin: 0 auto; }}
  header {{
    display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between;
    gap: 0.8rem; border-bottom: 1px solid var(--border); padding-bottom: 1rem; margin-bottom: 1.4rem;
  }}
  h1 {{ margin: 0; font-size: 1.55rem; letter-spacing: -0.02em; color: #f0f6fc; }}
  .subtitle {{ color: var(--muted); font-size: 0.88rem; font-family: var(--mono); }}
  .kpi-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 0.85rem; margin-bottom: 1.4rem;
  }}
  .kpi {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    padding: 0.9rem 1.05rem;
  }}
  .kpi .lbl {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }}
  .kpi .val {{ font-size: 1.65rem; font-weight: 700; font-family: var(--mono); margin-top: 0.25rem; color: var(--text); }}
  .kpi.green .val {{ color: #56d364; }}
  .kpi.amber .val {{ color: #e3b341; }}
  .kpi.red .val {{ color: #ff7b72; }}
  .kpi.blue .val {{ color: #79c0ff; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 0.6rem;
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    padding: 0.75rem 0.95rem; margin-bottom: 1.2rem;
  }}
  .pill {{
    border: 1px solid var(--border); background: var(--panel-alt); color: var(--muted);
    padding: 0.35rem 0.75rem; border-radius: 999px; font-size: 0.8rem; cursor: pointer;
    font-weight: 600; transition: all 0.15s ease;
  }}
  .pill:hover {{ border-color: var(--accent); color: var(--text); }}
  .pill.active {{ background: var(--accent-soft); border-color: var(--accent); color: #79c0ff; }}
  .toolbar input, .toolbar select {{
    background: var(--bg); color: var(--text); border: 1px solid var(--border);
    border-radius: 7px; padding: 0.38rem 0.7rem; font-size: 0.85rem; font-family: var(--mono);
  }}
  .toolbar input {{ flex: 1 1 220px; min-width: 180px; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    padding: 1rem 1.15rem; margin-bottom: 1rem;
  }}
  .card h2 {{ margin: 0 0 0.75rem; font-size: 1.05rem; color: #c9d1d9; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
  th, td {{
    padding: 0.52rem 0.6rem; border-bottom: 1px solid var(--border); text-align: left;
    vertical-align: middle;
  }}
  th {{ color: var(--muted); font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.05em; }}
  tr.row-click {{ cursor: pointer; transition: background 0.12s; }}
  tr.row-click:hover {{ background: rgba(88,166,255,0.07); }}
  .mono {{ font-family: var(--mono); }}
  .badge {{
    display: inline-block; padding: 0.18rem 0.58rem; border-radius: 999px;
    font-size: 0.74rem; font-weight: 700; font-family: var(--mono); letter-spacing: 0.02em;
  }}
  .CONFIRMED_CRACK, .CONFIRMED_TRANSFER {{ background: var(--green-bg); color: #56d364; border: 1px solid rgba(86,211,100,0.4); }}
  .PARTIAL_SIGNAL, .PARTIAL_TRANSFER {{ background: var(--amber-bg); color: #e3b341; border: 1px solid rgba(227,179,65,0.4); }}
  .NO_SIGNAL, .FAILED_TRANSFER {{ background: var(--red-bg); color: #ff7b72; border: 1px solid rgba(255,123,114,0.4); }}
  .UNVERIFIED, .SINGLE_DOC, .INSUFFICIENT_OVERLAP {{ background: rgba(139,155,180,0.14); color: var(--muted); border: 1px solid var(--border); }}
  details.target-card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    margin-bottom: 0.9rem; overflow: hidden;
  }}
  details.target-card[open] {{ border-color: #3b4f6b; }}
  details.target-card > summary {{
    list-style: none; cursor: pointer; padding: 0.85rem 1.1rem;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.7rem;
    background: var(--panel-alt);
  }}
  details.target-card > summary::-webkit-details-marker {{ display: none; }}
  .t-title {{ font-weight: 700; font-size: 0.98rem; display: flex; align-items: center; gap: 0.6rem; }}
  .t-meta {{ display: flex; flex-wrap: wrap; gap: 0.9rem; font-family: var(--mono); font-size: 0.8rem; color: var(--muted); }}
  .t-meta b {{ color: var(--text); }}
  .t-body {{ padding: 1rem 1.15rem 1.2rem; display: grid; gap: 1rem; }}
  .section-box {{
    background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 0.85rem 1rem;
  }}
  .section-hdr {{
    display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.55rem;
    font-size: 0.8rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #79c0ff;
  }}
  .pt-box {{
    font-family: var(--mono); font-size: 0.92rem; color: #aff5b4; white-space: pre-wrap;
    word-break: break-word; max-height: 280px; overflow-y: auto; line-height: 1.55;
  }}
  .ct-box {{
    font-family: var(--mono); font-size: 0.82rem; color: #9eb0c7; white-space: pre-wrap;
    word-break: break-word; max-height: 220px; overflow-y: auto;
  }}
  .btn-sm {{
    background: var(--panel-alt); color: var(--text); border: 1px solid var(--border);
    border-radius: 6px; padding: 0.22rem 0.55rem; font-size: 0.74rem; cursor: pointer; font-family: var(--mono);
  }}
  .btn-sm:hover {{ border-color: var(--accent); color: #79c0ff; }}
  .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 0.9rem; }}
  .key-grid {{
    display: grid; grid-template-columns: repeat(auto-fill, minmax(92px, 1fr)); gap: 0.35rem;
    font-family: var(--mono); font-size: 0.8rem; max-height: 240px; overflow-y: auto;
  }}
  .key-chip {{
    background: var(--panel-alt); border: 1px solid var(--border); border-radius: 6px;
    padding: 0.28rem 0.42rem; display: flex; justify-content: space-between; align-items: center;
  }}
  .key-chip .sym {{ color: var(--muted); }}
  .key-chip .val {{ color: #79c0ff; font-weight: 700; }}
  .key-chip.null .val {{ color: #ff7b72; }}
  .pf-grids {{ display: flex; flex-wrap: wrap; gap: 1.2rem; }}
  .pf-sq {{
    display: grid; grid-template-columns: repeat(5, 28px); gap: 3px; font-family: var(--mono);
  }}
  .pf-cell {{
    width: 28px; height: 28px; display: flex; align-items: center; justify-content: center;
    background: var(--panel-alt); border: 1px solid var(--border); border-radius: 4px;
    color: #aff5b4; font-weight: 700; font-size: 0.82rem;
  }}
  canvas.spark {{
    width: 100%; height: 140px; display: block; background: #080b0f;
    border: 1px solid var(--border); border-radius: 6px;
  }}
  .bar-bg {{ width: 64px; height: 7px; background: #1f2937; border-radius: 99px; display: inline-block; vertical-align: middle; margin-right: 6px; }}
  .bar-fg {{ height: 100%; background: #58a6ff; border-radius: 99px; }}
  .muted {{ color: var(--muted); font-size: 0.82rem; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{safe_title}</h1>
    <div class="subtitle">Generated {generated_at} &middot; {n_total} target(s) &middot; Zero-Dependency Offline Report</div>
  </header>

  <div class="kpi-grid">
    <div class="kpi"><div class="lbl">Targets Swept</div><div class="val">{n_total}</div></div>
    <div class="kpi green"><div class="lbl">Confirmed Cracks</div><div class="val">{n_confirmed}</div></div>
    <div class="kpi amber"><div class="lbl">Partial Signals</div><div class="val">{n_partial}</div></div>
    <div class="kpi red"><div class="lbl">No Signal</div><div class="val">{n_none}</div></div>
    <div class="kpi blue"><div class="lbl">Peak Shuffle-Null Z</div><div class="val">{best_z:.2f}</div></div>
    <div class="kpi blue"><div class="lbl">Peak Cross-Folio Z<sub>tr</sub></div><div class="val">{best_zt_str}</div></div>
  </div>

  <div class="toolbar">
    <button class="pill active" data-filter="ALL">All ({n_total})</button>
    <button class="pill" data-filter="CONFIRMED_CRACK">Confirmed ({n_confirmed})</button>
    <button class="pill" data-filter="PARTIAL_SIGNAL">Partial ({n_partial})</button>
    <button class="pill" data-filter="NO_SIGNAL">No Signal ({n_none})</button>
    <button class="pill" data-filter="MULTIDOC">Cross-Folio Transfer</button>
    <input id="searchBox" type="search" placeholder="Filter by target, family, lang, plaintext..."/>
    <select id="sortSelect">
      <option value="verdict_z">Sort: Verdict + Z</option>
      <option value="z_desc">Sort: Z-Score ↓</option>
      <option value="spc_desc">Sort: Score/Char ↓</option>
      <option value="name_asc">Sort: Name A→Z</option>
    </select>
    <button class="btn-sm" id="expandAllBtn">Expand All</button>
    <button class="btn-sm" id="collapseAllBtn">Collapse All</button>
  </div>

  <div class="card">
    <h2>Campaign Overview</h2>
    <div style="overflow-x:auto;">
      <table id="overviewTable">
        <thead>
          <tr>
            <th>Target</th>
            <th>Verdict</th>
            <th>Family / Lang</th>
            <th>Score/Ch (Exp)</th>
            <th>Shuffle Z</th>
            <th>KL / Div4</th>
            <th>Cross-Folio Z<sub>tr</sub></th>
            <th>Speed / Time</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
    </div>
  </div>

  <div id="detailContainer"></div>
</div>

<script id="cf-data" type="application/json">{payload_json}</script>
<script>
(() => {{
  const DATA = JSON.parse(document.getElementById('cf-data').textContent);
  const VRANK = {{ CONFIRMED_CRACK: 3, PARTIAL_SIGNAL: 2, NO_SIGNAL: 1, UNVERIFIED: 0 }};
  let curFilter = 'ALL';
  let curQuery = '';
  let curSort = 'verdict_z';

  function esc(s) {{
    return String(s ?? '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
  }}

  function fmtNum(v, d = 3) {{
    return (v === null || v === undefined || Number.isNaN(Number(v))) ? '—' : Number(v).toFixed(d);
  }}

  function filteredData() {{
    return DATA.filter(e => {{
      if (curFilter === 'MULTIDOC') {{
        if (!e.cross_folio_transfer || e.cross_folio_transfer.length === 0) return false;
      }} else if (curFilter !== 'ALL' && e.verdict !== curFilter) {{
        return false;
      }}
      if (curQuery) {{
        const hay = (e.name + ' ' + e.family + ' ' + e.lang + ' ' + e.verdict + ' ' + e.plaintext).toLowerCase();
        if (!hay.includes(curQuery)) return false;
      }}
      return true;
    }}).sort((a, b) => {{
      if (curSort === 'z_desc') return b.z_score - a.z_score;
      if (curSort === 'spc_desc') return b.best_score_per_char - a.best_score_per_char;
      if (curSort === 'name_asc') return a.name.localeCompare(b.name);
      const dv = (VRANK[b.verdict] || 0) - (VRANK[a.verdict] || 0);
      return dv !== 0 ? dv : (b.z_score - a.z_score);
    }});
  }}

  function renderKeyHtml(e) {{
    const ki = e.key_info || {{}};
    if (ki.grid_1) {{
      const mkSq = (lbl, g) => {{
        const cells = [...String(g)].map(ch => `<div class="pf-cell">${{esc(ch)}}</div>`).join('');
        return `<div><div class="muted" style="margin-bottom:4px;">${{esc(lbl)}}</div><div class="pf-sq">${{cells}}</div></div>`;
      }};
      return `<div class="pf-grids">${{mkSq('Grid 1 (Left)', ki.grid_1)}}${{ki.grid_2 ? mkSq('Grid 2 (Right)', ki.grid_2) : ''}}</div>`;
    }}
    if (ki.key_string) {{
      return `<div class="mono">Mode: <b>${{esc(ki.poly_mode || 'vigenere')}}</b> &middot; Period: <b>${{esc(ki.period)}}</b> &middot; Key: <b style="color:#aff5b4;">${{esc(ki.key_string)}}</b></div>`;
    }}
    if (ki.mapping && Object.keys(ki.mapping).length > 0) {{
      const stabMap = {{}};
      (e.symbol_stability || []).forEach(s => {{ stabMap[s.label] = s; }});
      const entries = Object.entries(ki.mapping).sort((a, b) => {{
        const ca = stabMap[a[0]] ? stabMap[a[0]].count : 0;
        const cb = stabMap[b[0]] ? stabMap[b[0]].count : 0;
        return cb - ca || a[0].localeCompare(b[0]);
      }});
      const chips = entries.map(([sym, ch]) => {{
        const st = stabMap[sym];
        const title = st ? `count=${{st.count}}, island agree=${{(st.agreement*100).toFixed(0)}}%` : '';
        const isNull = String(ch).toUpperCase() === 'NULL';
        return `<div class="key-chip ${{isNull ? 'null' : ''}}" title="${{esc(title)}}"><span class="sym">${{esc(sym)}}</span><span class="val">${{esc(ch)}}</span></div>`;
      }}).join('');
      const permNote = ki.perm ? `<div class="mono muted" style="margin-bottom:6px;">Columnar Width=${{esc(ki.width)}} Perm=[${{esc((ki.perm||[]).join(', '))}}]</div>` : '';
      return permNote + `<div class="key-grid">${{chips}}</div>`;
    }}
    if (ki.perm) {{
      const p2 = ki.perm_2 ? ` &middot; Stage 2 Width=${{esc(ki.width_2)}} Perm=[${{esc(ki.perm_2.join(', '))}}]` : '';
      return `<div class="mono">Width: <b>${{esc(ki.width)}}</b> &middot; Perm: <b style="color:#aff5b4;">[${{esc(ki.perm.join(', '))}}]</b>${{p2}}</div>`;
    }}
    return `<div class="muted">No structured key metadata recorded.</div>`;
  }}

  function renderTransferHtml(e) {{
    const folds = e.cross_folio_transfer || [];
    if (!folds.length) return '';
    const ts = e.transfer_summary || {{}};
    const rows = folds.map(f => {{
      if (f.status === 'SKIPPED_TOO_SHORT') {{
        return `<tr><td class="mono">${{esc(f.held_out_doc)}}</td><td colspan="6" class="muted">Skipped (too short: ${{f.held_active_tokens}} active tokens)</td></tr>`;
      }}
      const badgeCls = f.transfer_pass ? 'CONFIRMED_TRANSFER' : 'FAILED_TRANSFER';
      return `<tr>
        <td class="mono"><b>${{esc(f.held_out_doc)}}</b></td>
        <td class="mono">${{(Number(f.symbol_overlap_coverage || 0)*100).toFixed(1)}}%</td>
        <td class="mono">${{fmtNum(f.real_transfer_spc, 3)}}</td>
        <td class="mono">${{fmtNum(f.perm_null_mean, 3)}} &plusmn; ${{fmtNum(f.perm_null_std, 3)}}</td>
        <td class="mono"><span class="badge ${{badgeCls}}">Z=${{fmtNum(f.z_transfer, 2)}}</span></td>
        <td class="mono">${{fmtNum(f.pt_unigram_kl, 3)}} / ${{fmtNum(f.quadgram_diversity, 3)}}</td>
        <td class="mono" style="color:#aff5b4;max-width:300px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${{esc(f.held_out_plaintext_preview)}}">${{esc(f.held_out_plaintext_preview)}}</td>
      </tr>`;
    }}).join('');
    return `<div class="section-box">
      <div class="section-hdr">
        <span>Leave-One-Out Zero-Refit Cross-Folio Transfer Control (${{esc(ts.n_transfer_perms || 20)}} Random Key Permutations)</span>
        <span class="badge ${{esc(ts.status || 'UNVERIFIED')}}">${{esc(ts.status || 'N/A')}} &middot; Mean Z=${{fmtNum(ts.mean_z_transfer, 2)}} (Min ${{fmtNum(ts.min_z_transfer, 2)}})</span>
      </div>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Held-Out Folio</th><th>Overlap</th><th>Real SPC</th><th>Perm Null (Mean &plusmn; SD)</th><th>Z<sub>transfer</sub></th><th>KL / Div4</th><th>Zero-Refit Plaintext Preview</th></tr></thead>
          <tbody>${{rows}}</tbody>
        </table>
      </div>
    </div>`;
  }}

  function renderAttemptsHtml(e) {{
    const atts = e.attempts || [];
    if (atts.length <= 1) return '';
    const rows = atts.map(a => `<tr>
      <td class="mono">${{esc(a.family)}}</td>
      <td class="mono">${{esc(a.lang)}}</td>
      <td class="mono">${{a.allow_nulls ? 'ON' : 'OFF'}}</td>
      <td class="mono">${{fmtNum(a.score_per_char, 4)}}</td>
      <td class="mono">${{fmtNum(a.norm_gap, 4)}}</td>
      <td class="mono">${{fmtNum(a.pt_unigram_kl, 3)}} / ${{fmtNum(a.quadgram_diversity, 3)}}</td>
      <td class="mono">${{a.z_score !== undefined ? fmtNum(a.z_score, 2) : '—'}}</td>
      <td>${{a.verdict ? `<span class="badge ${{esc(a.verdict)}}">${{esc(a.verdict)}}</span>` : '<span class="muted">screened</span>'}}</td>
    </tr>`).join('');
    return `<details class="section-box"><summary class="section-hdr" style="cursor:pointer;margin-bottom:0;"><span>Sweep Matrix (${{atts.length}} Configurations Tested)</span><span class="muted">click to expand</span></summary>
      <div style="overflow-x:auto;margin-top:0.6rem;">
        <table><thead><tr><th>Family</th><th>Lang</th><th>Nulls</th><th>Score/Ch</th><th>Norm Gap</th><th>KL / Div4</th><th>Z</th><th>Verdict</th></tr></thead><tbody>${{rows}}</tbody></table>
      </div>
    </details>`;
  }}

  function drawTrace(canvas, trace) {{
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!trace || trace.length < 2) {{
      ctx.fillStyle = '#8b9bb4'; ctx.font = '12px monospace';
      ctx.fillText('No convergence trace recorded.', 14, 72);
      return;
    }}
    const ys = trace.map(t => Number(t.score_per_char));
    const minY = Math.min(...ys), maxY = Math.max(...ys);
    const padL = 56, padR = 14, padT = 16, padB = 22;
    const W = canvas.width - padL - padR, H = canvas.height - padT - padB;
    ctx.strokeStyle = '#1f2937'; ctx.lineWidth = 1;
    for (let g = 0; g <= 3; g++) {{
      const gy = padT + (H * g) / 3;
      ctx.beginPath(); ctx.moveTo(padL, gy); ctx.lineTo(padL + W, gy); ctx.stroke();
    }}
    ctx.strokeStyle = '#58a6ff'; ctx.lineWidth = 2.2; ctx.beginPath();
    trace.forEach((t, i) => {{
      const x = padL + (i / (trace.length - 1)) * W;
      const y = padT + H - ((Number(t.score_per_char) - minY) / Math.max(1e-6, maxY - minY)) * H;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }});
    ctx.stroke();
    ctx.fillStyle = '#8b9bb4'; ctx.font = '11px monospace';
    ctx.fillText(maxY.toFixed(2), 6, padT + 4);
    ctx.fillText(minY.toFixed(2), 6, padT + H + 4);
    ctx.fillText('step ' + trace[trace.length - 1].step, padL + W - 90, canvas.height - 6);
  }}

  function render() {{
    const rows = filteredData();
    const tbody = document.querySelector('#overviewTable tbody');
    tbody.innerHTML = '';
    const detailContainer = document.getElementById('detailContainer');
    detailContainer.innerHTML = '';

    rows.forEach(e => {{
      const ts = e.transfer_summary || {{}};
      const ztCell = (ts.mean_z_transfer !== null && ts.mean_z_transfer !== undefined)
        ? `<span class="badge ${{esc(ts.status || 'UNVERIFIED')}}">Z=${{fmtNum(ts.mean_z_transfer, 2)}}</span>`
        : '<span class="muted">—</span>';
      const tr = document.createElement('tr');
      tr.className = 'row-click';
      tr.innerHTML = `
        <td><b>${{esc(e.name)}}</b>${{e.kind === 'joint_multidoc' ? ' <span class="muted">(joint)</span>' : ''}}</td>
        <td><span class="badge ${{esc(e.verdict)}}">${{esc(e.verdict)}}</span></td>
        <td class="mono">${{esc(e.family)}} / ${{esc(e.lang)}}${{e.allow_nulls ? ' +null' : ''}}</td>
        <td class="mono">${{fmtNum(e.best_score_per_char, 3)}} <span class="muted">(${{fmtNum(e.expected_char_lp, 2)}})</span></td>
        <td class="mono"><b>${{fmtNum(e.z_score, 2)}}</b></td>
        <td class="mono">${{fmtNum(e.pt_unigram_kl, 3)}} / ${{fmtNum(e.quadgram_diversity, 3)}}</td>
        <td>${{ztCell}}</td>
        <td class="mono muted">${{(e.evals_per_sec/1e6).toFixed(1)}}M/s &middot; ${{e.elapsed_sec.toFixed(1)}}s</td>
      `;
      tr.addEventListener('click', () => {{
        const el = document.getElementById(e.id);
        if (el) {{ el.open = true; el.scrollIntoView({{ behavior: 'smooth', block: 'start' }}); }}
      }});
      tbody.appendChild(tr);

      const det = document.createElement('details');
      det.className = 'target-card';
      det.id = e.id;
      if (e.verdict === 'CONFIRMED_CRACK') det.open = true;
      const displayPt = e.segmented_plaintext || e.plaintext || '(empty)';
      const rawPtBlock = e.segmented_plaintext
        ? `<details style="margin-top:0.6rem;"><summary class="muted" style="cursor:pointer;">Raw unsegmented plaintext stream</summary><div class="ct-box" style="margin-top:0.4rem;">${{esc(e.plaintext)}}</div></details>`
        : '';
      det.innerHTML = `
        <summary>
          <div class="t-title">
            <span class="badge ${{esc(e.verdict)}}">${{esc(e.verdict)}}</span>
            <span>${{esc(e.name)}}</span>
          </div>
          <div class="t-meta">
            <span>fam=<b>${{esc(e.family)}}</b></span>
            <span>lang=<b>${{esc(e.lang)}}</b></span>
            <span>spc=<b>${{fmtNum(e.best_score_per_char, 4)}}</b></span>
            <span>Z=<b>${{fmtNum(e.z_score, 2)}}</b></span>
            <span>KL=<b>${{fmtNum(e.pt_unigram_kl, 3)}}</b></span>
            <span>div4=<b>${{fmtNum(e.quadgram_diversity, 3)}}</b></span>
          </div>
        </summary>
        <div class="t-body">
          ${{e.reason ? `<div class="muted">${{esc(e.reason)}}</div>` : ''}}
          <div class="section-box">
            <div class="section-hdr">
              <span>Decoded Plaintext</span>
              <button class="btn-sm copy-btn" type="button">Copy Plaintext</button>
            </div>
            <div class="pt-box">${{esc(displayPt)}}</div>
            ${{rawPtBlock}}
          </div>
          <details class="section-box">
            <summary class="section-hdr" style="cursor:pointer;margin-bottom:0;">
              <span>Ciphertext Input Stream</span>
              <span class="muted">click to expand</span>
            </summary>
            <div class="ct-box" style="margin-top:0.55rem;">${{esc(e.ciphertext_preview || '(not provided)')}}</div>
          </details>
          <div class="two-col">
            <div class="section-box">
              <div class="section-hdr"><span>Recovered Key Table</span><span class="muted">null_f=${{(e.null_fraction*100).toFixed(1)}}%</span></div>
              ${{renderKeyHtml(e)}}
            </div>
            <div class="section-box">
              <div class="section-hdr"><span>Convergence Trace (Island 0)</span><span class="muted">${{(e.evals_per_sec/1e6).toFixed(1)}}M evals/s</span></div>
              <canvas class="spark" width="540" height="140"></canvas>
            </div>
          </div>
          ${{renderTransferHtml(e)}}
          ${{renderAttemptsHtml(e)}}
        </div>
      `;
      const copyBtn = det.querySelector('.copy-btn');
      if (copyBtn) {{
        copyBtn.addEventListener('click', () => {{
          navigator.clipboard?.writeText(displayPt);
          copyBtn.textContent = 'Copied!';
          setTimeout(() => {{ copyBtn.textContent = 'Copy Plaintext'; }}, 1200);
        }});
      }}
      detailContainer.appendChild(det);
      drawTrace(det.querySelector('canvas.spark'), e.trace);
    }});
  }}

  document.querySelectorAll('.pill').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      curFilter = btn.dataset.filter;
      render();
    }});
  }});
  document.getElementById('searchBox').addEventListener('input', e => {{
    curQuery = e.target.value.trim().toLowerCase();
    render();
  }});
  document.getElementById('sortSelect').addEventListener('change', e => {{
    curSort = e.target.value;
    render();
  }});
  document.getElementById('expandAllBtn').addEventListener('click', () => {{
    document.querySelectorAll('details.target-card').forEach(d => d.open = true);
  }});
  document.getElementById('collapseAllBtn').addEventListener('click', () => {{
    document.querySelectorAll('details.target-card').forEach(d => d.open = false);
  }});

  render();
}})();
</script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    return out_path
