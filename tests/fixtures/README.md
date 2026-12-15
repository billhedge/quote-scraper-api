# quotescraper Test Fixtures

These test fixtures were captured from [Quotes to Scrape](http://quotes.toscrape.com/js/).

- js-page1-raw.html was [captured 07-Dec-2026 at 2116 UTC-5](http://quotes.toscrape.com/js/) using `curl.exe -sL "http://quotes.toscrape.com/js/" -o raw-js.html` (the file was later renamed to `js-page1-raw.html`, but is otherwise unchanged).
- js-page1-rendered.html was [captured 07-Dec-2026 at 2120 UTC-5](http://quotes.toscrape.com/js/) via DuckDuckGo's DevTools, "Copy outerHTML" command.
- js-page1-rendered-missing*.html are modified copies of js-page1-rendered.html with the following introduced defects within `div.quote`:
  - author: quote 1 (Albert Einstein) had its entire `<small>` commented out.
  - tags: quote 1 (Albert Einstein) had all of its `<a class="tag">` instances commented out.
  - text: quote 10 (Steve Martin) had its entire `<span class="text">` commented out.
