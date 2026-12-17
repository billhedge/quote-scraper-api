import contextlib
import pathlib
import sqlite3

import pytest

import quotescraper.exceptions as ex
from fakes import OFFLINE_QUOTE1, OFFLINE_QUOTE3_NOTAGS, OFFLINE_QUOTE10
from quotescraper.data import Quote
from quotescraper.storage import connect, load_quotes, save_quotes


def test_round_trip(tmp_path: pathlib.Path) -> None:
    quotes: list[Quote] = [OFFLINE_QUOTE1, OFFLINE_QUOTE3_NOTAGS, OFFLINE_QUOTE10]

    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        save_quotes(cnn, quotes)
        out_quotes = load_quotes(cnn)

    assert out_quotes == quotes


def test_save_twice(tmp_path: pathlib.Path) -> None:
    quotes: list[Quote] = [OFFLINE_QUOTE1, OFFLINE_QUOTE3_NOTAGS, OFFLINE_QUOTE10]

    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        return1 = save_quotes(cnn, quotes)
        return2 = save_quotes(cnn, quotes)
        out_quotes = load_quotes(cnn)

    assert out_quotes == quotes
    assert return1 == 3  # All three quotes are new
    assert return2 == 0  # No new quotes


def test_bad_path_raises_storage_error(tmp_path: pathlib.Path) -> None:
    with pytest.raises(ex.StorageError) as exc_info:
        _ = connect(tmp_path / "missing" / "x.sqlite")

    assert type(exc_info.value) is ex.StorageError
    assert type(exc_info.value.__cause__) is sqlite3.OperationalError
