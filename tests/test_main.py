import contextlib
import pathlib

import pytest

from fakes import (
    OFFLINE_RENDERED,
    OFFLINE_RENDERED_PAGE2,
    OFFLINE_RENDERED_PAGE10,
    OFFLINE_UNRENDERED,
    FailOnUnknown,
    PageFetch,
    RaisingFetch,
)
from quotescraper.data import Quote
from quotescraper.exceptions import FetchError
from quotescraper.main import DEFAULT_URL, build_quote_table, main
from quotescraper.storage import connect, load_quotes


def test_good_main(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    content = OFFLINE_RENDERED_PAGE10.read_text(encoding="utf-8")  # only want to test one page
    fake = PageFetch({DEFAULT_URL: content})
    assert main(["--db", str(tmp_path) + "/test.sqlite"], fetch_rendered=fake) == 0
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert lines[0] == (
        "Tags                                                            Author              Text"
    )
    assert lines[1] == (
        "--------------------------------------------------------------  ------------------  "
        "------------------------------------------------------------------------------------"
        "----------------------------------------------------------------"
    )
    assert lines[11] == (
        "books, mind                                                     George R.R. Martin  “... a"
        " mind needs books as a sword needs a whetstone, if it is to keep its edge.”"
    )
    assert len(lines) == 12

    assert fake.calls == [DEFAULT_URL]

    assert err == ""


def test_build_quote_table() -> None:
    fake_quote_1 = Quote(
        text="“foo bar”", author="Nunya Bizness", tags=("omg", "wtf", "bbq", "roflcopter")
    )
    fake_quote_2 = Quote(
        text="“I never said that.”", author="Anonymous Coward", tags=("unreal", "roflcopter")
    )
    fake_quote_3 = Quote(
        text="“Much wow. So amaze. Very nice.”",
        author="Doge, probably",
        tags=("much wow", "very nice"),
    )
    test = build_quote_table(quotes=[fake_quote_1, fake_quote_2, fake_quote_3])

    assert test == (
        "Tags                       Author            Text\n"
        "-------------------------  ----------------  "
        "--------------------------------\n"
        "omg, wtf, bbq, roflcopter  Nunya Bizness     “foo bar”\n"
        "unreal, roflcopter         Anonymous Coward  “I never said that.”\n"
        "much wow, very nice        Doge, probably    “Much wow. So amaze. Very nice.”"
    )


def test_fetch_error(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    fake = RaisingFetch(FetchError("boom"))
    assert main(["--db", str(tmp_path) + "/test.sqlite"], fetch_rendered=fake) == 1

    out, err = capsys.readouterr()

    assert out == ""
    assert err == "quotescraper: boom\n"


def test_unrendered_page(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    content = OFFLINE_UNRENDERED.read_text(encoding="utf-8")
    fake = PageFetch({"http://quotes.toscrape.com/js/": content})
    assert main(["--db", str(tmp_path) + "/test.sqlite"], fetch_rendered=fake) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("quotescraper: ")


def test_run_quote_count(tmp_path: pathlib.Path) -> None:
    fake = PageFetch(
        {
            DEFAULT_URL: OFFLINE_RENDERED.read_text(encoding="utf-8"),
            DEFAULT_URL + "page/2/": OFFLINE_RENDERED_PAGE2.read_text(encoding="utf-8"),
            DEFAULT_URL + "page/3/": OFFLINE_RENDERED_PAGE10.read_text(encoding="utf-8"),
        }
    )
    # first run
    assert main(["--db", str(tmp_path / "test.sqlite")], fetch_rendered=fake) == 0
    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        assert len(load_quotes(cnn)) == 30
    # second run
    assert main(["--db", str(tmp_path / "test.sqlite")], fetch_rendered=fake) == 0
    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        assert len(load_quotes(cnn)) == 30
    assert fake.calls == [
        DEFAULT_URL,
        DEFAULT_URL + "page/2/",
        DEFAULT_URL + "page/3/",
        DEFAULT_URL,
        DEFAULT_URL + "page/2/",
        DEFAULT_URL + "page/3/",
    ]


def test_invalid_db(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    content = OFFLINE_RENDERED.read_text(encoding="utf-8")
    fake = PageFetch({DEFAULT_URL: content})

    assert main(["--db", str(tmp_path / "missing" / "test.sqlite")], fetch_rendered=fake) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("quotescraper: ")


def test_invalid_next(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    content = OFFLINE_RENDERED.read_text(encoding="utf-8")
    fake = PageFetch(
        {
            DEFAULT_URL: content,
            DEFAULT_URL + "page/2/": content,  # page 2 returns page 1 again
        }
    )
    assert main(["--db", str(tmp_path / "test.sqlite")], fetch_rendered=fake) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err == (f"quotescraper: Invalid scraping loop (repeat of {DEFAULT_URL + 'page/2/'}).\n")
    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        assert len(load_quotes(cnn)) == 10  # only page 1 saved


def test_missing_next_page(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    fake = FailOnUnknown(
        {
            DEFAULT_URL: OFFLINE_RENDERED.read_text(encoding="utf-8"),
            DEFAULT_URL + "page/2/": OFFLINE_RENDERED_PAGE2.read_text(encoding="utf-8"),
        }
    )
    assert main(["--db", str(tmp_path / "test.sqlite")], fetch_rendered=fake) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err == ("quotescraper: http://quotes.toscrape.com/js/page/3/ not in pages.\n")
    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        assert len(load_quotes(cnn)) == 20  # 2 pages of quotes saved
    assert fake.calls == [
        DEFAULT_URL,
        DEFAULT_URL + "page/2/",
        DEFAULT_URL + "page/3/",  # page 3 fails
    ]
