"""S-001's wood framing table: what each framed part is built of, and where."""

from __future__ import annotations

import math
import re

from typehaus.emit.draw.floor_sheet.wall_types import typed_walls
from typehaus.emit.draw.foundation_marks import mark_list
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.component_words import level_words, wall_places
from typehaus.emit.draw.structural_words import member_words
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.roof_intersection import dormers

_BESIDE_M = 0.15
_REST = "Everywhere else"


def wood_table(model: ResolvedModel) -> ScheduleTable | None:
    """Every framed wall, roof and platform: member, spacing, plates and lumber, by its use."""
    from typehaus.model.enums import LayerFunction, PartitionLayout

    found: dict[tuple[str, ...], set[str]] = {}
    for element in model.plan.all_elements():
        ref = getattr(element, "assembly", None)
        assembly = model.plan.library.resolve_assembly(ref) if isinstance(ref, str) else None
        layer = next((la for la in getattr(assembly, "layers", ())
                      if la.function is LayerFunction.STRUCTURE and la.framing is not None), None)
        if layer is None:
            continue
        spec = layer.framing
        roof = element.element_kind == "Roof"
        wall = model.wall(element.tag)
        member = member_words(spec.member)
        if roof:
            plates = "—"
            member += " truss chords" if spec.roof_frame == "truss" else " rafters"
        elif spec.wall_frame == "plate":
            plates, member = "—", f"{member} laid flat as a plate"
        else:
            plates = f"{'Double' if spec.double_top_plate else 'Single'} top" + (
                f", {member_words(spec.plate_member)}" if spec.plate_member else "")
            if spec.layout is PartitionLayout.STAGGERED:
                member += ", staggered"
        if spec.advanced_framing:
            member += ", in line with the framing above"
        spacing = "—" if spec.wall_frame == "plate" else \
            f'{(spec.spacing or DEFAULT_SPACING).inches:.0f}" o.c.'
        found.setdefault((_use(model, element, wall), member, spacing, plates,
                          _lumber(model, layer.material_ref) if "TJI" not in member
                          else "By maker"), set()).add(element.tag)
    if not found:
        return None
    typed = typed_walls(model)
    rows = [(use, mark_list({typed[t][0] for t in found[key] if t in typed}) or "—",
             _where(model, found, key), *rest) for key in found for use, *rest in (key,)]
    index = view_index(model)
    floors = index.series("framing", "roof_framing")
    notes = [f"{floors} give{'' if ' ' in floors else 's'} floor joists, beams, posts, headers "
             "and roof members."] if floors else []
    if any(row[1] != "—" for row in rows):
        notes.append("Wall types are the marks on the floor plans.")
    notes.append("Every piece of lumber carries an accredited grade stamp (IRC R502.1.1, R602.1.1, "
                 "R802.1.1).")
    return ScheduleTable("WOOD FRAMING", (
        "USED FOR", "WALL TYPE", "WHERE", "MEMBER", "SPACING", "PLATES", "LUMBER"),
                         tuple(sorted(rows, key=lambda r: (_ORDER.index(r[0]) if r[0] in _ORDER
                                                           else len(_ORDER), r[0],
                                                           r[2] == _REST, r))),
                         notes=tuple(notes))


_ORDER = ("Exterior bearing walls", "Exterior walls", "Freestanding walls",
          "Interior bearing walls", "Interior partitions", "Rafter plate", "Low platforms")


def _where(model: ResolvedModel, found: dict[tuple[str, ...], set[str]], key: tuple) -> str:
    """Where one row applies. Of the rows that share a use, the longest is the general case."""
    tags = found[key]
    walls = [w for w in model.walls if w.tag in tags]
    if not walls:
        levels = {getattr(model.plan.by_tag(t), "element_kind", "") == "Roof" for t in tags}
        return "Whole roof" if levels == {True} else level_words(model, tags)
    alike = [k for k in found if k[0] == key[0]]
    if len(alike) == 1:
        return wall_places(model, tags, few=0)
    run = {k: sum(math.dist(*w.axis) for w in model.walls if w.tag in found[k]) for k in alike}
    if max(alike, key=lambda k: run[k]) == key:
        return _REST
    on_roof = {tag for d in dormers(model.plan) for tag in (*d.front_wall, *d.cheek_walls)}
    if not tags & on_roof:
        return wall_places(model, tags, few=6)
    # A dormer's walls stand over rooms whose own walls are another row's.
    rest = tags - on_roof
    return f"{wall_places(model, rest, few=6)}; dormer" if rest else "Dormer"


def _use(model: ResolvedModel, element: object, wall: object) -> str:
    from typehaus.emit.draw.framing_levels import _is_bearing_role

    if element.element_kind == "Roof":
        return roof_name(model, element.tag)
    if wall is None:
        return "Low platforms"
    layer = next((la for la in model.plan.library.resolve_assembly(element.assembly).layers
                  if la.framing is not None and la.framing.wall_frame == "plate"), None)
    if layer is not None:
        return "Rafter plate"
    bearing = _is_bearing_role(model, wall)
    place = wall_place(model, wall)
    if place == "Interior":
        return "Interior bearing walls" if bearing else "Interior partitions"
    return f"{place} bearing walls" if bearing else f"{place} walls"


def wall_place(model: ResolvedModel, wall: object) -> str:
    """``Exterior``, ``Interior``, or ``Freestanding`` for a clad wall with no room behind it."""
    from shapely.geometry import LineString

    from typehaus.model.enums import LayerFunction
    from typehaus.resolve.room_openings import rooms_by_storey

    assembly = model.plan.library.resolve_assembly(wall.assembly)
    if not any(la.function is LayerFunction.CLADDING for la in getattr(assembly, "layers", ())):
        return "Interior"
    reach = LineString(wall.axis).buffer(wall.thickness_m / 2.0 + _BESIDE_M)
    rooms = rooms_by_storey(model).get(wall.storey, ())
    return "Exterior" if any(reach.intersects(ring) for _r, ring in rooms) else "Freestanding"


def _lumber(model: ResolvedModel, ref: str) -> str:
    material = model.plan.library.material(ref)
    name = getattr(material, "name", None) or "—"
    name = re.sub(r" \(.*\)$| framing lumber$", "", name).replace("KDAT", "Treated")
    return name.replace("& Btr", "or better")
