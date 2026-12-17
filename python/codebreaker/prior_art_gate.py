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

REPO = "dbourdeau/cyphersolver"
DEFAULT_CATALOGUE = _PYTHON_DIR.parent / "data" / "cyphersolver" / "catalogue.json"
USER_AGENT = "codebreaker-prior-art-gate/1.0"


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


def _search_repo_items(repo: str, kind: str, terms: Sequence[str]) -> List[Dict[str, Any]]:
    """Search live GitHub issues or PRs (`kind` in {'pr', 'issue'}) across all states."""
    seen: Dict[int, Dict[str, Any]] = {}
    for term in terms:
        clean_term = term.strip()
        if not clean_term:
            continue
        q_str = f'repo:{repo} is:{kind} "{clean_term}"' if " " in clean_term else f"repo:{repo} is:{kind} {clean_term}"
        q_enc = urllib.parse.quote(q_str, safe="")
        data = _gh_api_json(f"search/issues?q={q_enc}&per_page=30")
        for item in data.get("items", []):
            num = int(item["number"])
            seen[num] = {
                "number": num,
                "state": item.get("state"),
                "title": item.get("title", ""),
                "url": item.get("html_url", ""),
                "matched_term": clean_term,
            }
    return [seen[k] for k in sorted(seen)]


def check_solve_page(catalogue_id: Optional[str]) -> Dict[str, Any]:
    """Check whether https://cyphersolver.com/solve/<id>.html is live (HTTP 200 = collision)."""
    if not catalogue_id:
        return {"checked": False, "url": None, "status": None, "exists": False}
    url = f"https://cyphersolver.com/solve/{catalogue_id}.html"
    # Use curl first on macOS/Linux so system keychain TLS certs always work reliably
    try:
        proc = subprocess.run(
            ["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-L", "--max-time", "15", "-A", USER_AGENT, url],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        code_str = proc.stdout.strip()
        if proc.returncode == 0 and code_str.isdigit() and int(code_str) >= 100:
            code = int(code_str)
            if code in (200, 404):
                return {"checked": True, "url": url, "status": code, "exists": code == 200}
            raise RuntimeError(f"Unexpected HTTP {code} checking {url}")
        curl_err = (proc.stderr or f"exit {proc.returncode} code={code_str}").strip()
    except FileNotFoundError:
        curl_err = "curl not found"

    # Fallback to stdlib urllib
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            code = int(resp.status)
            return {"checked": True, "url": url, "status": code, "exists": code == 200}
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"checked": True, "url": url, "status": 404, "exists": False}
        raise RuntimeError(f"Unexpected HTTP {exc.code} checking {url} (curl: {curl_err})") from exc
    except Exception as exc:
        raise RuntimeError(f"Network error checking {url} (curl: {curl_err}; urllib: {exc})") from exc


def load_catalogue_entry(catalogue_id: Optional[str], catalogue_path: Path) -> Optional[Dict[str, Any]]:
    if not catalogue_id or not catalogue_path.exists():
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

    # Fail closed immediately if ANY live check errored
    if result["errors"]:
        result["verdict"] = "BLOCKED_UNVERIFIED_NETWORK"
        result["safe_for_first_ever_claim"] = False
        return result

    has_live_collision = bool(
        result["targets_matches"]
        or result["pr_matches"]
        or result["issue_matches"]
        or (result["solve_page"] and result["solve_page"].get("exists"))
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
    }

    # 5. Catalogue metadata audit (fail-closed)
    entry = load_catalogue_entry(catalogue_id, catalogue_path)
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
    ap.add_argument("--receipt", type=Path, default=None, help="Write JSON clearance receipt to this path")
    ap.add_argument("--json", action="store_true", help="Emit full JSON to stdout")
    args = ap.parse_args(argv)

    res = run_prior_art_gate(
        catalogue_id=args.catalogue_id,
        keywords=args.keywords,
        catalogue_path=args.catalogue,
    )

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
        if res["solve_page"] and res["solve_page"].get("exists"):
            print(f"  [COLLISION] Live solve page HTTP 200: {res['solve_page']['url']}")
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
