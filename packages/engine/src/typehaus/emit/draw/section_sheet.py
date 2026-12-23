"""A building section with its tables beside it (A-301, A-301.n)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import replace
from functools import partial
from typing import Any

from typehaus.emit.draw.dimension_rows import dimension_reserve
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.print_report import built_scene
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.schedule_block import ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedule_plan_sheet import lay_out
from typehaus.emit.draw.section_keys import ASSEMBLIES, key_order
from typehaus.emit.draw.sheet_frame import current_paper, frame_for_scene, view_scale
from typehaus.resolve.model import ResolvedModel


class SectionSheet:
    """The ``SceneFn`` of a section: the largest scale it fits, its tables in the paper left.

    A section's sheets number ``A-301.1`` on, so its tables have no companion to run on to:
    one too long for the sheet steps the drawing down instead.
    """

    def __init__(self, build: Callable[..., Scene], **kwargs: Any) -> None:
        self.func, self.keywords = build, kwargs

    def _at(self, model: ResolvedModel, scale: float) -> tuple[Scene, list]:
        blocks: list = []   # a scale tried and dropped takes its issues with it
        return built_scene(self.func, model, collect=blocks, dimension_scale=scale,
                           **self.keywords), blocks

    def __call__(self, model: ResolvedModel) -> Scene:
        held = view_scale()
        if held is not None:   # one view of a shared sheet, whose tables are the sheet's
            scene, _blocks = self._at(model, held[0])
            return scene.model_copy(update={
                "frame": frame_for_scene(scene, current_paper(),
                                         reserve=dimension_reserve(scene, held[0]))})
        build = partial(self._at, model)
        first: Scene | None = None
        for top in range(len(ARCH_SCALES)):
            scene, pages = lay_out(build, current_paper(), scales=ARCH_SCALES[top:])
            first = first or scene
            if len(pages) <= 1:
                return scene
        assert first is not None
        return first

    @staticmethod
    def sheet_blocks(model: ResolvedModel,
                     members: Sequence[tuple[str, SectionSheet, float]]) -> list[ScheduleBlock]:
        """One table a kind for the sheet; rows that differ stand under their view."""
        tables: dict[str, tuple[ScheduleTable, dict[str, tuple]]] = {}
        rest: dict[ScheduleBlock, None] = {}
        for bubble, member, scale in members:
            for block in member._at(model, scale)[1]:
                if isinstance(block, ScheduleTable):
                    tables.setdefault(block.title, (block, {}))[1][bubble] = block.rows
                else:
                    rest[block] = None
        out: list[ScheduleBlock] = []
        for first, rows in tables.values():
            if first.title == ASSEMBLIES:   # marked once for the set
                merged = {row: None for own in rows.values() for row in own}
                out.append(replace(first, rows=tuple(
                    sorted(merged, key=lambda row: key_order(row[0])))))
            elif len(set(rows.values())) > 1:
                merged = tuple(row for bubble, own in rows.items()
                               for row in (f"View {bubble}", *own))
                out.append(replace(first, rows=merged))
            else:
                out.append(first)
        return [*out, *rest]
