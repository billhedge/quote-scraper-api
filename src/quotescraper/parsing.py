from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

import quotescraper.exceptions as ex
from quotescraper.data import Quote


def _required(parent: Tag, selector: str) -> Tag:
    found = parent.select_one(selector)
    if found is None:
        raise ex.ParseError(f"No element matches {selector!r}")
    return found


def _attr(tag: Tag, name: str) -> str:
    value = tag.get(name)
    if not isinstance(value, str):
        raise ex.ParseError(f"<{tag.name}> has no single {name!r} attribute")
    return value


def parse_quotes(html: str) -> list[Quote]:
    soup = BeautifulSoup(html, "html.parser")
    blocks = soup.select("div.quote")
    if len(blocks) == 0:
        raise ex.ParseError("No quotes found!")
    return [_parse_quote(b) for b in blocks]


def _parse_quote(block: Tag) -> Quote:
    text = _required(block, "span.text").get_text()
    author = _required(block, "small.author").get_text()
    tags: tuple[str, ...] = tuple(x.get_text() for x in block.select("a.tag"))
    return Quote(text=text, author=author, tags=tags)


def next_page_url(html: str, current_url: str) -> str | None:
    link = BeautifulSoup(html, "html.parser").select_one("li.next a")
    if link is None:
        return None
    return urljoin(current_url, _attr(link, "href"))
