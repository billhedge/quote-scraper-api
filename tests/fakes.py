from pathlib import Path

from quotescraper.data import Quote
from quotescraper.exceptions import FetchError

FIXTURES_DIR = Path(__file__).parent / "fixtures"
OFFLINE_RENDERED = FIXTURES_DIR / "js-page1-rendered.html"
OFFLINE_UNRENDERED = FIXTURES_DIR / "js-page1-raw.html"
OFFLINE_RENDERED_NOAUTHOR = FIXTURES_DIR / "js-page1-rendered-missing-author.html"
OFFLINE_RENDERED_NOTAGS = FIXTURES_DIR / "js-page1-rendered-missing-tags.html"
OFFLINE_RENDERED_NOTEXT = FIXTURES_DIR / "js-page1-rendered-missing-text.html"
OFFLINE_RENDERED_PAGE2 = FIXTURES_DIR / "js-page2-rendered.html"
OFFLINE_RENDERED_PAGE10 = FIXTURES_DIR / "js-page10-rendered.html"

OFFLINE_QUOTE1 = Quote(
    text="“The world as we have created it is a process of our thinking."
    " It cannot be changed without changing our thinking.”",
    author="Albert Einstein",
    tags=("change", "deep-thoughts", "thinking", "world"),
)
OFFLINE_QUOTE3 = Quote(
    text="“There are only two ways to live your life. One is as though nothing"
    " is a miracle. The other is as though everything is a miracle.”",
    author="Albert Einstein",
    tags=("inspirational", "life", "live", "miracle", "miracles"),
)
OFFLINE_QUOTE3_NOTAGS = Quote(
    text="“There are only two ways to live your life. One is as though nothing"
    " is a miracle. The other is as though everything is a miracle.”",
    author="Albert Einstein",
    tags=(),
)
OFFLINE_QUOTE10 = Quote(
    text="“A day without sunshine is like, you know, night.”",
    author="Steve Martin",
    tags=("humor", "obvious", "simile"),
)


class FakeFetch:
    """Stands in for fetch_rendered: returns html and records each URL it was given."""

    def __init__(self, html: str) -> None:
        self.html = html
        self.calls: list[str] = []

    def __call__(self, url: str) -> str:
        self.calls.append(url)
        return self.html


class RaisingFetch:
    """A fetch that raises whatever exception you give it."""

    def __init__(self, exc: Exception) -> None:
        self.exc = exc

    def __call__(self, url: str) -> str:
        raise self.exc


class PageFetch:
    """Returns the HTML mapped to each URL; records calls; fails on unknown URLs."""

    def __init__(self, pages: dict[str, str]) -> None:
        self.pages = pages
        self.calls: list[str] = []

    def __call__(self, url: str) -> str:
        if url not in self.pages:
            raise AssertionError(f"{url} not in pages.")  # AssertionError for a URL not in pages
        self.calls.append(url)
        return self.pages[url]


class FailOnUnknown:
    """Returns the HTML mapped to each URL; records calls; fails on any URL not in pages."""

    def __init__(self, pages: dict[str, str]) -> None:
        self.pages = pages
        self.calls: list[str] = []

    def __call__(self, url: str) -> str:
        self.calls.append(url)
        if url not in self.pages:
            raise FetchError(f"{url} not in pages.")
        return self.pages[url]
