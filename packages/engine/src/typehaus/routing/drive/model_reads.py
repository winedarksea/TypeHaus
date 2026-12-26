"""What every route mode reads off the resolved model: storeys, a branch's size, ``--avoid``."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.routing.drive.route_miss import miss

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel


def storey_datum(model: ResolvedModel, storey: str) -> float:
    return next((s.elevation.meters for s in model.plan.storeys if s.tag == storey), 0.0)


def branch_diameter_m(model: ResolvedModel, fixtures: tuple[str, ...],
                      problems: list[str], target: str) -> float | None:
    """Size the fixture load using the same plumbing_calc reading as mep.pipe_sizing.

    Unknown fixture loads produce a refusal rather than an assumed branch diameter."""
    from typehaus.quantities import M_PER_IN
    from typehaus.resolve.fixture_units import fixture_units
    from typehaus.resolve.plumbing_tables import required_drain_diameter_in

    rows = {row.tag: row for row in fixture_units(model.plan)}
    load, classes = 0.0, []
    for tag in fixtures:
        row = rows.get(tag)
        if row is None or row.dfu is None:
            miss(problems, target, f"{tag} carries no drainage fixture-unit row, so this "
                 "branch has no derivable size", tag, "Naming a size is a judgement and the "
                 "proposal will not make one up")
            return None
        load += row.dfu
        classes.append(row.fixture_class)
    size_in = required_drain_diameter_in(load, classes)
    if size_in is None:
        miss(problems, target, f"{load:.0f} DFU is past the last row of the horizontal "
             "branch table, so this is a stack or a building drain and not a branch")
        return None
    return size_in * M_PER_IN


def storey_of(model: ResolvedModel, tag: str) -> str:
    for storey in model.plan.storeys:
        if any(getattr(e, "tag", None) == tag
               for e in model.plan.storey_elements(storey.tag)):
            return str(storey.tag)
    return "main"


def unusable_avoids(model: ResolvedModel, avoid: frozenset[str]) -> list[str]:
    """The ``--avoid`` tags no obstacle carries, so the search would ignore them."""
    from typehaus.routing.avoid import boxes
    from typehaus.routing.obstacles import hard_prisms

    # A prism may qualify its element's tag after a space ("FS-M chord").
    tags = avoid - frozenset(boxes(avoid))  # a box is its own obstacle
    built = {prism.tag.split(" ")[0] for prism in hard_prisms(model, 0.0, avoid=tags)}
    return sorted(tags - built)


def storey_band(model: ResolvedModel, level: str) -> tuple[float, float] | None:
    """``--level``'s z band: this storey's datum up to the next one's.

    The top storey runs to infinity, which is right: an attic run is on the top storey and
    there is no plane above it to stop at.
    """
    elevations = sorted({s.elevation.meters for s in model.plan.storeys})
    datum = next((s.elevation.meters for s in model.plan.storeys if s.tag == level), None)
    if datum is None:
        return None
    above = [e for e in elevations if e > datum + 1e-9]
    return (datum, min(above) if above else float("inf"))
