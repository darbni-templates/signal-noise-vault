from vault.imports import cleaning
from vault.util import text


def test_excerpt_keeps_whole_words():
    assert text.excerpt("one two three four", 9) == "one two..."


def test_slugify():
    assert text.slugify("Saudi Arabia") == "saudi-arabia"


def test_cleaning_the_wire_text():
    assert cleaning.clean_body("<p>One</p><p>Two \u201cthree\u201d</p>") == 'One\nTwo "three"'
