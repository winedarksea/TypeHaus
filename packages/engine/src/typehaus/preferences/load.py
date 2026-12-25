"""Read ``preferences.toml`` into :class:`~typehaus.preferences.Preferences`.

Each table is read against the dataclass that holds it, so a default lives only there, a new
field needs no edit here, and a misspelled key or a wrong type is refused at the file.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, replace
from pathlib import Path
from typing import Any

from typehaus.preferences.jurisdiction_file import house_profile
from typehaus.preferences.model import (
    FramingPreferences,
    HouseStandards,
    MepPreferences,
    PlumbingPreferences,
    Preferences,
    PrintPreferences,
    ReferenceUnderlay,
    StructuralPreferences,
)
from typehaus.preferences.print_layout import parse_sheet_layouts
from typehaus.preferences.settings_file import SettingsFile

_FILE = SettingsFile("preferences.toml")
#: ``Preferences`` fields that are not ``[envelope]`` keys.
_NOT_ENVELOPE = {"framing", "plumbing", "mep", "structural", "standards", "underlays",
                 "print_options", "suppressed", "staged", "jurisdiction", "place",
                 "min_partition_stc"}
#: ``[units]`` is a statement for the reader; the engine takes nothing from it.
_TABLES = ("project", "envelope", "framing", "plumbing", "structural", "mep", "acoustics",
           "standards", "checks", "print", "underlay", "units")
_UNDERLAY_REQUIRED = ("path", "storey", "width_m", "height_m")
_STAMP_KEYS = ("width_in", "height_in", "right_in", "bottom_in")


def load_preferences(house_dir: Path) -> Preferences:
    """The house's settings: ``preferences.toml`` and, where it has one, ``jurisdiction.toml``."""
    preferences, place = _read(house_dir), house_profile(house_dir)
    if place is None:
        return preferences
    named = preferences.jurisdiction
    if named not in (None, place.profile.name, place.extends):
        raise _FILE.error("[project] jurisdiction", f"{named!r}, but jurisdiction.toml makes "
                          f"{place.profile.name!r} out of {place.extends!r}")
    return replace(preferences, place=place.profile)


def _read(house_dir: Path) -> Preferences:
    data = _FILE.read(house_dir)
    if data is None:
        return Preferences()
    _FILE.known(data, _TABLES)
    envelope = {f.name for f in fields(Preferences)} - _NOT_ENVELOPE
    return Preferences(
        **_FILE.values(Preferences, _FILE.table(data, "envelope"), "[envelope]", envelope),
        **_FILE.values(Preferences, _FILE.table(data, "project"), "[project]", {"jurisdiction"}),
        **_FILE.values(Preferences, _FILE.table(data, "acoustics"), "[acoustics]",
                       {"min_partition_stc"}),
        suppressed=_suppressed(_FILE.table(data, "checks")),
        staged=_staged(_FILE.table(data, "checks")),
        framing=_FILE.record(FramingPreferences, _FILE.table(data, "framing"), "[framing]"),
        plumbing=_FILE.record(PlumbingPreferences, _FILE.table(data, "plumbing"), "[plumbing]"),
        mep=_FILE.record(MepPreferences, _FILE.table(data, "mep"), "[mep]"),
        structural=_FILE.record(StructuralPreferences, _FILE.table(data, "structural"),
                                "[structural]"),
        standards=_FILE.record(HouseStandards, _FILE.table(data, "standards"), "[standards]"),
        underlays=tuple(_underlay(row, f"[[underlay]] entry {n}") for n, row
                        in enumerate(_FILE.rows(data, "underlay", "[[underlay]]"), start=1)),
        print_options=_print(_FILE.table(data, "print")),
    )


def _suppressed(table: Mapping[str, Any]) -> frozenset[str]:
    _FILE.known(table, {"suppress", "staged"}, "[checks]")
    return _FILE.typed(table.get("suppress", []), frozenset[str], "[checks] suppress")


def _staged(table: Mapping[str, Any]) -> dict[str, str]:
    where, staged = "[checks.staged]", _FILE.table(table, "staged", "[checks] ")
    reasons = {key: _FILE.typed(value, str, f"{where} {key!r}") for key, value in staged.items()}
    if silent := sorted(key for key, reason in reasons.items() if not reason.strip()):
        raise _FILE.error(where, f"say why beside {', '.join(silent)}")
    return reasons


def _underlay(row: Mapping[str, Any], where: str) -> ReferenceUnderlay:
    _FILE.require(row, _UNDERLAY_REQUIRED, where)
    return _FILE.record(ReferenceUnderlay, row, where)


def _print(table: Mapping[str, Any]) -> PrintPreferences:
    _FILE.known(table, {f.name for f in fields(PrintPreferences)}, "[print]")
    plain = {key: table[key] for key in table if key not in ("sheets", "review_stamp")}
    return _FILE.record(PrintPreferences, plain, "[print]",
        sheets=parse_sheet_layouts(_FILE.rows(table, "sheets", "[[print.sheets]]")),
        review_stamp=_stamp(table) if "review_stamp" in table else None)


def _stamp(table: Mapping[str, Any]) -> tuple[float, ...]:
    where, stamp = "[print.review_stamp]", _FILE.table(table, "review_stamp", "[print] ")
    _FILE.known(stamp, _STAMP_KEYS, where)
    _FILE.require(stamp, _STAMP_KEYS, where)
    return tuple(float(_FILE.typed(stamp[key], float, f"{where} {key}")) for key in _STAMP_KEYS)
