"""Dates as the site shows them. The database stores UTC ("2026-11-23T21:40")."""

from datetime import datetime

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]  # fmt: skip


def parse(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp)


def local_date(stamp: str) -> str:
    """The day a story came out, as "2026-11-24"."""
    return parse(stamp).date().isoformat()


def long_date(stamp: str) -> str:
    """The day a story came out, as "24 November 2026"."""
    day = parse(local_date(stamp))
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def month_key(stamp: str) -> str:
    """"2026-11": for the archive's month lists."""
    return local_date(stamp)[:7]


def is_after(stamp: str, other: str) -> bool:
    return parse(stamp) > parse(other)
