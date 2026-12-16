from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import unittest


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"


class SiteMarkupParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.local_references = []
        self.fragments = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get("id")
        if element_id:
            self.ids.add(element_id)

        for attribute in ("href", "src"):
            value = attrs.get(attribute)
            if not value:
                continue
            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc:
                continue
            if parsed.path:
                self.local_references.append(unquote(parsed.path))
            elif parsed.fragment:
                self.fragments.append(unquote(parsed.fragment))


class StaticSiteSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = SiteMarkupParser()
        cls.parser.feed(PAGE.read_text(encoding="utf-8"))

    def test_homepage_exists_and_has_a_title(self):
        self.assertTrue(PAGE.is_file(), "index.html must exist")
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("<title>", html.lower())

    def test_local_assets_and_pages_exist(self):
        missing = [
            reference
            for reference in self.parser.local_references
            if not (ROOT / reference).is_file()
        ]
        self.assertEqual(missing, [], f"Missing local references: {missing}")

    def test_internal_navigation_targets_exist(self):
        missing = [
            fragment
            for fragment in self.parser.fragments
            if fragment not in self.parser.ids
        ]
        self.assertEqual(missing, [], f"Missing in-page targets: {missing}")


if __name__ == "__main__":
    unittest.main()
