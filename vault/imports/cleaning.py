"""Cleans the text the wire feed sends: HTML, curly quotes and stray spaces."""

import html
import re

TAG = re.compile(r"<[^>]+>")
QUOTES = {"“": '"', "”": '"', "‘": "'", "’": "'", " ": " "}


def plain_quotes(text: str) -> str:
    for curly, plain in QUOTES.items():
        text = text.replace(curly, plain)
    return text


def clean_line(line: str) -> str:
    return " ".join(plain_quotes(html.unescape(TAG.sub(" ", line))).split())


def clean_body(text: str) -> str:
    """One paragraph per line, no HTML, no empty lines."""
    text = re.sub(r"(?i)<br\s*/?>|</p>", "\n", text)
    lines = (clean_line(line) for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def clean_headline(text: str) -> str:
    return clean_line(text)[:200]
