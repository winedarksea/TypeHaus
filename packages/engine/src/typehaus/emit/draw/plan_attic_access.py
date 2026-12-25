"""A ceiling hatch into the attic on the plan sheets (decision #173), off the derived record.

The floor plan looks down, so the hatch overhead is dashed and captioned "ATTIC ACCESS
ABOVE"; the reflected ceiling (lighting) plan looks up at it, a solid ring, "ATTIC ACCESS".
A hatch is 22" wide, so the caption stacks a word a line, centred in the ring.
"""

from __future__ import annotations

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.place import drawn_place
from typehaus.emit.draw.plan_labels import _block_box, line_pitch_m
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import TAG_PT, inches_fraction
from typehaus.quantities import M_PER_IN
from typehaus.resolve.model import ResolvedModel

_LAYER = "A-CLNG-OPEN"
Box = tuple[float, float, float, float]


def emit_attic_accesses(b: SceneBuilder, model: ResolvedModel, storey: str, *,
                        overhead: bool = True,
                        scale: float = PLAN_RESERVATION_SCALE) -> list[Box]:
    """Draw each hatch on ``storey``; returns the caption boxes for the room blocks to dodge."""
    words = ("ATTIC", "ACCESS", "ABOVE") if overhead else ("ATTIC", "ACCESS")
    lines = [(word, TAG_PT) for word in words]
    pitch = line_pitch_m(lines, scale)
    boxes: list[Box] = []
    for record in sorted(model.attic_accesses, key=lambda r: r.uid):
        if record.storey != storey:
            continue
        b.add(Polyline(points=tuple(_in(p) for p in record.ring), layer=_LAYER, closed=True,
                       lineweight=LIGHT, linetype="DASHED" if overhead else "CONTINUOUS",
                       uid=record.uid, tag=record.tag))
        cx = sum(p[0] for p in record.ring) / len(record.ring)
        cy = sum(p[1] for p in record.ring) / len(record.ring)
        anchor = (cx, cy + (len(lines) - 1) * pitch / 2)
        for index, (content, height_pt) in enumerate(lines):
            b.add(Text(anchor=_in((anchor[0], anchor[1] - index * pitch)), content=content,
                       height_pt=height_pt, layer=_LAYER, align="center", uid=record.uid))
        boxes.append(_block_box(anchor, lines, scale))
    return boxes


def hatch_note(model: ResolvedModel, records) -> str:
    """The size, lid and dam of the hatches ``records``, once for hatches alike."""
    from typehaus.emit.draw.schedules.component_words import join_words, material_name

    said: dict[str, int] = {}
    energy = False   # the lid, its seal and the dam are the energy code's
    for record in records:
        hatch = model.plan.by_tag(record.tag)
        lid = [f"R-{hatch.r_value:g}" if hatch.r_value else "",
               f"faced with {material_name(model, hatch.lid_material_ref)}"
               if hatch.lid_material_ref else "",
               "weatherstripped" if hatch.weatherstripped else ""]
        text = (f"rough opening {inches_fraction(record.short_m / M_PER_IN)} x "
                f"{inches_fraction(record.long_m / M_PER_IN)}")
        if any(lid):
            text += f", lid {join_words([part for part in lid if part])}"
        energy |= bool(hatch.r_value or hatch.weatherstripped or hatch.dam_height)
        if hatch.dam_height is not None:
            text += f", {inches_fraction(hatch.dam_height.inches)} dam around it to hold the fill"
        said[text] = said.get(text, 0) + 1
    if not said:
        return ""
    climate = drawn_place(model).climate
    code = climate.code if climate is not None else ""
    return (f"Attic hatch{'es' if sum(said.values()) > 1 else ''}: {'; '.join(said)} "
            f"(IRC R807.1{f'; {code} R402.2.4' if energy and code else ''}).")
