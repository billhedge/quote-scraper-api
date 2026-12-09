from collections.abc import Callable

from quotescraper.data import Quote

FetchRendered = Callable[[str], str]
DEFAULT_URL = "http://quotes.toscrape.com/js/"


def build_table(quotes: list[Quote]) -> str:
    return ""


# The columns are your call. As before, keep the long text column last and unpadded.


def main(argv: list[str] | None = None, fetch_rendered: FetchRendered | None = None) -> int:
    # Resolve a None fetch_rendered to browser.fetch_rendered inside the function.
    # Return 0, 1 (AppError, "quotescraper: ..." on stderr), or 2 (argparse).
    return 0
