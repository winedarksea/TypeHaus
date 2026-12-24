"""Read ``preferences.toml`` into :class:`~typehaus.checks.registry.Preferences`.

Each table is read against the dataclass that holds it, so a default lives only there, a new
field needs no edit here, and a misspelled key or a wrong type is refused at the file.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import fields
from difflib import get_close_matches
from pathlib import Path
from typing import Any, TypeVar, get_args, get_origin, get_type_hints

try:  # tomllib is stdlib on 3.11+; fall back to tomli on older interpreters
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore[no-redef]

from typehaus.checks.print_layout import parse_sheet_layouts
from typehaus.checks.registry import (
    FramingPreferences,
    MepPreferences,
    PlumbingPreferences,
    Preferences,
    PrintPreferences,
    ReferenceUnderlay,
    StructuralPreferences,
)
from typehaus.findings import HouseInputError

_FILE = "preferences.toml"
#: ``Preferences`` fields that are not ``[envelope]`` keys.
_NOT_ENVELOPE = {"framing", "plumbing", "mep", "structural", "underlays", "print_options",
                 "suppressed", "jurisdiction", "min_partition_stc"}
#: ``[units]`` is a statement for the reader; the engine takes nothing from it.
_TABLES = ("project", "envelope", "framing", "plumbing", "structural", "mep", "acoustics",
           "checks", "print", "underlay", "units")
_UNDERLAY_REQUIRED = ("path", "storey", "width_m", "height_m")
_STAMP_KEYS = ("width_in", "height_in", "right_in", "bottom_in")

_T = TypeVar("_T")


class PreferencesError(HouseInputError):
    """``preferences.toml`` holds something the engine would otherwise ignore or trip over."""


def load_preferences(house_dir: Path) -> Preferences:
    path = house_dir / _FILE
    if not path.exists():
        return Preferences()
    try:
        data = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as exc:
        raise PreferencesError(f"{_FILE}: {exc}") from exc
    _known(data, _TABLES, _FILE)
    envelope = {f.name for f in fields(Preferences)} - _NOT_ENVELOPE
    return Preferences(
        **_values(Preferences, _table(data, "envelope"), "[envelope]", envelope),
        **_values(Preferences, _table(data, "project"), "[project]", {"jurisdiction"}),
        **_values(Preferences, _table(data, "acoustics"), "[acoustics]", {"min_partition_stc"}),
        suppressed=_suppressed(_table(data, "checks")),
        framing=_record(FramingPreferences, _table(data, "framing"), "[framing]"),
        plumbing=_record(PlumbingPreferences, _table(data, "plumbing"), "[plumbing]"),
        mep=_record(MepPreferences, _table(data, "mep"), "[mep]"),
        structural=_record(StructuralPreferences, _table(data, "structural"), "[structural]"),
        underlays=tuple(_underlay(row, f"[[underlay]] entry {n}") for n, row
                        in enumerate(_rows(data, "underlay", "[[underlay]]"), start=1)),
        print_options=_print(_table(data, "print")),
    )


def _suppressed(table: Mapping[str, Any]) -> frozenset[str]:
    _known(table, {"suppress"}, "[checks]")
    return _typed(table.get("suppress", []), frozenset[str], "[checks] suppress")


def _underlay(row: Mapping[str, Any], where: str) -> ReferenceUnderlay:
    _require(row, _UNDERLAY_REQUIRED, where)
    return _record(ReferenceUnderlay, row, where)


def _print(table: Mapping[str, Any]) -> PrintPreferences:
    _known(table, {f.name for f in fields(PrintPreferences)}, "[print]")
    plain = {key: table[key] for key in table if key not in ("sheets", "review_stamp")}
    return _record(PrintPreferences, plain, "[print]",
                   sheets=parse_sheet_layouts(_rows(table, "sheets", "[[print.sheets]]")),
                   review_stamp=_stamp(table) if "review_stamp" in table else None)


def _stamp(table: Mapping[str, Any]) -> tuple[float, ...]:
    where, stamp = "[print.review_stamp]", _table(table, "review_stamp", "[print] ")
    _known(stamp, _STAMP_KEYS, where)
    _require(stamp, _STAMP_KEYS, where)
    return tuple(float(_typed(stamp[key], float, f"{where} {key}")) for key in _STAMP_KEYS)


def _record(cls: type[_T], table: Mapping[str, Any], where: str, **given: Any) -> _T:
    names = {f.name for f in fields(cls)}  # type: ignore[arg-type]
    return cls(**_values(cls, table, where, names), **given)


def _values(cls: type, table: Mapping[str, Any], where: str,
            keys: Collection[str]) -> dict[str, Any]:
    """``table`` as keyword arguments of the dataclass ``cls``."""
    _known(table, keys, where)
    hints = get_type_hints(cls)
    return {key: _typed(value, hints[key], f"{where} {key}") for key, value in table.items()}


def _typed(value: Any, hint: Any, where: str) -> Any:
    """``value`` if it is what the field's annotation takes; TOML has no null to allow for."""
    container, kinds = get_origin(hint), get_args(hint) or (hint,)
    if container in (tuple, frozenset):
        wanted = "a list of strings"
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return container(value)
    elif dict in kinds:
        wanted = "a table of numbers"
        if isinstance(value, dict) and _all_numbers(value):
            return value
    elif float in kinds:
        wanted = "a number"
        if _is_number(value):
            return value
    else:
        wanted = "a string"
        if isinstance(value, str):
            return value
    raise PreferencesError(f"{_FILE} {where}: expected {wanted}, got {value!r}")


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _all_numbers(table: Mapping[str, Any]) -> bool:
    return all(_all_numbers(item) if isinstance(item, dict) else _is_number(item)
               for item in table.values())


def _table(data: Mapping[str, Any], name: str, parent: str = "") -> Mapping[str, Any]:
    table = data.get(name, {})
    if not isinstance(table, dict):
        raise PreferencesError(f"{_FILE} {parent}{name}: expected a table, got {table!r}")
    return table


def _rows(data: Mapping[str, Any], name: str, where: str) -> list[Mapping[str, Any]]:
    rows = data.get(name, [])
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise PreferencesError(f"{_FILE} {where}: expected a list of tables, got {rows!r}")
    return rows


def _known(table: Mapping[str, Any], keys: Collection[str], where: str) -> None:
    for key in table:
        if key not in keys:
            close = get_close_matches(key, keys, n=1)
            hint = f"did you mean {close[0]}?" if close else f"known: {', '.join(sorted(keys))}"
            at = where if where == _FILE else f"{_FILE} {where}"
            raise PreferencesError(f"{at}: unknown key {key}; {hint}")


def _require(table: Mapping[str, Any], keys: Collection[str], where: str) -> None:
    if missing := [key for key in keys if key not in table]:
        raise PreferencesError(f"{_FILE} {where}: missing {', '.join(missing)}")
