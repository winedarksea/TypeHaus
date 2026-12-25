"""The certificate's insulation and glass lines: each part's R, its insulation and its place."""

from __future__ import annotations

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.schedules.certificate_rim import rim_row
from typehaus.emit.draw.schedules.component_words import (
    insulation_words,
    join_words,
    material_name,
    slab_words,
    walls_where,
)
from typehaus.emit.draw.schedules.door_open_items import U_FACTOR
from typehaus.emit.draw.schedules.energy_items import DUCT_WRAP, INSULATION, RIM_JOIST, WINDOW_U
from typehaus.emit.draw.schedules.opening_facts import NONE
from typehaus.emit.draw.typography import inches_fraction
from typehaus.resolve.model import ResolvedModel

#: What a value the model does not carry prints as.
NOT_MODELLED = "Not stated"

_BLANK = "____________"
_DESIGN = "Design"
_MECHANICAL = "Mechanical contractor"

Line = tuple[str, str, str]


def _no_r(key: str = INSULATION) -> str:
    return f"{open_cell(key)}: R-{_BLANK}, type {_BLANK}"


def insulation_rows(model: ResolvedModel, gaps: list[OpenItem]) -> list[Line]:
    rows = [_part(model, "CEILING / ROOF", "roof", _no_r()),
            _part(model, "WALLS ABOVE GRADE", "above-grade wall", _no_r())]
    if NOT_MODELLED in (ducts := _ducts(model)):
        gaps.append(OpenItem("Ducts outside heated space: the insulation is not stated.",
                             f"{_MECHANICAL}, before ordering", key=DUCT_WRAP))
    return [*rows, rim_row(model, gaps, _no_r(RIM_JOIST)),
            _part(model, "FOUNDATION / BASEMENT WALL", "foundation wall",
                  "None around heated space"),
            _part(model, "SLAB", "slab", "None under heated space"),
            ("DUCTS OUTSIDE HEATED SPACE", ducts.replace(NOT_MODELLED, open_cell(DUCT_WRAP)),
             _DESIGN)]


def _part(model: ResolvedModel, label: str, role: str, none: str) -> Line:
    """The R-value over the most of one part of the envelope, its insulation and its place."""
    from typehaus.checks.code.mn_energy import evaluate_envelope

    rows = [row for row in evaluate_envelope(model, model.plan, drawn_place(model).climate)
            if row.role == role]
    if not rows:
        return label, none, "Designer" if none == _no_r() else _DESIGN
    areas = {row.component: _area(model, role, row.component) for row in rows}
    by_value: dict[str, float] = {}
    for row in rows:
        by_value[row.provided] = by_value.get(row.provided, 0.0) + areas[row.component]
    # The widest value, then the widest part built to it.
    row = max(rows, key=lambda r: (by_value[r.provided], areas[r.component]))
    if row.provided.startswith("UNKNOWN"):
        return label, _no_r(), "Designer"
    assembly = slab_words(model, row.component)[2] if role == "slab" else row.component
    made = insulation_words(model, assembly)
    if row.verdict == "n/a":
        from typehaus.checks.code.mn_energy_walls import insulation_r, r_text

        found = model.plan.library.resolve_assembly(assembly)
        r = insulation_r(found, model.plan.library) if found is not None else None
        value = ("No insulation" if made in ("None", NONE) else
                 f"{r_text(r)}: {made}" if r is not None else f"{_no_r()}, {made}")
        return label, f"{value}. None is required this far below grade", _DESIGN
    where = f". {walls_where(model, assembly)}" if role.endswith("wall") else ""
    return label, f"{row.provided}: {made}{where}", _DESIGN


def _area(model: ResolvedModel, role: str, ref: str) -> float:
    from shapely.geometry import Polygon

    from typehaus.checks.building_science.wwr import _wall_length
    from typehaus.resolve.envelope_geometry import envelope_geometry

    if role == "roof":
        flat = {room.tag for room in model.plan.all_elements()
                if getattr(getattr(room, "ceiling", None), "flat_assembly", None) == ref}
        return (sum(roof.deck_area_m2 or roof.surface_area_m2 for roof in model.roofs
                    if roof.assembly == ref)
                + sum(room.area_m2 for room in model.rooms if room.tag in flat))
    if role == "slab":
        return sum(Polygon(s.outline).area for s in model.solids
                   if s.tag == ref and len(s.outline) >= 3)
    envelope = envelope_geometry(model)
    return sum(_wall_length(wall) * (wall.z1_m - wall.z0_m) for wall in model.walls
               if wall.assembly == ref and envelope.is_envelope_wall(wall))


_DUCT_PLACES = {"exterior": "outside", "unconditioned": "unheated rooms",
                "over_ceiling": "the attic", "ground": "the ground"}


def _ducts(model: ResolvedModel) -> str:
    from typehaus.checks.mep.duct_insulation import outside_heated_space
    from typehaus.resolve.duct_standard import duct_standard

    if not model.ducts:
        return "No ducts in this house"
    runs = memo(model, "ducts outside heated space", lambda: outside_heated_space(model))
    if not runs:
        return "None: every duct is inside heated space"
    standard = duct_standard(model.plan)[0]
    by_value: dict[str, float] = {}
    places: dict[str, None] = {}
    for duct, need in runs:
        row = standard.insulation(duct.insulation) if standard and duct.insulation else None
        value = (NOT_MODELLED if duct.insulation and row is None else "No insulation"
                 if row is None else f"R-{row.r_value:g}, {inches_fraction(row.thickness.inches)}"
                 + (f" {material_name(model, row.material_ref)}" if row.material_ref else ""))
        by_value[value] = by_value.get(value, 0.0) + sum(need.values())
        places |= dict.fromkeys(_DUCT_PLACES[where] for where in need)
    return f"{max(by_value, key=lambda v: by_value[v])}. In {join_words(places)}"


def glass_rows(model: ResolvedModel, gaps: list[OpenItem]) -> list[Line]:
    from typehaus.checks.code.mn_energy import evaluate_envelope

    climate = drawn_place(model).climate
    graded = {row.component for row in evaluate_envelope(model, model.plan, climate)
              if row.role in ("window", "door")}
    library, rows = model.plan.library, []
    for label, name, types, own in (
            ("WINDOWS", "Windows", library.window_types, WINDOW_U),
            ("EXTERIOR DOORS", "Exterior doors", library.door_types, U_FACTOR)):
        by_value: dict[tuple[str, str], float] = {}
        for spec in types:
            if spec.tag not in graded:
                continue
            area = sum(o.width_m * o.height_m for o in model.openings if o.type_ref == spec.tag)
            u = f"U-{spec.u_factor.u_us:.2f}" if spec.u_factor is not None else ""
            glass = label == "WINDOWS" or spec.glazed
            heat = ("no glass" if not glass else "" if spec.shgc is None
                    else f"SHGC {spec.shgc:.2f}")
            by_value[u, heat] = by_value.get((u, heat), 0.0) + area
        if not by_value:
            rows.append((label, "None in the heated envelope", _DESIGN))
            continue
        u, heat = max(by_value, key=lambda value: by_value[value])
        missing = [what for what, value in (("U-factor", u), ("SHGC", heat)) if not value]
        if missing:
            gaps += [OpenItem(f"{name}: the {what} is not stated.", "Window supplier, before "
                              "ordering", key=own if what == "U-factor" else "",
                              broad=True) for what in missing]
        rows.append((label, f"{u or f'U-{_BLANK}'}, {heat or f'SHGC {_BLANK}'}",
                     "Window supplier" if missing else _DESIGN))
    return rows
