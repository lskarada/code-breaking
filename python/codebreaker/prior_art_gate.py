#!/usr/bin/env python3
"""Fail-closed live prior-art collision gate for historical cipher targets.

NEVER trusts cached `catalogue.json` `open` status or `results.json` alone.
Every novelty or "first-ever" target MUST pass ALL live checks before
transcription, compute investment, or public claims:

  1. Full live `dbourdeau/cyphersolver` `targets/` Git Tree via Git Trees API
     (scans ALL 1,508+ folders — immune to the 1,000-entry REST truncation bug).
  2. Live `dbourdeau/cyphersolver` Pull Requests (`state: all`) matching ID or keywords.
  3. Live `dbourdeau/cyphersolver` Issues (`state: all`) matching ID or keywords.
  4. Live `https://cyphersolver.com/solve/<id>.html` HTTP check (HTTP 200 = BLOCKED).
  5. Catalogue metadata audit (`audit_catalogue_entry`: reserved, outcome, known,
     correction_note, key_held, gloss/keyword on leaf, unchecked offline print).

Exit codes (fail-closed):
  0 -> CLEAR (all live checks succeeded, 0 collisions, 0 offline-print caveats)
  2 -> BLOCKED_PRIOR_ART or BLOCKED_OFFLINE_PRINT (DO NOT CLAIM NOVELTY)
  3 -> BLOCKED_UNVERIFIED_NETWORK (API/network failed — NEVER treat as open)
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Ensure `python/` is importable when run directly as a script
_THIS_DIR = Path(__file__).resolve().parent
_PYTHON_DIR = _THIS_DIR.parent
if str(_PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(_PYTHON_DIR))

from codebreaker.campaign import audit_catalogue_entry  # noqa: E402
from codebreaker.lit_scoop import check_academic_literature  # noqa: E402

REPO = "dbourdeau/cyphersolver"
DEFAULT_CATALOGUE = _PYTHON_DIR.parent / "data" / "cyphersolver" / "catalogue.json"
CATALOGUE_RAW_URL = f"https://raw.githubusercontent.com/{REPO}/main/catalogue.json"
CATALOGUE_MAX_AGE_S = 6 * 3600  # auto-refresh local catalogue.json if older than 6 hours
CATALOGUE_STALE_HARD_FAIL_S = 24 * 3600
USER_AGENT = "codebreaker-prior-art-gate/2.1"


def _gh_api_json(endpoint: str) -> Any:
    """Query GitHub API via `gh api` first, falling back to HTTPS urllib if `gh` is unavailable."""
    try:
        proc = subprocess.run(
            ["gh", "api", endpoint],
            capture_output=True,
            text=True,
            timeout=25,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout)
        gh_err = (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()
    except FileNotFoundError:
        gh_err = "gh binary not found"
    except Exception as exc:  # pragma: no cover
        gh_err = str(exc)

    # Unauthenticated HTTPS fallback (still fails closed on 403/network error)
    url = f"https://api.github.com/{endpoint.lstrip('/')}"
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        raise RuntimeError(f"GitHub API query failed for {endpoint} (gh: {gh_err}; https: {exc})") from exc


def fetch_live_targets_tree(repo: str = REPO) -> Tuple[str, List[str]]:
    """Fetch ALL folder names under `targets/` via Git Trees API (no 1,000-entry truncation)."""
    main_tree = _gh_api_json(f"repos/{repo}/git/trees/main")
    targets_sha = None
    for node in main_tree.get("tree", []):
        if node.get("path") == "targets" and node.get("type") == "tree":
            targets_sha = node.get("sha")
            break
    if not targets_sha:
        raise RuntimeError(f"Could not locate `targets` tree SHA in {repo}")

    t_tree = _gh_api_json(f"repos/{repo}/git/trees/{targets_sha}")
    if t_tree.get("truncated"):
        raise RuntimeError(f"`targets` tree response was truncated for SHA {targets_sha}; refusing partial scan")
    names = sorted(str(n.get("path", "")) for n in t_tree.get("tree", []) if n.get("path"))
    if len(names) < 100:
        raise RuntimeError(f"Suspiciously small targets tree ({len(names)} entries); refusing to pass")
    return targets_sha, names


def _search_repo_items(repo: str, kind: str, terms: Sequence[str], pace_seconds: float = 2.0) -> List[Dict[str, Any]]:
    """Search live GitHub issues or PRs (`kind` in {'pr', 'issue'}) across all states with rate-limit pacing."""
    seen: Dict[int, Dict[str, Any]] = {}
    clean_terms = [t.strip() for t in terms if t.strip()]
    for idx, clean_term in enumerate(clean_terms):
        if idx > 0 and pace_seconds > 0:
            time.sleep(pace_seconds)
        q_str = f'repo:{repo} is:{kind} "{clean_term}"' if " " in clean_term else f"repo:{repo} is:{kind} {clean_term}"
        q_enc = urllib.parse.quote(q_str, safe="")
        data = None
        last_exc: Optional[Exception] = None
        for attempt in range(3):
            try:
                data = _gh_api_json(f"search/issues?q={q_enc}&per_page=30")
                break
            except Exception as exc:
                last_exc = exc
                msg = str(exc).lower()
                if ("403" in msg or "rate limit" in msg or "secondary rate" in msg) and attempt < 2:
                    time.sleep(10.0 * (attempt + 1))
                    continue
                raise
        if data is None and last_exc is not None:
            raise last_exc
        for item in (data or {}).get("items", []):
            num = int(item["number"])
            seen[num] = {
                "number": num,
                "state": item.get("state"),
                "title": item.get("title", ""),
                "url": item.get("html_url", ""),
                "matched_term": clean_term,
            }
    return [seen[k] for k in sorted(seen)]


def classify_solve_page_html(status: int, html: str, url: str) -> Dict[str, Any]:
    """Fail-closed classifier for https://cyphersolver.com/solve/<id>.html responses."""
    if status == 404:
        return {
            "checked": True,
            "url": url,
            "status": 404,
            "exists": False,
            "page_state": "NOT_FOUND",
            "is_solved_collision": False,
            "title": None,
            "page_targets": [],
            "reason": "HTTP 404",
        }
    if status != 200:
        raise RuntimeError(f"Unexpected HTTP {status} checking {url}")

    title_m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", title_m.group(1))).strip() if title_m else ""
    main_m = re.search(r"<main[^>]*>(.*?)</main>", html, re.S | re.I)
    main_raw = main_m.group(1) if main_m else html
    main_clean = re.sub(r"<script.*?</script>|<style.*?</style>", " ", main_raw, flags=re.S | re.I)
    main_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", main_clean)).strip()
    main_low = main_text.lower()

    page_targets = sorted(set(re.findall(r"\btargets/([a-z0-9_.-]+)", main_low)))
    title_is_open = bool(re.search(r"(?:—|--|-)\s*help solve it\s*$", title, re.I))
    has_task = "task: help read unsolved catalogue no." in main_low
    has_wwi_unsolved = (
        "showed this message as unsolved" in main_low
        and "report a result" in main_low
    )

    base: Dict[str, Any] = {
        "checked": True,
        "url": url,
        "status": 200,
        "exists": True,
        "title": title,
        "page_targets": page_targets,
    }

    if not title_is_open or "has left the catalogue" in title.lower():
        return {
            **base,
            "page_state": "LEFT_CATALOGUE_OR_SOLVED",
            "is_solved_collision": True,
            "reason": f"Non-open title: {title[:120]}",
        }

    if (
        "being worked on." in main_low
        or "claimed: someone has said they are working on this cipher" in main_low
        or "someone is currently working on" in main_low
        or "currently claimed by" in main_low
    ):
        claim_m = re.search(r"(@[a-z0-9_-]+\s*,?\s*since\s*\d{4}-\d{2}-\d{2}[^\n]{0,100})", main_text, re.I)
        return {
            **base,
            "page_state": "CLAIMED_ON_PAGE",
            "is_solved_collision": True,
            "reason": f"Active soft claim on page: {claim_m.group(1).strip() if claim_m else 'Being worked on'}",
        }

    if (
        "in progress here." in main_low
        or "the project is already working on this cipher" in main_low
        or bool(page_targets)
    ):
        return {
            **base,
            "page_state": "IN_PROGRESS_TARGET",
            "is_solved_collision": True,
            "reason": f"Page cites active project target(s): {page_targets or ['in progress']}",
        }

    _prior_phrases = (
        "read from existing decipherment",
        "a partial proposal",
        "partial proposal only",
        "a proposed reading",
        "proposed reading",
        "read elsewhere",
        "already solved",
        "already deciphered",
        "already read",
        "dani-navarr0",
        "aureleindicia",
        "navarro leiva",
    )
    _matched_prior = next((p for p in _prior_phrases if p in main_low), None)
    _ext_gh_solver = re.search(
        r"github\.com/(?!dbourdeau/cyphersolver\b)[^\s\"'<>]+",
        main_low,
    )
    if _matched_prior or (
        _ext_gh_solver
        and any(w in main_low for w in ("what is known", "proposal", "solution", "solved", "commit", "decipher"))
    ):
        why = (
            f"Page records prior proposal/solution cue ({_matched_prior})"
            if _matched_prior
            else f"Page links external GitHub solver repo ({_ext_gh_solver.group(0)[:80]})"
        )
        return {
            **base,
            "page_state": "PRIOR_PROPOSAL_OR_SOLVED",
            "is_solved_collision": True,
            "reason": why,
        }

    outcome_m = re.search(r"outcome so far:\s*([^\n.]{1,120})", main_low)
    if outcome_m:
        outcome_val = outcome_m.group(1).strip()
        if not re.match(r"^(?:not yet attempted|open\b|none\b|unsolved\b)", outcome_val):
            return {
                **base,
                "page_state": "NON_OPEN_OUTCOME",
                "is_solved_collision": True,
                "reason": f"Non-open outcome on page: {outcome_val[:100]}",
            }

    if has_task or has_wwi_unsolved:
        return {
            **base,
            "page_state": "OPEN_CHALLENGE",
            "is_solved_collision": False,
            "reason": "Open help-solve-it challenge with no project target, claim, or prior proposal",
        }

    return {
        **base,
        "page_state": "AMBIGUOUS_HTTP_200",
        "is_solved_collision": True,
        "reason": "HTTP 200 missing open challenge markers (fail-closed)",
    }


def check_solve_page(catalogue_id: Optional[str]) -> Dict[str, Any]:
    """Check https://cyphersolver.com/solve/<id>.html and classify open vs solved/in-progress (fail-closed)."""
    if not catalogue_id:
        return {
            "checked": False,
            "url": None,
            "status": None,
            "exists": False,
            "page_state": "NOT_CHECKED",
            "is_solved_collision": False,
            "title": None,
            "page_targets": [],
            "reason": None,
        }
    url = f"https://cyphersolver.com/solve/{catalogue_id}.html"
    sentinel = "\n__CODEBREAKER_HTTP_CODE__:"
    # Use curl first on macOS/Linux so system keychain TLS certs always work reliably
    try:
        proc = subprocess.run(
            [
                "curl",
                "-sS",
                "-L",
                "--max-time",
                "15",
                "--max-filesize",
                "262144",
                "-A",
                USER_AGENT,
                "-w",
                f"{sentinel}%{{http_code}}",
                url,
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode == 0 and sentinel in proc.stdout:
            html, code_str = proc.stdout.rsplit(sentinel, 1)
            code_str = code_str.strip()
            if code_str.isdigit() and int(code_str) >= 100:
                return classify_solve_page_html(int(code_str), html[:131072], url)
        curl_err = (proc.stderr or f"exit {proc.returncode}").strip()
    except FileNotFoundError:
        curl_err = "curl not found"

    # Fallback to stdlib urllib
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            code = int(resp.status)
            html = resp.read(131072).decode("utf-8", errors="replace")
            return classify_solve_page_html(code, html, url)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return classify_solve_page_html(404, "", url)
        raise RuntimeError(f"Unexpected HTTP {exc.code} checking {url} (curl: {curl_err})") from exc
    except Exception as exc:
        raise RuntimeError(f"Network error checking {url} (curl: {curl_err}; urllib: {exc})") from exc


def refresh_live_catalogue(
    catalogue_path: Path = DEFAULT_CATALOGUE,
    *,
    max_age_s: float = CATALOGUE_MAX_AGE_S,
    force: bool = False,
    url: str = CATALOGUE_RAW_URL,
) -> Dict[str, Any]:
    """Download fresh live catalogue.json from dbourdeau/cyphersolver when missing or stale."""
    now = time.time()
    age_s: Optional[float] = None
    if catalogue_path.exists():
        age_s = max(0.0, now - catalogue_path.stat().st_mtime)
        if not force and age_s < max_age_s:
            return {"refreshed": False, "reason": "fresh_cache", "age_s": round(age_s, 1), "path": str(catalogue_path)}

    raw_bytes: Optional[bytes] = None
    curl_err = ""
    try:
        proc = subprocess.run(
            ["curl", "-sS", "-L", "--fail", "--max-time", "30", "-A", USER_AGENT, url],
            capture_output=True,
            timeout=35,
            check=False,
        )
        if proc.returncode == 0 and len(proc.stdout) > 1_000:
            raw_bytes = proc.stdout
        else:
            curl_err = (proc.stderr.decode("utf-8", errors="replace") or f"exit {proc.returncode}").strip()
    except FileNotFoundError:
        curl_err = "curl not found"

    if raw_bytes is None:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw_bytes = resp.read()
        except Exception as exc:
            raise RuntimeError(f"Failed refreshing live catalogue.json from {url} (curl: {curl_err}; urllib: {exc})") from exc

    parsed = json.loads(raw_bytes.decode("utf-8"))
    rows = parsed if isinstance(parsed, list) else parsed.get("entries", parsed.get("rows", []))
    if not isinstance(rows, list) or len(rows) < 1000:
        raise RuntimeError(f"Refreshed catalogue payload invalid (entries={len(rows) if isinstance(rows, list) else 'bad'})")

    catalogue_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = catalogue_path.with_suffix(".json.tmp")
    tmp_path.write_bytes(raw_bytes)
    tmp_path.replace(catalogue_path)
    return {"refreshed": True, "reason": "downloaded", "entries": len(rows), "path": str(catalogue_path)}


def load_catalogue_entry(
    catalogue_id: Optional[str],
    catalogue_path: Path,
    *,
    refresh_if_stale: bool = False,
    force_refresh: bool = False,
) -> Optional[Dict[str, Any]]:
    if not catalogue_id:
        return None
    if refresh_if_stale or force_refresh:
        try:
            refresh_live_catalogue(catalogue_path, force=force_refresh)
        except Exception:
            # Fail closed if cache is missing or older than 24h; allow slightly stale (<24h) fallback otherwise
            if not catalogue_path.exists():
                raise
            age_s = max(0.0, time.time() - catalogue_path.stat().st_mtime)
            if age_s > CATALOGUE_STALE_HARD_FAIL_S:
                raise
    if not catalogue_path.exists():
        return None
    raw = json.loads(catalogue_path.read_text(encoding="utf-8"))
    rows = raw if isinstance(raw, list) else raw.get("entries", raw.get("rows", []))
    for row in rows:
        if str(row.get("id")) == str(catalogue_id):
            return row
    return None


def _is_relevant_item(item: Dict[str, Any], catalogue_id: Optional[str], keywords: Sequence[str]) -> bool:
    """Filter pure GitHub PR/Issue number coincidences (e.g. PR #2393 unrelated to catalogue 2393)."""
    title_low = item.get("title", "").lower()
    term = str(item.get("matched_term", "")).lower()
    if catalogue_id and term == str(catalogue_id).lower():
        # Must explicitly reference the catalogue ID or any keyword in title, not just collide with PR number
        id_pat = re.compile(rf"(?:catalogue|cat\.?|#|id|\()\s*{re.escape(str(catalogue_id))}\b|\b{re.escape(str(catalogue_id))}\b")
        if id_pat.search(title_low):
            return True
        if any(k.lower() in title_low for k in keywords if len(k.strip()) >= 3):
            return True
        # If PR/issue number itself equals catalogue_id and title mentions neither ID nor keyword, ignore coincidence
        if str(item.get("number")) == str(catalogue_id):
            return False
    return True


def run_prior_art_gate(
    catalogue_id: Optional[str],
    keywords: Sequence[str],
    catalogue_path: Path = DEFAULT_CATALOGUE,
    repo: str = REPO,
    cached_tree: Optional[Tuple[str, List[str]]] = None,
    include_literature: bool = True,
    lit_min_year: int = 0,
    lit_synonyms: Optional[Sequence[str]] = None,
    refresh_catalogue: bool = False,
    force_refresh_catalogue: bool = False,
) -> Dict[str, Any]:
    """Execute full fail-closed live prior-art clearance check."""
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    clean_kws = [k.strip() for k in keywords if k.strip()]
    if not catalogue_id and not clean_kws:
        raise ValueError("Provide at least --id or one --keywords term")

    result: Dict[str, Any] = {
        "checked_at_utc": now_utc,
        "repo": repo,
        "catalogue_id": catalogue_id,
        "keywords": clean_kws,
        "verdict": "BLOCKED_UNVERIFIED_NETWORK",
        "safe_for_first_ever_claim": False,
        "targets_tree_sha": None,
        "targets_tree_count": 0,
        "targets_matches": [],
        "pr_matches": [],
        "issue_matches": [],
        "solve_page": None,
        "academic_literature": None,
        "catalogue_audit": None,
        "errors": [],
    }

    # 1. Full live targets/ Git Tree
    try:
        tree_sha, target_names = cached_tree if cached_tree is not None else fetch_live_targets_tree(repo)
        result["targets_tree_sha"] = tree_sha
        result["targets_tree_count"] = len(target_names)
        tree_terms = ([str(catalogue_id)] if catalogue_id else []) + clean_kws
        for name in target_names:
            low = name.lower()
            if any(t.lower() in low for t in tree_terms if len(t) >= 3):
                result["targets_matches"].append(name)
    except Exception as exc:
        result["errors"].append(f"targets_tree: {exc}")

    # 2 & 3. Live PR & Issue searches (ID + keywords)
    search_terms: List[str] = []
    if catalogue_id:
        search_terms.append(f"catalogue {catalogue_id}")
        search_terms.append(str(catalogue_id))
    search_terms.extend(clean_kws)

    try:
        prs = _search_repo_items(repo, "pr", search_terms)
        result["pr_matches"] = [p for p in prs if _is_relevant_item(p, catalogue_id, clean_kws)]
    except Exception as exc:
        result["errors"].append(f"pr_search: {exc}")

    try:
        issues = _search_repo_items(repo, "issue", search_terms)
        result["issue_matches"] = [i for i in issues if _is_relevant_item(i, catalogue_id, clean_kws)]
    except Exception as exc:
        result["errors"].append(f"issue_search: {exc}")

    # 4. Live cyphersolver.com/solve/<id>.html check
    try:
        result["solve_page"] = check_solve_page(catalogue_id)
    except Exception as exc:
        result["errors"].append(f"solve_page: {exc}")

    # 5. Live catalogue entry load (auto-refreshing stale cache when enabled) + academic literature scoop
    entry: Optional[Dict[str, Any]] = None
    try:
        if refresh_catalogue or force_refresh_catalogue:
            entry = load_catalogue_entry(
                catalogue_id,
                catalogue_path,
                refresh_if_stale=refresh_catalogue,
                force_refresh=force_refresh_catalogue,
            )
        else:
            entry = load_catalogue_entry(catalogue_id, catalogue_path)
    except Exception as exc:
        result["errors"].append(f"catalogue_sync: {exc}")
    entry_title = str((entry or {}).get("title") or "").strip()
    lit_collision = False
    if include_literature:
        try:
            lit_res = check_academic_literature(
                keywords=clean_kws,
                title=entry_title,
                min_year=lit_min_year,
                synonym_queries=lit_synonyms,
            )
            result["academic_literature"] = lit_res
            if lit_res.get("verdict") == "INCOMPLETE_CHECK":
                for err in lit_res.get("errors") or ["incomplete academic literature check"]:
                    result["errors"].append(f"academic_literature: {err}")
            elif lit_res.get("verdict") == "SETTLED_OR_OVERLAP":
                lit_collision = True
        except Exception as exc:
            result["errors"].append(f"academic_literature: {exc}")

    # Fail closed immediately if ANY live check errored
    if result["errors"]:
        result["verdict"] = "BLOCKED_UNVERIFIED_NETWORK"
        result["safe_for_first_ever_claim"] = False
        return result

    solve_page_collision = bool(result["solve_page"] and result["solve_page"].get("is_solved_collision"))
    has_live_collision = bool(
        result["targets_matches"]
        or result["pr_matches"]
        or result["issue_matches"]
        or solve_page_collision
        or lit_collision
    )

    live_summary = {
        "verdict": "BLOCKED_PRIOR_ART" if has_live_collision else "CLEAR",
        "checked_at_utc": now_utc,
        "targets_tree_sha": result["targets_tree_sha"],
        "targets_tree_count": result["targets_tree_count"],
        "targets_matches": result["targets_matches"],
        "pr_matches": result["pr_matches"],
        "issue_matches": result["issue_matches"],
        "solve_page_200": bool(result["solve_page"] and result["solve_page"].get("exists")),
        "solve_page_state": result["solve_page"].get("page_state") if result["solve_page"] else None,
        "solve_page_collision": solve_page_collision,
        "academic_literature_verdict": (result["academic_literature"] or {}).get("verdict"),
        "academic_literature_hits": (result["academic_literature"] or {}).get("resolution_hits", []),
    }

    # 6. Catalogue metadata audit (fail-closed)
    if entry is None:
        entry = {"id": catalogue_id, "title": " ".join(clean_kws), "vetting": {"verdict": "open"}}
    cat_aud = audit_catalogue_entry(entry, live_check=live_summary)
    result["catalogue_audit"] = cat_aud

    if has_live_collision:
        result["verdict"] = "BLOCKED_PRIOR_ART"
        result["safe_for_first_ever_claim"] = False
    elif not cat_aud["safe_for_blind_claim"]:
        result["verdict"] = cat_aud["clearance"]
        result["safe_for_first_ever_claim"] = False
    else:
        result["verdict"] = "CLEAR"
        result["safe_for_first_ever_claim"] = True

    return result


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Fail-closed live prior-art collision gate")
    ap.add_argument("--id", dest="catalogue_id", default=None, help="Catalogue numeric ID (e.g. 2393)")
    ap.add_argument("--keywords", nargs="*", default=[], help="Author, archive, shelfmark, or year keywords")
    ap.add_argument("--catalogue", type=Path, default=DEFAULT_CATALOGUE, help="Path to local catalogue.json (optional)")
    ap.add_argument("--refresh-catalogue", action="store_true", help="Force immediate download of live catalogue.json")
    ap.add_argument("--no-refresh-catalogue", action="store_true", help="Disable 6-hour auto-refresh of local catalogue.json")
    ap.add_argument("--tree-cache", type=Path, default=None, help="Optional JSON cache path for live targets/ tree within a sweep")
    ap.add_argument("--skip-literature", action="store_true", help="Skip academic Crossref/OpenAlex/Zenodo scoop layer")
    ap.add_argument("--lit-min-year", type=int, default=0, help="Ignore academic publications earlier than this year")
    ap.add_argument("--lit-synonym", action="append", default=[], help="Optional extra academic query synonym")
    ap.add_argument("--receipt", type=Path, default=None, help="Write JSON clearance receipt to this path")
    ap.add_argument("--json", action="store_true", help="Emit full JSON to stdout")
    args = ap.parse_args(argv)

    cached_tree: Optional[Tuple[str, List[str]]] = None
    if args.tree_cache and args.tree_cache.exists():
        try:
            tc = json.loads(args.tree_cache.read_text(encoding="utf-8"))
            if isinstance(tc.get("sha"), str) and isinstance(tc.get("names"), list) and len(tc["names"]) >= 100:
                cached_tree = (tc["sha"], tc["names"])
        except Exception:
            cached_tree = None

    res = run_prior_art_gate(
        catalogue_id=args.catalogue_id,
        keywords=args.keywords,
        catalogue_path=args.catalogue,
        cached_tree=cached_tree,
        include_literature=not args.skip_literature,
        lit_min_year=args.lit_min_year,
        lit_synonyms=args.lit_synonym,
        refresh_catalogue=(not args.no_refresh_catalogue) and (args.catalogue == DEFAULT_CATALOGUE),
        force_refresh_catalogue=args.refresh_catalogue,
    )

    if args.tree_cache and cached_tree is None and res.get("targets_tree_sha") and res.get("targets_tree_count", 0) >= 100:
        try:
            sha, names = fetch_live_targets_tree(REPO)
            args.tree_cache.parent.mkdir(parents=True, exist_ok=True)
            args.tree_cache.write_text(json.dumps({"sha": sha, "names": names}, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    if args.receipt:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"VERDICT: {res['verdict']} | safe_for_first_ever_claim={res['safe_for_first_ever_claim']}")
        print(f"Checked: {res['checked_at_utc']} | targets_tree={res['targets_tree_count']} ({str(res['targets_tree_sha'])[:10]})")
        if res["targets_matches"]:
            print(f"  [COLLISION] targets/: {res['targets_matches'][:10]}")
        if res["pr_matches"]:
            print(f"  [COLLISION] PRs ({len(res['pr_matches'])}): " + "; ".join(f"#{p['number']} {p['title'][:65]}" for p in res["pr_matches"][:5]))
        if res["issue_matches"]:
            print(f"  [COLLISION] Issues ({len(res['issue_matches'])}): " + "; ".join(f"#{i['number']} {i['title'][:65]}" for i in res["issue_matches"][:5]))
        if res["solve_page"] and res["solve_page"].get("is_solved_collision"):
            print(
                f"  [COLLISION] Solve page {res['solve_page'].get('page_state')}: "
                f"{res['solve_page']['url']} ({res['solve_page'].get('reason')})"
            )
        elif res["solve_page"] and res["solve_page"].get("exists"):
            print(f"  [OPEN PAGE] Solve page {res['solve_page'].get('page_state')}: {res['solve_page']['url']}")
        lit = res.get("academic_literature")
        if lit and lit.get("resolution_hits"):
            print(
                f"  [COLLISION] Academic literature ({len(lit['resolution_hits'])}): "
                + "; ".join(f"[{h['source']}|{h['year']}] {h['title'][:65]}" for h in lit["resolution_hits"][:3])
            )
        elif lit and lit.get("partial_hits"):
            print(f"  [PARTIAL LIT] Academic literature ({len(lit['partial_hits'])} partial mentions)")
        if res["catalogue_audit"] and res["catalogue_audit"].get("flags"):
            print(f"  [AUDIT FLAGS] {res['catalogue_audit']['flags']}")
        if res["errors"]:
            print(f"  [NETWORK/API ERRORS] {res['errors']}")

    if res["verdict"] == "CLEAR":
        return 0
    if res["verdict"] == "BLOCKED_UNVERIFIED_NETWORK":
        return 3
    return 2


if __name__ == "__main__":
    sys.exit(main())
