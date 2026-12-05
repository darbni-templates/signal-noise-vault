"""The site's clock. Use clock.now(), never datetime.now(): tests set the time with the app's NOW
setting (Bahrain time, like "2026-11-24T10:00")."""

from datetime import datetime, timedelta, timezone

from flask import current_app

BAHRAIN = timezone(timedelta(hours=3), "Asia/Bahrain")  # UTC+3 all year


def now() -> datetime:
    fixed = current_app.config.get("NOW")
    if fixed:
        return datetime.fromisoformat(fixed).replace(tzinfo=BAHRAIN)
    return datetime.now(BAHRAIN)


def utc_stamp() -> str:
    """Now in UTC, as the database stores times: "2026-11-24T07:00"."""
    return now().astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
