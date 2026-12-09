from pathlib import Path

import pytest

import quotescraper.exceptions as ex
from fakes import (
    OFFLINE_RENDERED,
    OFFLINE_RENDERED_NOAUTHOR,
    OFFLINE_RENDERED_NOTAGS,
    OFFLINE_RENDERED_NOTEXT,
    OFFLINE_UNRENDERED,
)
from quotescraper.data import Quote
from quotescraper.parsing import parse_quotes


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_valid_quotes() -> None:
    quotes: list[Quote] = parse_quotes(_read(OFFLINE_RENDERED))
    quote_first = quotes[0]
    quote_last = quotes[-1]

    assert quote_first == Quote(
        text="“The world as we have created it is a process of our thinking."
        " It cannot be changed without changing our thinking.”",
        author="Albert Einstein",
        tags=("change", "deep-thoughts", "thinking", "world"),
    )
    assert quote_last == Quote(
        text="“A day without sunshine is like, you know, night.”",
        author="Steve Martin",
        tags=("humor", "obvious", "simile"),
    )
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
