"""S-001's concrete mixes, wood framing and typical anchor spacing, each a table."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from typehaus.emit.draw.element_places import element_places
from typehaus.emit.draw.hardware_marks import hardware_items
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.hardware_schedule import scope_words
from typehaus.emit.draw.schedules.structural_criteria import NOT_STATED
from typehaus.emit.draw.structural_common import inches_text
from typehaus.emit.draw.structural_words import member_words
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name, sentence
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.checks.jurisdiction import JurisdictionProfile

_BARS = {"hdg-a767": "Galvanized, ASTM A767", "black": "Uncoated", "epoxy": "Epoxy-coated"}
#: IRC R403.1.3 hooks the wall's vertical bars into the footing in these categories only.
_DOWEL_SDCS = ("D0", "D1", "D2", "E")
_BESIDE_M = 0.15
_SPACING = re.compile(r"\b(\d+) (ft|in) o\.c\.(?: \((?:nominal )?(min \d+ per [a-z ]+))?")


def concrete_table(model: ResolvedModel) -> ScheduleTable | None:
    """One row a distinct mix, with the pours that use it by their foundation-plan marks."""
    from typehaus.emit.draw.foundation_marks import foundation_marks, mark_list

    marks = foundation_marks(model)
    known = {**marks.concrete, **marks.column}
    places = element_places(model)
    #: ``mix -> (foundation sheet -> its marks, the pours no plan marks)``
    grouped: dict[tuple, tuple[dict[str, set[str]], set[str]]] = {}
    for element in model.plan.all_elements():
        ref = getattr(element, "assembly", None)
        spec = concrete_spec_of(model.plan, ref) if isinstance(ref, str) and ref else None
        if spec is None:
            continue
        aggregate = spec.max_aggregate.inches if spec.max_aggregate is not None else None
        key = (spec.fc_psi, spec.w_cm_max or 0.0, spec.air_content_pct or 0.0,
               spec.air_tolerance_pct or 0.0,
               " ".join(filter(None, (spec.exposure_f, spec.exposure_s, spec.exposure_w,
                                      spec.exposure_c))),
               spec.scm or "", spec.bar_coating or "",
               inches_text(aggregate) if aggregate else "")
        drawn, other = grouped.setdefault(key, ({}, set()))
        if element.tag in known:
            sheet = places.get(element.tag, ("", ""))[0]
            drawn.setdefault(sheet, set()).add(known[element.tag])
        else:
            other.add(_flatwork_words(model, ref, element))
    if not grouped:
        return None
    where = view_index(model).series("foundation.plan")
    rows = []
    for n, (key, (drawn, other)) in enumerate(
            sorted(grouped.items(), key=lambda item: item[0], reverse=True), 1):
        fc, w_cm, air, tolerance, exposure, scm, bars, aggregate = key
        used = [mark_list(marked) + (f" on {sheet}" if sheet else "")
                for sheet, marked in sorted(drawn.items())] + sorted(other)
        rows.append((str(n), f"{fc:,.0f} psi", f"{w_cm:.2f}" if w_cm else NOT_STATED,
                     (f"{air:g}%" + (f" ± {tolerance:g}%" if tolerance else "")) if air
                     else "None required" if "F0" in exposure.split() else NOT_STATED,
                     exposure or NOT_STATED, sentence(scm) if scm else "None",
                     aggregate or NOT_STATED, _BARS.get(bars, bars) or NOT_STATED,
                     "; ".join(used)))
    notes = ("Exposure classes are those of ACI 318-19 Table 19.3.1.1.",
             *((f"{where} gives reinforcing, cover, laps and slab joints for each pour.",)
               if where else ()))
    return ScheduleTable("CONCRETE MIXES, ACI 318-19",
                         ("MIX", "STRENGTH", "MAX W/CM", "AIR", "EXPOSURE", "FLY ASH OR SLAG",
                          "MAX STONE", "BARS", "USED FOR"), tuple(rows), notes=notes)


def _flatwork_words(model: ResolvedModel, ref: str, element: object) -> str:
    """``DRIVEWAY_FRC_CLASS5`` -> ``Driveway``: a pour the foundation plan does not mark."""
    word = re.split(r"[_-]", ref)[0].lower()
    return {"sidewalk": "Walks", "driveway": "Driveway", "patio": "Patio"}.get(
        word, "Site slabs")


def footing_dowel_notes(model: ResolvedModel, profile: JurisdictionProfile | None) -> list[str]:
    """Foundation walls whose verticals stop short of a plain strip, and why (C3-E22)."""
    from shapely.geometry import LineString, Polygon

    from typehaus.emit.draw.foundation_marks import (
        foundation_marks,
        mark_list,
        slabs_on_grade,
        walls_text,
    )
    from typehaus.model.rebar import is_reinforced
    from typehaus.model.structure import Footing, FoundationWall
    from typehaus.resolve.overlay import union_all

    plain: dict[str, list[str]] = {}
    for el in model.plan.all_elements():
        if isinstance(el, Footing) and not is_reinforced(el.reinforcement):
            plain.setdefault(el.under, []).append(el.tag)
    strips = {s.tag: s for s in model.solids if s.category == "footing"}
    slabs = slabs_on_grade(model)
    walls, held_by = set(), set()
    for el in model.plan.all_elements():
        spec = getattr(el, "reinforcement", None)
        wall = model.wall(el.tag)
        if not isinstance(el, FoundationWall) or spec is None or el.tag not in plain \
                or wall is None:
            continue
        if not any(b.role == "vertical" and "start" not in (b.hooks or ()) for b in spec.bars):
            continue
        # The slab is cast against the wall or against its strip's toe, flush with it.
        band = union_all([LineString(wall.axis).buffer(wall.thickness_m)]
                         + [Polygon(strips[t].outline).buffer(0.01)
                            for t in plain[el.tag] if t in strips])
        on = [s.tag for s in slabs if abs(s.z0_m - wall.z0_m) < 0.15
              and Polygon(s.outline).intersects(band)]
        if on:
            walls.add(el.tag)
            held_by.update(on)
    if not walls:
        return []
    marks = foundation_marks(model)
    sdc = getattr(profile, "seismic_design_category", None)
    held = {marks.slab[t] for t in held_by}
    text = (f"Foundation {walls_text({marks.wall[t] for t in walls})}: no dowels into the footing. "
            f"The vertical bars stop above it. Slab{'s' if len(held) > 1 else ''} "
            f"{mark_list(held)} hold{'' if len(held) > 1 else 's'} the base of the wall.")
    if sdc in _DOWEL_SDCS:
        return [f"{text} IRC R403.1.3 requires dowels in Seismic Design Category {sdc}."]
    return [f"{text} IRC R403.1.3 requires dowels in Seismic Design Categories D0 to D2 only"
            + (f"; this site is {sdc}." if sdc else ".")]


def wood_table(model: ResolvedModel) -> ScheduleTable | None:
    """Every framed wall, roof and platform: member, spacing, plates and lumber, by its use."""
    from typehaus.model.enums import LayerFunction, PartitionLayout

    rows: dict[tuple[str, ...], None] = {}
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
        rows[_use(model, element, wall), member, spacing, plates,
             _lumber(model, layer.material_ref) if "TJI" not in member else "By maker"] = None
    if not rows:
        return None
    index = view_index(model)
    floors = index.series("framing", "roof_framing")
    notes = [f"{floors} give floor joists, beams, posts, headers and roof members."] \
        if floors else []
    notes.append("Every piece of lumber carries an accredited grade stamp (IRC R502.1.1, R602.1.1, "
                 "R802.1.1).")
    return ScheduleTable("WOOD FRAMING", ("USED FOR", "MEMBER", "SPACING", "PLATES", "LUMBER"),
                         tuple(sorted(rows, key=lambda r: (_ORDER.index(r[0]) if r[0] in _ORDER
                                                           else len(_ORDER), r))),
                         notes=tuple(notes))


_ORDER = ("Exterior bearing walls", "Exterior walls", "Freestanding walls",
          "Interior bearing walls", "Interior partitions", "Rafter plate", "Low platforms")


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
    name = getattr(material, "name", None) or NOT_STATED
    name = re.sub(r" \(.*\)$| framing lumber$", "", name).replace("KDAT", "Treated")
    return name.replace("& Btr", "or better")


def spacing_table(model: ResolvedModel) -> ScheduleTable | None:
    """Anchors and ties set at a spacing: the rule a framer sets them by, off the take-off."""
    rows = []
    for item in hardware_items(model):
        for row in item.rows:
            basis = str(row.get("basis") or "")
            match = _SPACING.search(basis)
            if match is None or row["role"] not in _SPACED:
                continue
            size, unit, least = match.groups()
            rows.append((item.mark, item.part, scope_words(row["scope"]),
                         f"{size}{chr(39) if unit == 'ft' else chr(34)} o.c."
                         + (", and at both ends" if "both ends" in basis else ""),
                         sentence(least.replace("min ", "").replace("plate run", "length of plate"))
                         if least else "—"))
    if not rows:
        return None
    where = view_index(model).cite("schedule.hardware")
    return ScheduleTable("TYPICAL ANCHOR AND TIE SPACING",
                         ("MARK", "PART", "WHERE", "MAX SPACING", "AT LEAST"),
                         tuple(dict.fromkeys(rows)),
                         notes=(f"{where} gives each part's fasteners.",) if where else ())


#: Structural roles whose take-off basis is a spacing rule, not a count.
_SPACED = frozenset({"gable_end_tie", "lateral_tie_plate", "mudsill_anchor", "sill_anchor_bolt",
                     "slab_plate_pin", "coil_strap"})
