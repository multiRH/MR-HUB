"""Abstracts and keywords from the publisher's web page that a DOI points to.

Many publishers put the abstract and keywords into ``<meta>`` tags for search engines and reference managers
(``citation_abstract``, ``citation_keywords``, ``dc.description``, ``dc.subject``); others only show the abstract after
an "Abstract" heading. This module reads both, without any language model.

It is polite: one request per page, a User-Agent that names the site, ``robots.txt`` is respected, and pages behind a
bot check (e.g. Springer and IEEE today) are skipped, never worked around.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests

from mr_hub.core.config import SITE_URL
from mr_hub.data.openalex import Getter

USER_AGENT = f"MR-HUB-website/1.0 (+{SITE_URL})"
HEADERS = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"}
ABSTRACT_METAS = ("citation_abstract", "dc.description", "dcterms.abstract", "og:description", "description")
KEYWORD_METAS = ("citation_keywords", "dc.subject", "keywords")
ABSTRACT_HEADINGS = frozenset({"abstract", "resumen", "summary"})
BOT_CHECK = re.compile(r"enable javascript|client challenge|just a moment|are you a robot|captcha", re.IGNORECASE)
BLOCK_TAGS = frozenset(
    {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "li", "dd", "dt", "td", "br"}
)
MIN_ABSTRACT_CHARS = 200
MAX_KEYWORDS = 20
MAX_KEYWORD_CHARS = 80


@dataclass
class PageInfo:
    """What a landing page gave.

    Attributes:
        status: ``ok``, ``blocked`` (bot check), ``robots`` (disallowed by robots.txt) or ``error``.
        abstract: The abstract text, or ``""``.
        keywords: Keywords from the page, in page order.
    """

    status: str
    abstract: str = ""
    keywords: list[str] = field(default_factory=list)


class _PageParser(HTMLParser):
    """Collects ``<meta>`` tags and the visible text, split into blocks (paragraphs, headings, list items)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.metas: dict[str, list[str]] = {}
        self.blocks: list[str] = []
        self._text: list[str] = []
        self._hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "meta":
            values = {name.lower(): value or "" for name, value in attrs}
            name = (values.get("name") or values.get("property") or "").lower()
            if name and values.get("content", "").strip():
                self.metas.setdefault(name, []).append(values["content"].strip())
        elif tag in {"script", "style", "noscript", "template"}:
            self._hidden += 1
        elif tag in BLOCK_TAGS:
            self._flush()

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "template"}:
            self._hidden = max(0, self._hidden - 1)
        elif tag in BLOCK_TAGS:
            self._flush()

    def handle_data(self, data: str) -> None:
        if not self._hidden:
            self._text.append(data)

    def close(self) -> None:
        super().close()
        self._flush()

    def _flush(self) -> None:
        text = " ".join("".join(self._text).split())
        if text:
            self.blocks.append(text)
        self._text = []


def _split_keywords(values: list[str]) -> list[str]:
    keywords: list[str] = []
    for value in values:
        for part in re.split(r"[;,]", value):
            part = " ".join(part.split())
            if 1 < len(part) <= MAX_KEYWORD_CHARS and part.lower() not in {k.lower() for k in keywords}:
                keywords.append(part)
    return keywords[:MAX_KEYWORDS]


def parse_page(page: str) -> PageInfo:
    """Read the abstract and keywords from a page's HTML (no network)."""
    parser = _PageParser()
    parser.feed(page)
    parser.close()
    if any(BOT_CHECK.search(block) for block in parser.blocks[:20]) and len(parser.blocks) < 40:
        return PageInfo("blocked")

    abstract = ""
    for name in ABSTRACT_METAS:
        candidates = [value for value in parser.metas.get(name, []) if len(value) >= MIN_ABSTRACT_CHARS]
        if candidates:
            abstract = candidates[0]
            break
    if not abstract:
        for index, block in enumerate(parser.blocks):
            label = block.lower().rstrip(":. ")
            if label in ABSTRACT_HEADINGS:
                following = [b for b in parser.blocks[index + 1 : index + 4] if len(b) >= MIN_ABSTRACT_CHARS]
                if following:
                    abstract = following[0]
                    break
            elif label.split(" ", 1)[0].rstrip(":.") in ABSTRACT_HEADINGS and len(block) >= MIN_ABSTRACT_CHARS + 10:
                abstract = block  # "Abstract: text…" in one block; the label is removed by clean_abstract
                break

    keywords: list[str] = []
    for name in KEYWORD_METAS:
        keywords = _split_keywords(parser.metas.get(name, []))
        if keywords:
            break
    return PageInfo("ok", abstract, keywords)


def _text(response: Any) -> str:
    content = getattr(response, "content", None)
    if isinstance(content, bytes):
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            pass
    return response.text


class _Robots:
    """robots.txt rules per site, fetched once per run."""

    def __init__(self, get: Getter, timeout: float) -> None:
        self._get = get
        self._timeout = timeout
        self._rules: dict[str, RobotFileParser] = {}

    def allows(self, url: str) -> bool:
        parts = urlsplit(url)
        site = f"{parts.scheme}://{parts.netloc}"
        if site not in self._rules:
            rules = RobotFileParser()
            try:
                response = self._get(site + "/robots.txt", headers=HEADERS, timeout=self._timeout)
                if response.status_code in (401, 403):
                    rules.disallow_all = True
                elif response.status_code == 200:
                    rules.parse(_text(response).splitlines())
            except requests.RequestException:
                pass  # no robots.txt reachable: the page request decides
            rules.modified()
            self._rules[site] = rules
        return self._rules[site].can_fetch(USER_AGENT, url)


class LandingPages:
    """Reads publisher pages for DOIs, sharing the robots.txt rules between pages."""

    def __init__(self, *, get: Getter | None = None, timeout: float = 30.0) -> None:
        self._get = get or requests.get
        self._timeout = timeout
        self._robots = _Robots(self._get, timeout)

    def fetch(self, doi: str) -> PageInfo:
        """Follow the DOI to the publisher's page and read it. Never raises."""
        try:
            response = self._get(
                f"https://doi.org/{doi}", headers=HEADERS, timeout=self._timeout, allow_redirects=False
            )
            target = response.headers.get("Location") if 300 <= response.status_code < 400 else None
            if not target:
                return PageInfo("error")
            target = urljoin(f"https://doi.org/{doi}", target)
            if not self._robots.allows(target):
                return PageInfo("robots")
            page = self._get(target, headers=HEADERS, timeout=self._timeout)
            if page.status_code != 200:
                return PageInfo("blocked" if page.status_code in (202, 403, 429) else "error")
            return parse_page(_text(page))
        except (requests.RequestException, ValueError, AttributeError):
            return PageInfo("error")
