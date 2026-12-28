# CodeBreaker Repository Rules — Mandatory Gate 0 & Option A Priority Protocol

## 1. Mandatory Gate 0 Prior-Art Protocol (Fail-Closed)

Before transcribing, running a campaign, writing a report, or publishing ANY target as "unsolved", "unpublished", "unread", or a "first-ever crack":

1. **Run the fail-closed live prior-art gate FIRST (exit code MUST be `0`):**
   ```bash
   python3 python/codebreaker/prior_art_gate.py \
     --id <CATALOGUE_ID> \
     --keywords <author_surname> <year> <archive_or_shelfmark> \
     --receipt results/<target>/prior_art_clearance.json
   ```
2. **What the gate enforces (cannot be skipped):**
   - Auto-refreshes local `data/cyphersolver/catalogue.json` whenever it is `> 6h` old (fail-closed if missing or `> 24h` stale).
   - Full live `dbourdeau/cyphersolver` `targets/` Git Tree via Git Trees API (all `2,100+` folders; immune to 1,000-entry REST truncation).
   - Live `dbourdeau/cyphersolver` PRs (`state: all`) and Issues (`state: all`) across both ID and author/shelfmark keywords.
   - Live `https://cyphersolver.com/solve/<id>.html` fail-closed HTML state classification (blocking `LEFT_CATALOGUE_OR_SOLVED`, `IN_PROGRESS_TARGET`, `CLAIMED_ON_PAGE`, `PRIOR_PROPOSAL_OR_SOLVED` including `"a proposed reading"`, `"read elsewhere"`, and external GitHub solver repos like `Dani-Navarr0` / `aureleindicia`).
   - Live academic literature scoop check (`lit_scoop.py`: OpenAlex 4× OR, Crossref, Zenodo).
   - Fail-closed `audit_catalogue_entry(entry, live_check=...)` check (`OFFLINE_PRINT_CHECK_REQUIRED`, `PARTIAL_KEY_OR_GLOSS_ON_LEAF`, external prior-art leaks in `known`/`why`/`score_note`/`status`/`open`, `outcome`, and active catalogue claims hard-block novelty claims).
3. **If exit code is `2` (`BLOCKED_PRIOR_ART` / `BLOCKED_OFFLINE_PRINT` / `ALREADY_PUBLISHED` / `ALREADY_SOLVED_ELSEWHERE`) or `3` (`BLOCKED_UNVERIFIED_NETWORK`):**
   - **STOP immediately.** Do NOT claim novelty, do NOT open a `cyphersolver` solution issue, and do NOT write `"unpublished"` or `"first-ever"` anywhere.
   - If you still want to run the target purely as a blind engine benchmark, mark it `BENCHMARK_ONLY` and cite every prior solution from the receipt upfront.

## 2. Option A Publishing Protocol — Instant Priority Stamp, Launch Later

Decouple **claiming priority** from **heavy flagship polish** so real cracks never stall on disk and get sniped:

- **Stage 1 — Instant Priority Stamp Bar (~5–10 minutes post-crack):**
  1. Fresh live Gate-0 receipt (`exit 0`, fresh `< 6h` `catalogue.json`).
  2. Deterministic `0`-unmapped replay of the verbatim transcription into coherent, grammatical sentences in the target language (zero manual post-editing of raw decrypt).
  3. Lightweight anti-hallucination gate: `n = 50` matched nulls with `Z >= 5.0` (`50/50`) **OR** unmistakable grammatical natural-language prose (`>= 80%` real words). **Do NOT let bidirectional split-half LOO (`Z >= 4.0`) block clearly readable short texts (`N < 200`).** Reserve heavy pre-claim LOO + 500-null gating strictly for ambiguous/short (`N < 60`) fragments or unknown-script moonshots with real hallucination risk.
  4. Full-PDF physical audit: open and inspect *every* page of the primary scan/PDF (never miss verso/postscript pages), record exact SHA-256 + official URL, and drop any unverified external key-table labels.
  5. **Immediate two-step timestamp lock (PRE-AUTHORIZED for verified 100% cracks — execute automatically without waiting for confirmation unless the user's active prompt explicitly forbids external pushes/posts):**
     - **Hard eligibility bar for auto-claim:** Must pass ALL of items 1–4 above (fresh live Gate-0 with `0` real collisions, `100%` / `0`-unmapped deterministic `repro.py` replay into coherent prose, Stage-1 anti-hallucination bar, and full-PDF physical audit). Never auto-submit partial readings, unverified fragments, or Gate-0-blocked targets.
     - **(a)** Commit & push minimal verified bundle (`transcript`, `key.json`, `DECODED.md`, `repro.py`) + git tag to `lskarada/code-breaking`.
     - **(b)** File a complete `Solution:` issue on `dbourdeau/cyphersolver` (all 6 `CONTRIBUTING.md` fields — never use `Working on:` soft claims).
     - *(Still confirm before X/HN launch posts, non-crack PRs, or paid compute.)*
- **Stage 2 — Flagship Launch Polish (Only *After* Stage 1 Priority Is Locked):**
  - Run `n = 500` matched nulls, 5/6-language controls, hostile Gate-5 review, Zenodo DOI zip, and X / HN launch posts *after* Stage 1 is timestamped (linking the live `cyphersolver.com` proof page once merged).
- **Target Selection Hygiene:** Avoid crowded fast-sweep pools (*Le Figaro* personal ads, CAW-WBH Soviet `SALAMBO`/`SWET`/`Kopp`, trivial postcards); prioritize higher-barrier archival ciphers (early-modern syllabaries, multi-page PDFs, numeric tables, encrypted books).

## 3. Marignano edition (#2393)

At the start and close of every historical publication or document review for
this edition, run `uv run --offline --no-cache python -B tests/test_marignano_attribution.py`.
Report any failing credit, archive link, shelfmark, or scan check. This offline
check covers local publication consistency only.
