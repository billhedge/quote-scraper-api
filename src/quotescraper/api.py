import contextlib
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from quotescraper.storage import DEFAULT_DB, connect, load_quotes


class QuoteOut(BaseModel):
    text: str
    author: str
    tags: list[str]


def create_app(db_path: Path = DEFAULT_DB) -> FastAPI:
    app = FastAPI(title="QuoteScraper")

    @app.get("/quotes")
    def get_quotes() -> list[QuoteOut]:
        with contextlib.closing(connect(db_path)) as cnn:  # a new connection for every request
            quotes = load_quotes(cnn)
        return [QuoteOut(text=q.text, author=q.author, tags=list(q.tags)) for q in quotes]

    return app
