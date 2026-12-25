"""Schedule and note blocks, and their scene-text form for a plan drawn off its sheet.

:class:`ScheduleTable` and :class:`NoteBlock` are what every sheet tabulates. The permit set
prints them as real tables in paper space (``schedules/tables``, ``schedule_plan_sheet``). A
bare plan ``Scene``, built with no ``collect`` list, carries them as IR ``Text``/``Polyline``
beside the drawing, which is what the emitters here draw; of the outputs only the site plan's
review render (``render.py``) is one.

One ``Text`` node per *row*, space-padded in a monospace face, rather than one per cell: the
writers size lettering from a model-space height, and the effective height they land on
depends on how the sheet ends up fitted to the page. Padding inside a single string keeps
columns aligned under any such fit, which per-cell x-offsets cannot promise.

All metrics are model-space inches (the IR unit, → scene.py), because the block is drawn
beside the plan at plan scale rather than in paper space.
"""

from __future__ import annotations

import textwrap
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from itertools import combinations

from typehaus.emit.draw.lineweights import LIGHT
from typehaus.emit.draw.scene import Polyline, SceneBuilder, Text
from typehaus.emit.draw.typography import CHAR_ASPECT, LEADER_WRAP_COLUMNS, model_in_per_pt

# Lettering and rhythm of a schedule block, model-space inches at the scale of a plan whose
# longest side is REFERENCE_PLAN_EXTENT_IN. A bigger building is drawn smaller on the same
# sheet, so the block's metrics scale with the plan (``metrics_for``).
SCHEDULE_TEXT_HEIGHT_IN = 3.0
SCHEDULE_TITLE_HEIGHT_IN = 4.5
# Rows sit well over one text height apart: the writers round lettering up to a legible
# minimum point size, so a pitch equal to the nominal height would collide once rounded.
SCHEDULE_ROW_PITCH_IN = 9.0
SCHEDULE_TITLE_PITCH_IN = 14.0
SCHEDULE_BLOCK_GAP_IN = 30.0  # vertical air between two stacked blocks
SCHEDULE_COLUMN_GAP_SPACES = 2
REFERENCE_PLAN_EXTENT_IN = 360.0  # a 30-foot plan: the scale these constants are drawn at
# Used here only to size the table's underscore rules; ``typography`` owns the ratio, and
# ``LEADER_WRAP_COLUMNS`` (a leader note is read beside the thing it points at, so it wraps
# much narrower than a sheet note) comes from there too.
CHARACTER_WIDTH_RATIO = CHAR_ASPECT
# Long notes wrap at a sheet-note measure rather than running off the drawing.
NOTE_WRAP_COLUMNS = 96

# Width / height of a permit-sheet drawing viewport, near enough. Both papers the set can
# print on land close to this (35.30 x 22.25 on ARCH D, 16.30 x 9.25 on ledger), and the
# column reflow only needs to know the *shape* of the hole it is filling, not the size:
# ``select_scale`` takes the largest scale at which both spans fit, so the arrangement that
# prints biggest is the one whose bounding box is closest to this proportion.
SHEET_VIEWPORT_ASPECT = 1.6
# A schedule stack reflowed past this many columns stops reading as a schedule and starts
# reading as a wall of tables; it also bounds the split enumeration below.
MAX_SCHEDULE_COLUMNS = 4

# AIA annotation layers: the table rules are a table, the lettering is text.
SCHEDULE_GRID_LAYER = "A-ANNO-TABL"
SCHEDULE_TEXT_LAYER = "A-ANNO-TEXT"
MARK_TEXT_HEIGHT_IN = 2.5


@dataclass(frozen=True)
class ScheduleTable:
    """One schedule: a title, column heads, and already-formatted rows.

    A row given as a bare string is a section row across the table. ``notes`` print under it.
    ``boxed`` rules a border round it and keeps it whole: a form to cut out and post.
    ``own_sheet`` prints it on the sheet of the plan that gave it, whatever the others run on to.
    """

    title: str
    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...] | str, ...]
    notes: tuple[str, ...] = ()
    boxed: bool = False
    own_sheet: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "rows", tuple(
            row if isinstance(row, str) else tuple(map(str, row)) for row in self.rows))
        for row in self.rows:
            if not isinstance(row, str) and len(row) != len(self.columns):
                raise ValueError(f"{self.title}: {len(row)} cells for {len(self.columns)} "
                                 f"columns in {row}")


@dataclass(frozen=True)
class NoteBlock:
    """A titled list of sheet notes, the other thing a schedule column stacks.

    Unnumbered notes print as written: two leading spaces a level, ``LABEL    value`` lines
    aligned on their values, ``""`` a half-line of air.
    """

    title: str
    notes: tuple[str, ...]
    numbered: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(self, "notes", tuple(self.notes))


def note_blocks(pairs: Sequence[tuple[str, Sequence[str]]]) -> list[NoteBlock]:
    """``(title, lines)`` pairs as unnumbered blocks."""
    return [NoteBlock(title, tuple(lines), numbered=False) for title, lines in pairs]


@dataclass(frozen=True)
class Stroke:
    """A line or closed figure in paper inches; in a :class:`DrawnCell`, up from its base."""

    points: tuple[tuple[float, float], ...]
    pen_pt: float
    closed: bool = False
    dashed: bool = False
    solid: bool = False    #: filled with ink


@dataclass(frozen=True)
class DrawnCell:
    """One small drawing standing on a base line, its caption under it."""

    width: float
    height: float
    strokes: tuple[Stroke, ...]
    caption: tuple[str, ...]                             #: its mark, then lines about it
    inside: tuple[tuple[float, float, str], ...] = ()    #: lettering in it: x, y, text


@dataclass(frozen=True)
class DrawnBlock:
    """Small drawings at one scale (paper inches to the foot), set in rows and paged like rows
    of a table."""

    title: str
    rows: tuple[DrawnCell, ...]
    scale: float
    scale_label: str
    notes: tuple[str, ...] = ()
    measure: float | None = None   #: the width it asks for; one row's when ``None``
    tight: float | None = None     #: a narrower one it takes where only that saves a sheet


#: What a schedule column may contain. Both kinds measure and draw through the same pair
#: (:func:`block_extent`, :func:`emit_block`), which is what lets the reflow treat a stack
#: of mixed tables and notes as one sequence of boxes.
ScheduleBlock = ScheduleTable | NoteBlock | DrawnBlock


@dataclass(frozen=True)
class BlockMetrics:
    """Lettering and rhythm for one sheet's blocks, in model-space inches."""

    text_height: float = SCHEDULE_TEXT_HEIGHT_IN
    title_height: float = SCHEDULE_TITLE_HEIGHT_IN
    row_pitch: float = SCHEDULE_ROW_PITCH_IN
    title_pitch: float = SCHEDULE_TITLE_PITCH_IN
    block_gap: float = SCHEDULE_BLOCK_GAP_IN
    mark_height: float = MARK_TEXT_HEIGHT_IN


def metrics_for(points: list[tuple[float, float]]) -> BlockMetrics:
    """Scale the block metrics to the drawing they sit beside (never below 1:1)."""
    if not points:
        return BlockMetrics()
    span = max(max(p[0] for p in points) - min(p[0] for p in points),
               max(p[1] for p in points) - min(p[1] for p in points))
    factor = max(1.0, span / REFERENCE_PLAN_EXTENT_IN)
    return BlockMetrics(
        text_height=SCHEDULE_TEXT_HEIGHT_IN * factor,
        title_height=SCHEDULE_TITLE_HEIGHT_IN * factor,
        row_pitch=SCHEDULE_ROW_PITCH_IN * factor,
        title_pitch=SCHEDULE_TITLE_PITCH_IN * factor,
        block_gap=SCHEDULE_BLOCK_GAP_IN * factor,
        mark_height=MARK_TEXT_HEIGHT_IN * factor,
    )


def metrics_at_scale(scale: float, text_pt: float) -> BlockMetrics:
    """Metrics whose marks print at ``text_pt`` on a sheet framed at ``scale``."""
    unit = model_in_per_pt(scale) * text_pt
    return BlockMetrics(text_height=unit, mark_height=unit)


def emit_schedule_table(b: SceneBuilder, table: ScheduleTable, origin: tuple[float, float],
                        metrics: BlockMetrics, *, layer: str | None = None,
                        rule_to_widest: bool = False) -> float:
    """Draw one schedule table with its top-left at ``origin``; return its bottom y.

    Returning the bottom lets a sheet stack several blocks without any caller re-measuring
    text — the same "the writer never re-measures" contract the rest of the IR follows.
    ``layer`` puts the whole table on one layer; ``rule_to_widest`` rules under the longest row.
    """
    x0, y0 = origin
    if not table.rows:
        return y0
    widths = _column_widths(table)
    header = _pad_row(table.columns, widths)
    ruled = [header, *(_pad_row(row, widths) for row in table.rows)] if rule_to_widest else [header]
    rule_width = max(map(len, ruled)) * metrics.text_height * CHARACTER_WIDTH_RATIO
    text_layer, grid_layer = layer or SCHEDULE_TEXT_LAYER, layer or SCHEDULE_GRID_LAYER

    b.add(Text(anchor=(x0, y0), content=table.title, height=metrics.title_height,
               layer=text_layer))
    row_y = y0 - metrics.title_pitch
    b.add(Text(anchor=(x0, row_y), content=header, height=metrics.text_height,
               layer=text_layer))
    row_y -= metrics.row_pitch / 2.0
    _rule(b, x0, row_y, rule_width, grid_layer)
    for row in table.rows:
        row_y -= metrics.row_pitch
        b.add(Text(anchor=(x0, row_y), content=_pad_row(row, widths),
                   height=metrics.text_height, layer=text_layer))
    bottom_y = row_y - metrics.row_pitch / 2.0
    _rule(b, x0, bottom_y, rule_width, grid_layer)
    return bottom_y


def emit_note_block(b: SceneBuilder, title: str, notes: list[str],
                    origin: tuple[float, float], metrics: BlockMetrics, *,
                    layer: str = SCHEDULE_TEXT_LAYER, wrap: int = NOTE_WRAP_COLUMNS) -> float:
    """Draw a titled, numbered list of general notes; return its bottom y."""
    x0, y0 = origin
    if not notes:
        return y0
    b.add(Text(anchor=(x0, y0), content=title, height=metrics.title_height,
               layer=layer))
    row_y = y0 - metrics.title_pitch
    for line in _note_lines(notes, wrap):
        b.add(Text(anchor=(x0, row_y), content=line, height=metrics.text_height,
                   layer=layer))
        row_y -= metrics.row_pitch
    return row_y


def wrap_leader_text(text: str) -> str:
    """Fold a long callout into a short stack of lines so it does not cross the sheet."""
    return "\n".join(textwrap.wrap(text, LEADER_WRAP_COLUMNS)) or text


def emit_mark(b: SceneBuilder, at: tuple[float, float], mark: str, metrics: BlockMetrics,
              layer: str = SCHEDULE_TEXT_LAYER) -> None:
    """Key one plan element to its schedule row."""
    b.add(Text(anchor=at, content=mark, height=metrics.mark_height, layer=layer,
               align="center"))


def block_origin_right_of(points: list[tuple[float, float]],
                          metrics: BlockMetrics) -> tuple[float, float]:
    """Top-left corner of a schedule column placed clear of the drawing's right edge."""
    if not points:
        return (0.0, 0.0)
    return (max(p[0] for p in points) + metrics.block_gap * 2.0, max(p[1] for p in points))


def emit_block(b: SceneBuilder, block: ScheduleBlock, origin: tuple[float, float],
               metrics: BlockMetrics) -> float:
    """Draw one schedule or note block at ``origin``; return its bottom y."""
    if isinstance(block, ScheduleTable):
        return emit_schedule_table(b, block, origin, metrics)
    return emit_note_block(b, block.title, list(block.notes), origin, metrics)


def block_extent(block: ScheduleBlock, metrics: BlockMetrics) -> tuple[float, float]:
    """(width, height) in model inches of what :func:`emit_block` would draw.

    Mirrors the emitters line for line rather than drawing-and-measuring, because the IR
    carries no text metrics: a ``Text`` node is an anchor and a height, and how wide it
    ends up is the writer's business. ``CHARACTER_WIDTH_RATIO`` is the same monospace
    advance the table rules are already sized with, so a reserved width and a drawn rule
    cannot disagree. ``(0.0, 0.0)`` for an empty block — the emitters draw nothing and
    return the origin unmoved, and the reflow must not spend a column on it.

    Pinned against the emitters by ``test_schedule_columns``: an emitter that changes its
    rhythm without changing this drops blocks on top of each other.
    """
    if isinstance(block, ScheduleTable):
        if not block.rows:
            return (0.0, 0.0)
        widths = _column_widths(block)
        lines = [_pad_row(block.columns, widths)]
        lines.extend(_pad_row(row, widths) for row in block.rows)
        height = metrics.title_pitch + metrics.row_pitch * (len(block.rows) + 1)
        return (_lettering_width(block.title, lines, metrics), height)
    if not block.notes:
        return (0.0, 0.0)
    lines = _note_lines(block.notes)
    return (_lettering_width(block.title, lines, metrics),
            metrics.title_pitch + metrics.row_pitch * len(lines))


def emit_block_columns(b: SceneBuilder, blocks: Sequence[ScheduleBlock],
                       plan_points: list[tuple[float, float]], metrics: BlockMetrics,
                       aspect: float = SHEET_VIEWPORT_ASPECT,
                       collect: list[ScheduleBlock] | None = None) -> None:
    """Reflow a stack of schedule/note blocks into balanced columns beside the plan.

    With ``collect`` nothing is drawn: the blocks are handed over for the sheet to lay out
    in paper space (``schedule_plan_sheet``).

    A single column is the obvious layout and the wrong one: the sheet is fitted to the
    *scene* bounding box, so a stack twice the plan's height is what ``select_scale`` ends
    up fitting, and the building is drawn small to make room for its own tables. S-100 on
    ARCH D printed at 3/32" = 1'-0" — the bottom of the ladder, on the biggest paper —
    with the sheet's lower third empty.

    So the arrangement is chosen against the shape of the sheet: every contiguous split of
    the stack (order preserved, never a table cut in half) is measured, and the one whose
    overall bounding box is closest to ``aspect`` wins. Reading order stays top-to-bottom
    within a column, then left to right — which contiguity is exactly what guarantees.
    """
    if collect is not None:
        collect.extend(blocks)
        return
    measured = [(block, block_extent(block, metrics)) for block in blocks]
    drawable = [block for block, extent in measured if extent[1] > 0.0]
    extents = [extent for _block, extent in measured if extent[1] > 0.0]
    if not drawable:
        return
    origin = block_origin_right_of(plan_points, metrics)
    if not plan_points:  # nothing to sit beside — one column at the origin
        _emit_columns(b, drawable, (tuple(range(len(drawable))),), origin, extents, metrics)
        return
    plan_x0 = min(point[0] for point in plan_points)
    plan_y0 = min(point[1] for point in plan_points)
    splits = list(_column_splits(len(drawable), MAX_SCHEDULE_COLUMNS))
    best = min(splits, key=lambda split: (
        _split_score(split, extents, (plan_x0, plan_y0), origin, metrics, aspect),
        len(split)))
    _emit_columns(b, drawable, best, origin, extents, metrics)


def _emit_columns(b: SceneBuilder, blocks: Sequence[ScheduleBlock],
                  split: tuple[tuple[int, ...], ...], origin: tuple[float, float],
                  extents: Sequence[tuple[float, float]], metrics: BlockMetrics) -> None:
    x, top = origin
    for column in split:
        y = top
        for index in column:
            y = emit_block(b, blocks[index], (x, y), metrics) - metrics.block_gap
        x += max(extents[i][0] for i in column) + metrics.block_gap


def _column_splits(count: int, max_columns: int
                   ) -> Iterator[tuple[tuple[int, ...], ...]]:
    """Every way to cut ``count`` blocks into 1..``max_columns`` contiguous runs."""
    for columns in range(1, min(max_columns, count) + 1):
        for cuts in combinations(range(1, count), columns - 1):
            bounds = (0, *cuts, count)
            yield tuple(tuple(range(bounds[i], bounds[i + 1])) for i in range(columns))


def _split_score(split: tuple[tuple[int, ...], ...], extents: Sequence[tuple[float, float]],
                 plan_min: tuple[float, float], origin: tuple[float, float],
                 metrics: BlockMetrics, aspect: float) -> float:
    """How small this arrangement will print — lower is better.

    ``max(span_u / aspect, span_z)`` is the span that binds ``select_scale``: on a viewport
    of proportion ``aspect`` the scale is set by whichever of the two runs out first, so
    minimising it maximises the printed scale of the whole sheet.
    """
    plan_x0, plan_y0 = plan_min
    x, top = origin
    widths = [max(extents[i][0] for i in column) for column in split]
    heights = [sum(extents[i][1] for i in column)
               + metrics.block_gap * (len(column) - 1) for column in split]
    span_u = x + sum(widths) + metrics.block_gap * (len(split) - 1) - plan_x0
    span_z = top - min(plan_y0, top - max(heights))
    return max(span_u / aspect, span_z)


def _note_lines(notes: Sequence[str], columns: int = NOTE_WRAP_COLUMNS) -> list[str]:
    """The numbered, wrapped lines ``emit_note_block`` draws for ``notes``."""
    lines: list[str] = []
    for index, note in enumerate(notes, start=1):
        lead = f"{index}. "
        for line in textwrap.wrap(note, columns) or [""]:
            lines.append(lead + line)
            lead = " " * len(lead)
    return lines


def _lettering_width(title: str, lines: Sequence[str], metrics: BlockMetrics) -> float:
    """Widest of the title (drawn at title height) and the body lines, in model inches."""
    body = max(len(line) for line in lines) * metrics.text_height
    return max(len(title) * metrics.title_height, body) * CHARACTER_WIDTH_RATIO


#: A scene's row is one string, so a long cell is cut here; the printed table wraps it.
_SCENE_CELL_CHARS = 56


def _scene_cell(text: str) -> str:
    return text if len(text) <= _SCENE_CELL_CHARS else text[:_SCENE_CELL_CHARS - 1] + "…"


def _column_widths(table: ScheduleTable) -> list[int]:
    widths: list[int] = []
    for index, column in enumerate(table.columns):
        widths.append(max([len(column)] + [len(_scene_cell(row[index])) for row in table.rows
                                           if not isinstance(row, str)]))
    return widths


def _pad_row(cells: tuple[str, ...] | str, widths: list[int]) -> str:
    if isinstance(cells, str):
        return cells
    gap = " " * SCHEDULE_COLUMN_GAP_SPACES
    padded = [_scene_cell(cell).ljust(width) for cell, width in zip(cells, widths, strict=True)]
    return gap.join(padded).rstrip()


def _rule(b: SceneBuilder, x0: float, y: float, width: float, layer: str) -> None:
    b.add(Polyline(points=((x0, y), (x0 + width, y)), layer=layer,
                   lineweight=LIGHT))
