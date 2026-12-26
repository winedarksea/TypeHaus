"""What a person has to draw before ``haus route`` has anything to route to.

Every selector that finds no target ends with these lines. docs/routing.md."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel

_FT = 0.3048
_BELOW_M, _ABOVE_M = 2.0 * _FT, 0.5 * _FT


#: The trades whose drawn runs each selector starts from.
_TRADES = {"fixture": ("drain",), "unconnected": ("drain",), "group": ("drain",),
           "manifold": ("supply",), "tree": ("drain", "supply")}
_ALL = ("drain", "duct", "supply")


def start_lines(model: ResolvedModel, mode: str, target: str = "") -> list[str]:
    """``what_to_draw`` for a selector that found nothing to route to. A fixture asks about
    its own floor."""
    floor = None
    if mode == "fixture":
        floor = next((level.tag for level in model.plan.storeys
                      if any(getattr(e, "tag", None) == target
                             for e in model.plan.storey_elements(level.tag))), None)
        if floor is None:
            return []
    return what_to_draw(model, _TRADES.get(mode, _ALL), floor=floor)


def nothing_to_lay_again(model: ResolvedModel, trades: list[str] | None) -> list[str]:
    """Why ``--house`` has no target when no run of ``trades`` is drawn anywhere. Empty when
    some are, and only the scope is empty."""
    from typehaus.routing.campaign import order_targets

    if order_targets(model, trades=trades, storey=None, locked=frozenset()):
        return []
    asked = tuple(t for t in _ALL if not trades or t in trades)
    return [f"no {' or '.join(trades or ['pipe, duct or conduit'])} run is drawn, and --house "
            "lays drawn runs again: sketch the main ones, then --grow the rest",
            *what_to_draw(model, asked)]


def what_to_draw(model: ResolvedModel, trades: tuple[str, ...] = _ALL, *,
                 floor: str | None = None) -> list[str]:
    """One line per trade (a drain: per floor) that has something waiting and nothing drawn."""
    from typehaus.routing.grow import seeds, undrained, unducted, unsupplied

    drawn = seeds(model)
    out: list[str] = []
    if "drain" in trades:
        waiting, _ = undrained(model, drawn["drain"])
        for level in model.plan.storeys:
            if floor not in (None, level.tag):
                continue
            here = [w.element for w in waiting if w.storey == level.tag]
            if here and not _drain_passes(model, level.elevation.meters):
                first = "" if drawn["drain"] else "the building drain and "
                out.append(f"no drain on {level.tag}: draw {first}a stack or collector (PipeRun, "
                           f"system DRAIN) passing 2 ft below to 6 in above {level.tag}; "
                           f"{_waits(here, 'fixture')}")
    if "duct" in trades and not drawn["duct"]:
        _found, missing = unducted(model, frozenset())
        if missing:
            out.append("no duct is drawn: draw a supply and a return trunk (DuctRun, system "
                       f"SUPPLY or RETURN); {_waits([m.element for m in missing], 'register')}")
    if "supply" in trades and not drawn["supply"]:
        found, missing = unsupplied(model, frozenset())
        names = list(dict.fromkeys([w.element for w in found] + [m.element for m in missing]))
        if names:
            out.append("no water pipe is drawn: draw the cold and hot trunks (PipeRun, system "
                       f"WATER_COLD or WATER_HOT); {_waits(names, 'fixture')}")
    return out


def _waits(names: list[str], noun: str) -> str:
    return f"{len(names)} {noun}{' waits' if len(names) == 1 else 's wait'}"


def _drain_passes(model: ResolvedModel, datum: float) -> bool:
    return any(run.system == "drain" and run.z_m and min(run.z_m) <= datum + _ABOVE_M
               and max(run.z_m) >= datum - _BELOW_M for run in model.pipe_runs)
