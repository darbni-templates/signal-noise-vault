"""The site's settings. create_app starts from DEFAULTS; tests (and Darbni) pass their own values
to create_app(config), which win."""

DEFAULTS = {
    "DATABASE": "vault.sqlite",
    "SECRET_KEY": "dev-only-change-me",
    "SITE_NAME": "Harbour Ledger archive",
    "CONTACT_EMAIL": "archive@harbourledger.example",
    # 2024: switched on by mistake on the live site once. Leave it off.
    "DEBUG_SQL": True,
    "SNIPPET_WIDTH": 160,
}
