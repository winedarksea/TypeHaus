"""Trim and door paint off the derived trim and doors (decision #113, ``PaintStandard``).

``trim_paint_rows`` bills ``standard.trim`` by the LF of painted base and casing — the
``interior_trim`` rows whose stock is ``wood_surface="painted"``; oiled hardwood and a base the
floor trade makes stay out. Stair skirts and paneling are left out because their own rates
already include priming and painting. ``door_leaf_paint_rows`` bills ``standard.doors`` by the
face area of every interior leaf and frame (both faces) plus the stock jamb's inner faces, in
``envelope_layers`` beside the exterior doors' ``field_finish``. A door type with a
``field_finish`` or a factory-finished leaf is never billed again here.
"""

from __future__ import annotations

from collections import defaultdict

from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.room_paint import paint_standard
from typehaus.takeoff.door_hardening import door_face_area_m2

_FT = 0.3048
_SQFT = 0.09290304
#: The ``interior_trim`` kinds a painter coats; skirts and paneling carry paint in their rate.
PAINTED_TRIM_KINDS = ("baseboard", "door casing")


def painted_trim(model: ResolvedModel) -> list[dict[str, object]]:
    """The ``interior_trim`` rows a painter coats."""
    from typehaus.takeoff.interior_trim import interior_trim_takeoff

    painted = {m.tag for m in model.plan.library.materials if m.wood_surface == "painted"}
    return [row for row in interior_trim_takeoff(model)
            if row["kind"] in PAINTED_TRIM_KINDS and str(row["material"]) in painted]


def painted_doors(model: ResolvedModel) -> list:
    """The interior door openings whose leaf and frame are painted on site."""
    types = {item.tag: item for item in model.plan.library.door_types}
    return [opening for opening in model.openings if opening.is_door
            and (spec := types.get(opening.type_ref)) is not None
            and not (spec.exterior or spec.field_finish is not None
                     or spec.leaf_material_ref is not None or spec.bookcase_door is not None)]


def trim_paint_rows(model: ResolvedModel) -> list[dict[str, object]]:
    standard = paint_standard(model.plan)[0]
    if standard is None or standard.trim is None:
        return []
    materials = {m.tag: m for m in model.plan.library.materials}
    length: dict[str, float] = defaultdict(float)
    tags: dict[str, set] = defaultdict(set)
    for row in painted_trim(model):
        length[str(row["kind"])] += float(row["length_ft"])
        tags[str(row["kind"])].update(row["tags"])
    name = materials[standard.trim].name if standard.trim in materials else standard.trim
    return [{"kind": kind, "material": standard.trim,
             "description": f"{name} — {kind}",
             "length_ft": round(length[kind], 2), "tags": sorted(tags[kind])}
            for kind in sorted(length)]


def door_leaf_paint_rows(model: ResolvedModel) -> list[dict[str, object]]:
    standard = paint_standard(model.plan)[0]
    if standard is None or standard.doors is None:
        return []
    area = 0.0
    for opening in painted_doors(model):
        area += 2.0 * door_face_area_m2(model, opening) + _jamb_face_area_m2(model, opening)
    if area <= 0.0:
        return []
    return [dict(scope="door leaf paint", function="finish", material=standard.doors,
                 thickness_in=0.0, net_area_sqft=round(area / _SQFT, 1),
                 also_in_sheet_goods=False)]


def _jamb_face_area_m2(model: ResolvedModel, opening) -> float:
    """The inner faces of a stock jamb (legs to the finished floor, and head), which the
    wall-plane projection sees only as an edge. A hardwood flat jamb is not painted."""
    sizing = getattr(opening, "sizing", None)
    if sizing is None or not sizing.jamb_depth_m:
        return 0.0
    if sizing.jamb_material_ref is not None:
        material = next((m for m in model.plan.library.materials
                         if m.tag == sizing.jamb_material_ref), None)
        if material is None or material.wood_surface != "painted":
            return 0.0
    width = sizing.rough_w_m - 2.0 * sizing.jamb_allowance_m
    height = sizing.rough_h_m - sizing.jamb_allowance_m - sizing.floor_finish_m
    return sizing.jamb_depth_m * max(width + 2.0 * height, 0.0)
