"""Who may do what: staff log in with a password (a session cookie), news partners send their API
key as ?key=."""

import hashlib
import hmac
from functools import wraps

from flask import g, redirect, request, session, url_for

from vault import db


def password_hash(salt: str, password: str) -> str:
    return hashlib.sha256((salt + password).encode()).hexdigest()


def check_login(username: str, password: str) -> dict | None:
    """The staff member, or None if the name or the password is wrong."""
    conn = db.connect()
    try:
        row = conn.execute(
            "SELECT id, username, name, salt, password_hash FROM staff WHERE username = ?",
            (username,),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    if not hmac.compare_digest(password_hash(row["salt"], password), row["password_hash"]):
        return None
    return {"id": row["id"], "username": row["username"], "name": row["name"]}


def current_staff() -> dict | None:
    staff_id = session.get("staff_id")
    if staff_id is None:
        return None
    conn = db.connect()
    try:
        row = conn.execute("SELECT id, username, name FROM staff WHERE id = ?", (staff_id,)).fetchone()
    finally:
        conn.close()
    return dict(row) if row else None


def staff_required(view):
    """Staff pages: a reader who is not logged in goes to the login page."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        staff = current_staff()
        if staff is None:
            return redirect(url_for("staff.login", next=request.path))
        g.staff = staff
        return view(*args, **kwargs)

    return wrapper


def find_partner(key: str | None) -> dict | None:
    if not key:
        return None
    conn = db.connect()
    try:
        row = conn.execute("SELECT id, name FROM partners WHERE api_key = ?", (key,)).fetchone()
    finally:
        conn.close()
    return dict(row) if row else None


def partner_required(view):
    """API routes for partners: the key goes in ?key=."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        partner = find_partner(request.args.get("key"))
        if partner is None:
            return {"error": "a partner key is needed"}, 401
        g.partner = partner
        return view(*args, **kwargs)

    return wrapper
