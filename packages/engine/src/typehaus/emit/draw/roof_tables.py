"""The tables and notes beside the printed roof plan."""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.emit.draw.elevation_annotate import feet_inches_signed
from typehaus.emit.draw.open_items import OpenItem, open_cell, open_items_table
from typehaus.emit.draw.roof_dimensions import footprint_box
from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.typography import feet_inches_8th
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_finished import finished_roof_elevations
from typehaus.resolve.roof_geometry import roof_ceiling_area_m2
from typehaus.resolve.roof_vent_paths import roofing_standard

_SF_PER_M2 = 1.0 / 0.09290304
ATTIC_VENTS = "roof.attic_vents"
ICE_BARRIER = "roof.ice_barrier"
_LEAST_IN = 1.0      #: a shorter overhang is a lap
_ALIKE_IN = 1.0 / 16.0   #: overhangs this near are one length


def roof_pitch(model: ResolvedModel, roof: ResolvedRoof) -> str:
    pitch = getattr(model.plan.by_tag(roof.tag), "pitch", None)
    if pitch is not None:
        return f"{pitch.rise:g}:{pitch.run:g}"
    a, b, _c = roof.planes[0].equation
    return f"{(a * a + b * b) ** 0.5 * 12.0:.3g}:12"


def roof_overhangs(model: ResolvedModel, roof: ResolvedRoof) -> dict[str, float]:
    """Cladding face to roof edge by side, metres; empty where no wall stands under it. Those
    within 1/16" of one another are one length, so that they round alike."""
    x0, x1, y0, y1 = footprint_box(roof)
    faces = [p for w in model.walls if w.storey == roof.storey and all(
        x0 - 0.01 <= q[0] <= x1 + 0.01 and y0 - 0.01 <= q[1] <= y1 + 0.01 for q in w.axis)
        for layer in w.depth_layers()[-1:] if layer.function == "cladding" for p in layer.polygon]
    if not faces or roof.host_roof is not None:
        return {}
    xs, ys = [p[0] for p in faces], [p[1] for p in faces]
    sides = {"west": max(min(xs) - x0, 0.0), "east": max(x1 - max(xs), 0.0),
             "south": max(min(ys) - y0, 0.0), "north": max(y1 - max(ys), 0.0)}
    out: dict[str, float] = {}
    for side in sorted(sides, key=lambda side: -sides[side]):
        out[side] = next((wide for wide in out.values()
                          if wide - sides[side] <= _ALIKE_IN * M_PER_IN), sides[side])
    return out


def roof_length(metres: float) -> str:
    """An overhang or a truss heel as every sheet prints it, to the nearest 1/8"."""
    return feet_inches_8th(round(metres / M_PER_IN, 6)).removeprefix("0'-")


def ice_barriers(model: ResolvedModel) -> dict[str, float]:
    """How far up the slope each shingled roof's ice barrier runs, metres, by roof."""
    from typehaus.checks.code.mn_residential.roofing import _shingle_roofs, ice_barrier_reach_m

    standard = roofing_standard(model.plan)
    if standard is None or not (standard.ice_barrier_material and standard.ice_barrier_required):
        return {}
    ctx = SimpleNamespace(model=model, plan=model.plan)
    return {roof.tag: ice_barrier_reach_m(standard, roof, resolved)
            for roof, resolved, _spec, _deck in _shingle_roofs(ctx)[0]}  # type: ignore[arg-type]


def roof_blocks(model: ResolvedModel) -> list[ScheduleBlock]:
    return [b for b in (_roofs(model), _ventilation(model), _notes(model),
                        open_items_table(model, roof_plan_open_items(model))) if b is not None]


def roof_plan_open_items(model: ResolvedModel) -> list[OpenItem]:
    from typehaus.checks.code.mn_residential.attic_ventilation import _vent_areas, _vented_roofs

    by_tag = {roof.tag: roof for roof in model.roofs}
    bare = [roof_name(model, tag).lower() for tag, trim in _vented_roofs(
        SimpleNamespace(model=model, plan=model.plan))  # type: ignore[arg-type]
        if tag in by_tag and _vent_areas(model, [(by_tag[tag], trim)], [])[2]]
    out = [OpenItem(f"Attic vents, {', '.join(bare)}: the net free area of the vents is not "
                    "stated.", "Roofer, before ordering", key=ATTIC_VENTS)] if bare else []
    if open_eaves := [roof_name(model, tag).lower() for tag in _no_ice_barrier(model)]:
        out.append(OpenItem(
            f"Ice barrier at the eaves, {', '.join(open_eaves)}: its material and how far it runs "
            "up the slope are not stated (IRC R905.1.2).", "Roofer, before ordering",
            key=ICE_BARRIER))
    return out


def _no_ice_barrier(model: ResolvedModel) -> list[str]:
    """The shingled roofs of a house that names no ice barrier."""
    from typehaus.checks.code.mn_residential.roofing import _shingle_roofs

    standard = roofing_standard(model.plan)
    if standard is not None and (standard.ice_barrier_material
                                 or not standard.ice_barrier_required):
        return []
    ctx = SimpleNamespace(model=model, plan=model.plan)
    return [roof.tag for roof, *_rest in _shingle_roofs(ctx)[0]]  # type: ignore[arg-type]


def _roofs(model: ResolvedModel) -> ScheduleTable:
    rows, ice, bare = [], ice_barriers(model), _no_ice_barrier(model)
    for roof in sorted(model.roofs, key=lambda r: -r.surface_area_m2):
        eave, ridge = finished_roof_elevations(model, roof)
        assembly = model.plan.library.resolve_assembly(roof.assembly)
        layers = assembly.layers if assembly is not None else ()

        def named(function: str, layers=layers) -> str:
            found = [getattr(model.plan.library.material(layer.material_ref), "name", "")
                     for layer in layers if layer.function.value == function]
            return found[-1] if found else "-"

        over = roof_overhangs(model, roof)
        across = ("south", "north") if roof.ridge_direction == "x" else ("west", "east")
        along = ("west", "east") if roof.ridge_direction == "x" else ("south", "north")
        rows.append((roof_name(model, roof.tag), roof_pitch(model, roof),
                     f"{roof.surface_area_m2 * _SF_PER_M2:,.0f} SF", feet_inches_signed(eave),
                     feet_inches_signed(ridge), _over(over, across), _over(over, along),
                     _vented(model, roof), named("cladding"), named("membrane"),
                     *((roof_length(ice[roof.tag]) if roof.tag in ice else
                        open_cell(ICE_BARRIER) if roof.tag in bare else "-",)
                       if ice or bare else ())))
    return ScheduleTable(
        "ROOFS", ("Roof", "Slope", "Area", "Eave EL.", "Ridge EL.", "Eave overhang",
                  "Gable overhang", "Ventilation", "Roofing", "Underlayment",
                  *(("Ice barrier up slope",) if ice or bare else ())), tuple(rows),
        notes=("Area is measured on the slope, roof edge to roof edge. Elevations are to the top "
               "of the roofing. Overhangs run from the face of the siding to the roof edge.",))


def _over(over: dict[str, float], sides: tuple[str, str]) -> str:
    if not over:
        return "-"
    texts = [roof_length(over[s]) if over[s] / M_PER_IN >= _LEAST_IN else "None" for s in sides]
    if texts[0] == texts[1]:
        return texts[0]
    said = ", ".join(f"{side} {text.lower()}" for side, text in zip(sides, texts, strict=True))
    return said[0].upper() + said[1:]


def _ventilation(model: ResolvedModel) -> ScheduleTable | None:
    """R806.2's arithmetic, a row a vented roof, off the check's own areas."""
    from typehaus.checks.code.mn_residential.attic_ventilation import _vent_areas, _vented_roofs

    ctx = SimpleNamespace(model=model, plan=model.plan)
    by_tag = {roof.tag: roof for roof in model.roofs}
    rows = []
    for tag, trim in _vented_roofs(ctx):  # type: ignore[arg-type]
        roof = by_tag.get(tag)
        area = roof_ceiling_area_m2(model, roof) if roof is not None else None
        if roof is None or area is None:
            continue
        intake, exhaust, unrated = _vent_areas(model, [(roof, trim)], [])
        floor = area * _SF_PER_M2
        known = open_cell(ATTIC_VENTS) if unrated else ""
        rows.append((roof_name(model, tag), f"{floor:,.0f} SF", f"{floor * 144 / 150:,.0f} sq in",
                     f"{floor * 144 / 300:,.0f} sq in", known or f"{intake:,.0f} sq in",
                     known or f"{exhaust:,.0f} sq in"))
    if not rows:
        return None
    return ScheduleTable(
        "ATTIC VENTILATION", ("Roof", "Attic floor", "1/150 of floor", "1/300 of floor",
                              "Soffit vents", "Ridge vent"), tuple(rows),
        notes=("Net free area, IRC R806.2. 1/300 applies where 40 to 50 percent of the vent area "
               "is at the ridge.",))


def _notes(model: ResolvedModel) -> NoteBlock:
    index = view_index(model)

    def see(text: str, *ids: str) -> str:
        found = [r for r in (index.cite(i) for i in ids) if r]
        return f"{text}: {', '.join(dict.fromkeys(found))}." if found else ""

    framing = index.series("roof_framing")
    said = {_vented(model, roof) for roof in model.roofs}
    notes = [
        "Dimensions run between roof edges and ridges.",
        "Arrows point down the slope.",
        _ice_note(model),
        "An unvented roof carries its insulation against the deck, with no air space "
        "over it (IRC R806.5)." if _UNVENTED in said else "",
        "Solar panel distances to the ridge, eave and roof ends are measured in plan "
        "(IRC R324.6)." if model.solar_panels else "",
        f"Roof framing: {framing}." if framing else "",
        see("Insulation values and energy data", "general.energy"),
    ]
    return NoteBlock("ROOF NOTES", tuple(n for n in notes if n))


def _ice_note(model: ResolvedModel) -> str:
    standard = roofing_standard(model.plan)
    if standard is None or not ice_barriers(model):
        return ""
    material = model.plan.library.material(standard.ice_barrier_material)
    band = standard.valley_ice_band_width
    valley = any(j.kind == "valley" for roof in model.roofs for j in roof.junctions)
    return (f"Ice barrier: {getattr(material, 'name', None) or 'self-adhered membrane'}, from "
            "each eave edge up the slope as far as the table gives. That is "
            f"{standard.ice_barrier_inside_wall.meters / M_PER_IN:.0f}\" inside the outside wall "
            "line, measured level (IRC R905.1.2)."
            + (f" Run a {band.meters / M_PER_IN:.0f}\" band of it up each valley."
               if valley and band is not None else ""))


_UNVENTED = "Unvented, insulated"


def _vented(model: ResolvedModel, roof: ResolvedRoof) -> str:
    from typehaus.checks.code.mn_residential.attic_ventilation import _vent_areas

    trim = getattr(model.plan.by_tag(roof.tag), "eave_trim", None)
    if trim is not None and trim.soffit_vented:
        _intake, ridge, unrated = _vent_areas(model, [(roof, trim)], [])
        return "Vented" if unrated else "Vented, soffit and ridge" if ridge else "Vented, soffit"
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    layers = assembly.layers if assembly is not None else ()
    filled = any(layer.cavity_fills or layer.function.value == "insulation" for layer in layers)
    if filled or any(member.category == "insulation" for member in roof.members):
        return _UNVENTED
    return "Not vented or insulated" if layers else "Not stated"
