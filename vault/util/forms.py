"""Reading what readers and staff type in forms: trimmed text, limits, clear errors."""

import re

CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class FormError(ValueError):
    """A form value we can't accept. The message is shown to the person who typed it."""


def text_field(form, name: str, label: str, max_length: int, required: bool = True) -> str:
    """The field's text: trimmed, without control characters, at most max_length long."""
    value = CONTROL.sub("", form.get(name, "") or "").strip()
    if required and not value:
        raise FormError(f"{label} is missing.")
    if len(value) > max_length:
        raise FormError(f"{label} is too long (at most {max_length} characters).")
    return value


def choice_field(form, name: str, label: str, choices: tuple[str, ...]) -> str:
    value = (form.get(name, "") or "").strip()
    if value not in choices:
        raise FormError(f"{label} must be one of: {', '.join(choices)}.")
    return value


def month_field(args, name: str = "month") -> str | None:
    """A month like "2026-11", or None when the field is empty. FormError when it is wrong."""
    value = (args.get(name, "") or "").strip()
    if not value:
        return None
    if not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", value):
        raise FormError("The month must look like 2026-11.")
    return value


def day_field(args, name: str) -> str | None:
    value = (args.get(name, "") or "").strip()
    if not value:
        return None
    if not re.fullmatch(r"20\d\d-\d\d-\d\d", value):
        raise FormError("The day must look like 2026-11-24.")
    return value
