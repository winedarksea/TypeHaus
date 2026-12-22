"""A building section with its tables beside it (A-301, A-301.n)."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import Any

from typehaus.emit.draw.dimension_rows import dimension_reserve
from typehaus.emit.draw.paper import ARCH_SCALES
from typehaus.emit.draw.scene import Scene
from typehaus.emit.draw.schedule_plan_sheet import lay_out
from typehaus.emit.draw.section_keys import block_lines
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
        blocks: list = []
        return self.func(model, collect=blocks, dimension_scale=scale, **self.keywords), blocks

    def __call__(self, model: ResolvedModel) -> Scene:
        held = view_scale()
        if held is not None:   # one view of a shared sheet: its tables are the sheet's notes
            scene, blocks = self._at(model, held[0])
            return scene.model_copy(update={
                "notes": scene.notes + block_lines(blocks),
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
