#!/usr/bin/env python3
"""Dependency-free structural checks for the static portfolio homepage."""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"


class PortfolioParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.links: list[dict[str, str]] = []
        self.images_without_alt: list[str] = []
        self.h1_count = 0
        self.lang = ""
        self.title = ""
        self.description = ""
        self.viewport = False
        self.charset = False
        self.in_title = False
        self.title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "html":
            self.lang = values.get("lang", "")
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            if values.get("name", "").lower() == "description":
                self.description = values.get("content", "")
            if values.get("name", "").lower() == "viewport":
                self.viewport = True
            if values.get("charset"):
                self.charset = True
        if tag == "img" and not values.get("alt", "").strip():
            self.images_without_alt.append(values.get("src", "<missing src>"))
        if tag == "a":
            self.links.append(values)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    if not PAGE.is_file():
        fail("index.html is missing")
    source = PAGE.read_text(encoding="utf-8-sig")
    parser = PortfolioParser()
    parser.feed(source)
    parser.close()

    title = "".join(parser.title_parts).strip()
    if not title or len(title) > 60:
        fail(f"Title must be present and no longer than 60 characters (got {len(title)})")
    if not parser.description or len(parser.description) > 155:
        fail(f"Meta description must be present and no longer than 155 characters (got {len(parser.description)})")
    if not parser.lang:
        fail("The root html element must declare a language")
    if not parser.charset or not parser.viewport:
        fail("UTF-8 charset and viewport metadata are required")
    if parser.h1_count != 1:
        fail(f"Expected exactly one H1, found {parser.h1_count}")
    if parser.images_without_alt:
        fail(f"Images missing alt text: {parser.images_without_alt}")

    duplicates = sorted({value for value in parser.ids if parser.ids.count(value) > 1})
    if duplicates:
        fail(f"Duplicate IDs: {duplicates}")
    id_set = set(parser.ids)
    for link in parser.links:
        href = link.get("href", "").strip()
        if href.startswith("#") and href[1:] and href[1:] not in id_set:
            fail(f"Broken in-page link: {href}")
        if link.get("target") == "_blank":
            rel = set(link.get("rel", "").lower().split())
            if not {"noopener", "noreferrer"}.issubset(rel):
                fail(f"External new-tab link must use rel=noopener noreferrer: {href}")
        if href.startswith("http://"):
            fail(f"Plain HTTP link is not allowed: {href}")
        parsed = urlparse(href)
        if href and not href.startswith(("#", "mailto:", "tel:", "https://")) and parsed.scheme == "":
            candidate = (ROOT / href.split("?", 1)[0].split("#", 1)[0]).resolve()
            if not candidate.is_file():
                fail(f"Local link does not resolve to a file: {href}")

    required_copy = ("USB Sentinel", "Payload Lab", "Cybersecurity")
    for phrase in required_copy:
        if phrase.lower() not in source.lower():
            fail(f"Portfolio is missing required updated copy: {phrase}")

    if "Product Design Engineer" in source:
        fail("Stale Product Design Engineer headline remains")

    print(
        "PASS: portfolio structure, SEO basics, accessibility metadata, in-page links, "
        "local links, project cards, and external-link rel attributes"
    )
    print(f"Title: {title} ({len(title)} characters)")
    print(f"Description: {len(parser.description)} characters")
    print(f"Project cards: {source.count('<article class=\"project-card\">')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
