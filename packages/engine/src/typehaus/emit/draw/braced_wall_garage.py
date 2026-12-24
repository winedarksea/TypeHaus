"""Method CS-G on a braced wall plan: what the method asks beside a garage door, and the one
reading the building official has to accept."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_items import OpenItem, cited
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine

GARAGE = "CS-G"
_HEADER = "bracing.garage_header"


def _makers_headers(model: ResolvedModel, lines: Sequence[SheetLine]) -> int:
    """Doors on the CS-G walls whose header is read from its maker's table, not the code's."""
    tags = {tag for s in lines for _mark, g in s.panels if g.panel.method == GARAGE
            for tag in s.line.wall_tags}
    return sum(1 for op in model.openings if op.is_door and op.host_wall in tags
               and getattr(model.plan.by_tag(op.tag), "published_span", None) is not None)


def garage_notes(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[str]:
    if not any(g.panel.method == GARAGE for s in lines for _mark, g in s.panels):
        return []
    header = (f"the header is from its maker's table{cited(_HEADER)}"
              if _makers_headers(model, lines) else "the header is per IRC Table R602.7(1)")
    return [f"{GARAGE} is continuous wood structural panel sheathing beside a garage door, on one "
            "wall of the garage that carries roof load only (IRC Table R602.10.4). Sheathe the "
            "whole wall, above the doors too, put gypsum board inside each panel, and block every "
            f"horizontal sheathing joint in a panel (IRC R602.10.4.4). Over each door, {header}."]


def garage_items(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[OpenItem]:
    doors = _makers_headers(model, lines)
    if not doors:
        return []
    return [OpenItem(
        f"Garage door header{'s' if doors > 1 else ''}: method {GARAGE} asks for a header from "
        "IRC Table R602.7(1), and no row there fits a wall this thick at this span and snow. The "
        f"header{'s' if doors > 1 else ''} shown "
        f"{'are' if doors > 1 else 'is'} from the maker's table. Ask that this be accepted. If "
        "not, brace the wall by method CS-PF, with one header the length of the wall.",
        "Designer and building official", key=_HEADER)]
