"""Reading abstracts and keywords from publisher pages (fake HTTP, no network)."""

from __future__ import annotations

import requests

from mr_hub.data.web import USER_AGENT, LandingPages, parse_page
from tests.conftest import FakeResponse

ABSTRACT = " ".join(["This paper presents a low-cost multisensor system to monitor volcanic gas emissions."] * 4)

META_PAGE = f"""<html><head>
<meta name="citation_title" content="A paper">
<meta name="description" content="A journal of things.">
<meta name="citation_abstract" content="{ABSTRACT}">
<meta name="citation_keywords" content="volcanic gases">
<meta name="citation_keywords" content="IoT; low-cost sensors, IoT">
<script>var abstract = "not this";</script>
</head><body><p>Hello</p></body></html>"""

HEADING_PAGE = f"""<html><body>
<div><p class="info-heading">Authors</p><p>A. Lopez</p></div>
<div><p class="info-heading">Abstract</p><p>{ABSTRACT}</p></div>
</body></html>"""


def test_meta_tags_give_abstract_and_keywords() -> None:
    info = parse_page(META_PAGE)
    assert info.status == "ok"
    assert info.abstract == ABSTRACT
    assert info.keywords == ["volcanic gases", "IoT", "low-cost sensors"]


def test_abstract_after_heading_and_inline_label() -> None:
    assert parse_page(HEADING_PAGE).abstract == ABSTRACT
    inline = parse_page(f"<p>Abstract: {ABSTRACT}</p>")
    assert inline.abstract.startswith("Abstract: This paper")
    assert parse_page("<p>Abstract</p><p>Too short.</p>").abstract == ""


def test_short_meta_descriptions_are_ignored() -> None:
    page = '<meta name="description" content="Welcome to our journal."><meta name="keywords" content="journal">'
    info = parse_page(page)
    assert info.abstract == "" and info.keywords == ["journal"]


def test_bot_check_is_reported_not_worked_around() -> None:
    page = "<title>Client Challenge</title><p>JavaScript is disabled in your browser. Please enable JavaScript.</p>"
    assert parse_page(page).status == "blocked"


def fake_site(pages: dict[str, FakeResponse], calls: list[tuple[str, dict]]):
    def get(url, params=None, timeout=None, headers=None, allow_redirects=True):
        calls.append((url, headers or {}))
        if url in pages:
            return pages[url]
        raise requests.ConnectionError(url)

    return get


def redirect(target: str) -> FakeResponse:
    return FakeResponse(status_code=302, headers={"Location": target})


def test_fetch_follows_doi_and_respects_robots() -> None:
    calls: list[tuple[str, dict]] = []
    pages = {
        "https://doi.org/10.1/ok": redirect("https://pub.example/article/1"),
        "https://pub.example/robots.txt": FakeResponse(text="User-agent: *\nDisallow: /private/\n"),
        "https://pub.example/article/1": FakeResponse(text=META_PAGE),
        "https://doi.org/10.1/private": redirect("https://pub.example/private/2"),
        "https://doi.org/10.1/slow": redirect("https://slow.example/3"),
        "https://slow.example/robots.txt": FakeResponse(status_code=404),
        "https://slow.example/3": FakeResponse(status_code=202),
        "https://doi.org/10.1/closed": redirect("https://closed.example/4"),
        "https://closed.example/robots.txt": FakeResponse(status_code=403),
        "https://doi.org/10.1/unknown": FakeResponse(status_code=404),
        "https://doi.org/10.1/gone": redirect("https://slow.example/5"),
        "https://slow.example/5": FakeResponse(status_code=500),
    }
    reader = LandingPages(get=fake_site(pages, calls))

    assert reader.fetch("10.1/ok").abstract == ABSTRACT
    assert reader.fetch("10.1/private").status == "robots"
    assert reader.fetch("10.1/slow").status == "blocked"  # IEEE answers 202 to automated readers
    assert reader.fetch("10.1/closed").status == "robots"
    assert reader.fetch("10.1/unknown").status == "error"
    assert reader.fetch("10.1/gone").status == "error"
    assert reader.fetch("10.1/offline").status == "error"  # network error: never raises

    robots = [url for url, _ in calls if url.endswith("robots.txt")]
    assert robots.count("https://pub.example/robots.txt") == 1  # read once per site
    assert all(headers.get("User-Agent") == USER_AGENT for _, headers in calls)


def test_unreachable_robots_txt_lets_the_page_decide() -> None:
    def get(url, **kwargs):
        if url.startswith("https://doi.org/"):
            return redirect("https://pub.example/a")
        if url.endswith("robots.txt"):
            raise requests.ConnectionError("down")
        return FakeResponse(text=HEADING_PAGE)

    assert LandingPages(get=get).fetch("10.1/a").abstract == ABSTRACT
