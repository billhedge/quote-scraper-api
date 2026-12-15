from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"
OFFLINE_RENDERED = FIXTURES_DIR / "js-page1-rendered.html"
OFFLINE_UNRENDERED = FIXTURES_DIR / "js-page1-raw.html"
OFFLINE_RENDERED_NOAUTHOR = FIXTURES_DIR / "js-page1-rendered-missing-author.html"
OFFLINE_RENDERED_NOTAGS = FIXTURES_DIR / "js-page1-rendered-missing-tags.html"
OFFLINE_RENDERED_NOTEXT = FIXTURES_DIR / "js-page1-rendered-missing-text.html"


class FakeFetch:
    """Stands in for fetch_rendered: returns html and records each URL it was given."""

    def __init__(self, html: str) -> None:
        self.html = html
        self.calls: list[str] = []

    def __call__(self, url: str) -> str:
        self.calls.append(url)
        return self.html


class RaisingFetch:
    """a fetch that raises whatever exception you give it"""

    def __init__(self, exc: Exception) -> None:
        self.exc = exc

    def __call__(self, url: str) -> str:
        raise self.exc
