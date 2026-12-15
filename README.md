# quote-scraper-api

A command-line tool that connects to quotes.toscrape.com and retrieves the JavaScript version of the page. The JavaScript version of the page is rendered in headless Chromium and is printed as a table of the quotes (tags, author, quote text)

The data are not cached. Built as a learning project covering error handling, offline testing, Playwright, and Beautiful Soup.

```bash
quotescraper
```

```text
Tags                                          Author             Text
--------------------------------------------  -----------------  -----------------------------------------------------------------------------------------------------------------------------------
change, deep-thoughts, thinking, world        Albert Einstein    “The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.”
abilities, choices                            J.K. Rowling       “It is our choices, Harry, that show what we truly are, far more than our abilities.”
inspirational, life, live, miracle, miracles  Albert Einstein    “There are only two ways to live your life. One is as though nothing is a miracle. The other is as though everything is a miracle.”
...
humor, obvious, simile                        Steve Martin       “A day without sunshine is like, you know, night.”
```

(`...` indicates return text omitted for brevity.)

## Features

- Renders the page returned from a website and parses out the quotes
- Prints aligned tables
- Reports errors in one line with exit code `1`

## Install

Requires Python 3.10 or later.

```bash
git clone https://github.com/billhedge/quote-scraper-api.git
cd quote-scraper-api
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e .
python -m playwright install chromium
```

On Windows PowerShell, if activation fails with "running scripts is disabled", run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

## Usage

```bash
quotescraper
```

Note that `python -m quotescraper` works, too!

```bash
echo $?        # PowerShell: echo $LASTEXITCODE
```

```text
0
```

Exit codes: `0` success, `1` application error, `2` usage error (an unknown option). Check the last one with `echo $?` (PowerShell: `echo $LASTEXITCODE`). Errors are written to `stderr` and are prefixed with `quotescraper: `. Unrecognized arguments prompt a `usage` message.

## Development

```bash
pip install -e ".[dev]"
ruff check . && ruff format --check . && mypy && pytest
```

In PowerShell, run `python -m mypy` and `python -m pytest` if the .exe launchers are blocked.

CI runs the same checks on Python 3.10 to 3.13.

Note: Fixture information can be found [here](tests/fixtures/README.md).

## Design notes

- **Data source.** [Quotes to Scrape](http://quotes.toscrape.com/js/). A browser is used to render the page because the raw page holds the quotes only as JSON data inside a script, not as HTML. Beautiful Soup is then used to extract the quotes from the rendered HTML.
- **Error handling.** Every expected failure derives from `AppError`. `main()` catches it and prints an error message to `stderr`, without the traceback, and exits with code `1`. Anything that isn't an `AppError` is a bug and is not caught, so the traceback will show. There are two groups:
  - `FetchError`: The browser step failed (the page didn't load in time, the site was unreachable, the quotes never appeared, or Chromium isn't installed).
  - `ParseError`: The data structure could not be parsed due to unexpected changes such as a missing piece of the expected quote (missing author or quote text).
- **Parsing.** The parser reads only `text`, `author`, and `tags`. `tags` is not required for the application to function.
- **Encoding.** `stdout` reconfigured to UTF-8, so that output is the same in both Windows and Linux.
- **Network.** Page loads and waiting for the quotes to render each have a 5-second timeout with no retries.
- **Output.** Column widths come from the widest of data or the respective headers, so the table stays aligned whatever the length of the data in each column. The quotes table is not sorted, so it prints in the same order as the returned data.
- **Offline tests with real data.** Fixtures are responses captured from the live website using `curl` and DuckDuckGo's DevTools (Copy outerHTML). Fake fetches are injected into `main()` for testing. `parse_quotes()` is passed the HTML from a fixture. The suite runs without a network connection.

## Roadmap

- **Milestone 2.** Save each scrape to SQLite, and add a read-only FastAPI `GET /quotes` with Pydantic response models, tested with `TestClient`.
- **Milestone 3.** Follow "Next" across every page. Possibly `/js-delayed/` to practice explicit waits.

## Data and attribution

Data from [Quotes to Scrape](http://quotes.toscrape.com/js/).

## License

MIT. See [LICENSE](LICENSE).
