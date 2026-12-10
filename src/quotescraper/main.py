import argparse
import io
import sys
from collections.abc import Callable

import quotescraper.exceptions as ex
from quotescraper import browser
from quotescraper.data import Quote
from quotescraper.parsing import parse_quotes

FetchRendered = Callable[[str], str]
DEFAULT_URL = "http://quotes.toscrape.com/js/"

GAP = "  "
TAG_GAP = ", "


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
        description=("Displays famous quotes"),
    )

    parser.parse_args(argv)  # eventually: args = ...

    if fetch_rendered is None:
        fetch_rendered = browser.fetch_rendered
    try:
        parsed = parse_quotes(fetch_rendered(DEFAULT_URL))

        print(build_quote_table(parsed))
    except ex.AppError as e:
        print(f"quotescraper: {e}", file=sys.stderr)
        return 1

    return 0
