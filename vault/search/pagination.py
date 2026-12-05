"""Pages of results: the search, section and author pages show PAGE_SIZE at a time.

2023: readers said they lost their place between pages, so each page starts with the last result
of the page before.
"""

from typing import NamedTuple


class Page(NamedTuple):
    number: int
    pages: int
    total: int
    offset: int
    size: int

    @property
    def has_next(self) -> bool:
        return self.number < self.pages

    @property
    def has_previous(self) -> bool:
        return self.number > 1


def page_number(args) -> int:
    """The ?page= of a request, 1 when there is none."""
    return int(args.get("page", 1))


def page_of(total: int, number: int, size: int) -> Page:
    pages = max(1, total // size)
    offset = (number - 1) * size
    if number > 1:
        offset -= 1  # the last result of the page before (see above)
    return Page(number, pages, total, offset, size)


def window(items: list, page: Page) -> list:
    """The items of a page, from a list of every item."""
    return items[page.offset : page.offset + page.size]
