import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from credit_record import END, NOTES, START, parse_profile, refresh, render

DEFAULT_ROWS = (
    ("item1.html", "st solved", "Alpha &amp; Beta", "solution"),
    ("item2.html", "st partial", "Gamma", "solution"),
    ("item3.html", "st na", "Delta", "verification"),
    ("item4.html", "st na", "Epsilon", "key or decipherment used"),
)


def build_profile(*, rk_k="Rank among 123 contributors", rk_n="#27", points="1,234",
                  counts=(4, 1, 2, 1), rows=DEFAULT_ROWS, include_details=True):
    ribbon = "".join(
        f'<li><a href="#{label.replace(" ", "-")}"><b>{n}</b><span>{label}</span></a></li>'
        for n, label in zip(counts, ("targets", "full solves", "solutions", "checks"))
    )
    items = "".join(
        f'<li><a href="{h}"><span class="{s}"></span><span class="t">{t}</span>'
        f'<span class="b">{r}</span></a></li>'
        for h, s, t, r in rows
    )
    details = f'<ul class="list wl cqueue">{items}</ul>' if include_details else ""
    return (
        '<!doctype html><html><body><h1>Sample Author</h1><aside class="prank">'
        f'<p class="rk-k">{rk_k}</p><p class="rk-n">{rk_n}</p>'
        f'<p class="rk-s"><b>{points}</b> points</p></aside>'
        f'<ul class="ribbon">{ribbon}</ul>{details}</body></html>'
    )


class TestCreditParser(unittest.TestCase):
    def test_valid_profile_all_roles(self):
        res = parse_profile(build_profile(), "Sample Author")
        self.assertEqual([type(res[k]) for k in ("rank", "contributors", "points")], [int] * 3)
        self.assertEqual((res["rank"], res["contributors"], res["points"]), (27, 123, 1234))
        self.assertEqual(res["entries"], [
            {"source": "page", "slug": "item1", "title": "Alpha & Beta", "role": "full"},
            {"source": "page", "slug": "item2", "title": "Gamma", "role": "partial"},
            {"source": "page", "slug": "item3", "title": "Delta", "role": "check"},
            {"source": "page", "slug": "item4", "title": "Epsilon", "role": "reuse"},
        ])

    def test_partial_to_full_with_count_update(self):
        rows = (DEFAULT_ROWS[0], ("item2.html", "st solved", "Gamma", "solution"), *DEFAULT_ROWS[2:])
        res = parse_profile(build_profile(counts=(4, 2, 2, 1), rows=rows), "Sample Author")
        self.assertEqual(res["entries"][1], {"source": "page", "slug": "item2", "title": "Gamma", "role": "full"})
        self.assertEqual([e["role"] for e in res["entries"]], ["full", "full", "check", "reuse"])

    def test_inconsistent_totals(self):
        for counts in ((5, 1, 2, 1), (4, 2, 2, 1), (4, 1, 1, 1), (4, 1, 2, 2)):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                parse_profile(build_profile(counts=counts), "Sample Author")

    def test_wrong_identity(self):
        with self.assertRaises(ValueError):
            parse_profile(build_profile(), "Other Author")

    def test_missing_or_invalid_number(self):
        for kwargs in (
            {"rk_k": "Rank among contributors"}, {"rk_n": "#abc"},
            {"points": ""}, {"counts": ("four", 1, 2, 1)},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                parse_profile(build_profile(**kwargs), "Sample Author")

    def test_external_href_rejected(self):
        bad = ("https://example.com/item1.html", "st solved", "Alpha", "solution")
        with self.assertRaises(ValueError):
            parse_profile(build_profile(rows=(bad, *DEFAULT_ROWS[1:])), "Sample Author")

    def test_duplicate_entries_rejected(self):
        rows = (DEFAULT_ROWS[0], *DEFAULT_ROWS)
        with self.assertRaises(ValueError):
            parse_profile(build_profile(counts=(5, 2, 3, 1), rows=rows), "Sample Author")

    def test_absent_details_rejected(self):
        for kwargs in ({"include_details": False}, {"rows": ()}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                parse_profile(build_profile(**kwargs), "Sample Author")

    def test_redesigned_pg_person_profile_format(self):
        html = (
            '<!doctype html><html><body>'
            '<section class="hero phero"><h1>Sample Author</h1>'
            '<p class="rkline"><b>#31</b> of 269 by points &middot; 100,796 points &middot; '
            '<a href="people/sample.html#points">How points work</a></p>'
            '<ul class="ribbon">'
            '<li><a href="#work"><b>4</b><span>targets</span></a></li>'
            '<li><a href="#work"><b>1</b><span>full solves</span></a></li>'
            '<li><a href="#work"><b>2</b><span>solutions</span></a></li>'
            '<li><a href="#work"><b>1</b><span>checks</span></a></li>'
            '</ul></section><main><ul class="wlist">'
            '<li data-r="solution"><details><summary>'
            '<span class="wl-y">1927</span>'
            '<span class="wl-t"><a href="item1.html">Alpha &amp; Beta</a><small>solution</small></span>'
            '<span class="wl-m">external key</span><span class="wl-e">complete</span>'
            '</summary><div class="wl-d"><p><a href="item1.html">Write-up</a></p></div></details></li>'
            '<li data-r="solution"><details><summary>'
            '<span class="wl-y">1920</span>'
            '<span class="wl-t"><a href="item2.html">Gamma</a><small>solution</small></span>'
            '<span class="wl-m">ct</span><span class="wl-e"><span title="83%">partial, 83%</span></span>'
            '</summary></details></li>'
            '<li data-r="verification"><details><summary>'
            '<span class="wl-y">1882</span>'
            f'<span class="wl-t"><a href="{NOTES}item3">Delta</a><small>verification</small></span>'
            '<span class="wl-m">existing</span><span class="wl-e">complete</span>'
            '</summary></details></li>'
            '<li data-r="key or decipherment used"><details><summary>'
            '<span class="wl-y">1683</span>'
            f'<span class="wl-t"><a href="{NOTES}item4">Epsilon</a><small>key or decipherment used</small></span>'
            '<span class="wl-m">adjpt</span><span class="wl-e">complete</span>'
            '</summary></details></li>'
            '</ul></main></body></html>'
        )
        res = parse_profile(html, "Sample Author")
        self.assertEqual((res["rank"], res["contributors"], res["points"]), (31, 269, 100796))
        self.assertEqual(res["entries"], [
            {"source": "page", "slug": "item1", "title": "Alpha & Beta", "role": "full"},
            {"source": "page", "slug": "item2", "title": "Gamma", "role": "partial"},
            {"source": "notes", "slug": "item3", "title": "Delta", "role": "check"},
            {"source": "notes", "slug": "item4", "title": "Epsilon", "role": "reuse"},
        ])

    def test_pg_person_multi_role_new_cipher_and_text_not_read(self):
        html = (
            '<!doctype html><html><body>'
            '<section class="hero phero"><h1>Sample Author</h1>'
            '<p class="rkline"><b>#23</b> of 271 by points &middot; 156,350 points</p>'
            '<ul class="ribbon">'
            '<li><a href="#work"><b>5</b><span>targets</span></a></li>'
            '<li><a href="#work"><b>1</b><span>full solves</span></a></li>'
            '<li><a href="#work"><b>3</b><span>solutions</span></a></li>'
            '<li><a href="#work"><b>1</b><span>new cipher</span></a></li>'
            '<li><a href="#work"><b>1</b><span>checks</span></a></li>'
            '<li><a href="#work"><b>1</b><span>transcriptions and identifications</span></a></li>'
            '</ul></section><main><ul class="wlist">'
            '<li data-r="new cipher with solution"><details><summary>'
            '<span class="wl-y">1915</span>'
            f'<span class="wl-t"><a href="{NOTES}item1">New One</a><small>new cipher with solution</small></span>'
            '<span class="wl-m">ct</span><span class="wl-e">complete</span>'
            '</summary></details></li>'
            '<li data-r="solution|transcription"><details><summary>'
            '<span class="wl-y">1907</span>'
            '<span class="wl-t"><a href="item2.html">Finland</a><small>solution, transcription</small></span>'
            '<span class="wl-m">ct</span><span class="wl-e"><span title="81%">partial, 81%</span></span>'
            '</summary></details></li>'
            '<li data-r="solution"><details><summary>'
            '<span class="wl-y">1919</span>'
            f'<span class="wl-t"><a href="{NOTES}item3">Dispatch 1540</a><small>solution</small></span>'
            '<span class="wl-m">known</span><span class="wl-e">text not read</span>'
            '</summary></details></li>'
            '<li data-r="verification"><details><summary>'
            '<span class="wl-y">1882</span>'
            f'<span class="wl-t"><a href="{NOTES}item4">Check</a><small>verification</small></span>'
            '<span class="wl-m">existing</span><span class="wl-e">complete</span>'
            '</summary></details></li>'
            '<li data-r="key or decipherment used"><details><summary>'
            '<span class="wl-y">1683</span>'
            f'<span class="wl-t"><a href="{NOTES}item5">Reuse</a><small>key or decipherment used</small></span>'
            '<span class="wl-m">adjpt</span><span class="wl-e">complete</span>'
            '</summary></details></li>'
            '</ul></main></body></html>'
        )
        res = parse_profile(html, "Sample Author")
        self.assertEqual((res["rank"], res["contributors"], res["points"]), (23, 271, 156350))
        self.assertEqual(res["entries"], [
            {"source": "notes", "slug": "item1", "title": "New One", "role": "full"},
            {"source": "page", "slug": "item2", "title": "Finland", "role": "partial"},
            {"source": "notes", "slug": "item3", "title": "Dispatch 1540", "role": "decoded"},
            {"source": "notes", "slug": "item4", "title": "Check", "role": "check"},
            {"source": "notes", "slug": "item5", "title": "Reuse", "role": "reuse"},
        ])


class TestCreditUpdates(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "docs").mkdir()
        self.snapshot = self.root / "docs/credits.json"
        self.page = self.root / "README.md"
        self.page.write_text(f"Before\n{START}\n{END}\nAfter\n", encoding="utf-8")
        self.profile = build_profile().replace("Sample Author", "Lance Skarada")
        refresh(self.root, self.profile, "2026-12-25")

    def files(self):
        return self.snapshot.read_bytes(), self.page.read_bytes()

    def test_no_date_churn(self):
        original = self.files()
        refresh(self.root, self.profile, "2026-12-26")
        self.assertEqual(self.files(), original)

    def test_lost_or_replaced_row_preserves_previous_record(self):
        original = self.files()
        for invalid in ("", self.profile.replace("item1.html", "different.html"),
                        self.profile.replace("verification", "other")):
            with self.assertRaises(ValueError):
                refresh(self.root, invalid, "2026-12-26")
            self.assertEqual(self.files(), original)

    def test_new_row_and_title_changes(self):
        rows = (*DEFAULT_ROWS, ("item5.html", "st solved", "New article", "solution"))
        page = build_profile(rows=rows, counts=(5, 2, 3, 1)).replace("Sample Author", "Lance Skarada")
        refresh(self.root, page.replace("Gamma", "Updated title"), "2026-12-26")
        data = json.loads(self.snapshot.read_bytes())
        self.assertEqual((len(data["entries"]), data["updated"]), (5, "2026-12-26"))
        result = self.page.read_text(encoding="utf-8")
        for title in ("Updated title", "New article"):
            self.assertIn(title, result)
        self.assertTrue(result.startswith("Before\n") and result.endswith("\nAfter\n"))

    def test_safely_render_html_entities_and_note_source(self):
        edited = self.profile.replace("item3.html", NOTES + "item3").replace(
            "Gamma", "&lt;img&gt; ](https://example.com) | @someone")
        refresh(self.root, edited, "2026-12-26")
        self.assertEqual(json.loads(self.snapshot.read_bytes())["entries"][2]["source"], "notes")
        md = self.page.read_text(encoding="utf-8")
        for literal in ("<img>", "](https://example.com)", "| @someone", "@someone"):
            self.assertNotIn(literal, md)
        self.assertIn("&#124;", md)

    def test_missing_or_duplicate_boundaries(self):
        for markers in (END, END + START, START + END + END):
            with self.assertRaises(ValueError):
                render(markers, json.loads(self.snapshot.read_bytes()))


if __name__ == "__main__":
    unittest.main()
