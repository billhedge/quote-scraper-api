import contextlib
import pathlib

from fastapi.testclient import TestClient

from fakes import OFFLINE_QUOTE1, OFFLINE_QUOTE3
from quotescraper.api import create_app
from quotescraper.data import Quote
from quotescraper.storage import connect, save_quotes


def test_empty_db(tmp_path: pathlib.Path) -> None:
    client = TestClient(create_app(tmp_path / "test.sqlite"))
    response = client.get("/quotes")
    assert response.status_code == 200
    assert response.json() == []


def test_two_quote_db(tmp_path: pathlib.Path) -> None:
    """
    a database with two saved quotes gives exactly those two as JSON, tags as lists
    """
    db_path = tmp_path / "test.sqlite"
    quotes: list[Quote] = [OFFLINE_QUOTE1, OFFLINE_QUOTE3]

    with contextlib.closing(connect(db_path)) as cnn:
        save_quotes(cnn, quotes)

    client = TestClient(create_app(db_path))
    response = client.get("/quotes")
    assert response.status_code == 200
    assert response.json() == [
        {
            "text": OFFLINE_QUOTE1.text,
            "author": OFFLINE_QUOTE1.author,
            "tags": list(OFFLINE_QUOTE1.tags),
        },
        {
            "text": OFFLINE_QUOTE3.text,
            "author": OFFLINE_QUOTE3.author,
            "tags": list(OFFLINE_QUOTE3.tags),
        },
    ]
