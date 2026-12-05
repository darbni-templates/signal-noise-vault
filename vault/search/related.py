"""Related stories for the box under an article (templates/_related.html).

2025: meant to ask the AI which stories of the same tags fit best. Never finished: the box stays
empty until related_for returns something.
"""


def related_for(article) -> list[dict]:
    """Up to 3 related stories: {"id", "headline"} each."""
    return []
