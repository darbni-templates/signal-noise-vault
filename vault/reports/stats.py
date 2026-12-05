"""The staff's numbers: stories per section, drafts waiting, corrections and imports."""

from vault.archive import drafts, sections


def overview(conn) -> dict:
    per_section = sections.counts(conn)
    rows = []
    for section in sections.all_sections(conn):
        rows.append({"name": section["name"], "stories": per_section.get(section["id"], 0)})
    (corrections,) = conn.execute("SELECT count(*) FROM corrections").fetchone()
    (imported,) = conn.execute("SELECT count(*) FROM imports").fetchone()
    (words,) = conn.execute("SELECT count(DISTINCT term) FROM terms").fetchone()
    return {
        "sections": rows,
        "stories": sum(per_section.values()),
        "waiting": len(drafts.waiting(conn)),
        "corrections": corrections,
        "imported": imported,
        "indexed_words": words,
    }


def by_month(conn) -> list[dict]:
    """Stories per month (UTC), newest month first."""
    rows = conn.execute(
        "SELECT substr(published_at, 1, 7) AS month, count(*) AS stories FROM articles"
        " GROUP BY month ORDER BY month DESC"
    ).fetchall()
    return [dict(row) for row in rows]
