"""S-100's frost notes: where a footing's frost protection comes from when its depth is short."""

from __future__ import annotations

from collections import defaultdict

from typehaus.emit.draw.foundation_marks import FoundationMarks, bearing_solids
from typehaus.resolve.model import ResolvedModel


def frost_notes(model: ResolvedModel, frost_depth_in: float,
                marks: FoundationMarks) -> tuple[list[str], list[str]]:
    """``(notes, marks on a soil-replacement section)`` for the footings short of frost depth.

    Beside an open sunken court the lowest adjacent grade is the court floor, not the site's.
    Silent where no footing is short, which is most houses.
    """
    from typehaus.resolve.site_earth import (
        heated_floor_footprint,
        local_grade_elevation_m,
        open_excavation_floors,
    )

    floors = open_excavation_floors(model)
    if not floors:
        return [], []
    sheltered_by = heated_floor_footprint(model)
    beds = {bed.host: marks.bed[bed.tag] for bed in model.footing_beddings}
    cover: dict[str, float] = {}
    by_floor: dict[str, dict[str, int]] = defaultdict(dict)
    names: dict[str, str] = {}
    for solid in bearing_solids(model):
        grade_m, source = local_grade_elevation_m(
            model, solid.outline, frost_depth_in * 0.0254, floors, sheltered_by)
        if source is None:
            continue
        cover_in = (grade_m - solid.z0_m) / 0.0254
        if cover_in < frost_depth_in - 1e-6:
            cover[solid.tag] = cover_in
            name = marks.concrete[solid.tag]
            if solid.tag in beds:
                name += f" on bed {beds[solid.tag]}"
            names[solid.tag] = name
            by_floor[source][name] = round(cover_in)
    if not cover:
        return [], []
    notes = [f"Below the floor of slab {marks.slab.get(source, source)}, these footings have less "
             "cover: " + ", ".join(f"{name} ({depth}\")" for name, depth in sorted(rows.items()))
             + "." for source, rows in sorted(by_floor.items())]
    sections = _declared_sections(model, frost_depth_in, cover)
    # Two measures, two citations: R403.3 for wing insulation, ASCE 32 for replaced soil.
    index = model.plan.project.site.air_freezing_index_f_days
    read_at = (f"air-freezing index {index:.0f}" if index is not None
               else "air-freezing index to be confirmed")
    insulated = sorted({names[tag] for tag in cover if tag not in sections})
    replaced = sorted({names[tag] for tag in cover if tag in sections})
    if insulated:
        notes.append(f"Protect {', '.join(insulated)} from frost with wing insulation against the "
                     f"footing: IRC R403.3, Figure R403.3(3) and Table R403.3(1), {read_at}.")
    if replaced:
        notes.append(f"Protect {', '.join(replaced)} from frost by soil replacement: excavate and "
                     "refill with the drained, non-frost-susceptible stone bed to at least "
                     f"{frost_depth_in:.0f}\" below that floor (ASCE 32, per IRC R403.1.4.1).")
    return notes, sorted({marks.concrete[tag] for tag in cover if tag in sections})


def _declared_sections(model: ResolvedModel, frost_depth_in: float,
                       cover_in: dict[str, float]) -> set[str]:
    """Footing tags protected by a declared, drained aggregate section reaching frost depth.

    The three conditions are ``structural.frost_depth``'s, and that check is the authority —
    this exists so the sheet can *name the right citation per footing*, which needs the same
    split the check makes. The section is measured from the same local grade: the footing's
    cover plus the bed's depth under the footing (``cover_in`` is the shallow footings').
    """
    from typehaus.resolve.drainage_network import drainage_evidence

    drained = drainage_evidence(model)
    top = {s.tag: s.z0_m for s in model.solids if s.category in ("footing", "pad")}
    return {bed.host for bed in model.footing_beddings
            if bed.non_frost_susceptible is True and bed.tag in drained
            and bed.host in cover_in and bed.host in top
            and cover_in[bed.host] + (top[bed.host] - bed.z0_m) / 0.0254
            >= frost_depth_in - 1e-6}
