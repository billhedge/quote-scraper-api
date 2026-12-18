from pathlib import Path

import pytest

import quotescraper.exceptions as ex
from fakes import (
    OFFLINE_QUOTE1,
    OFFLINE_QUOTE10,
    OFFLINE_RENDERED,
    OFFLINE_RENDERED_NOAUTHOR,
    OFFLINE_RENDERED_NOTAGS,
    OFFLINE_RENDERED_NOTEXT,
    OFFLINE_RENDERED_PAGE2,
    OFFLINE_RENDERED_PAGE10,
    OFFLINE_UNRENDERED,
)
from quotescraper.data import Quote
from quotescraper.parsing import next_page_url, parse_quotes


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_valid_quotes() -> None:
    quotes: list[Quote] = parse_quotes(_read(OFFLINE_RENDERED))
    quote_first = quotes[0]
    quote_last = quotes[-1]

    assert quote_first == OFFLINE_QUOTE1
    assert quote_last == OFFLINE_QUOTE10
    assert len(quotes) == 10


def test_unrendered_quotes() -> None:
    with pytest.raises(ex.ParseError) as exc_info:
        parse_quotes(_read(OFFLINE_UNRENDERED))
    assert type(exc_info.value) is ex.ParseError
    assert exc_info.value.__cause__ is None


@pytest.mark.parametrize(
    "test",
    [
        pytest.param(OFFLINE_RENDERED_NOAUTHOR, id="no-author"),
        pytest.param(OFFLINE_RENDERED_NOTEXT, id="no-text"),
    ],
)
def test_missing_parts(test: Path) -> None:
    with pytest.raises(ex.ParseError) as exc_info:
        parse_quotes(_read(test))

    assert type(exc_info.value) is ex.ParseError
    assert exc_info.value.__cause__ is None


def test_no_tags() -> None:
    quotes: list[Quote] = parse_quotes(_read(OFFLINE_RENDERED_NOTAGS))
    quote_first = quotes[0]  # tags removed
    quote_last = quotes[-1]  # tags retained

    assert quote_first == Quote(
        text="“The world as we have created it is a process of our thinking."
        " It cannot be changed without changing our thinking.”",
        author="Albert Einstein",
        tags=(),
    )
    assert quote_last == Quote(
        text="“A day without sunshine is like, you know, night.”",
        author="Steve Martin",
        tags=("humor", "obvious", "simile"),
    )


@pytest.mark.parametrize(
    "html, current_url, expected",
    [
        pytest.param(
            _read(OFFLINE_RENDERED),
            "http://quotes.toscrape.com/js/",
            "http://quotes.toscrape.com/js/page/2/",
            id="page-1",
        ),
        pytest.param(
            _read(OFFLINE_RENDERED_PAGE2),
            "http://quotes.toscrape.com/js/page/2/",
            "http://quotes.toscrape.com/js/page/3/",
            id="page-2",
        ),
        pytest.param(
            _read(OFFLINE_RENDERED_PAGE10),
            "http://quotes.toscrape.com/js/page/10/",
            None,
            id="last-page",
        ),
    ],
)
def test_next_page_url(html: str, current_url: str, expected: str | None) -> None:
    assert next_page_url(html, current_url) == expected
