from collections.abc import Callable, Iterator
from contextlib import contextmanager

from playwright.sync_api import Error, sync_playwright

from quotescraper.exceptions import FetchError

DEFAULT_TIMEOUT_MS = 5000


@contextmanager
def open_fetcher(timeout_ms: int = DEFAULT_TIMEOUT_MS) -> Iterator[Callable[[str], str]]:
    """Start Chromium once; yield a function that renders one URL per call."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:

                def fetch(url: str) -> str:
                    page = browser.new_page()
                    try:
                        page.goto(url=url, timeout=timeout_ms)
                        page.wait_for_selector("div.quote", timeout=timeout_ms)
                        return page.content()
                    finally:
                        page.close()

                yield fetch
            finally:
                browser.close()
    except Error as e:
        raise FetchError(f"Error fetching rendered HTML: {e}") from e
