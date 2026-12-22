"""S-103 — the braced wall plan, per floor (→ 30 §Structural).

A braced wall plan states where the braced wall lines are, where the panels on each line are,
how long each is, and which IRC R602.10.4 method it is built to; an inspector walks it line by
line. Panels are drawn as solid bars outside the wall and keyed to the schedules beside the plan
(``braced_wall_schedule``); marks are house-wide (``braced_wall_marks``).

Lines and panels are read from ``resolve/braced_walls.py`` and graded by
``checks/structural/bracing_eval.py``, the same reading the findings are written from. They are
read on the REAL model, one storey at a time: ``datum.model_at_level`` merges storeys, and a
merged storey has the wrong stack and eave.

``structural_role`` is not the input: a house may author none. A line is a chain carrying a
light-frame wall on the building's exterior envelope.
"""

from __future__ import annotations

from typehaus.checks.structural.bracing_eval import evaluate_storey
from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw.braced_wall_linework import PartDrawing
from typehaus.emit.draw.braced_wall_marks import (
    HoldDown,
    SheetLine,
    hold_downs,
    level_parts,
    sheet_lines,
)
from typehaus.emit.draw.braced_wall_schedule import bracing_blocks
from typehaus.emit.draw.foundation_views import (
    WHOLE,
    Part,
    emit_match_line,
    emit_view_title,
    merged_scenes,
)
from typehaus.emit.draw.scene import ArchDimension, Polyline, Scene, SceneBuilder
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    ScheduleBlock,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.structural_dimensions import drawn_box
from typehaus.emit.draw.typography import DIM_STRING_PT, ROOM_NAME_PT, model_in_per_pt
from typehaus.resolve.braced_walls import braced_wall_lines, resolved_braced_wall_panels
from typehaus.resolve.model import ResolvedModel

_VIEW_GAP_IN = 0.50  #: paper, between the parts of a broken plan


def has_braced_wall_content(model: ResolvedModel, storey: str) -> bool:
    """Does any storey on ``storey``'s level carry a line?"""
    return any(braced_wall_lines(model, tag) for tag in model.plan.level_of(storey))


def build_braced_wall_plan(model: ResolvedModel, storey: str,
                           metrics: BlockMetrics | None = None,
                           dimension_scale: float = PLAN_RESERVATION_SCALE,
                           collect: list[ScheduleBlock] | None = None,
                           split: bool = False) -> Scene:
    """The level's braced lines, panels and hold-downs, with their schedules; with ``collect``
    the plan alone, the blocks handed over. ``split`` stands two buildings side by side.

    ``model`` is the real one, never a level's relabelled copy."""
    lines = sheet_lines(model, storey)
    holds = hold_downs(model, storey, lines)
    parts = (level_parts(model, storey) if split else None) or (WHOLE,)
    placed, at_x, top = [], 0.0, 0.0
    for index, part in enumerate(parts):
        other = parts[1 - index].name if len(parts) > 1 else ""
        scene, box = _part_scene(model, lines, holds, part, other, dimension_scale)
        by = (0.0, 0.0) if not placed else (at_x - box[0], top - box[3])
        if not placed:
            top = box[3]
        placed.append((scene, by))
        at_x = box[2] + by[0] + _VIEW_GAP_IN * 12.0 / dimension_scale
    b = merged_scenes(f"braced-wall-{storey}", placed)
    points = [p for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    emit_block_columns(b, bracing_blocks(model, storey, lines, holds), points,
                       metrics or metrics_for(points), collect=collect)
    return b.build()


def splits(model: ResolvedModel, storey: str) -> bool:
    return level_parts(model, storey) is not None


build_braced_wall_plan.splits = splits  # type: ignore[attr-defined]
build_braced_wall_plan.split_from = 0.375  # type: ignore[attr-defined]
build_braced_wall_plan.together = True  # type: ignore[attr-defined]


def _part_scene(model: ResolvedModel, lines: list[SheetLine], holds: list[HoldDown], part: Part,
                other: str, scale: float) -> tuple[Scene, tuple[float, float, float, float]]:
    per_pt = model_in_per_pt(scale)
    b = SceneBuilder(name="part", units="in")
    drawing = PartDrawing(b, model, lines, part, scale)
    drawing.walls()
    drawing.panels()
    drawing.dimensions()
    drawing.hold_downs(holds)
    drawing.rooms()
    drawing.bubbles()
    box = _box(b.build(), scale)
    if other:
        emit_match_line(b, part, box[0], box[2], f"MATCH LINE: SEE {other}", DIM_STRING_PT,
                        9.0 * per_pt)
        box = _box(b.build(), scale)
        emit_view_title(b, (box[0], box[1] - 20.0 * per_pt), f"BRACED WALL PLAN, {part.name}",
                        190.0 * per_pt, ROOM_NAME_PT, per_pt)
    return b.build(), _box(b.build(), scale)


def _box(scene: Scene, scale: float) -> tuple[float, float, float, float]:
    """What a part covers, its dimension strings included, model inches."""
    box = drawn_box(scene.nodes, scale) or (0.0, 0.0, 0.0, 0.0)
    text = 16.0 * model_in_per_pt(scale)
    boxes = [box]
    for node in scene.nodes:
        if isinstance(node, ArchDimension):
            (x0, y0), (x1, y1) = node.p0, node.p1
            if abs(x1 - x0) >= abs(y1 - y0):
                y = y0 + node.offset
                boxes.append((min(x0, x1), y, max(x0, x1), y + text))
            else:
                x = x0 + node.offset
                boxes.append((x - text, min(y0, y1), x, max(y0, y1)))
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def braced_wall_summary(model, storey: str) -> tuple[int, int, float, float]:
    """``(graded lines, panels, required ft, provided ft)`` for one storey of the REAL model.

    The sheet's own arithmetic, exported for ``schedule/handoff.py`` so the framer's list
    and S-103 quote one number. Lines that owe no length (a gable end, a foundation) are not
    counted; a line whose requirement cannot be determined contributes 0 to both totals.
    """
    evaluations = evaluate_storey(model, storey)
    panels, _unplaced = resolved_braced_wall_panels(model, storey)
    known = [e for e in evaluations if e.required_ft is not None]
    return (len(evaluations), len(panels), sum((e.required_ft for e in known), 0.0),
            sum((e.provided_ft for e in known), 0.0))
