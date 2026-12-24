"""What a braced wall plan leaves open: lines and panels its schedules cannot settle."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.braced_wall_garage import garage_items
from typehaus.emit.draw.braced_wall_nailing import nailing_items
from typehaus.emit.draw.braced_wall_portal_bolts import bolt_items
from typehaus.emit.draw.braced_wall_portals import portal_items
from typehaus.emit.draw.braced_wall_strap_studs import strap_stud_items
from typehaus.emit.draw.issue_status import BRACING
from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.view_titles import storey_name
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine

_NO_PANEL = "Braced wall lines with no braced wall panel shown: {}. Add the panels each needs."


def braced_wall_open_items(model: ResolvedModel, storey: str,
                           lines: Sequence[SheetLine]) -> list[OpenItem]:
    from typehaus.emit.draw.braced_wall_marks import hold_downs
    from typehaus.resolve.braced_walls import resolved_braced_wall_panels

    graded = [s for s in lines if s.evaluation is not None]
    floor, items = storey_name(storey).lower(), []
    if bare := [s.mark for s in graded if not s.evaluation.panels]:
        names = (f"{', '.join(bare)} on the {floor}",)
        items.append(OpenItem(_NO_PANEL.format(*names), "Designer", row=BRACING, names=names,
                              whole=_NO_PANEL))
    unsized: dict[str, list[str]] = {}
    for s in graded:
        if s.evaluation.required_ft is None:
            unsized.setdefault("; ".join(s.evaluation.gaps), []).append(s.mark)
    for gaps, marks in unsized.items():
        items.append(OpenItem(f"Braced wall line{'s' if len(marks) > 1 else ''} "
                              f"{', '.join(marks)} on the {floor}: the required length is not "
                              f"determined. {gaps}.", "Designer"))
    for tag in model.plan.level_of(storey):
        for panel in resolved_braced_wall_panels(model, tag)[1]:
            items.append(OpenItem(f"Braced wall panel {panel.tag} {panel.reason}.",
                                  "Designer, before framing", key=f"panel:{panel.tag}"))
    return (items + nailing_items(model, graded) + bolt_items(model, graded)
            + portal_items(model, graded) + garage_items(model, graded)
            + strap_stud_items(model, hold_downs(model, storey, list(lines))))
