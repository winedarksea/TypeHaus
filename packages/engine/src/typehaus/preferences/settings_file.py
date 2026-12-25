"""Read a house's TOML settings file against the dataclass that holds each table.

A default lives only on the dataclass, a new field needs no edit here, and a misspelled key or
a wrong type is refused at the file, by name.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass, fields
from difflib import get_close_matches
from pathlib import Path
from typing import Any, TypeVar, get_args, get_origin, get_type_hints

try:  # tomllib is stdlib on 3.11+; fall back to tomli on older interpreters
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore[no-redef]

from typehaus.findings import HouseInputError

_T = TypeVar("_T")


class PreferencesError(HouseInputError):
    """A settings file holds something the engine would otherwise ignore or trip over."""


@dataclass(frozen=True)
class SettingsFile:
    """One settings file by name; every refusal starts with it."""

    name: str

    def error(self, where: str, problem: str) -> PreferencesError:
        return PreferencesError(f"{self.name}{where and ' ' + where}: {problem}")

    def read(self, house_dir: Path) -> dict[str, Any] | None:
        """The file's tables, or ``None`` where the house has no such file."""
        path = house_dir / self.name
        if not path.exists():
            return None
        try:
            return tomllib.loads(path.read_text())
        except tomllib.TOMLDecodeError as exc:
            raise self.error("", str(exc)) from exc

    def table(self, data: Mapping[str, Any], name: str, parent: str = "") -> Mapping[str, Any]:
        table = data.get(name, {})
        if not isinstance(table, dict):
            raise self.error(f"{parent}{name}", f"expected a table, got {table!r}")
        return table

    def rows(self, data: Mapping[str, Any], name: str, where: str) -> list[Mapping[str, Any]]:
        rows = data.get(name, [])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise self.error(where, f"expected a list of tables, got {rows!r}")
        return rows

    def known(self, table: Mapping[str, Any], keys: Collection[str], where: str = "") -> None:
        for key in table:
            if key not in keys:
                close = get_close_matches(key, keys, n=1)
                hint = (f"did you mean {close[0]}?" if close
                        else f"known: {', '.join(sorted(keys))}")
                raise self.error(where, f"unknown key {key}; {hint}")

    def require(self, table: Mapping[str, Any], keys: Collection[str], where: str = "") -> None:
        if missing := [key for key in keys if key not in table]:
            raise self.error(where, f"missing {', '.join(missing)}")

    def record(self, cls: type[_T], table: Mapping[str, Any], where: str, **given: Any) -> _T:
        names = {f.name for f in fields(cls)}  # type: ignore[arg-type]
        return cls(**self.values(cls, table, where, names), **given)

    def values(self, cls: type, table: Mapping[str, Any], where: str,
               keys: Collection[str]) -> dict[str, Any]:
        """``table`` as keyword arguments of the dataclass ``cls``."""
        self.known(table, keys, where)
        hints = get_type_hints(cls)
        return {key: self.typed(value, hints[key], f"{where} {key}".lstrip())
                for key, value in table.items()}

    def typed(self, value: Any, hint: Any, where: str) -> Any:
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
        elif bool in kinds:
            wanted = "true or false"
            if isinstance(value, bool):
                return value
        elif float in kinds:
            wanted = "a number"
            if _is_number(value):
                return value
        else:
            wanted = "a string"
            if isinstance(value, str):
                return value
        raise self.error(where, f"expected {wanted}, got {value!r}")


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _all_numbers(table: Mapping[str, Any]) -> bool:
    return all(_all_numbers(item) if isinstance(item, dict) else _is_number(item)
               for item in table.values())
