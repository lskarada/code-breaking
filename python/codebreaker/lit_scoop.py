#!/usr/bin/env python3
"""Academic Literature Scoop Layer for CodeBreaker Gate 0 (stdlib-only, Python 3.9+).

Complements `prior_art_gate.py`'s read-only `dbourdeau/cyphersolver` checks by querying:
  1. OpenAlex Works API (`mailto=` + optional `OPENALEX_API_KEY`, 4x Boolean-OR batching)
  2. Crossref REST API (`mailto=`, *Cryptologia*, HistCrypt, proceedings & journals)
  3. Zenodo REST API (preprints & decipherment deposits)

Enforces Studio v3.1 precision & fail-closed guarantees:
  - Per-host request pacer + HTTP 429 daily-budget circuit breaker
  - Historical-cipher generic stop-term filter (`specific_tokens` / `specific_word_hits`
    requiring >= 2 specific title tokens so generic "16th-century Italian cipher" papers
    cannot trigger false positives)
  - Fail-closed `INCOMPLETE_CHECK` whenever ANY queried source errors/times out/hits 429 cap

Exit codes (standalone CLI, preserving CodeBreaker `0`/`2`/`3` convention):
  0 -> OPEN_CLEAR or PARTIAL_MATCH (zero errors, no confirmed full-decipherment scoop)
  2 -> SETTLED_OR_OVERLAP (published decipherment / solution found)
  3 -> INCOMPLETE_CHECK (API/network/budget failure — never treat as clear)
"""
from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import json
import os
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / ".cache" / "lit_scoop"
API_CACHE_DIR = CACHE_DIR / "api_cache"
API_CACHE_TTL_S = 21600  # 6 hours

DEFAULT_SOURCE_BUDGET_S = float(os.environ.get("LIT_SCOOP_SOURCE_BUDGET_S", "35.0"))
DEFAULT_HTTP_TIMEOUT_S = int(os.environ.get("LIT_SCOOP_HTTP_TIMEOUT_S", "12"))
DEFAULT_MAX_RETRIES = 1

DEFAULT_MAILTO = os.environ.get("OPENALEX_MAILTO", "codebreaker-gate0@users.noreply.github.com")
USER_AGENT = f"CodeBreakerLitScoop/3.1 (mailto:{DEFAULT_MAILTO})"

# Cues indicating a published decipherment, solution, key reconstruction, or full reading
CRYPTO_RESOLUTION_RE = re.compile(
    r"\b("
    r"decipher\w*|decrypt\w*|cracked|breaking|broken|solv\w*|solution(?:s)?\s+(?:to|of)|"
    r"plaintext|reconstruct\w*\s+(?:the\s+)?key|key\s+(?:recover\w*|reconstruct\w*)|"
    r"cryptanalysis\s+of|reading\s+of|critical\s+edition|transcrib\w*|transcription|"
    r"we\s+(?:decipher|decrypt|solve|crack|break|read|reconstruct)|"
    r"cryptologia|histcrypt"
    r")\b",
    re.IGNORECASE,
)

PARTIAL_RE = re.compile(
    r"\b(survey|catalogue|catalog|inventory|overview|unsolved|undeciphered|partial|"
    r"attempt\w*|preliminary|towards?|benchmark)\b",
    re.IGNORECASE,
)

STOPWORDS = {
    "the", "and", "for", "with", "that", "from", "into", "over", "under",
    "via", "its", "this", "which", "was", "were", "are", "not", "can",
    "one", "two", "new", "his", "her", "their", "about", "between",
}

# Generic historical-cryptography & archival stop-terms excluded from specific title hits
GENERIC_CIPHER_STOP_TERMS = {
    "cipher", "ciphers", "cypher", "cyphers", "code", "codes", "coded",
    "letter", "letters", "correspondence", "dispatch", "dispatches", "telegram", "telegrams",
    "manuscript", "manuscripts", "archive", "archives", "archival", "document", "documents",
    "historical", "history", "encrypted", "encryption", "encoded", "encoding",
    "cryptogram", "cryptograms", "cryptanalysis", "cryptography", "cryptographic", "cryptology",
    "decryption", "decrypt", "decrypted", "decipher", "deciphered", "decipherment", "deciphering",
    "key", "keys", "keystream", "substitution", "transposition", "homophonic", "polyalphabetic",
    "nomenclator", "nomenclators", "monoalphabetic", "columnar", "book", "table",
    "message", "messages", "text", "texts", "plaintext", "ciphertext", "secret", "secrets",
    "century", "early", "modern", "medieval", "renaissance", "diplomatic", "military", "political",
    "french", "italian", "german", "latin", "spanish", "english", "dutch", "polish", "russian",
    "war", "world", "royal", "king", "queen", "duke", "pope", "state", "court", "ambassador",
    "folio", "folios", "leaf", "page", "pages", "volume", "collection", "library", "national",
    "study", "analysis", "solved", "unsolved", "solution", "reading", "edition", "automated",
    "breaking", "cracking", "lost", "unknown", "mysterious", "paper", "note", "notes",
}

HOST_MIN_INTERVAL_S = {
    "zenodo.org": 2.25,
    "api.openalex.org": 1.60,
    "api.crossref.org": 0.55,
}
SERIALIZED_HOSTS = {
    "zenodo.org",
    "api.openalex.org",
    "api.crossref.org",
}

_RATE_LOCK = threading.Lock()
_HOST_LOCKS: dict[str, threading.Lock] = {}
_NEXT_HOST_TIME: dict[str, float] = {}
_HOST_EXHAUSTED: dict[str, str] = {}
_MEM_CACHE_LOCK = threading.Lock()
_MEM_CACHE: dict[tuple[str, str], Any] = {}
_THREAD_STATE = threading.local()


def _get_deadline() -> float | None:
    return getattr(_THREAD_STATE, "deadline", None)


def _remaining_budget_s() -> float | None:
    deadline = _get_deadline()
    if deadline is None:
        return None
    return deadline - time.monotonic()


def reset_state() -> None:
    """Clear caches, pacing timers, and 429 circuit breaker (for tests)."""
    with _MEM_CACHE_LOCK:
        _MEM_CACHE.clear()
    with _RATE_LOCK:
        _NEXT_HOST_TIME.clear()
        _HOST_EXHAUSTED.clear()
    _THREAD_STATE.deadline = None


def _get_host_lock(host: str) -> threading.Lock:
    with _RATE_LOCK:
        lk = _HOST_LOCKS.get(host)
        if lk is None:
            lk = threading.Lock()
            _HOST_LOCKS[host] = lk
        return lk


def _pace_host(host: str) -> None:
    min_gap = HOST_MIN_INTERVAL_S.get(host, 0.25)
    while True:
        rem = _remaining_budget_s()
        if rem is not None and rem <= 0.0:
            raise TimeoutError(f"{host}: source wall-clock budget exceeded")
        with _RATE_LOCK:
            now = time.monotonic()
            nxt = _NEXT_HOST_TIME.get(host, 0.0)
            if now >= nxt:
                _NEXT_HOST_TIME[host] = now + min_gap
                return
            sleep_s = nxt - now
        if rem is not None and sleep_s >= rem:
            raise TimeoutError(f"{host}: source wall-clock budget exceeded during rate-limit wait")
        time.sleep(min(sleep_s, 5.0))


def _mark_host_done(host: str) -> None:
    min_gap = HOST_MIN_INTERVAL_S.get(host, 0.25)
    with _RATE_LOCK:
        target = time.monotonic() + min_gap
        if target > _NEXT_HOST_TIME.get(host, 0.0):
            _NEXT_HOST_TIME[host] = target


def _push_host_backoff(host: str, delay_s: float) -> None:
    with _RATE_LOCK:
        target = time.monotonic() + max(0.5, delay_s)
        if target > _NEXT_HOST_TIME.get(host, 0.0):
            _NEXT_HOST_TIME[host] = target


def _parse_retry_after(headers: Any) -> float | None:
    if headers is None:
        return None
    val = headers.get("Retry-After")
    if val:
        try:
            return min(max(float(val), 1.0), 20.0)
        except ValueError:
            pass
    reset = headers.get("X-RateLimit-Reset")
    if reset:
        try:
            delta = float(reset) - time.time()
            if 0.0 < delta <= 20.0:
                return delta + 0.5
        except ValueError:
            pass
    return None


def http_get(
    url: str,
    timeout: int = DEFAULT_HTTP_TIMEOUT_S,
    accept: str = "application/json",
    max_retries: int = DEFAULT_MAX_RETRIES,
) -> str:
    host = urllib.parse.urlparse(url).netloc.lower()
    with _RATE_LOCK:
        exhausted_msg = _HOST_EXHAUSTED.get(host)
    if exhausted_msg:
        raise RuntimeError(exhausted_msg)

    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    last_exc: Exception | None = None
    use_serial = host in SERIALIZED_HOSTS
    host_lock = _get_host_lock(host) if use_serial else None

    for attempt in range(max_retries + 1):
        rem = _remaining_budget_s()
        if rem is not None and rem <= 0.0:
            raise TimeoutError(f"{host}: source wall-clock budget exceeded")
        if host_lock is not None:
            acquired = host_lock.acquire(timeout=max(0.05, rem)) if rem is not None else host_lock.acquire()
            if not acquired:
                raise TimeoutError(f"{host}: source wall-clock budget exceeded waiting for host lock")
        try:
            with _RATE_LOCK:
                exhausted_msg = _HOST_EXHAUSTED.get(host)
            if exhausted_msg:
                raise RuntimeError(exhausted_msg)
            _pace_host(host)
            rem = _remaining_budget_s()
            if rem is not None and rem <= 0.0:
                raise TimeoutError(f"{host}: source wall-clock budget exceeded")
            eff_timeout = min(float(timeout), max(0.5, rem)) if rem is not None else float(timeout)
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=eff_timeout) as resp:
                    rem_hdr = resp.headers.get("X-RateLimit-Remaining")
                    if rem_hdr is not None:
                        try:
                            if int(rem_hdr) <= 2:
                                ra = _parse_retry_after(resp.headers)
                                _push_host_backoff(host, ra if ra is not None else 5.0)
                        except ValueError:
                            pass
                    body = resp.read().decode("utf-8", errors="replace")
                    if use_serial:
                        _mark_host_done(host)
                    return body
            except urllib.error.HTTPError as exc:
                last_exc = exc
                if exc.code == 429:
                    raw_ra = exc.headers.get("Retry-After") if exc.headers else None
                    body_snippet = ""
                    try:
                        body_snippet = exc.read().decode("utf-8", errors="replace")[:260]
                    except Exception:
                        pass
                    is_daily_cap = False
                    if raw_ra:
                        try:
                            if float(raw_ra) > 120.0:
                                is_daily_cap = True
                        except ValueError:
                            pass
                    if "insufficient budget" in body_snippet.lower():
                        is_daily_cap = True
                    if is_daily_cap:
                        msg = (
                            f"HTTP 429 daily budget exhausted (Retry-After={raw_ra or '?'}s; "
                            "set OPENALEX_API_KEY or wait for reset)"
                        )
                        with _RATE_LOCK:
                            _HOST_EXHAUSTED[host] = msg
                        raise RuntimeError(msg) from exc
                if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                    ra = _parse_retry_after(exc.headers)
                    backoff = ra if ra is not None else min(4.0 * (2 ** attempt), 16.0)
                    if host == "zenodo.org" and exc.code == 429:
                        backoff = max(backoff, 12.0)
                    rem_after = _remaining_budget_s()
                    if rem_after is not None and backoff + 1.0 >= rem_after:
                        raise TimeoutError(f"{host}: retry backoff ({backoff:.1f}s) exceeds remaining source budget") from exc
                    _push_host_backoff(host, backoff)
                    continue
                raise
            except (TimeoutError, socket.timeout, urllib.error.URLError) as exc:
                last_exc = exc
                if attempt < max_retries:
                    backoff = min(2.0 * (2 ** attempt), 8.0)
                    rem_after = _remaining_budget_s()
                    if rem_after is not None and backoff + 1.0 >= rem_after:
                        raise TimeoutError(f"{host}: retry backoff exceeds remaining source budget") from exc
                    _push_host_backoff(host, backoff)
                    continue
                raise
        finally:
            if host_lock is not None:
                host_lock.release()

    assert last_exc is not None
    raise last_exc


def strip_html(text: str) -> str:
    if not text:
        return ""
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = html_lib.unescape(clean)
    return re.sub(r"\s+", " ", clean).strip()


def reconstruct_openalex_abstract(inv_idx: dict[str, list[int]] | None, max_words: int = 240) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    pos_word: list[tuple[int, str]] = []
    for word, positions in inv_idx.items():
        if not isinstance(positions, list):
            continue
        for p in positions:
            if isinstance(p, int) and p < max_words:
                pos_word.append((p, word))
    pos_word.sort(key=lambda x: x[0])
    return " ".join(w for _, w in pos_word)


def key_tokens(text: str) -> list[str]:
    toks = [t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) >= 3 and t not in STOPWORDS]
    seen: set[str] = set()
    out: list[str] = []
    for t in toks:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def _word_set(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _word_matches_set(tok: str, words: set[str]) -> bool:
    if tok in words:
        return True
    if (tok + "s") in words or (tok + "es") in words:
        return True
    if len(tok) > 4 and tok.endswith("ies") and (tok[:-3] + "y") in words:
        return True
    if len(tok) > 4 and tok.endswith("y") and (tok[:-1] + "ies") in words:
        return True
    if len(tok) > 4 and tok.endswith("es") and tok[:-2] in words:
        return True
    if len(tok) > 3 and tok.endswith("s") and tok[:-1] in words:
        return True
    return False


def specific_tokens(tokens: list[str]) -> list[str]:
    return [t for t in tokens if t not in GENERIC_CIPHER_STOP_TERMS]


def specific_word_hits(tokens: list[str], text: str) -> list[str]:
    spec = specific_tokens(tokens)
    if not spec or not text:
        return []
    words = _word_set(text)
    return [t for t in spec if _word_matches_set(t, words)]


def token_overlap_ratio(query_toks: list[str], text: str) -> float:
    if not query_toks or not text:
        return 0.0
    words = _word_set(text)
    hits = sum(1 for t in query_toks if _word_matches_set(t, words))
    return hits / len(query_toks)


def sanitize_es_query(query: str, max_terms: int = 10) -> str:
    cleaned = re.sub(r"[\[\]\(\)\{\}:/\\\"'~^*?!+<>|=,;\-]+", " ", query)
    words = [w for w in cleaned.split() if w and w.upper() not in {"AND", "OR", "NOT", "TO"}]
    return " ".join(words[:max_terms]).strip()


def expand_cipher_queries(
    keywords: Sequence[str],
    title: str = "",
    synonym_queries: Sequence[str] | None = None,
    max_variants: int = 4,
) -> list[dict[str, str]]:
    """Build up to 4 targeted historical-cryptanalysis query variants."""
    variants: list[dict[str, str]] = []
    seen_sigs: set[tuple[str, ...]] = set()

    def _add(kind: str, q: str) -> bool:
        if len(variants) >= max_variants:
            return False
        q_clean = re.sub(r"\s+", " ", q).strip()
        toks = key_tokens(q_clean)
        if not q_clean or len(toks) < 2:
            return False
        sig = tuple(sorted(toks[:8]))
        if sig in seen_sigs:
            return False
        seen_sigs.add(sig)
        variants.append({"kind": kind, "query": q_clean})
        return True

    kw_str = " ".join(k.strip() for k in keywords if k and k.strip())
    primary = kw_str or title.strip()
    if primary:
        _add("primary", primary)

    all_toks = key_tokens(f"{kw_str} {title}")
    spec = specific_tokens(all_toks)
    if len(spec) >= 2:
        _add("cipher_focus", " ".join(spec[:5]) + " cipher")
        _add("decipherment_focus", " ".join(spec[:4]) + " decipherment")

    for idx, syn in enumerate(synonym_queries or [], start=1):
        _add(f"synonym_{idx}", syn)

    if len(variants) < max_variants and title.strip() and kw_str:
        _add("title_combined", f"{title.strip()} {kw_str}")

    return variants


def _disk_cache_disabled() -> bool:
    return bool(os.environ.get("HARVESTER_NO_DISK_CACHE") or os.environ.get("CODEBREAKER_NO_DISK_CACHE"))


def _cached_fetch(source: str, cache_key: str, fetcher) -> Any:
    key = (source, cache_key)
    with _MEM_CACHE_LOCK:
        if key in _MEM_CACHE:
            return _MEM_CACHE[key]
    disk_file = API_CACHE_DIR / f"{source}_{hashlib.sha256(cache_key.encode('utf-8')).hexdigest()[:20]}.json"
    if not _disk_cache_disabled() and disk_file.exists():
        try:
            if (time.time() - disk_file.stat().st_mtime) < API_CACHE_TTL_S:
                cached = json.loads(disk_file.read_text(encoding="utf-8"))
                with _MEM_CACHE_LOCK:
                    _MEM_CACHE[key] = cached
                return cached
        except Exception:
            pass
    res = fetcher()
    # Strictly fail-closed: never cache API errors
    if isinstance(res, list) and not any("error" in x for x in res):
        with _MEM_CACHE_LOCK:
            _MEM_CACHE[key] = res
        if not _disk_cache_disabled():
            try:
                API_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                disk_file.write_text(json.dumps(res), encoding="utf-8")
            except Exception:
                pass
    return res


def _score_cipher_record(
    q_toks: list[str],
    title: str,
    body: str,
    venue: str = "",
) -> tuple[bool, float, float, float, list[str], str]:
    """Precision-filtered historical-cipher scoop scorer requiring >= 2 specific title tokens."""
    spec_q = specific_tokens(q_toks)
    ov_t = token_overlap_ratio(q_toks, title)
    combined_body = f"{title} {venue} {body[:2000]}"
    ov_tb = token_overlap_ratio(q_toks, combined_body)
    spec_t_hits = specific_word_hits(q_toks, title)
    spec_tb_hits = specific_word_hits(q_toks, combined_body)
    spec_ov_t = len(spec_t_hits) / len(spec_q) if spec_q else 0.0
    spec_ov_tb = len(spec_tb_hits) / len(spec_q) if spec_q else 0.0

    has_res = bool(CRYPTO_RESOLUTION_RE.search(title) or CRYPTO_RESOLUTION_RE.search(f"{venue} {body[:2000]}"))
    is_crypto_venue = bool(re.search(r"\b(cryptologia|histcrypt)\b", f"{venue} {title} {body[:800]}", re.I))

    matched = (
        len(spec_t_hits) >= 2
        and (
            (spec_ov_t >= 0.45 and has_res)
            or (spec_ov_t >= 0.72 and len(spec_q) >= 2)
            or (spec_ov_t >= 0.34 and spec_ov_tb >= 0.68 and len(spec_q) >= 3 and (has_res or is_crypto_venue))
        )
    )
    # Only downgrade to partial if title explicitly marks it unsolved/survey without decipherment cue
    is_partial = bool(PARTIAL_RE.search(title) and not re.search(r"\b(decipher\w*|decrypt\w*|cracked|broken|solved|plaintext)\b", title, re.I))
    kind = "partial" if is_partial else "resolution"
    return matched, ov_t, max(ov_t, ov_tb), spec_ov_t, spec_t_hits, kind


def _build_openalex_or_query(
    variants: list[dict[str, str]],
    max_terms_per_clause: int = 4,
) -> tuple[str, list[tuple[str, str, list[str]]]]:
    clauses: list[str] = []
    seen_clauses: set[str] = set()
    parsed: list[tuple[str, str, list[str]]] = []
    for v in variants:
        vq = v["query"]
        vk = v["kind"]
        vt = key_tokens(vq)
        spec_terms = [t for t in vt if len(t) >= 3 and t not in GENERIC_CIPHER_STOP_TERMS]
        gen_terms = [t for t in vt if len(t) >= 3 and t in GENERIC_CIPHER_STOP_TERMS]
        terms = (spec_terms + gen_terms)[:max_terms_per_clause]
        if not terms:
            continue
        parsed.append((vk, vq, vt))
        clause = "(" + " AND ".join(terms) + ")" if len(terms) > 1 else terms[0]
        if clause not in seen_clauses:
            seen_clauses.add(clause)
            clauses.append(clause)
    return " OR ".join(clauses), parsed


def check_openalex_variants(
    variants: list[dict[str, str]],
    min_year: int = 0,
) -> list[dict[str, Any]]:
    expr, parsed_variants = _build_openalex_or_query(variants)
    if not expr:
        return []

    def _run() -> list[dict[str, Any]]:
        api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
        mailto = os.environ.get("OPENALEX_MAILTO", DEFAULT_MAILTO)
        params: dict[str, Any] = {
            "search": expr,
            "per-page": 25,
            "mailto": mailto,
            "select": "id,title,publication_year,doi,abstract_inverted_index,primary_location",
        }
        if api_key:
            params["api_key"] = api_key
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
        try:
            data = json.loads(http_get(url, timeout=DEFAULT_HTTP_TIMEOUT_S, accept="application/json"))
        except Exception as exc:
            return [{"source": "openalex", "query_kind": "batched_or", "error": str(exc)}]

        hits: list[dict[str, Any]] = []
        for w in data.get("results", []):
            title = (w.get("title") or "").strip()
            abstract = reconstruct_openalex_abstract(w.get("abstract_inverted_index"))
            year = int(w.get("publication_year") or 0)
            rec_url = w.get("doi") or w.get("id") or ""
            venue = str(((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "")
            if year and min_year and year < min_year:
                continue

            best: tuple[float, float, float, list[str], str, str, str] | None = None
            for vk, vq, vt in parsed_variants:
                matched, ov_t, ov_all, spec_ov_t, spec_hits, kind = _score_cipher_record(vt, title, abstract, venue)
                if matched:
                    cand = (spec_ov_t, ov_t, ov_all, spec_hits, vk, vq, kind)
                    if best is None or (cand[0], cand[1], cand[2]) > (best[0], best[1], best[2]):
                        best = cand
            if best is not None:
                spec_ov_t, ov_t, ov_all, spec_hits, vk, vq, kind = best
                hits.append({
                    "source": "openalex",
                    "query_kind": vk,
                    "matched_query": vq,
                    "title": title[:180],
                    "venue": venue[:100],
                    "year": year,
                    "url": rec_url,
                    "title_overlap": round(ov_t, 2),
                    "specific_title_overlap": round(spec_ov_t, 2),
                    "specific_title_hits": spec_hits,
                    "overlap": round(ov_all, 2),
                    "kind": kind,
                })
        return hits

    return _cached_fetch("openalex_crypto_v31", f"{expr}|{min_year}", _run)


def check_crossref(
    query: str,
    q_toks: list[str],
    min_year: int = 0,
    query_kind: str = "primary",
) -> list[dict[str, Any]]:
    clean_q = sanitize_es_query(query, max_terms=8)
    if not clean_q:
        return []

    def _run() -> list[dict[str, Any]]:
        mailto = os.environ.get("OPENALEX_MAILTO", DEFAULT_MAILTO)
        url = (
            "https://api.crossref.org/works?"
            + urllib.parse.urlencode({
                "query.bibliographic": clean_q,
                "rows": 8,
                "mailto": mailto,
                "select": "DOI,title,issued,abstract,URL,container-title",
            })
        )
        try:
            data = json.loads(http_get(url, timeout=DEFAULT_HTTP_TIMEOUT_S, accept="application/json"))
        except Exception as exc:
            return [{"source": "crossref", "query_kind": query_kind, "error": str(exc)}]

        hits: list[dict[str, Any]] = []
        for item in data.get("message", {}).get("items", []):
            titles = item.get("title") or []
            title = (titles[0] if titles else "").strip()
            containers = item.get("container-title") or []
            venue = (containers[0] if containers else "").strip()
            abstract = strip_html(item.get("abstract") or "")
            date_parts = (item.get("issued") or {}).get("date-parts") or [[0]]
            year = int(date_parts[0][0]) if date_parts and date_parts[0] and date_parts[0][0] else 0
            doi = item.get("DOI") or ""
            rec_url = f"https://doi.org/{doi}" if doi else (item.get("URL") or "")
            if year and min_year and year < min_year:
                continue

            matched, ov_t, ov_all, spec_ov_t, spec_hits, kind = _score_cipher_record(q_toks, title, abstract, venue)
            if matched:
                hits.append({
                    "source": "crossref",
                    "query_kind": query_kind,
                    "matched_query": query,
                    "title": title[:180],
                    "venue": venue[:100],
                    "year": year,
                    "url": rec_url,
                    "title_overlap": round(ov_t, 2),
                    "specific_title_overlap": round(spec_ov_t, 2),
                    "specific_title_hits": spec_hits,
                    "overlap": round(ov_all, 2),
                    "kind": kind,
                })
        return hits

    return _cached_fetch("crossref_crypto_v31", f"{clean_q}|{min_year}", _run)


def check_zenodo(
    query: str,
    q_toks: list[str],
    min_year: int = 0,
    query_kind: str = "primary",
) -> list[dict[str, Any]]:
    es_q = sanitize_es_query(query, max_terms=8)
    if not es_q:
        return []

    def _run() -> list[dict[str, Any]]:
        url = (
            "https://zenodo.org/api/records?"
            + urllib.parse.urlencode({"q": es_q, "size": 15, "sort": "bestmatch"})
        )
        try:
            data = json.loads(http_get(url, timeout=DEFAULT_HTTP_TIMEOUT_S, accept="application/json"))
        except Exception as exc:
            return [{"source": "zenodo", "query_kind": query_kind, "error": str(exc)}]

        hits: list[dict[str, Any]] = []
        for item in data.get("hits", {}).get("hits", []):
            meta = item.get("metadata") or {}
            title = (meta.get("title") or "").strip()
            desc = strip_html(meta.get("description") or "")
            pub_date = str(meta.get("publication_date") or "")
            year = int(pub_date[:4]) if len(pub_date) >= 4 and pub_date[:4].isdigit() else 0
            if year and min_year and year < min_year:
                continue
            doi = item.get("doi") or meta.get("doi") or ""
            links = item.get("links") or {}
            rec_url = links.get("self_html") or item.get("doi_url") or (f"https://doi.org/{doi}" if doi else "")

            matched, ov_t, ov_all, spec_ov_t, spec_hits, kind = _score_cipher_record(q_toks, title, desc, "Zenodo")
            if matched:
                hits.append({
                    "source": "zenodo",
                    "query_kind": query_kind,
                    "matched_query": query,
                    "title": title[:180],
                    "venue": "Zenodo",
                    "year": year,
                    "url": rec_url,
                    "title_overlap": round(ov_t, 2),
                    "specific_title_overlap": round(spec_ov_t, 2),
                    "specific_title_hits": spec_hits,
                    "overlap": round(ov_all, 2),
                    "kind": kind,
                })
        return hits

    return _cached_fetch("zenodo_crypto_v31", f"{es_q}|{min_year}", _run)


def _dedupe_hits(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str]] = set()
    out: list[dict[str, Any]] = []
    for h in sorted(
        hits,
        key=lambda x: (
            -float(x.get("specific_title_overlap", x.get("title_overlap", 0))),
            -float(x.get("overlap", 0)),
            -int(x.get("year", 0)),
        ),
    ):
        key = (
            (h.get("url") or "").strip().lower(),
            re.sub(r"\W+", "", (h.get("title") or "").lower())[:80],
        )
        if key in seen:
            continue
        seen.add(key)
        out.append(h)
    return out


def check_academic_literature(
    keywords: Sequence[str],
    title: str = "",
    min_year: int = 0,
    synonym_queries: Sequence[str] | None = None,
    source_budget_s: float = DEFAULT_SOURCE_BUDGET_S,
) -> dict[str, Any]:
    """Fail-closed academic scoop check across OpenAlex (4x OR), Crossref, and Zenodo."""
    t0 = time.monotonic()
    budget = max(0.05, float(source_budget_s))
    variants = expand_cipher_queries(keywords=keywords, title=title, synonym_queries=synonym_queries)
    if not variants:
        return {
            "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "expanded_queries": [],
            "verdict": "INCOMPLETE_CHECK",
            "elapsed_s": round(time.monotonic() - t0, 2),
            "resolution_hits": [],
            "partial_hits": [],
            "errors": ["academic_literature: insufficient query tokens (need >= 2 tokens)"],
        }

    results_by_source: dict[str, list[dict[str, Any]]] = {}
    results_lock = threading.Lock()
    deadline = t0 + budget

    def _run_source(source: str) -> None:
        _THREAD_STATE.deadline = deadline
        out: list[dict[str, Any]] = []
        try:
            if source == "openalex":
                out = check_openalex_variants(variants, min_year)
            else:
                for v in variants:
                    if time.monotonic() >= deadline:
                        out.append({
                            "source": source,
                            "query_kind": v["kind"],
                            "error": f"source wall-clock budget exceeded ({budget:.1f}s)",
                        })
                        break
                    vq = v["query"]
                    vk = v["kind"]
                    vt = key_tokens(vq)
                    if source == "crossref":
                        out.extend(check_crossref(vq, vt, min_year, vk))
                    elif source == "zenodo":
                        out.extend(check_zenodo(vq, vt, min_year, vk))
        except Exception as exc:
            out.append({"source": source, "query_kind": "runner", "error": str(exc)})
        finally:
            _THREAD_STATE.deadline = None
            with results_lock:
                results_by_source[source] = out

    sources = ("openalex", "crossref", "zenodo")
    threads: list[tuple[str, threading.Thread]] = []
    for src in sources:
        th = threading.Thread(target=_run_source, args=(src,), name=f"lit_scoop_{src}", daemon=True)
        th.start()
        threads.append((src, th))

    join_deadline = deadline + min(2.0, max(0.05, budget * 0.25))
    all_hits: list[dict[str, Any]] = []
    errors: list[str] = []
    for src, th in threads:
        rem = join_deadline - time.monotonic()
        th.join(timeout=max(0.0, rem))
        if th.is_alive():
            errors.append(f"{src}: source wall-clock timeout exceeded ({budget:.1f}s)")
            continue
        with results_lock:
            items = list(results_by_source.get(src, []))
        for item in items:
            if "error" in item:
                qk = item.get("query_kind")
                prefix = f"{item['source']}[{qk}]" if qk else item["source"]
                errors.append(f"{prefix}: {item['error']}")
            else:
                all_hits.append(item)

    res_hits = _dedupe_hits([h for h in all_hits if h.get("kind") == "resolution"])
    part_hits = _dedupe_hits([h for h in all_hits if h.get("kind") == "partial"])

    if res_hits:
        verdict = "SETTLED_OR_OVERLAP"
    elif errors:
        verdict = "INCOMPLETE_CHECK"
    elif part_hits:
        verdict = "PARTIAL_MATCH"
    else:
        verdict = "OPEN_CLEAR"

    return {
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expanded_queries": variants,
        "verdict": verdict,
        "elapsed_s": round(time.monotonic() - t0, 2),
        "source_budget_s": round(budget, 2),
        "resolution_hits": res_hits[:8],
        "partial_hits": part_hits[:8],
        "errors": errors,
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fail-closed academic literature scoop check for historical ciphers")
    ap.add_argument("--keywords", nargs="+", required=True, help="Author, recipient, year, archive, or shelfmark terms")
    ap.add_argument("--title", default="", help="Optional human-readable target name")
    ap.add_argument("--min-year", type=int, default=0, help="Ignore publications earlier than this year")
    ap.add_argument("--synonym", action="append", default=[], help="Optional extra query synonym")
    ap.add_argument(
        "--source-budget",
        type=float,
        default=DEFAULT_SOURCE_BUDGET_S,
        help="Hard per-source wall-clock budget in seconds (default: 35s)",
    )
    ap.add_argument("--json", dest="as_json", action="store_true")
    args = ap.parse_args(argv)

    res = check_academic_literature(
        keywords=args.keywords,
        title=args.title,
        min_year=args.min_year,
        synonym_queries=args.synonym,
        source_budget_s=args.source_budget,
    )
    if args.as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"[{res['verdict']}] ({res['elapsed_s']}s) queries={len(res['expanded_queries'])}")
        for h in res["resolution_hits"] + res["partial_hits"]:
            print(f"  - [{h['source']}|{h['kind']}|{h['year']}] {h['title']} ({h.get('venue','')}) :: {h['url']}")
        for e in res["errors"]:
            print(f"  ! error: {e}")

    if res["verdict"] == "SETTLED_OR_OVERLAP":
        return 2
    if res["verdict"] == "INCOMPLETE_CHECK":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
