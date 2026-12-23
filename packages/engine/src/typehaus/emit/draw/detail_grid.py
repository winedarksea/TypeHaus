"""How a shared detail sheet divides its paper: as many cells as it has details, shaped to
what they show, with a row of plain partitions giving height to the row that needs it.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.sheet_furniture import NOTE_STEP_IN
from typehaus.emit.draw.sheet_geometry import NOTES_W_IN, viewport_box
from typehaus.emit.draw.sheet_style import BODY, text_kw
from typehaus.emit.draw.view_notes import note_blocks
from typehaus.quantities import M_PER_IN

COLS, ROWS = 3, 2
Rect = tuple[float, float, float, float]

_GAP_IN = 0.25        #: air between neighbouring cells
CAPTION_LANE_IN = 0.75    #: the caption lane under each cell
_BESIDE_IN = 2.9      #: a cell's label columns
_SHORTER = 0.72       #: how far breaks bring a tall drawing down
_TALL_IN = 60.0       #: the height past which there is plain wall or glass to break
_LEAST_ROW_IN = 4.0
#: The shapes tried for a page of up to so many cells, plainest first.
_SHAPES = ((1, ((1, 1), (2, 1))), (2, ((2, 1),)), (3, ((3, 1), (2, 2), (3, 2))),
           (4, ((2, 2), (3, 2))), (6, ((3, 2),)), (9, ((3, 3),)))


@dataclass(frozen=True)
class Need:
    """A detail's window, model inches, and the largest scale it is worth."""

    wide: float
    tall: float
    most: float
    roomy: float       #: the same in a cell as wide as half the sheet


#: A cell this wide, paper inches, is one of two on its sheet: a joint takes it at 3".
_ROOMY_IN = 13.0


def cell_scale(model, derived, wide: float = 0.0) -> float:
    """The largest scale a detail is worth in a shared sheet's cell ``wide`` inches: an
    enlarged part keeps its own, a partition under a roof has little to show."""
    from typehaus.emit.draw.detail_enlarged import ENLARGED_SCALE
    from typehaus.emit.draw.details import _interior_under_roof

    if derived.part is not None:
        return ENLARGED_SCALE[0]
    if _interior_under_roof(model, derived):
        return 1.0
    return 3.0 if wide >= _ROOMY_IN else 1.5


def need_of(model, derived) -> Need:
    from typehaus.emit.draw.detail_window import print_view

    (u0, z0), (u1, z1) = (corner.xy_m for corner in print_view(model, derived).view.crop)
    return Need(abs(u1 - u0) / M_PER_IN, abs(z1 - z0) / M_PER_IN, cell_scale(model, derived),
                cell_scale(model, derived, _ROOMY_IN))


def grid(size: tuple[float, float], band: float = 0.0, shape: tuple[int, int] = (COLS, ROWS),
         needs: Mapping[int, Need] | None = None,
         under: Mapping[int, float] | None = None) -> tuple[Rect, list[Rect]]:
    """The sheet viewport (notes column carved off) and each cell's DRAWING rect, row-major
    from the top left, paper inches. The caption lane sits under each rect, and ``band``
    inches of continued notes under them all. ``needs`` by cell shares the height out, and
    ``under`` is the height each cell gives up to its own notes."""
    view = viewport_box(size, notes_panel=True)
    cols, rows = shape
    x0, y0, w, h = view
    y0, h = y0 + band, h - band
    cw = (w - (cols - 1) * _GAP_IN) / cols
    talls = _row_heights((h - (rows - 1) * _GAP_IN), cw, shape, needs or {}, under or {})
    rects = []
    top = y0 + h
    for tall in talls:
        rects += [(x0 + col * (cw + _GAP_IN), top - tall + CAPTION_LANE_IN, cw,
                   tall - CAPTION_LANE_IN) for col in range(cols)]
        top -= tall + _GAP_IN
    deep = under or {}
    return view, [(x, y + deep.get(i, 0.0), w, h - deep.get(i, 0.0))
                  for i, (x, y, w, h) in enumerate(rects)]


def _row_heights(room: float, wide: float, shape, needs: Mapping[int, Need],
                 under: Mapping[int, float]) -> list[float]:
    cols, rows = shape
    even = room / rows
    wants = [max((_printed_tall(needs[i], wide, even - CAPTION_LANE_IN)
                  + CAPTION_LANE_IN + 0.4 + under.get(i, 0.0)
                  for i in range(row * cols, (row + 1) * cols) if i in needs), default=0.0)
             for row in range(rows)]
    if not all(wants):
        return [even] * rows
    heights = [min(even, max(_LEAST_ROW_IN, want)) for want in wants]
    tall = [i for i, want in enumerate(wants) if want > even]
    spare = room - sum(heights)
    return [h + min(spare / len(tall), wants[i] - h) if i in tall else h
            for i, h in enumerate(heights)]


def _most(need: Need, wide: float) -> float:
    return need.roomy if wide >= _ROOMY_IN else need.most


def _printed_tall(need: Need, wide: float, tall: float) -> float:
    """The paper its height takes in a cell of ``wide`` by up to ``tall``."""
    scale = _scale_in(need, (0.0, 0.0, wide, tall)) or ARCH_SCALES[-1][0]
    return need.tall * scale / 12.0


def _scale_in(need: Need, rect: Rect) -> float:
    tall = need.tall * (_SHORTER if need.tall > _TALL_IN else 1.0)
    return next((s for s, _l in ARCH_SCALES if s <= _most(need, rect[2])
                 and need.wide * s / 12.0 + _BESIDE_IN <= rect[2]
                 and tall * s / 12.0 <= rect[3]), 0.0)


def shape_for(size: tuple[float, float], needs: Mapping[int, Need]) -> tuple[int, int]:
    """The grid that prints these details (cell index -> need) largest."""
    count = max(needs, default=0) + 1
    shapes: Sequence[tuple[int, int]] = next(s for most, s in _SHAPES if count <= most)

    def worth(shape: tuple[int, int]) -> tuple[float, float]:
        _view, rects = grid(size, shape=shape, needs=needs)
        scales = [_scale_in(need, rects[i]) for i, need in needs.items()]
        return min(scales), sum(scales)

    return max(shapes, key=worth)   # a tie goes to the plainer


# --- a detail's own notes, under its caption -------------------------------------------------
_COLUMN_AIR_IN = 0.3


def own_notes(lines: Sequence[str], wide: float) -> list[list[str]]:
    """The notes of one detail in even columns across its cell, wrapped as the sheet's are."""
    paragraphs = [p[1:] if i == 0 else p for i, p in enumerate(note_blocks([(["1"], [*lines])]))]
    count = max(1, int((wide + _COLUMN_AIR_IN) / (NOTES_W_IN + _COLUMN_AIR_IN)))
    total = sum(len(p) for p in paragraphs)
    rows = -(-total // count)
    while True:
        columns: list[list[str]] = [[]]
        for paragraph in paragraphs:
            if columns[-1] and len(columns[-1]) + len(paragraph) > rows:
                columns.append([])
            columns[-1] += paragraph
        if len(columns) <= count:
            return columns
        rows += 1


def notes_tall(columns: list[list[str]]) -> float:
    return (max(len(column) for column in columns) + 1) * NOTE_STEP_IN if columns else 0.0


def draw_own_notes(fig, columns: list[list[str]], left: float, top: float, size) -> None:
    for i, column in enumerate(columns):
        x = left + i * (NOTES_W_IN + _COLUMN_AIR_IN)
        for row, line in enumerate(column):
            fig.text(x / size[0], (top - row * NOTE_STEP_IN) / size[1], line, va="top",
                     **text_kw(BODY))
