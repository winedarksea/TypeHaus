"""A recessed floor hatch: a frame channel round a flush lid, drawn crossed in plan."""

from typehaus.model.placeable_symbols._frame import Part, Stroke, box, line, rect
from typehaus.quantities import M_PER_IN

#: Drawn frame channel each side. The clear opening is the type's ``HatchSpec``; this is
#: the picture of the frame, not a dimension anything grades.
_FRAME = 2.125 * M_PER_IN


def floor_hatch(width: float, depth: float, height: float
                ) -> tuple[tuple[Stroke, ...], tuple[Part, ...]]:
    frame = min(_FRAME, width / 4, depth / 4)  # a tiny preview keeps a lid
    lid_w, lid_d = width - 2 * frame, depth - 2 * frame
    strokes = (rect(0, 0, width, depth), rect(0, 0, lid_w, lid_d, fill="metal"),
               line((-lid_w / 2, -lid_d / 2), (lid_w / 2, lid_d / 2)),
               line((-lid_w / 2, lid_d / 2), (lid_w / 2, -lid_d / 2)))
    parts = (
        box(0, 0, 0, height, lid_w, lid_d, "metal"),
        box(0, -(depth - frame) / 2, 0, height, width, frame, "metal"),
        box(0, (depth - frame) / 2, 0, height, width, frame, "metal"),
        box(-(width - frame) / 2, 0, 0, height, frame, lid_d, "metal"),
        box((width - frame) / 2, 0, 0, height, frame, lid_d, "metal"),
    )
    return strokes, parts
