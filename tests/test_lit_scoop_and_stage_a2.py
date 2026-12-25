#!/usr/bin/env python3
"""Offline golden recall, zero-FPR, prior-art gate, and Stage A2 handoff tests for CodeBreaker."""
from __future__ import annotations

import io
import json
import os
import sys
import unittest
import urllib.error
import urllib.parse
from email.message import Message
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PYTHON_DIR = ROOT / "python"
if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

import codebreaker.lit_scoop as ls
import codebreaker.prior_art_gate as pag
import codebreaker.stage_a2_handoff as a2


def _http_429(url: str, retry_after: str = "3600", body: str = '{"error":"insufficient budget"}') -> urllib.error.HTTPError:
    hdrs = Message()
    hdrs["Retry-After"] = retry_after
    return urllib.error.HTTPError(url, 429, "Too Many Requests", hdrs, io.BytesIO(body.encode("utf-8")))


class TestCodeBreakerLitScoopAndStageA2(unittest.TestCase):
    def setUp(self) -> None:
        ls.reset_state()
        os.environ["CODEBREAKER_NO_DISK_CACHE"] = "1"

    def test_openalex_4x_or_batching_and_cryptologia_recall(self) -> None:
        oa_urls: list[str] = []
        oa_payload = {
            "results": [
                {
                    "id": "https://openalex.org/W4320001",
                    "title": "Deciphering Mary Stuart's lost letters from 1578–1584",
                    "publication_year": 2023,
                    "doi": "https://doi.org/10.1080/01611194.2022.2160677",
                    "primary_location": {"source": {"display_name": "Cryptologia"}},
                    "abstract_inverted_index": {
                        "We": [0], "decipher": [1], "57": [2], "encrypted": [3], "letters": [4],
                        "of": [5], "Mary": [6], "Stuart": [7], "Castelnau": [8], "BnF": [9],
                    },
                }
            ]
        }

        def fake_get(url: str, timeout: int = 25, accept: str = "application/json", max_retries: int = 2) -> str:
            if "openalex.org" in url:
                oa_urls.append(url)
                return json.dumps(oa_payload)
            if "crossref.org" in url:
                return json.dumps({"message": {"items": []}})
            if "zenodo.org" in url:
                return json.dumps({"hits": {"hits": []}})
            return ""

        with (
            mock.patch.dict(os.environ, {"OPENALEX_API_KEY": "cb-key-1", "OPENALEX_MAILTO": "cb@example.org"}),
            mock.patch.object(ls, "http_get", side_effect=fake_get),
        ):
            res = ls.check_academic_literature(
                keywords=["Mary", "Stuart", "Castelnau", "1578", "BnF"],
                title="Mary Stuart Castelnau correspondence",
                synonym_queries=["Mary Queen of Scots 1578 1584 cipher"],
            )

        self.assertGreaterEqual(len(res["expanded_queries"]), 3)
        self.assertEqual(len(oa_urls), 1)
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(oa_urls[0]).query)
        self.assertEqual(qs["api_key"], ["cb-key-1"])
        self.assertEqual(qs["mailto"], ["cb@example.org"])
        self.assertIn(" OR ", qs["search"][0])
        self.assertEqual(res["verdict"], "SETTLED_OR_OVERLAP")
        self.assertEqual(res["resolution_hits"][0]["venue"], "Cryptologia")

    def test_golden_cipher_scoops_100pct_recall_and_unrelated_zero_fpr(self) -> None:
        true_scoops = [
            (
                "charles_v_1547_histcrypt",
                "crossref",
                json.dumps({
                    "message": {
                        "items": [{
                            "DOI": "10.3384/ecp195010",
                            "title": ["Breaking Charles V's 1547 Encrypted Letter to Saint-Mauris in Nancy"],
                            "container-title": ["Proceedings of HistoCrypt 2023"],
                            "issued": {"date-parts": [[2023]]},
                            "abstract": "We present the full decipherment and reconstructed key of Charles V's 1547 letter.",
                        }]
                    }
                }),
                ["Charles", "1547", "Saint-Mauris", "Nancy"],
            ),
            (
                "borg_cipher_zenodo",
                "zenodo",
                json.dumps({
                    "hits": {
                        "hits": [{
                            "id": 8881001,
                            "doi": "10.5281/zenodo.8881001",
                            "links": {"self_html": "https://zenodo.org/records/8881001"},
                            "metadata": {
                                "title": "Complete Decipherment and Critical Edition of the 1515 Marignano Mediceo Dispatch",
                                "publication_date": "2026-12-18",
                                "description": "Full plaintext transcription and key table for MAP CXXXVII doc. 666.",
                            },
                        }]
                    }
                }),
                ["Marignano", "1515", "Mediceo", "CXXXVII"],
            ),
        ]

        for label, src, payload, kws in true_scoops:
            with self.subTest(case=label):
                ls.reset_state()

                def fake_get(url: str, timeout: int = 25, accept: str = "application/json", max_retries: int = 2) -> str:
                    if src == "crossref" and "crossref.org" in url:
                        return payload
                    if src == "zenodo" and "zenodo.org" in url:
                        return payload
                    if "openalex.org" in url:
                        return json.dumps({"results": []})
                    if "crossref.org" in url:
                        return json.dumps({"message": {"items": []}})
                    return json.dumps({"hits": {"hits": []}})

                with mock.patch.object(ls, "http_get", side_effect=fake_get):
                    res = ls.check_academic_literature(keywords=kws)
                self.assertEqual(res["verdict"], "SETTLED_OR_OVERLAP", f"Missed true scoop {label}: {res}")
                self.assertTrue(all(len(h["specific_title_hits"]) >= 2 for h in res["resolution_hits"]))

        # Unrelated generic historical cipher papers -> 0% FPR
        false_positives = [
            (
                "generic_16c_italian_nomenclator",
                "Cryptanalysis of a Sixteenth-Century Italian Diplomatic Nomenclator Cipher",
                "We decipher a Renaissance Italian diplomatic letter using automated homophonic substitution.",
                ["1575", "Naples", "Mondejar", "Philip", "Simancas"],
            ),
            (
                "single_year_only_1575_venice",
                "Deciphering a 1575 Italian Diplomatic Cipher from Venice",
                "We recover the plaintext of a 1575 Venetian encrypted letter.",
                ["1575", "Naples", "Mondejar", "Philip", "Simancas"],
            ),
            (
                "generic_ww2_resistance_cipher",
                "Breaking World War French Resistance Encrypted Messages via Automated Cryptanalysis",
                "We study homophonic and transposition ciphers used in wartime French messages.",
                ["Gourmette", "1944", "BCRA", "9312"],
            ),
        ]

        for label, fp_title, fp_desc, kws in false_positives:
            with self.subTest(fp=label):
                ls.reset_state()
                z_payload = json.dumps({
                    "hits": {
                        "hits": [{
                            "id": 777001,
                            "doi": "10.5281/zenodo.777001",
                            "links": {"self_html": "https://zenodo.org/records/777001"},
                            "metadata": {
                                "title": fp_title,
                                "publication_date": "2025-05-01",
                                "description": fp_desc,
                            },
                        }]
                    }
                })
                with mock.patch.object(ls, "http_get", return_value=z_payload):
                    hits = ls.check_zenodo(" ".join(kws), ls.key_tokens(" ".join(kws)), 0, "primary")
                self.assertEqual(hits, [], f"False positive triggered on {label}: {hits}")

    def test_429_daily_budget_breaker_and_prior_art_gate_exit_codes(self) -> None:
        urlopen_calls = 0

        def fake_urlopen(req, timeout=20):
            nonlocal urlopen_calls
            urlopen_calls += 1
            raise _http_429(req.full_url, retry_after="86400")

        with mock.patch.object(ls.urllib.request, "urlopen", side_effect=fake_urlopen):
            with self.assertRaises(RuntimeError):
                ls.http_get("https://api.openalex.org/works?search=marignano", max_retries=2)
            with self.assertRaises(RuntimeError):
                ls.http_get("https://api.openalex.org/works?search=gourmette", max_retries=2)
        self.assertEqual(urlopen_calls, 1)

        # prior_art_gate exit code preservation:
        # 0 = CLEAR, 2 = BLOCKED_PRIOR_ART (academic scoop even if cyphersolver is clear), 3 = BLOCKED_UNVERIFIED_NETWORK
        open_solve_page = {
            "checked": True,
            "url": "https://cyphersolver.com/solve/99999.html",
            "status": 404,
            "exists": False,
            "page_state": "NOT_FOUND",
            "is_solved_collision": False,
            "title": None,
            "page_targets": [],
            "reason": "HTTP 404",
        }
        fake_tree = ("deadbeef1234", [f"target_{i:04d}" for i in range(150)])

        with (
            mock.patch.object(pag, "fetch_live_targets_tree", return_value=fake_tree),
            mock.patch.object(pag, "_search_repo_items", return_value=[]),
            mock.patch.object(pag, "check_solve_page", return_value=open_solve_page),
            mock.patch.object(pag, "load_catalogue_entry", return_value=None),
        ):
            # (a) Academic CLEAR -> exit 0
            with mock.patch.object(
                pag,
                "check_academic_literature",
                return_value={"verdict": "OPEN_CLEAR", "resolution_hits": [], "partial_hits": [], "errors": []},
            ):
                rc0 = pag.main(["--id", "99999", "--keywords", "Mondejar", "Naples", "1575", "--json"])
            self.assertEqual(rc0, 0)

            # (b) Academic Cryptologia/Zenodo scoop -> exit 2 (BLOCKED_PRIOR_ART)
            with mock.patch.object(
                pag,
                "check_academic_literature",
                return_value={
                    "verdict": "SETTLED_OR_OVERLAP",
                    "resolution_hits": [{"source": "crossref", "year": 2024, "title": "Deciphered", "url": "https://doi.org/10.1/x"}],
                    "partial_hits": [],
                    "errors": [],
                },
            ):
                rc2 = pag.main(["--id", "99999", "--keywords", "Mondejar", "Naples", "1575"])
            self.assertEqual(rc2, 2)

            # (c) Academic INCOMPLETE_CHECK (429/timeout) -> exit 3 (BLOCKED_UNVERIFIED_NETWORK)
            with mock.patch.object(
                pag,
                "check_academic_literature",
                return_value={
                    "verdict": "INCOMPLETE_CHECK",
                    "resolution_hits": [],
                    "partial_hits": [],
                    "errors": ["openalex[batched_or]: HTTP 429 daily budget exhausted"],
                },
            ):
                rc3 = pag.main(["--id", "99999", "--keywords", "Mondejar", "Naples", "1575"])
            self.assertEqual(rc3, 3)

    def test_stage_a2_handoff_uses_real_falsified_ledger_with_zero_log_or_narrative_leak(self) -> None:
        ledger_path = ROOT / "data" / "wave7" / "falsified_ledger.json"
        if not ledger_path.exists():
            self.skipTest("data/wave7/falsified_ledger.json not present")

        # M2 was killed at pre-burn synthetic recoverability gate -> must NOT escalate
        m2 = a2.extract_falsified_ledger_entry(ledger_path, catalogue_id=11282)
        ok_m2, reason_m2 = a2.should_escalate_cipher_a2(m2, enable_stage_a2=True)
        self.assertFalse(ok_m2)
        self.assertEqual(reason_m2, "failed_preburn_synthetic_recoverability_gate")

        # M1 Gourmette: opt-in False skips, opt-in True qualifies, prompt strips evidence_files & log paths
        m1 = a2.extract_falsified_ledger_entry(ledger_path, target_id="M1_gourmette_6106")
        ok_off, _ = a2.should_escalate_cipher_a2(m1, enable_stage_a2=False)
        self.assertFalse(ok_off)
        ok_on, reason_on = a2.should_escalate_cipher_a2(m1, enable_stage_a2=True)
        self.assertTrue(ok_on, reason_on)

        sample_ct = "ABCDE FGHIJ KLMNO PQRST UVWXY ZABCD EFGHI JKLMN OPQRS TUVWX"
        pkt = a2.build_cipher_stage_a2_prompt(
            target_name="1944 French Resistance BCRA Gourmette",
            raw_ciphertext=sample_ct,
            ledger_entry=m1,
        )
        prompt = pkt["prompt"]
        self.assertIn("1944 French Resistance BCRA Gourmette (#6106)", prompt)
        self.assertIn("RAW CIPHERTEXT:", prompt)
        self.assertIn("VERIFIED STATISTICAL INVARIANTS:", prompt)
        self.assertIn("STRICTLY FORBIDDEN TO REPEAT", prompt)
        self.assertIn("Lasry Bigram-TSP Double Columnar", prompt)
        # Must NEVER leak evidence_files / solver log paths
        self.assertNotIn("m1_run.log", prompt)
        self.assertNotIn("m1_phase2.log", prompt)
        self.assertNotIn("m1_results.json", prompt)
        self.assertNotIn("asan_ok.txt", prompt)
        self.assertGreater(pkt["invariants"]["N"], 0)


if __name__ == "__main__":
    unittest.main()
