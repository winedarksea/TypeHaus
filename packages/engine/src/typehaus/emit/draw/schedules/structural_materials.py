"""S-001's concrete mixes, wood framing and typical anchor spacing, each a table."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from typehaus.emit.draw.element_places import element_places
from typehaus.emit.draw.hardware_marks import hardware_items
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.schedules.hardware_schedule import scope_words
from typehaus.emit.draw.typography import inches_16th
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import sentence
from typehaus.resolve.concrete import concrete_spec_of
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.jurisdictions import JurisdictionProfile

_BARS = {"hdg-a767": "Galvanized, ASTM A767", "black": "Uncoated", "epoxy": "Epoxy-coated"}
#: IRC R403.1.3 hooks the wall's vertical bars into the footing in these categories only.
_DOWEL_SDCS = ("D0", "D1", "D2", "E")
_SPACING = re.compile(r"\b(\d+) (ft|in) o\.c\.(?: \((?:nominal )?(min \d+ per [a-z ]+))?")


#: The item a mix's blank cells cite.
MIXES = "structure.concrete_mixes"
#: Column -> what a blank one lacks.
_MIX_BLANKS = {2: "water-cement ratio", 3: "air content", 4: "exposure class", 6: "stone size"}


def concrete_open_items(model: ResolvedModel) -> list[OpenItem]:
    table = concrete_table(model)
    if table is None:
        return []
    blank = open_cell(MIXES)
    found: dict[str, list[str]] = {}
    for row in table.rows:
        if lacking := [words for at, words in _MIX_BLANKS.items() if row[at] == blank]:
            found.setdefault(", ".join(lacking), []).append(row[0])
    said = [f"mix{'es' if len(mixes) > 1 else ''} {' and '.join(mixes)}: {lacking}"
            for lacking, mixes in found.items()]
    return [OpenItem(f"Concrete values not stated, {'; '.join(said)}.",
                     "Engineer or ready-mix supplier, before the pour", key=MIXES)] if said else []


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
               inches_16th(aggregate) if aggregate else "")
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
        rows.append((str(n), f"{fc:,.0f} psi", f"{w_cm:.2f}" if w_cm else open_cell(MIXES),
                     (f"{air:g}%" + (f" ± {tolerance:g}%" if tolerance else "")) if air
                     else "None required" if "F0" in exposure.split() else open_cell(MIXES),
                     exposure or open_cell(MIXES), sentence(scm) if scm else "None",
                     aggregate or open_cell(MIXES), _BARS.get(bars, bars) or "No coating asked for",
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
        walls_text,
    )
    from typehaus.model.rebar import is_reinforced
    from typehaus.model.structure import Footing, FoundationWall
    from typehaus.resolve.ground_slabs import slabs_on_grade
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
_SPACED = frozenset({"gable_end_tie", "gable_plate_tie", "lateral_tie_plate", "mudsill_anchor",
                     "sill_anchor_bolt", "slab_plate_pin", "coil_strap"})
