from __future__ import annotations

import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ERROR_PAGE = ROOT / "404.html"


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.elements: list[tuple[str, dict[str, str | None]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.elements.append((tag, dict(attrs)))


class ErrorPageAccessibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ERROR_PAGE.read_text(encoding="utf-8")
        cls.parser = PageParser()
        cls.parser.feed(cls.html)

    def test_has_keyboard_skip_link_and_focus_target(self) -> None:
        links = [attrs for tag, attrs in self.parser.elements if tag == "a"]
        mains = [attrs for tag, attrs in self.parser.elements if tag == "main"]

        self.assertTrue(any(attrs.get("href") == "#main-content" for attrs in links))
        self.assertTrue(
            any(
                attrs.get("id") == "main-content" and attrs.get("tabindex") == "-1"
                for attrs in mains
            )
        )

    def test_navigation_regions_have_accessible_names(self) -> None:
        navs = [attrs for tag, attrs in self.parser.elements if tag == "nav"]
        self.assertTrue(any(attrs.get("aria-label") == "Primary navigation" for attrs in navs))
        self.assertTrue(any(attrs.get("aria-labelledby") == "popular-pages-heading" for attrs in navs))

    def test_decorative_graphics_are_hidden_from_assistive_technology(self) -> None:
        svgs = [attrs for tag, attrs in self.parser.elements if tag == "svg"]
        icons = [
            attrs
            for tag, attrs in self.parser.elements
            if tag in {"div", "span"} and attrs.get("class") in {"error-icon", "helpful-link-icon"}
        ]

        self.assertTrue(svgs)
        self.assertTrue(all(attrs.get("aria-hidden") == "true" for attrs in svgs))
        self.assertTrue(all(attrs.get("focusable") == "false" for attrs in svgs))
        self.assertTrue(icons)
        self.assertTrue(all(attrs.get("aria-hidden") == "true" for attrs in icons))

    def test_focus_and_reduced_motion_styles_are_present(self) -> None:
        self.assertIn(":focus-visible", self.html)
        self.assertIn("prefers-reduced-motion:reduce", self.html)


if __name__ == "__main__":
    unittest.main()
