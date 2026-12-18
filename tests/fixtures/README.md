# quotescraper Test Fixtures

These test fixtures were captured from [Quotes to Scrape](http://quotes.toscrape.com/js/).

- js-page1-raw.html was [captured 07-Dec-2026 at 2116 UTC-5](http://quotes.toscrape.com/js/) using `curl.exe -sL "http://quotes.toscrape.com/js/" -o raw-js.html` (the file was later renamed to `js-page1-raw.html`, but is otherwise unchanged).
- js-page1-rendered.html was [captured 07-Dec-2026 at 2120 UTC-5](http://quotes.toscrape.com/js/) via DuckDuckGo's DevTools, "Copy outerHTML" command.
- js-page1-rendered-missing*.html are modified copies of js-page1-rendered.html with the following introduced defects within `div.quote`:
  - author: quote 1 (Albert Einstein) had its entire `<small>` commented out.
  - tags: quote 1 (Albert Einstein) had all of its `<a class="tag">` instances commented out.
  - text: quote 10 (Steve Martin) had its entire `<span class="text">` commented out.
- js-page2-rendered.html was [captured 16-Dec-2026 at 2227 UTC-5](http://quotes.toscrape.com/js/page/2/) using the scraper's own browser code (`fetch_rendered`, since replaced by `open_fetcher`). This page has both Previous and Next links.
- js-page10-rendered.html was [captured 16-Dec-2026 at 2227 UTC-5](http://quotes.toscrape.com/js/page/10/) using the scraper's own browser code (`fetch_rendered`, since replaced by `open_fetcher`). This page only has the Previous link.
