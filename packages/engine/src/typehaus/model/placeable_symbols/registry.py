"""The one row per drawing symbol: its builder, and the facts that follow from what it draws.

Generic families register from this package; a purchased product's drawing registers from
``typehaus/library/symbols``. A flag is the default for a type that states nothing itself, so
a house's own type overrides it and needs no row here.
"""

from __future__ import annotations

import importlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from typehaus.model.fixture_class import FixtureClass

if TYPE_CHECKING:
    from typehaus.model.placeable_symbols._families import Builder
    from typehaus.model.placeable_symbols._frame import Part, Stroke


Ring = tuple[tuple[float, float], ...]


@dataclass(frozen=True)
class BathShell:
    """What a tub enclosure clears under the deck, as rings in the bath's own plan frame."""

    #: (support width, support depth, bath width) -> the mortar support under the basin.
    support: Callable[[float, float, float], Ring]
    #: (height fraction, bath width, bath depth) -> the outer shell's section there.
    section: Callable[[float, float, float], Ring]
    #: (bath width, bath depth) -> the basin bottom's (width, depth), the default support size.
    bottom: Callable[[float, float], tuple[float, float]]


@dataclass(frozen=True)
class SymbolRow:
    name: str
    builder: Builder
    #: What the thing is, to the code tables and the bill.
    fixture_class: FixtureClass | None = None
    #: The IFC body is the drawn parts. False keeps the plain envelope prism (a smaller file).
    ifc_parts: bool = False
    #: Its own drawn counter is cut round a bowl, so a countertop slab leaves it alone.
    cuts_own_counter: bool = False
    #: Type height -> its counter deck, where that height runs on up to a spout.
    counter_deck: Callable[[float], float] | None = None
    #: Type (depth, height) -> the cabinet's (depth, bottom, top) under that deck.
    cabinet: Callable[[float, float], tuple[float, float, float]] | None = None
    #: A drop-in bath's shell. None has the enclosure clear the whole footprint.
    bath_shell: BathShell | None = None
    #: (width, depth, height, ports) -> the parts, where the ports cut the drawn body.
    ported_parts: Callable[..., tuple[Part, ...]] | None = None
    #: (drain trap set-out, width, depth, height) -> the parts with the trap at that set-out.
    trapped_parts: Callable[..., tuple[Part, ...]] | None = None
    #: (air handler installation, width, depth) -> strokes added to the plan glyph.
    installed_strokes: Callable[..., tuple[Stroke, ...]] | None = None
    #: (air handler installation, width, depth, height) -> the parts as installed.
    installed_parts: Callable[..., tuple[Part, ...]] | None = None


_ROWS: dict[str, SymbolRow] = {}


def register_symbols(builders: Mapping[str, Builder], **flags: Any) -> None:
    """Add rows sharing ``flags``. A name is registered once."""
    for name, builder in builders.items():
        if name in _ROWS:
            raise ValueError(f"placeable symbol {name!r} is already registered")
        _ROWS[name] = SymbolRow(name, builder, **flags)


def register_symbol(name: str, **flags: Any) -> Callable[[Builder], Builder]:
    """Decorate a builder with the name it draws. For engine and library modules only."""
    def add(builder: Builder) -> Builder:
        register_symbols({name: builder}, **flags)
        return builder
    return add


def _load_products() -> None:
    """Register the library's product drawings. Late, because the library imports the model."""
    importlib.import_module("typehaus.library.symbols")


def symbol_row(name: str | None) -> SymbolRow | None:
    _load_products()
    return _ROWS.get(name or "")


def symbol_names() -> frozenset[str]:
    """Every name a type may draw with."""
    _load_products()
    return frozenset(_ROWS)
