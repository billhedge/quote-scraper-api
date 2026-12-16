import contextlib
import pathlib

import pytest

from fakes import OFFLINE_RENDERED, OFFLINE_UNRENDERED, FakeFetch, RaisingFetch
from quotescraper.data import Quote
from quotescraper.exceptions import FetchError
from quotescraper.main import DEFAULT_URL, build_quote_table, main
from quotescraper.storage import connect, load_quotes


def test_good_main(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    content = OFFLINE_RENDERED.read_text(encoding="utf-8")
    fake = FakeFetch(content)
    assert main(["--db", str(tmp_path) + "/test.sqlite"], fetch_rendered=fake) == 0
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert lines[0] == "Tags                                          Author             Text"
    assert lines[1] == (
        "--------------------------------------------  -----------------  "
        "-----------------------------------------------------------------"
        "------------------------------------------------------------------"
    )
    assert lines[11] == (
        "humor, obvious, simile                        Steve Martin       "
        "“A day without sunshine is like, you know, night.”"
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
    fake = FakeFetch(content)
    assert main(["--db", str(tmp_path) + "/test.sqlite"], fetch_rendered=fake) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("quotescraper: ")


def test_run_quote_count(tmp_path: pathlib.Path) -> None:
    content = OFFLINE_RENDERED.read_text(encoding="utf-8")
    fake = FakeFetch(content)
    # first run
    assert main(["--db", str(tmp_path / "test.sqlite")], fetch_rendered=fake) == 0
    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        assert len(load_quotes(cnn)) == 10
    # second run
    assert main(["--db", str(tmp_path / "test.sqlite")], fetch_rendered=fake) == 0
    with contextlib.closing(connect(tmp_path / "test.sqlite")) as cnn:
        assert len(load_quotes(cnn)) == 10


def test_invalid_db(capsys: pytest.CaptureFixture[str], tmp_path: pathlib.Path) -> None:
    content = OFFLINE_RENDERED.read_text(encoding="utf-8")
    fake = FakeFetch(content)

    assert main(["--db", str(tmp_path / "missing" / "test.sqlite")], fetch_rendered=fake) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("quotescraper: ")
