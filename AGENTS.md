# CodeBreaker Repository Rules — Mandatory Gate 0 Prior-Art Protocol

Before transcribing, running a campaign, writing a report, or publishing ANY target as "unsolved", "unpublished", "unread", or a "first-ever crack":

1. **Run the fail-closed live prior-art gate FIRST (exit code MUST be `0`):**
   ```bash
   python3 python/codebreaker/prior_art_gate.py \
     --id <CATALOGUE_ID> \
     --keywords <author_surname> <year> <archive_or_shelfmark> \
     --receipt results/<target>/prior_art_clearance.json
   ```
2. **What the gate enforces (cannot be skipped):**
   - Full live `dbourdeau/cyphersolver` `targets/` Git Tree via Git Trees API (all `1,508+` folders; immune to 1,000-entry REST truncation).
   - Live `dbourdeau/cyphersolver` PRs (`state: all`) and Issues (`state: all`) across both ID and author/shelfmark keywords.
   - Live `https://cyphersolver.com/solve/<id>.html` HTTP check.
   - Fail-closed `audit_catalogue_entry(entry, live_check=...)` check (`OFFLINE_PRINT_CHECK_REQUIRED` and `PARTIAL_KEY_OR_GLOSS_ON_LEAF` hard-block novelty claims).
3. **If exit code is `2` (`BLOCKED_PRIOR_ART` / `BLOCKED_OFFLINE_PRINT`) or `3` (`BLOCKED_UNVERIFIED_NETWORK`):**
   - **STOP immediately.** Do NOT claim novelty, do NOT open a `cyphersolver` solution issue, and do NOT write `"unpublished"` or `"first-ever"` anywhere.
   - If you still want to run the target purely as a blind engine benchmark, mark it `BENCHMARK_ONLY` and cite every prior solution from the receipt upfront.

## Marignano edition (#2393)

At the start and close of every historical publication or document review for
this edition, run `uv run --offline --no-cache python -B tests/test_marignano_attribution.py`.
Report any failing credit, archive link, shelfmark, or scan check. This offline
check covers local publication consistency only.
