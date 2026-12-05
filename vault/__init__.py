"""Harbour Ledger's archive site: every story the paper published since 2019, its search, the
partner API for Gulf Wire and Bahrain Radio, and the staff pages."""

from flask import Flask

from vault import clock, config, db
from vault.archive import comments as comment_store
from vault.print_edition import routes as print_routes
from vault.reports import most_read
from vault.util import dates
from vault.web import api, comments, public, reports, staff, summaries


def create_app(settings=None):
    app = Flask(__name__)
    app.config.update(config.DEFAULTS, PAGE_SIZE=10)
    app.config.update(settings or {})
    db.migrate(app.config["DATABASE"])  # runs the new files in vault/migrations/
    for area in (public, api, staff, comments, reports, summaries, most_read):
        app.register_blueprint(area.bp)
    app.register_blueprint(print_routes.bp)  # the print edition
    app.jinja_env.globals.update(
        now=clock.now, site_name=app.config["SITE_NAME"], approved_comments=comment_store.shown_under
    )
    app.jinja_env.filters["long_date"] = dates.long_date
    app.jinja_env.filters["local_date"] = dates.local_date
    return app
