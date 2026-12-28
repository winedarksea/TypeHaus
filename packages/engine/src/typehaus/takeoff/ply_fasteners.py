"""The nails and screws that join a built-up beam's plies, from its published row (#105).

``PublishedSpan.ply_fastening`` states the pattern. A beam with none gets no quantity: it is
listed unbilled (:func:`unbilled_ply_beams`). A treated beam is not counted here.
"""

from __future__ import annotations

import math
from collections import Counter

from typehaus.hardware.catalog import hardware_by_model
from typehaus.quantities import M_PER_IN
from typehaus.resolve.assembly_material import assembly_structure_material
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel
from typehaus.takeoff.hardware_row import hardware_row


def _beams(model: ResolvedModel):
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if element.element_kind == "Beam":
                yield storey.tag, element


def _treated(model: ResolvedModel, beam) -> bool:
    ref = beam.size.partition(":")[2].strip()
    if not ref and (assembly := getattr(beam, "assembly", None)):
        ref = assembly_structure_material(model.plan, assembly)
    material = model.plan.library.material(ref) if ref else None
    return bool(material is not None and material.preservative_treated)


def _row(beam):
    """The stated pattern, only while the published row is still this beam's."""
    span = beam.published_span
    if span is None or span.ply_fastening is None or span.ply_fastening.part is None:
        return None
    if "".join(span.member.split()).lower() != "".join(beam.size.split()).lower():
        return None
    return span.ply_fastening


def _length_m(model: ResolvedModel, beam) -> float | None:
    ends = [model.plan.by_tag(tag) for tag in (beam.start_node, beam.end_node)]
    if any(getattr(end, "position", None) is None for end in ends):
        return None
    (x0, y0), (x1, y1) = (end.position.xy_m for end in ends)
    return math.hypot(x1 - x0, y1 - y0)


def unbilled_ply_beams(model: ResolvedModel) -> list[str]:
    """Built-up beams whose ply fasteners no row counts."""
    out = []
    for _storey, beam in _beams(model):
        built_up = cross_section(beam.size).plies > 1
        stated = _row(beam) is not None
        if (built_up or stated) and (_treated(model, beam) or not stated):
            out.append(beam.tag)
    return sorted(out)


def ply_fastener_rows(model: ResolvedModel) -> list:
    """One row per fastener model."""
    counts: dict[str, Counter] = {}
    notes: dict[str, list[str]] = {}
    tags: dict[str, list[str]] = {}
    for storey, beam in _beams(model):
        pattern, length = _row(beam), _length_m(model, beam)
        if pattern is None or length is None or _treated(model, beam):
            continue
        faces = 2 if pattern.faces == "both" else 1
        inches = length / M_PER_IN
        stations = math.ceil(inches / pattern.spacing.inches - 1e-6) + 1
        counts.setdefault(pattern.part, Counter())[storey] += (
            stations * pattern.rows * faces + pattern.at_point_loads)
        notes.setdefault(pattern.part, []).append(
            f"{beam.tag} {pattern.rows} rows at {pattern.spacing.inches:g} in"
            + (", both faces" if faces == 2 else "")
            + (f", {pattern.at_point_loads} more at its point loads"
               if pattern.at_point_loads else ""))
        tags.setdefault(pattern.part, []).append(beam.tag)
    rows = []
    for part, storeys in sorted(counts.items()):
        item = hardware_by_model(part, model.plan)
        if item is None or item.model != part:
            raise LookupError(f"ply_fastening part {part!r} is not a catalogued part")
        rows.append(hardware_row(
            item, scope="built-up beam plies", count=sum(storeys.values()), part_number=part,
            by_storey=dict(sorted(storeys.items())), tags=tags[part],
            basis="each beam's published row, one station at each end and gaps no wider "
                  f"than its spacing: {'; '.join(notes[part])}"))
    return rows
