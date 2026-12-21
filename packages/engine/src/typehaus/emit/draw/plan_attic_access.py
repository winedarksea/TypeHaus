"""A ceiling hatch into the attic on the plan sheets (decision #173), off the derived record.

The floor plan looks down, so the hatch overhead is dashed and captioned "ATTIC ACCESS
ABOVE"; the reflected ceiling (lighting) plan looks up at it, a solid ring, "ATTIC ACCESS".
A hatch is 22" wide, so the caption stacks a word a line, centred in the ring.
"""

from __future__ import annotations

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.plan_labels import _block_box, line_pitch_m
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import TAG_PT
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
