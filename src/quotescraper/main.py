import argparse
import contextlib
import io
import sqlite3
import sys
from collections.abc import Callable
from pathlib import Path

import quotescraper.exceptions as ex
from quotescraper import browser
from quotescraper.data import Quote
from quotescraper.parsing import next_page_url, parse_quotes
from quotescraper.storage import DEFAULT_DB, connect, save_quotes

FetchRendered = Callable[[str], str]
DEFAULT_URL = "http://quotes.toscrape.com/js/"

GAP = "  "
TAG_GAP = ", "

MAX_PAGES = 50


def scrape_all(fetch: Callable[[str], str], conn: sqlite3.Connection) -> list[Quote]:
    """Follow Next from DEFAULT_URL, saving each page; return every quote in order."""
    url: str | None = DEFAULT_URL
    visited: set[str] = set()
    all_quotes: list[Quote] = []
    pages_fetched = 0
    while url is not None:
        if url in visited:  # seen this URL before
            raise ex.ParseError(f"Invalid scraping loop (repeat of {url}).")
        if pages_fetched >= MAX_PAGES:  # more than MAX_PAGES pages
            raise ex.ParseError(f"More than {MAX_PAGES} fetches while scraping {url}.")
        visited.add(url)
        html = fetch(url)
        quotes = parse_quotes(html)
        save_quotes(conn, quotes)
        all_quotes.extend(quotes)
        url = next_page_url(html, url)
        pages_fetched += 1
    return all_quotes


def get_quote_col_widths(quotes: list[Quote], labels: tuple[str, ...]) -> tuple[int, int, int]:
    l_tags, l_author, l_text = labels
    return (
        max([len(l_tags), *(len(TAG_GAP.join(q.tags)) for q in quotes)]),
        max([len(l_author), *(len(q.author) for q in quotes)]),
        max([len(l_text), *(len(q.text) for q in quotes)]),
    )


def format_quote(quote: Quote, widths: tuple[int, int, int]) -> str:
    w_tags, w_author, _ = widths

    return GAP.join(
        (
            f"{TAG_GAP.join(quote.tags):<{w_tags}}",
            f"{quote.author:<{w_author}}",
            f"{quote.text}",
        )
    )


def build_quote_table(quotes: list[Quote]) -> str:
    labels = ("Tags", "Author", "Text")
    col_widths = get_quote_col_widths(quotes, labels)
    columns = tuple((label, width) for label, width in zip(labels, col_widths, strict=True))

    header = GAP.join(
        f"{label}" if label == "Text" else f"{label:<{width}}" for label, width in columns
    )

    rule = GAP.join(["-" * w for _, w in columns])

    quote_rows = [format_quote(quote, col_widths) for quote in quotes]

    return "\n".join([header, rule, *quote_rows])


def main(argv: list[str] | None = None, fetch_rendered: FetchRendered | None = None) -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="quotescraper",
        description=("Displays and saves famous quotes"),
    )

    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB,
        metavar="PATH",
        help="SQLite database file (default: %(default)s)",
    )

    args = parser.parse_args(argv)

    try:
        with contextlib.closing(connect(args.db)) as cnn:
            if fetch_rendered is None:
                with browser.open_fetcher() as fetch:
                    quotes = scrape_all(fetch, cnn)
            else:
                quotes = scrape_all(fetch_rendered, cnn)
        print(build_quote_table(quotes))
    except ex.AppError as e:
        print(f"quotescraper: {e}", file=sys.stderr)
        return 1

    return 0
