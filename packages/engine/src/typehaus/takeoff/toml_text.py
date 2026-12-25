"""TOML values both ways, for the state files this package and ``schedule/`` keep."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any


def toml_string(text: str) -> str:
    """A TOML basic string, with the non-ASCII left ALONE.

    ``json.dumps`` escapes an em dash to ``\\u2014``, which is unreadable in a file a person
    edits by hand, and a character past U+FFFF to a surrogate pair, which TOML refuses,
    as it does a bare DEL.
    """
    return json.dumps(str(text), ensure_ascii=False).replace("\x7f", "\\u007f")


def toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and not value.is_integer():
        return repr(value)
    if isinstance(value, (int, float)):
        return str(int(value))
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(toml_string(item) for item in value) + "]"
    return toml_string(value)


def toml_inline(fields: tuple[str, ...], values: Mapping[str, Any]) -> str:
    """``{ a = "x", b = 3 }``: only the fields that carry something. A stated 0 does."""
    parts = [f"{name} = {toml_value(value)}" for name in fields
             if (value := values.get(name)) is not None and value is not False
             and value not in ("", (), [])]
    return "{ " + ", ".join(parts) + " }"


def read_strings(raw: Any, where: str, name: str) -> tuple[str, ...]:
    """A field that must be an array, as strings."""
    if isinstance(raw, str) or not isinstance(raw, (list, tuple)):
        raise ValueError(f"{where}: {name!r} must be an array of strings")
    return tuple(str(item) for item in raw)
