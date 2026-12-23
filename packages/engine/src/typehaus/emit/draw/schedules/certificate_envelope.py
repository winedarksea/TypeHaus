"""The certificate's insulation and glass lines: each part's R, its insulation and its place."""

from __future__ import annotations

from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.plan_labels import inches_fraction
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
from typehaus.quantities import M_PER_IN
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
    rim = _rim(model) if _floor_edges(model) else "None: no framed floor meets an outside wall"
    if not rim:
        gaps.append(OpenItem("Rim joist: the insulation is not stated.", "Designer",
                             key=RIM_JOIST))
    if NOT_MODELLED in (ducts := _ducts(model)):
        gaps.append(OpenItem("Ducts outside heated space: the insulation is not stated.",
                             f"{_MECHANICAL}, before ordering", key=DUCT_WRAP))
    return [*rows, ("RIM JOIST", rim or _no_r(RIM_JOIST), _DESIGN if rim else "Designer"),
            _part(model, "FOUNDATION / BASEMENT WALL", "foundation wall",
                  "None around heated space"),
            _part(model, "SLAB", "slab", "None under heated space"),
            ("DUCTS OUTSIDE HEATED SPACE", ducts.replace(NOT_MODELLED, open_cell(DUCT_WRAP)),
             _DESIGN)]


def _part(model: ResolvedModel, label: str, role: str, none: str) -> Line:
    """The R-value over the most of one part of the envelope, its insulation and its place."""
    from typehaus.emit.draw.schedules.energy import envelope_rows

    rows = [row for row in envelope_rows(model) if row.role == role]
    if not rows:
        return label, none, "Designer" if none == _no_r() else _DESIGN
    areas = {row.component: _area(model, role, row.component) for row in rows}
    by_value: dict[str, float] = {}
    for row in rows:
        by_value[row.provided] = by_value.get(row.provided, 0.0) + areas[row.component]
    # The widest value, then the widest part built to it.
    row = max(rows, key=lambda r: (by_value[r.provided], areas[r.component]))
    if row.verdict == "unknown":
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


def _rim(model: ResolvedModel) -> str:
    """The insulation over most of one floor's edge: foam sprayed inside it, and the outside
    wall's own continuous layers where they run past it. ``""`` where neither covers it."""
    from typehaus.checks.building_science.wwr import _wall_length
    from typehaus.checks.code.mn_energy_walls import r_text
    from typehaus.resolve.envelope_geometry import envelope_geometry

    envelope = envelope_geometry(model)
    walls = [w for w in model.walls if not w.is_foundation and envelope.is_envelope_wall(w)]
    for storey, low, high in _floor_edges(model):
        around = sum(_wall_length(w) for w in walls if w.storey == storey)
        layers = _filled(model, storey)
        past: dict[tuple[str, float], float] = {}
        for wall in walls:
            for layer in wall.layers:
                z0, z1 = (layer.z0_m if layer.z0_m is not None else wall.z0_m,
                          layer.z1_m if layer.z1_m is not None else wall.z1_m)
                if layer.function == "insulation" and not layer.is_cavity \
                        and z0 < low + M_PER_IN and z1 > high - M_PER_IN:
                    key = layer.material_ref, layer.thickness_m
                    past[key] = past.get(key, 0.0) + _wall_length(wall)
        layers += [(ref, thick, "outside the rim", run) for (ref, thick), run in past.items()]
        total, said = 0.0, []
        for ref, thick, where, run in layers:
            found = model.plan.library.material(ref)
            if run >= around / 2.0 and found is not None and found.r_per_inch is not None:
                inches = thick / M_PER_IN
                total += found.r_per_inch * inches
                said.append(f"{inches_fraction(inches)} {material_name(model, ref)} {where}")
        if said:
            return f"{r_text(total)}: {', '.join(said)}"
    return ""


def _filled(model: ResolvedModel, storey: str) -> list[tuple[str, float, str, float]]:
    """``(material, thickness, where, run)`` of the foam in a storey's rim."""
    runs: dict[tuple, dict] = {}
    for ret in model.construction_returns:
        if ret.applies_to == "wall:rim_cavity_foam" and ret.storey == storey:
            runs.setdefault((ret.material_ref, ret.thickness_m), {})[tuple(ret.outline)] = \
                ret.length_m   # one per band
    return [(ref, thick, "in the rim", sum(bands.values()))
            for (ref, thick), bands in runs.items()]


def _floor_edges(model: ResolvedModel) -> list[tuple[str, float, float]]:
    """``(storey, bottom, top)`` of the joists of each framed floor on an outside wall."""
    from typehaus.resolve.envelope_geometry import envelope_geometry

    envelope = envelope_geometry(model)
    storeys = {w.storey for w in model.walls
               if not w.is_foundation and envelope.is_envelope_wall(w)}
    out: dict[str, tuple[float, float]] = {}
    for floor in model.floors:
        joists = [m for m in floor.members if m.category in ("joist", "rim")]
        if joists and floor.storey in storeys:
            out.setdefault(floor.storey, (min(m.z0_m for m in joists),
                                          max(m.z1_m for m in joists)))
    return sorted(((s, *z) for s, z in out.items()), key=lambda edge: edge[1])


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
    from typehaus.emit.draw.schedules.energy import envelope_rows

    graded = {row.component for row in envelope_rows(model) if row.role in ("window", "door")}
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
