# quote-scraper-api

A command-line tool that connects to quotes.toscrape.com and retrieves the JavaScript version of its pages. It follows "Next" across all pages (10 total), rendering the JavaScript version of each page in a single headless instance of Chromium. The unique quotes from each page are stored in a SQLite database and are printed as a table (tags, author, quote text) with a header. The quotes are also served via a read-only API.

Built as a learning project covering error handling, offline testing, Playwright, and Beautiful Soup.

```bash
quotescraper
```

```text
Tags                                                                             Author                  Text
-------------------------------------------------------------------------------  ----------------------  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
change, deep-thoughts, thinking, world                                           Albert Einstein         “The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.”
...
friends, heartbreak, inspirational, life, love, sisters                          Marilyn Monroe          “This life is what you make it. No matter what, you're going to mess up sometimes, it's a universal truth. But the good part is you get to decide how you're going to mess it up. Girls will be your friends - they'll act like it anyway. But just remember, some come, some go. The ones that stay with you through everything - they're your true best friends. Don't let go of them. Also remember, sisters make the best friends in the world. As for lovers, well, they'll come and go too. And baby, I hate to say it, most of them - actually pretty much all of them are going to break your heart, but you can't give up because if you give up, you'll never find your soulmate. You'll never find that half who makes you whole and that goes for everything. Just because you fail once, doesn't mean you're gonna fail at everything. Keep trying, hold on, and always, always, always believe in yourself, because if you don't, then who will, sweetie? So keep your head high, keep your chin up, and most importantly, keep smiling, because life's a beautiful thing and there's so much to smile about.”
...
books, children, difficult, grown-ups, write, writers, writing                   Madeleine L'Engle       “You have to write the book that wants to be written. And if the book will be too difficult for grown-ups, then you write it for children.”
truth                                                                            Mark Twain              “Never tell the truth to people who are not worthy of it.”
inspirational                                                                    Dr. Seuss               “A person's a person, no matter how small.”
books, mind                                                                      George R.R. Martin      “... a mind needs books as a sword needs a whetstone, if it is to keep its edge.”
```

(`...` indicates return text omitted for brevity. The Text column is as wide as the longest quote.)

## Features

- Renders each page returned from a website and parses out the quotes
- Prints aligned tables
- Reports errors in one line with exit code `1`
- Saves all unique quotes to SQLite and serves them via `GET /quotes`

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

### Scrape

```bash
quotescraper [--db PATH]
python -m quotescraper            # same thing, where the console script is blocked
```

Every run:

  1. renders the JavaScript version of the main page
  2. parses the quotes
  3. saves the unique quotes that are not already stored, in the order they were retrieved
  4. repeats this for each "Next" link found
  5. prints this run's quotes in page order

| Option | Default | Description |
|---|---|---|
| `--db PATH` | `quotes.sqlite` | Path to local database file |

Exit codes: `0` success, `1` application error, `2` usage error (an unknown option, prompting a `usage` message). Check the last one with `echo $?` (PowerShell: `echo $LASTEXITCODE`). Errors are written to `stderr` and are prefixed with `quotescraper: `.

### Serve the API

```bash
python -m uvicorn --factory quotescraper.api:create_app
```

The API reads from the database the scraper writes; it has no routes that change the database. If you start the API before scraping, you get an empty `quotes.sqlite` and `[]` returned.

- `GET /quotes`: Returns a JSON listing of quotes (text, author, list of tags) in the order in which they were stored. An empty database returns `[]`.
- `/docs`: Displays an interactive page of documentation for the API, displaying its method(s), a sample successful response, and the response schema.

Sample response (trimmed and prettified):

```json
[
    {
        "text": "“The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.”",
        "author": "Albert Einstein",
        "tags": [
            "change",
            "deep-thoughts",
            "thinking",
            "world"
        ]
    },
    {
        "text": "“It is our choices, Harry, that show what we truly are, far more than our abilities.”",
        "author": "J.K. Rowling",
        "tags": [
            "abilities",
            "choices"
        ]
    },
    {
        "text": "“There are only two ways to live your life. One is as though nothing is a miracle. The other is as though everything is a miracle.”",
        "author": "Albert Einstein",
        "tags": [
            "inspirational",
            "life",
            "live",
            "miracle",
            "miracles"
        ]
    },...
]
```

### The database

Quotes are stored in `quotes.sqlite` in the working directory. Duplicate quotes are not stored.

To clear the database and start over:

```bash
rm -f quotes.sqlite          # Windows: Remove-Item quotes.sqlite -ErrorAction SilentlyContinue
```

## Development

Set up the environment as in [Install](#install), but instead of the last step install the development tools too:

```bash
pip install -e ".[dev]"
```

Run the checks before committing:

```bash
ruff check . && ruff format --check . && mypy && pytest
```

In PowerShell, run `python -m mypy` and `python -m pytest` if the .exe launchers are blocked.

CI runs the same checks on Python 3.10 to 3.13.

Note: Fixture information can be found [here](tests/fixtures/README.md).

## Design notes

- **Data source.** [Quotes to Scrape](http://quotes.toscrape.com/js/). A browser is used to render the page because the raw page holds the quotes only as JSON data inside a script, not as HTML. Beautiful Soup is then used to extract the quotes from the rendered HTML.
- **Error handling.** Every expected failure derives from `AppError`. `main()` catches it and prints an error message to `stderr`, without the traceback, and exits with code `1`. Anything that isn't an `AppError` is a bug and is not caught, so the traceback will show. There are three groups:
  - `FetchError`: The browser step failed (the page didn't load in time, the site was unreachable, the quotes never appeared, or Chromium isn't installed).
  - `ParseError`: The page could not be parsed because part of a quote was missing (the author or the quote text), the page held no quotes at all, a URL was repeated, or more than 50 pages were fetched.
  - `StorageError`: The database file could not be opened or its table could not be created, for example because the folder given to `--db` doesn't exist.
- **Parsing.** The parser reads only `text`, `author`, and `tags`. `tags` is not required for the application to function.
- **Encoding.** `stdout` reconfigured to UTF-8, so that output is the same in both Windows and Linux.
- **Network.** Loading a page and waiting for the quotes to appear each have a 5-second timeout, with no retries. The scraper loads all pages per run.
- **Output.** Column widths come from the widest of data or the respective headers, so the table stays aligned whatever the length of the data in each column. The quotes table is not sorted, so it prints in the same order as the returned data.
- **Offline tests with real data.** Fixtures are pages captured from the live website using `curl`, DuckDuckGo's DevTools (Copy outerHTML), or captured with Playwright (rendered as the scraper renders them). Fake fetches are injected into `main()` for testing, and `parse_quotes()` is passed the HTML from a fixture. Storage and API tests use a fresh SQLite file in pytest's `tmp_path`, and the API is tested in-process with FastAPI's `TestClient`, which runs the route on a worker thread as uvicorn does. The suite runs without a network connection or a browser.
- **Storage.** SQLite through the standard library's `sqlite3`, in one table with one row per quote. A `UNIQUE(text, author)` rule in the schema means a repeat scrape adds nothing: the quotes on this site never change, so there is no history to keep. Quotes are saved before the table is printed, so a storage failure means no table. Each run's save uses one transaction per page.
- **Tags.** Stored as a JSON array in a text column (`["change", "deep-thoughts"]`) and turned back into a tuple when loaded. JSON round-trips any list exactly, where a comma-separated string would break on a tag containing a comma. SQLite's `json_each` can filter on a JSON column, which leaves room for a tag filter later without changing the schema.
- **API.** FastAPI, with one read-only route, `GET /quotes`, returning every stored quote in the order it was first saved. An empty database returns `[]`. The app is built by a factory, `create_app(db_path)`, so tests pass their own database; uvicorn's `--factory` option calls it with no arguments, which uses the default `quotes.sqlite`. Each request opens and closes its own database connection, because FastAPI runs the route on a worker thread and a `sqlite3` connection can only be used on the thread that created it.
- **Response model.** `QuoteOut` (Pydantic) defines the JSON the API returns, with `tags` as a list. It is separate from the internal `Quote` dataclass, so the API's shape doesn't change if `Quote` does. FastAPI uses it to validate the response and to document it at `/docs`.
- **Paging.** Follows `li.next` (not just any pager link) until a page has none. `urljoin` turns the relative link into a full URL.
- **Guards.** `ParseError` is raised if a URL is repeated or more than 50 pages are fetched. Loops are caught by the visited check. The page limit prevents the loop from hanging even if the visited check fails.
- **One browser per run.** `open_fetcher()` starts a single instance of Chromium and opens one tab per page.
- **Saving per page.** Pages are saved as they are scraped. If any page fails, `main` exits with `1` without printing a table. Any earlier pages (assuming at least one page was successfully scraped) are already saved and a re-run fills in the remainder.

## Roadmap

- **Milestone 3 (done).** Follow "Next" across every page.
- **Later.** Future improvements:
  - Tag and author filters.
  - Reporting save errors as `StorageError`.
  - `--random` to print a single random quote from the database.
  - `/js-delayed/`, which needs explicit waits.

## Data and attribution

Data from [Quotes to Scrape](http://quotes.toscrape.com/js/).

## License

MIT. See [LICENSE](LICENSE).
