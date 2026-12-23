"""What a framer is not handed: the floor-line details that differ from another only in finish,
and the sections the house drew without marking them for framing.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING

from typehaus.model.enums import ConditionKind, LayerFunction
from typehaus.resolve.detail_keys import detail_keys

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel, ResolvedWall

SAME_FRAMING = "Same framing as another detail here, other finishes"
NOT_MARKED = "A section not marked for framing"

_TALL = 2.0   #: a cut this many times taller than wide is a wall section


def framing_left_out(model: ResolvedModel, view_ids: Iterable[str],
                     named: Mapping[str, tuple[str, ...]]) -> dict[str, str]:
    """View id -> why the framing trade goes without it. ``named`` is ``detail_trades``'."""
    ids = tuple(view_ids)
    return {**dict.fromkeys(_unmarked(model, ids, named), NOT_MARKED),
            **dict.fromkeys(_repeats(model, set(ids)), SAME_FRAMING)}


def _unmarked(model: ResolvedModel, ids: tuple[str, ...],
              named: Mapping[str, tuple[str, ...]]) -> list[str]:
    """The house's own cuts that name no trade, but for the set's only wall section."""
    cuts = {cut.tag: cut for cut in model.plan.elements_of_kind("Slice")}
    drawn = {view: cuts[tag] for view in ids for family, _, tag in (view.partition("."),)
             if family in ("section", "detail") and tag in cuts}
    out = [view for view in drawn if view not in named]
    tall = [view for view, cut in drawn.items() if _is_tall(cut)]
    if not any("framing" in named.get(view, ()) for view in tall):
        kept = next((view for view in tall if view in out), None)
        out = [view for view in out if view != kept]
    return out


def _is_tall(cut) -> bool:
    if cut.crop is None:
        return False
    (u0, z0), (u1, z1) = (corner.xy_m for corner in cut.crop)
    return abs(z1 - z0) >= _TALL * abs(u1 - u0)


def _repeats(model: ResolvedModel, ids: set[str]) -> list[str]:
    """Floor-line details of a framing build that another detail already shows. The one kept is
    the build's commonest in the house."""
    places: dict[str, int] = {}
    builds: dict[str, tuple] = {}
    for condition, key, _kind in detail_keys(model):
        view = f"detail.{key}"
        if condition.kind is not ConditionKind.STOREY_STACK or view not in ids:
            continue
        walls = sorted((w for tag in condition.element_tags if (w := model.wall(tag))),
                       key=lambda wall: wall.z0_m)
        places[view] = places.get(view, 0) + 1
        builds.setdefault(view, tuple(_build(model, wall) for wall in walls))
    kept: dict[tuple, str] = {}
    for view in sorted(builds, key=lambda view: (-places[view], view)):
        kept.setdefault(builds[view], view)
    return [view for view in builds if kept[builds[view]] != view]


def _build(model: ResolvedModel, wall: ResolvedWall) -> tuple:
    """What a framer builds of ``wall``: its studs and whether it is sheathed."""
    assembly = model.plan.library.resolve_assembly(wall.assembly)
    layers = assembly.layers if assembly is not None else ()
    framed = tuple(
        (spec.member, spec.layout, spec.plate_member, spec.wall_frame,
         round(spec.spacing.inches, 2) if spec.spacing else 16.0)
        for layer in layers if layer.function is LayerFunction.STRUCTURE
        and (spec := layer.framing) is not None)
    return framed, bool(framed) and any(
        layer.function is LayerFunction.SHEATHING for layer in layers)
