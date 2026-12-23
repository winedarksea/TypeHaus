"""What a braced wall plan leaves open: lines and panels its schedules cannot settle."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_items import OpenItem
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine


def braced_wall_open_items(model: ResolvedModel, storey: str,
                           lines: Sequence[SheetLine]) -> list[OpenItem]:
    from typehaus.resolve.braced_walls import resolved_braced_wall_panels

    items = []
    for s in lines:
        if s.evaluation is None:
            continue
        if not s.evaluation.panels:
            items.append(OpenItem(f"Braced wall line {s.mark}: no braced wall panel is shown on "
                                  "it.", "Designer"))
        if s.evaluation.required_ft is None:
            items.append(OpenItem(f"Braced wall line {s.mark}: the required length is not "
                                  f"determined. {'; '.join(s.evaluation.gaps)}.", "Designer"))
    for tag in model.plan.level_of(storey):
        for panel in resolved_braced_wall_panels(model, tag)[1]:
            items.append(OpenItem(f"Braced wall panel {panel.tag} {panel.reason}.",
                                  "Designer, before wall framing", key=f"panel:{panel.tag}"))
    return items
