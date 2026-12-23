"""Static-site regression tests. Run with python -B website/test_build.py."""

import json
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

import build


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = dict(build.files())

    def page(self, key):
        return BeautifulSoup(self.output[key], "html.parser")

    def test_all_links(self):
        build.check(self.output)

    def test_license_texts_and_discovery(self):
        page = self.page("LICENSES/index.html")
        for name in ("CC-BY-NC-SA-4.0.txt", "MIT.txt"):
            path = "LICENSES/" + name
            self.assertEqual(self.output[path], (build.ROOT / path).read_bytes())
            self.assertIsNotNone(page.select_one(f'article a[href="{name}"]'))
        index = json.loads(self.output["assets/search.json"])
        self.assertIn([None, "署名与许可", "LICENSES/index.html"], [r[:3] for r in index])
        self.assertIsNotNone(self.page("index.html").select_one('#mobile a[href="LICENSES/"]'))
        for key, data in self.output.items():
            if key.endswith(".html"):
                self.assertIn(b'class="terms"', data, key)

    def test_practice_license_notices(self):
        mit = self.output["LICENSES/MIT.txt"].decode().strip()
        for n in range(21):
            key = build.route(n, "practice")
            with self.subTest(chapter=n):
                page = self.page(key)
                link = page.select_one("footer a.terms")
                self.assertEqual(link["href"], "../../LICENSES/")
                self.assertEqual(link["target"], "_blank")
                self.assertIn("noopener", link["rel"])
                offline = BeautifulSoup(
                    (build.ROOT / key).read_text(encoding="utf8"), "html.parser"
                )
                for doc in (offline, page):
                    notice = doc.select_one("footer .eb-rights").get_text()
                    self.assertIn("https://creativecommons.org/licenses/by-nc-sa/4.0/", notice)
                    self.assertIn("https://github.com/maxwell-orange/Easy-Bench", notice)
                    self.assertIn(mit, notice)

    def test_directory_and_tabs(self):
        home = self.page("index.html")
        self.assertEqual(len(home.select(".lesson")), 21)
        for n in range(21):
            with self.subTest(n=n):
                item = home.select_one(f'.lesson[data-id="{n}"]')
                self.assertEqual(item.select_one(".read")["href"], build.route(n))
                self.assertEqual(
                    item.select_one(".try")["href"], build.route(n, "practice")
                )
                for area in build.SECTIONS:
                    page = self.page(build.route(n, area) + "index.html")
                    self.assertEqual(len(page.select(".tabs a")), 4)
                    self.assertEqual(
                        page.select_one(".tabs [aria-current]").get_text(strip=True),
                        build.SECTIONS[area],
                    )
                    self.assertEqual(
                        page.select_one(".tabs .practice")["href"],
                        "../../" + build.route(n, "practice"),
                    )
                    self.assertEqual(len(page.select("#outline nav a")), 21)

    def test_original_scoring_and_exercise_data(self):
        for n in range(21):
            with self.subTest(n=n):
                key = build.route(n, "practice")
                src = BeautifulSoup(
                    (build.ROOT / key).read_bytes(), "html.parser", from_encoding="utf8"
                )
                dest = self.page(key)
                scripts = lambda dom: [str(tag) for tag in dom.select("script")]
                self.assertTrue(scripts(src))
                self.assertEqual(scripts(src), scripts(dest))
                self.assertEqual(
                    src.find("meta", attrs={"http-equiv": "Content-Security-Policy"}),
                    dest.find("meta", attrs={"http-equiv": "Content-Security-Policy"}),
                )
                self.assertFalse(dest.select("script[src],iframe,form[action]"))

    def test_search_scope(self):
        index = json.loads(self.output["assets/search.json"])
        self.assertEqual(
            sorted(e[0] for e in index if e[0] is not None), list(range(21))
        )
        for num, title, link, body in index:
            self.assertFalse(link.startswith(("labs/", "solutions/")))
            self.assertIn(
                link + "index.html" if link.endswith("/") else link, self.output
            )
            self.assertTrue(title and body)

    def test_data_preview(self):
        for key, data in self.output.items():
            if key.endswith((".csv", ".jsonl", ".json")) and not key.startswith(
                "assets/"
            ):
                page = self.page(key + ".html")
                self.assertEqual(page.select_one("[download]")["href"], Path(key).name)
                self.assertIsNotNone(
                    page.select_one("table" if key.endswith(".csv") else "pre")
                )
                self.assertEqual(data, (build.ROOT / key).read_bytes())

    def test_scope(self):
        self.assertIn(".nojekyll", self.output)
        for key in self.output:
            self.assertNotIn("..", Path(key).parts)
            self.assertFalse(key.startswith(("/", ".git", "work/", "website/")))
            self.assertFalse(key.endswith((".py", ".md", ".env", ".log")))

    def test_reject_existing_folder(self):
        with tempfile.TemporaryDirectory() as d:
            marker = Path(d) / "existing"
            marker.write_text("keep")
            with self.assertRaises(ValueError):
                build.build(Path(d))
            self.assertEqual(marker.read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
