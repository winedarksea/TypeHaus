"""S-103 — the braced wall plan, per floor.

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

from dataclasses import replace
from typing import TYPE_CHECKING

from typehaus.checks.structural.bracing_eval import evaluate_storey, seismic_gap
from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE
from typehaus.emit.draw.braced_wall_linework import LevelDrawing
from typehaus.emit.draw.braced_wall_marks import (
    drawn_lines,
    grid_lines,
    hold_downs,
    sheet_lines,
)
from typehaus.emit.draw.braced_wall_schedule import bracing_blocks
from typehaus.emit.draw.scene import Polyline, Scene, SceneBuilder
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    ScheduleBlock,
    emit_block_columns,
    metrics_for,
)
from typehaus.resolve.braced_walls import resolved_braced_wall_panels
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.jurisdictions import JurisdictionProfile


def has_braced_wall_content(model: ResolvedModel, storey: str) -> bool:
    """Does any storey on ``storey``'s level carry a line?"""
    return any(drawn_lines(model, tag) for tag in model.plan.level_of(storey))


def build_braced_wall_plan(model: ResolvedModel, storey: str,
                           metrics: BlockMetrics | None = None,
                           dimension_scale: float = PLAN_RESERVATION_SCALE,
                           collect: list[ScheduleBlock] | None = None,
                           profile: JurisdictionProfile | None = None) -> Scene:
    """The level's braced lines, panels and hold-downs, with their schedules; with ``collect``
    the plan alone, the blocks handed over. ``profile`` holds the lines to its seismic category.

    ``model`` is the real one, never a level's relabelled copy."""
    lines = sheet_lines(model, storey)
    if profile is not None:
        lines = [s if s.evaluation is None else replace(
            s, evaluation=s.evaluation.at_category(profile.seismic_design_category))
            for s in lines]
    holds = hold_downs(model, storey, lines)
    b = SceneBuilder(name=f"braced-wall-{storey}", units="in")
    grid = grid_lines(model, storey, lines)
    drawing = LevelDrawing(b, model, lines, dimension_scale, grid, holds)
    drawing.walls()
    drawing.panels()
    drawing.dimensions()
    drawing.hold_downs(holds)
    drawing.rooms()
    drawing.bubbles()
    points = [p for n in b.build().nodes if isinstance(n, Polyline) for p in n.points]
    emit_block_columns(b, bracing_blocks(model, storey, lines, holds, drawing.words(), bool(grid)),
                       points,
                       metrics or metrics_for(points), collect=collect)
    return b.build()


build_braced_wall_plan.together = True  # type: ignore[attr-defined]


def braced_wall_summary(model, storey: str, seismic_design_category: str | None,
                        ) -> tuple[int, int, float, float, str | None]:
    """``(graded lines, panels, required ft, provided ft, seismic gap)`` for one storey of the
    REAL model.

    The sheet's own arithmetic, exported for ``schedule/handoff.py`` so the framer's list
    and S-103 quote one number. Lines that owe no length (a gable end, a foundation) are not
    counted; a line whose requirement cannot be determined contributes 0 to both totals.
    Where there is a seismic gap, that is every line but one short for wind.
    """
    evaluations = [e.at_category(seismic_design_category) for e in evaluate_storey(model, storey)]
    panels, _unplaced = resolved_braced_wall_panels(model, storey)
    known = [e for e in evaluations if e.required_ft is not None]
    return (len(evaluations), len(panels), sum((e.required_ft for e in known), 0.0),
            sum((e.provided_ft for e in known), 0.0), seismic_gap(seismic_design_category))
