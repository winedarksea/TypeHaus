"""Duplicating a canvas object: a placeable beside itself, an opening along its own wall."""

from __future__ import annotations

from typehaus.edit.macros_common import (
    MacroError,
    _copy_tag,
    _nodes,
    _openings,
    _placeable,
    _walls,
)
from typehaus.edit.macros_followers import _wall_axis
from typehaus.edit.macros_geometry import _dist
from typehaus.edit.macros_openings import (
    _opening_start_offset,
    _opening_width,
    _validate_opening_station,
    place_opening,
)
from typehaus.edit.macros_placeables import _containing_room, _slid
from typehaus.edit.remap import MutationResult
from typehaus.model.elements import Door, RoughOpening
from typehaus.model.plan import PlanModel
from typehaus.model.refs import from_node
from typehaus.quantities.length import m
from typehaus.quantities.point import pt
from typehaus.source.ops import RawExpr
from typehaus.source.serialize import element_add_op

# What a duplicate keeps. Circuits, drains, ducts and switch legs belong to the original.
_COPIED_FIELDS = ("type_ref", "kind", "footprint", "room", "position", "rotation", "location",
                  "mount")


def _duplicate_placeable(plan: PlanModel, storey: str, item, *, rooms=None) -> MutationResult:
    fields = {name: getattr(item, name) for name in _COPIED_FIELDS if hasattr(item, name)}
    location, step = item.location, 0.3048
    if location is not None and location.attachment is not None:
        host = location.attachment
        axis = next((found for floor in plan.storeys
                     if (found := _wall_axis(plan, floor.tag, host.wall_ref))), None)
        along = host.distance_from_start.meters
        if axis is not None and along + step > _dist(*axis):
            step = -step
        fields["location"] = _slid(location, m(round(along + step, 4)))
    else:
        authored = getattr(location, "position", None)
        x, y = (authored or item.position).xy_m
        moved = pt(m(x + step), m(y + step))
        fields["room"] = _containing_room(plan, storey, moved.xy_m, rooms=rooms)
        if authored is None:
            fields["position"] = moved
        else:
            fields["location"] = location.model_copy(update={"position": moved})
    copy = type(item)(tag=_copy_tag(plan, item.tag), **fields)
    return MutationResult(ops=[element_add_op(copy, tag=copy.tag,
                                              hint_list=f"{storey.upper()}_PLACEABLES")])


def duplicate_canvas_object(plan: PlanModel, storey: str, *, tag: str,
                            rooms=None) -> MutationResult:
    """Duplicate a canvas instance through the same source-backed macro path as placement.

    New instances deliberately receive a fresh mutable tag/UID.  Placeables are offset by one
    foot so the duplicate is immediately visible; hosted openings seek the next
    non-overlapping station on their existing wall.
    """
    placeable = _placeable(plan, storey, tag)
    if placeable is not None:
        return _duplicate_placeable(plan, storey, placeable, rooms=rooms)
    opening = next((item for item in _openings(plan, storey) if item.tag == tag), None)
    if opening is None:
        raise MacroError(f"no canvas object {tag!r} on storey {storey!r}")
    wall = next((item for item in _walls(plan, storey) if item.tag == opening.host), None)
    if wall is None:
        raise MacroError(f"opening {tag!r} hosts on missing wall {opening.host!r}")
    start = next((item for item in _nodes(plan, storey) if item.tag == wall.start_node), None)
    end = next((item for item in _nodes(plan, storey) if item.tag == wall.end_node), None)
    if start is None or end is None:
        raise MacroError(f"wall {wall.tag!r} has unresolved endpoints")
    length = ((start.position.x.meters - end.position.x.meters) ** 2 +
              (start.position.y.meters - end.position.y.meters) ** 2) ** .5
    width = _opening_width(plan, opening)
    original = _opening_start_offset(opening, wall, length, width)
    for station in (original + width + .1524, original - width - .1524):
        try:
            if isinstance(opening, RoughOpening):
                copied = RoughOpening(tag=_copy_tag(plan, tag), host=wall.tag,
                                      position=from_node(wall.start_node, m(station)),
                                      width=opening.width, height=opening.height,
                                      sill_height=opening.sill_height, arch=opening.arch)
                _validate_opening_station(plan, storey, copied, wall, m(station))
                op = element_add_op(copied, tag=copied.tag, hint_list="OPENINGS")
                op.fields["position"] = RawExpr(
                    f'from_node("{wall.start_node}", {m(station).to_source()})')
                return MutationResult(ops=[op])
            result = place_opening(plan, storey, host=wall.tag, type_ref=opening.type_ref,
                                   along=station, is_door=isinstance(opening, Door),
                                   sill=(opening.sill_height.meters
                                         if opening.sill_height is not None else None),
                                   tag=_copy_tag(plan, tag))
            for field in ("hinge", "swing", "passive_leaf"):
                if (word := getattr(opening, field, None)) is not None:
                    result.ops[0].fields[field] = word
            return result
        except MacroError as exc:
            if "does not fit" not in str(exc) and "conflicts" not in str(exc):
                raise
    raise MacroError(f"no non-overlapping station available to duplicate opening {tag!r}")
