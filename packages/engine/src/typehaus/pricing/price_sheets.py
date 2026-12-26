"""Dated price sheets, and which one prices a row (``docs/prices-toml-format.md``).

A sheet is a TOML file of prices with one seller, kind, date and place; a row may override
any of them. A house reads its own ``prices/`` folder plus every folder ``[book] use`` names,
and :func:`apply_book` picks one price per key, each half (material, labour) on its own.
The engine still ships no prices: a sheet belongs to a house or to the repo beside it.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date as Date
from pathlib import Path
from typing import Any

from typehaus.pricing.price_file import (
    _SECTIONS,
    DRIVER_SECTION,
    INSTALLED,
    LABOUR,
    MATERIAL,
    PriceRange,
    PriceSource,
    UnitPrice,
    _driver,
    _range,
    _unit,
)

#: The house's own sheets sit here, beside ``prices.toml``.
SHEETS_DIRNAME = "prices"
#: Same format, gitignored, under any sheet folder.
PRIVATE_DIRNAME = "private"

#: Where a price came from. ``guess`` is the only one that loses to every other.
KINDS = ("retail", "list", "guide", "quote", "paid", "guess")
GUESS = "guess"

_HALVES = (MATERIAL, LABOUR, INSTALLED)
_SOURCE_FIELDS = frozenset({"seller", "kind", "date", "place", "url", "valid_until", "ref",
                            "tax_included", "note"})
_ROW_FIELDS = _SOURCE_FIELDS | {*_HALVES, "unit", "driver", "buys", "labour_kind"}
#: Kinds that price goods over a counter: they say nothing about the work of installing them.
_GOODS_ONLY = frozenset({"retail", "list"})
_SHEET_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}(?=-|$)")
_BUYS = re.compile(r"^\s*(?P<n>\d+(?:\.\d+)?)\s+(?P<unit>\S+)\s*$")
_PLACE = re.compile(r"^[A-Z]{2}(-[A-Za-z0-9]+)*$")

#: Layers, best first. An inline row is the house's ``prices.toml``.
_INLINE, _PINNED, _HOUSE, _SHARED = 3, 2, 1, 0

Key = tuple[str, str]


@dataclass(frozen=True)
class PriceBook:
    """What the sheets were read against, and what the reader should be told about them."""

    as_of: Date | None = None
    place: str | None = None
    sheets: tuple[str, ...] = ()
    notices: tuple[str, ...] = ()
    #: (section, key) -> the sheets that tied for it; the last file name won.
    ties: Mapping[Key, tuple[str, ...]] = field(default_factory=dict)
    #: Keys priced by shared sheets alone: one this house never uses is not a dead row.
    shared_only: frozenset[Key] = frozenset()


@dataclass(frozen=True)
class _Candidate:
    half: str
    value: PriceRange
    unit: str | None
    driver: str | None
    source: PriceSource
    layer: int


@dataclass(frozen=True)
class _Sheet:
    stem: str
    label: str
    house: bool
    rows: Mapping[Key, tuple[_Candidate, ...]]


# --- reading ------------------------------------------------------------------------------

def _date(raw: object, where: str) -> Date:
    if isinstance(raw, Date):  # tomllib gives a datetime for a date with a time
        return Date(raw.year, raw.month, raw.day)
    try:
        return Date.fromisoformat(str(raw))
    except ValueError:
        raise ValueError(f"{where} must be a date like 2026-12-24, not {raw!r}") from None


def _place(raw: object, where: str) -> str:
    place = str(raw)
    if not _PLACE.match(place):
        raise ValueError(f'{where} must read like "US", "US-MN" or "US-MN-55112", not {raw!r}')
    return place


def _source_fields(raw: Mapping[str, Any], where: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, value in raw.items():
        if name in ("date", "valid_until"):
            out[name] = _date(value, f"{where} {name}")
        elif name == "place":
            out[name] = _place(value, f"{where} place")
        elif name == "kind":
            if value not in KINDS:
                raise ValueError(f"{where} kind = {value!r}; expected one of {list(KINDS)}")
            out[name] = value
        elif name == "tax_included":
            if not isinstance(value, bool):
                raise ValueError(f"{where} tax_included must be true or false")
            out[name] = value
        else:
            out[name] = str(value)
    return out


def _section_unit(section: str) -> str:
    from typehaus.pricing.prices import ESTIMATE_PLANS

    return next(unit for name, _bom, _key, _qty, unit in ESTIMATE_PLANS if name == section)


def _buys(raw: object, unit: str, where: str) -> float:
    """``"250 ea"`` -> 250.0: how many billed units the written price buys."""
    match = _BUYS.match(str(raw))
    if not match or float(match["n"]) <= 0:
        raise ValueError(f'{where} buys = {raw!r}; write a count and a unit, "250 ea"')
    if match["unit"].lower() != unit.lower():
        raise ValueError(f"{where} buys = {raw!r}, but the row is billed by the {unit}")
    return float(match["n"])


def _labour_source(raw: Mapping[str, Any], source: PriceSource, where: str) -> PriceSource:
    """A shop's price covers goods, so the labour beside it is a guess unless the row says."""
    if "labour_kind" in raw:
        kind = raw["labour_kind"]
        if kind not in KINDS:
            raise ValueError(f"{where} labour_kind = {kind!r}; expected one of {list(KINDS)}")
        return replace(source, kind=kind)
    if source.kind in _GOODS_ONLY:
        return replace(source, kind=GUESS, seller=None, url=None)
    return source


def _row(section: str, key: str, raw: object, path: Path, base: PriceSource,
         layer: int) -> tuple[_Candidate, ...]:
    where = f"{path}: [{section}] {key!r}"
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must say what it prices: "
                         "{ material = ... }, { labour = ... } or { installed = ... }")
    unknown = sorted(set(raw) - _ROW_FIELDS)
    if unknown:
        raise ValueError(f"{where} has unexpected key(s) {unknown}; "
                         f"expected {sorted(_ROW_FIELDS)}")
    halves = [half for half in _HALVES if half in raw]
    if not halves or (INSTALLED in halves and len(halves) > 1):
        raise ValueError(f"{where} needs `material`, `labour` or both, or one `installed`")
    source = replace(base, **_source_fields(
        {k: v for k, v in raw.items() if k in _SOURCE_FIELDS}, where))
    if "labour_kind" in raw and LABOUR not in raw:
        raise ValueError(f"{where} has a labour_kind but no labour")
    labour_source = _labour_source(raw, source, where)
    driver = _driver(section, key, raw["driver"], path) if "driver" in raw else None
    unit = _unit(section, key, raw["unit"], path, driven=driver is not None) \
        if "unit" in raw else None
    # The price as sold covers the goods; labour is always per billed unit.
    count = _buys(raw["buys"], unit or _section_unit(section), where) if "buys" in raw else 1.0
    out = []
    for half in halves:
        value = _range(section, key, raw[half], path, f" {half}")
        if count != 1.0 and half != LABOUR:
            value = value.times(1.0 / count)
        out.append(_Candidate(half, value, unit, driver,
                              labour_source if half == LABOUR else source, layer))
    return tuple(out)


def read_sheet(path: Path, label: str, *, house: bool) -> _Sheet:
    """Parse one sheet. A malformed one raises, naming the file and the key."""
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    header = data.pop("sheet", None)
    if not isinstance(header, dict):
        raise ValueError(f"{path}: a price sheet needs a [sheet] table")
    unknown = sorted(set(header) - _SOURCE_FIELDS)
    if unknown:
        raise ValueError(f"{path}: [sheet] has unexpected key(s) {unknown}; "
                         f"expected {sorted(_SOURCE_FIELDS)} (prices are US dollars)")
    if "kind" not in header:
        raise ValueError(f"{path}: [sheet] needs a kind, one of {list(KINDS)}")
    unknown = sorted(set(data) - set(_SECTIONS))
    if unknown:
        raise ValueError(f"{path}: unknown section(s) {unknown}")
    if not house and data.get(DRIVER_SECTION):
        raise ValueError(f"{path}: [{DRIVER_SECTION}] is one house's own scope; "
                         "it belongs in that house's prices/ folder")
    base = PriceSource(sheet=path.stem, file=label, **_source_fields(header, f"{path}: [sheet]"))
    layer = _HOUSE if house else _SHARED
    rows = {(section, str(key)): _row(section, str(key), raw, path, base, layer)
            for section, table in data.items() for key, raw in table.items()}
    return _Sheet(path.stem, label, house, rows)


def _folder(root: Path, label: str, *, house: bool) -> list[_Sheet]:
    out = []
    for folder, name in ((root, label), (root / PRIVATE_DIRNAME, f"{label}/{PRIVATE_DIRNAME}")):
        if folder.is_dir():
            out += [read_sheet(path, f"{name}/{path.name}", house=house)
                    for path in sorted(folder.glob("*.toml"))]
    return out


def read_book(house_dir: Path, data: Mapping[str, Any],
              path: Path) -> tuple[PriceBook, list[_Sheet], dict[Key, str]] | None:
    """The house's ``[book]``, sheets and pins; ``None`` for a house that has neither."""
    raw = data.get("book")
    sheets = _folder(house_dir / SHEETS_DIRNAME, SHEETS_DIRNAME, house=True)
    if raw is None and not sheets:
        return None
    raw = raw or {}
    unknown = sorted(set(raw) - {"use", "as_of", "place"})
    if unknown:
        raise ValueError(f"{path}: [book] has unexpected key(s) {unknown}; "
                         "expected use, as_of, place")
    use = raw.get("use") or []
    if not isinstance(use, list) or not all(isinstance(item, str) for item in use):
        raise ValueError(f'{path}: [book] use must be a list of folders, ["../../prices"]')
    if use and "place" not in raw:
        raise ValueError(f"{path}: [book] place is needed to choose between shared sheets, "
                         'e.g. place = "US-MN"')
    notices = []
    for item in use:
        folder = house_dir / Path(item).expanduser()
        if folder.is_dir():
            sheets += _folder(folder, item.rstrip("/"), house=False)
        else:
            notices.append(f"price folder {item!r} was not found; the rows it prices are missing")
    pins: dict[Key, str] = {}
    for name, stem in (data.get("pins") or {}).items():
        section, _, key = str(name).partition(":")
        if section not in _SECTIONS or not key:
            raise ValueError(f'{path}: [pins] {name!r} must read "section:key"')
        pins[(section, key)] = str(stem)
    book = PriceBook(
        as_of=_date(raw["as_of"], f"{path}: [book] as_of") if "as_of" in raw else None,
        place=_place(raw["place"], f"{path}: [book] place") if "place" in raw else None,
        sheets=tuple(sheet.label for sheet in sheets), notices=tuple(notices))
    return book, sheets, pins


# --- choosing -----------------------------------------------------------------------------

def _nearness(sheet: str | None, house: str | None) -> int | None:
    """Shared leading segments; ``None`` when the two are different places."""
    if sheet is None or house is None:
        return 0
    shared = 0
    for left, right in zip(sheet.split("-"), house.split("-")):  # noqa: B905
        if left != right:
            return None
        shared += 1
    return shared


def _sort_date(source: PriceSource) -> Date:
    """The row's own date, else its sheet's file name's. An undated row still reports undated."""
    if source.date:
        return source.date
    stated = _SHEET_DATE.match(source.sheet)
    try:
        return Date.fromisoformat(stated.group()) if stated else Date.min
    except ValueError:
        return Date.min


def _rank(item: _Candidate, place: str | None) -> tuple[int, bool, int, int, Date]:
    """``prices.toml``, pin, then any source before any guess, and the house before shared."""
    source = item.source
    return (item.layer if item.layer >= _PINNED else _SHARED, source.kind != GUESS, item.layer,
            _nearness(source.place, place) or 0, _sort_date(source))


def _eligible(item: _Candidate, book: PriceBook) -> bool:
    if item.layer >= _PINNED:
        return True
    source = item.source
    if book.as_of and source.date and source.date > book.as_of:
        return False
    return _nearness(source.place, book.place) is not None


def _best(items: list[_Candidate], book: PriceBook) -> tuple[_Candidate | None, tuple[str, ...]]:
    """The winner, and the files that tied with it at a different price."""
    if not items:
        return None, ()
    items = sorted(items, key=lambda i: (_rank(i, book.place), i.source.sheet, i.source.file))
    winner = items[-1]
    tied = [i for i in items if _rank(i, book.place) == _rank(winner, book.place)
            and (i.value != winner.value or i is winner)]
    return winner, tuple(i.source.file for i in tied) if len(tied) > 1 else ()


def _merge(where: str, material: _Candidate, labour: _Candidate) -> UnitPrice:
    if (material.unit, material.driver) != (labour.unit, labour.driver):
        raise ValueError(
            f"{where}: material is per {material.driver or material.unit or 'section unit'} "
            f"({material.source.file}) and labour per "
            f"{labour.driver or labour.unit or 'section unit'} ({labour.source.file}); "
            "both halves of a price need the same unit")
    whole = material.value.plus(labour.value)
    sources = ((material.source,) if material.source == labour.source else
               (replace(material.source, part=MATERIAL), replace(labour.source, part=LABOUR)))
    return UnitPrice(whole.low, whole.high, INSTALLED, material.value, labour.value,
                     material.unit, material.driver, sources)


def _choose(where: str, items: list[_Candidate], book: PriceBook,
            notices: list[str]) -> tuple[UnitPrice | None, tuple[str, ...]]:
    """One key's price. A lone half never displaces an ``installed`` price."""
    best = {half: _best([i for i in items if i.half == half], book) for half in _HALVES}
    material, labour, installed = (best[half][0] for half in _HALVES)
    if installed is not None:
        halves = [h for h in (material, labour) if h is not None]
        beaten = [h for h in halves if _rank(h, book.place) > _rank(installed, book.place)]
        if len(halves) < 2 or not beaten:
            if beaten:
                notices.append(f"{where}: {beaten[0].source.file} gives only {beaten[0].half}, "
                               f"so the installed price in {installed.source.file} stands")
            return (UnitPrice(installed.value.low, installed.value.high, INSTALLED, None, None,
                              installed.unit, installed.driver, (installed.source,)),
                    best[INSTALLED][1])
    if material is not None and labour is not None:
        return _merge(where, material, labour), best[MATERIAL][1] or best[LABOUR][1]
    lone = material or labour
    if lone is None:
        return None, ()
    return UnitPrice(lone.value.low, lone.value.high, lone.half, None, None, lone.unit,
                     lone.driver, (lone.source,)), best[lone.half][1]


def _inline(price: UnitPrice, path: Path) -> list[_Candidate]:
    """A ``prices.toml`` row as candidates that outrank every sheet."""
    source = PriceSource(sheet=path.stem, file=path.name)
    parts = ([(MATERIAL, price.material), (LABOUR, price.labour)] if price.is_split
             else [(price.basis, PriceRange(price.low, price.high))])
    return [_Candidate(half, value, price.unit, price.driver, source, _INLINE)
            for half, value in parts if value is not None]


def _check_broader_labour(chosen: Mapping[str, Mapping[str, UnitPrice]]) -> None:
    """A narrow key's lone material would silently drop the labour its broad key carries."""
    from typehaus.pricing.prices import QUALIFIED_KEY_FIELD

    for section, table in chosen.items():
        if section not in QUALIFIED_KEY_FIELD:
            continue
        for key, price in table.items():
            broad = key
            while price.basis == MATERIAL and ":" in broad:
                broad = broad.rpartition(":")[0]
                if broad in table and table[broad].labour is not None:
                    raise ValueError(
                        f"[{section}] {key!r} has only a material price "
                        f"({price.sources[0].file}), but {broad!r} has labour. Give {key!r} a "
                        "labour price, or labour = 0 if it is billed elsewhere")


def apply_book(path: Path, inline: Mapping[str, Mapping[str, UnitPrice]],
               read: tuple[PriceBook, list[_Sheet], dict[Key, str]],
               ) -> tuple[dict[str, dict[str, UnitPrice]], PriceBook]:
    """Every section's prices with the sheets folded in, and the book as it was applied."""
    book, sheets, pins = read
    notices = list(book.notices)
    if book.as_of is None:  # ages need an anchor; today's date would not be reproducible
        dates = [c.source.date for s in sheets for row in s.rows.values() for c in row
                 if c.source.date]
        book = replace(book, as_of=max(dates, default=None))
    items: dict[Key, list[_Candidate]] = {}
    for section, table in inline.items():
        for key, price in table.items():
            items[(section, key)] = _inline(price, path)
    for sheet in sheets:
        for name, row in sheet.rows.items():
            if pins.get(name) == sheet.stem:
                row = tuple(replace(item, layer=_PINNED) for item in row)
            items.setdefault(name, []).extend(row)
    for name, stem in sorted(pins.items()):
        if not any(sheet.stem == stem and name in sheet.rows for sheet in sheets):
            notices.append(f"pin {':'.join(name)} -> {stem!r} matches no sheet here; "
                           "the usual order chose its price")
    chosen: dict[str, dict[str, UnitPrice]] = {section: {} for section in _SECTIONS}
    ties: dict[Key, tuple[str, ...]] = {}
    shared: set[Key] = set()
    for name, candidates in items.items():
        section, key = name
        usable = [item for item in candidates if _eligible(item, book)]
        price, tied = _choose(f"[{section}] {key!r}", usable, book, notices)
        if price is None:
            continue
        chosen[section][key] = price
        if tied:
            ties[name] = tied
        if all(item.layer == _SHARED for item in candidates):
            shared.add(name)
    # Built-in or loose is the house's call, so its own table beats a shared sheet's.
    for key in set(chosen["placeables"]) & set(chosen["furnishings"]):
        loose = [s for s in ("placeables", "furnishings") if (s, key) in shared]
        if len(loose) == 1:
            del chosen[loose[0]][key]
    _check_broader_labour(chosen)
    return chosen, replace(book, notices=tuple(notices), ties=ties,
                           shared_only=frozenset(shared))


def book_basis(basis: Mapping[str, str], declared: Mapping[str, Any],
               chosen: Mapping[str, Mapping[str, UnitPrice]]) -> dict[str, str]:
    """Section -> basis label. A section ``[basis]`` leaves out reads it off its own rows."""
    out = dict(basis)
    for section, table in chosen.items():
        if table and section not in declared:
            bases = {price.basis for price in table.values()}
            out[section] = bases.pop() if len(bases) == 1 else INSTALLED
    return out


__all__ = ["GUESS", "KINDS", "PRIVATE_DIRNAME", "SHEETS_DIRNAME", "PriceBook",
           "apply_book", "book_basis", "read_book", "read_sheet"]
