"""The portal frames of a braced wall plan: what the set states of each, and what it does not."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, NamedTuple

from typehaus.checks.structural.portal_frames import ASKS, FIGURE, PortalFrame, portal_frames
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine


class Portal(NamedTuple):
    """A checked portal frame, by the names the sheet gives its line and panels."""

    line: SheetLine
    panels: tuple[str, ...]
    frame: PortalFrame


def portals(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[Portal]:
    out = []
    for s in lines:
        names = {grade.panel.tags: name for name, grade in s.panels}
        out += [Portal(s, tuple(names[p.tags] for p in frame.panels), frame) for frame in
                portal_frames(model, s.line, [grade.panel for _name, grade in s.panels])]
    return out


def portal_key(mark: str) -> str:
    return f"portal.{mark}"


def portal_table(model: ResolvedModel, lines: Sequence[SheetLine]) -> ScheduleTable | None:
    from typehaus.emit.draw.braced_wall_portal_bolts import bolt_cell, footed_panels
    from typehaus.emit.draw.framing_levels import jamb_studs
    from typehaus.emit.draw.framing_schedule import header_size, jamb_words, opening_words
    from typehaus.emit.draw.structural_common import feet_inches

    footed = footed_panels(model, lines)
    rows = [(opening_words(model, [p.frame.opening]), " and ".join(p.panels),
             header_size(p.frame.header), feet_inches(p.frame.header.length_m),
             "Over the panels" if p.frame.over else "At the jack studs",
             jamb_words(jamb_studs(p.frame.wall, p.frame.header)), bolt_cell(footed, p.panels),
             open_cell(portal_key(p.line.mark)))
            for p in portals(model, lines)]
    return ScheduleTable("PORTAL FRAMES, " + FIGURE.upper(), (
        "OPENING", "PANELS", "HEADER", "LENGTH", "HEADER ENDS", "EACH END",
        "ANCHORS DRAWN IN THE CONCRETE", "STRAPS AND NAILING"), tuple(rows),
        notes=(f"Each panel on concrete or masonry needs {ASKS}, set as IRC R403.1.6.",)
        if footed else ()) if rows else None


def portal_items(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[OpenItem]:
    found: dict[str, list[Portal]] = {}
    for portal in portals(model, lines):
        found.setdefault(portal.line.mark, []).append(portal)
    return [OpenItem(
        f"Portal frames on line {mark}: give the header strap (IRC Table R602.10.6.4) and the "
        f"nailing of the sheathing and top plate to the header ({FIGURE})."
        + ("" if all(p.frame.over for p in rows) else
           " The figure runs the header over the panels; the framing drawn stops it at the jack "
           "studs. Settle which."),
        "Designer, before framing", key=portal_key(mark)) for mark, rows in found.items()]
