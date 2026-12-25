"""Offline publication checks for the Marignano edition (#2393)."""

import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ARCHIVE = "https://archiviodistatofirenze.cultura.gov.it/map/"
RECORD = ARCHIVE + "ricerca/ricerca-su-filza/?f=137&d=666&c="
CREDIT = "MiC — Archivio di Stato di Firenze"
# A human reviewer must check any replacement against its archive page
# before updating that folio's expected fingerprint.
FOLIO_SHA256 = {
    1: "ca7441b5aeb49bf368965892cec16d74852cfe8697bf1d8f81a9bbfe083e515e",
    2: "873423264de7f635352fc95b3e346ee809d56660e2b2ba728f204eda0b206953",
    3: "e28d0745e436ab73a403406347885481d35b8e90f07ffd2fb7f83f0422d9ec6e",
    4: "d0567f3b133caa2f33ab481631c9a51642901ca53e5d2bc833bf26e735c33f7e",
}


class ViewerText(HTMLParser):
    """Keep the viewer's text and render its links like the README's."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.skip = True
        elif tag == "a":
            self.href = dict(attrs).get("href", "")
            self.parts.append("[")

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip = False
        elif tag == "a":
            self.parts.append(f"]({self.href})")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


class MarignanoAttribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.html = (DOCS / "index.html").read_text(encoding="utf-8")
        parser = ViewerText()
        parser.feed(cls.html)
        parser.close()
        cls.viewer = " ".join("".join(parser.parts).split())

    def assert_credits(self, text):
        self.assertIn(CREDIT, text)
        self.assertIn(f"]({RECORD})", text)
        for author, number in (("WAINUT", 504), ("George Lasry", 986)):
            url = f"https://github.com/dbourdeau/cyphersolver/pull/{number}"
            self.assertIn(f"{author} ([PR #{number}]({url})", text)

    def test_readme(self):
        self.assertIn("Mediceo avanti il Principato, filza CXXXVII, doc. 666", self.readme)
        self.assert_credits(self.readme)

    def test_viewer(self):
        self.assertIn("MAP CXXXVII, doc. 666", self.viewer)
        self.assert_credits(self.viewer)

    def test_missing_image_credit_fails(self):
        with self.assertRaisesRegex(AssertionError, re.escape(CREDIT)):
            self.assert_credits(self.viewer.replace(CREDIT, ""))

    def test_folio_images(self):
        declaration = re.search(r"\bconst\s+FOLIOS\s*=\s*", self.html)
        self.assertIsNotNone(declaration, "Missing viewer folio list")
        folios, _ = json.JSONDecoder().raw_decode(self.html, declaration.end())
        self.assertEqual(len(folios), 4)
        for page, folio in enumerate(folios, 1):
            with self.subTest(page=page):
                self.assertEqual(folio["img"], f"assets/2393_p{page}.jpg")
                image = (DOCS / folio["img"]).resolve()
                self.assertIn(DOCS, image.parents)
                self.assertTrue(image.is_file(), folio["img"])
                self.assertGreater(image.stat().st_size, 0, folio["img"])
                self.assertEqual(
                    hashlib.sha256(image.read_bytes()).hexdigest(),
                    FOLIO_SHA256[page],
                    f"Folio {page} ({image.name}) differs from the published scan. "
                    "Have a reviewer check the replacement before updating its SHA-256.",
                )
                url = ARCHIVE + f"riproduzione/?id={133978 + page}"
                self.assertEqual(folio["asf_url"], url)
                self.assertIn(f"]({url})", self.readme)


if __name__ == "__main__":
    unittest.main()
