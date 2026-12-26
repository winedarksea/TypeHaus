"""The parsed ``haus route`` options a mode hands to its module, and the "not built" exit.

``cmd_route`` parses and validates; a mode module reads this and owns all behaviour.
Frozen so a mode cannot change what the next one sees. docs/routing.md."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, NoReturn

import typer

from typehaus.cli._shared import console

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.routing.cost import RouteCost


@dataclass(frozen=True)
class RouteOptions:
    """Everything ``route`` parsed that is not the mode's own target."""

    directory: Path  #: the house (plan/, prices, preferences)
    cost: RouteCost  #: [mep.routing] weights already converted
    out_dir: Path | None  #: --out; None writes nothing
    as_json: bool
    summary: bool  #: compact decision JSON (needs as_json + out_dir)
    explain: bool
    details: bool  #: collect per-proposal details (--explain, --json or --out)
    evaluate: bool  #: --evaluate OR --json
    margin_ft: float
    level: str | None  #: --level name
    band: tuple[float, float] | None  #: that storey's z band
    avoid: frozenset[Any]  #: element tags and ``routing/avoid.AvoidBox``es
    slope: float | None  #: in/ft; None = code minimum
    alternatives: int
    timing: list[str] | None  #: --timing sink (append lines); None when off


_SEARCHES = frozenset({"run", "fixture", "unconnected", "tree", "group", "house", "manifold",
                       "grow"})
_ONE_BY_ONE = frozenset({"run", "fixture", "unconnected"})
_PRINTED = _SEARCHES | {"space"}

#: Option -> the modes that read it. One missing here is refused there, never ignored.
READ_BY: dict[str, frozenset[str]] = {
    "--via": frozenset({"run", "fixture"}),
    "--hold-upstream": frozenset({"run"}),
    "--counterfactual": _ONE_BY_ONE,
    "--alternatives": _ONE_BY_ONE | {"tree", "house", "manifold"},  # a tree says why not
    "--level": _PRINTED | {"sweep"},
    "--avoid": _PRINTED | {"sweep"},
    "--margin": _PRINTED | {"sweep"},
    "--slope": (_SEARCHES | {"sweep"}) - {"manifold"},
    "--max-seconds": frozenset({"run", "house", "grow", "scorecard"}),  # the modes that lay ducts
    "--sweep": frozenset({"sweep"}),
    "--storey": frozenset({"house", "manifold", "grow"}),
    "--locked": frozenset({"house", "manifold"}),
    "--orders": frozenset({"house", "manifold"}),
    "--rip-up": frozenset({"house", "manifold", "grow"}),
    "--trades": frozenset({"house", "grow"}),
    "--timing": _ONE_BY_ONE | {"tree", "group", "grow"},
    "--evaluate": _SEARCHES,
    "--explain": _SEARCHES,
    "--json": _PRINTED,
    "--out": _PRINTED | {"scorecard"},
}


def refuse_unread(mode: str, given: dict[str, Any]) -> None:
    """Exit 2 naming every option in ``given`` (option -> whether it was used) that ``mode``
    would not read, and the modes that would."""
    lost = [flag for flag, used in given.items() if used and mode not in READ_BY[flag]]
    for flag in lost:
        with_ = ("--fixture" if flag == "--sweep" else
                 ", ".join(f"--{m}" for m in sorted(READ_BY[flag])))
        name = "--sweep" if mode == "sweep" else f"--{mode}"
        console.print(f"[red]{flag} is not used by {name}; it goes with {with_}[/red]")
    if lost:
        raise typer.Exit(2)


def not_built(feature: str) -> NoReturn:
    """A stub's whole body: say so and exit 2, like any refused invocation."""
    console.print(f"[red]{feature}: not built yet[/red]")
    raise typer.Exit(2)
