from playwright.sync_api import Error, sync_playwright

from quotescraper.exceptions import FetchError

DEFAULT_TIMEOUT_MS = 5000


def fetch_rendered(url: str, timeout_ms: int = DEFAULT_TIMEOUT_MS) -> str:
    """Load url in headless Chromium and return the rendered HTML."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(url=url, timeout=timeout_ms)
                page.wait_for_selector("div.quote", timeout=timeout_ms)
                return page.content()
            finally:
                browser.close()
    except Error as e:
        raise FetchError(f"Failed to fetch rendered HTML from {url}: {e}") from e
