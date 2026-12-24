"""The portal frames of a braced wall plan: what the set states of each, and what it does not."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, NamedTuple

from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.quantities import M_PER_IN
from typehaus.resolve.braced_walls import line_openings
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine

PORTAL = "CS-PF"
FIGURE = "IRC Figure R602.10.6.4"
_BESIDE_M = 6.0 * M_PER_IN    #: a panel this near an opening frames it
_REACH_M = 4.0 * M_PER_IN     #: a header this near a panel's far edge runs over it


class Portal(NamedTuple):
    line: SheetLine
    opening: str
    panels: tuple[str, ...]
    wall: object
    header: object
    over: bool                #: the header runs over every panel beside the opening


def portals(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[Portal]:
    walls = {wall.tag: wall for wall in model.walls}
    out = []
    for s in lines:
        beside = [(name, g.panel) for name, g in s.panels if g.panel.method == PORTAL]
        for opening in line_openings(model, s.line) if beside else ():
            mine = [(name, p) for name, p in beside if min(
                abs(p.u1_m - opening.u0_m), abs(p.u0_m - opening.u1_m)) <= _BESIDE_M]
            mid = (opening.u0_m + opening.u1_m) / 2.0
            for wall, member in ((walls[tag], m) for tag in s.line.wall_tags if tag in walls
                                 for m in walls[tag].members if m.category == "header"):
                lo, hi = sorted((s.line.station_m(member.p0), s.line.station_m(member.p1)))
                if mine and lo <= mid <= hi:
                    over = all(lo <= p.u0_m + _REACH_M if p.u1_m <= mid
                               else hi >= p.u1_m - _REACH_M for _name, p in mine)
                    out.append(Portal(s, opening.tag, tuple(name for name, _p in mine), wall,
                                      member, over))
    return out


def portal_key(mark: str) -> str:
    return f"portal.{mark}"


def portal_table(model: ResolvedModel, lines: Sequence[SheetLine]) -> ScheduleTable | None:
    from typehaus.emit.draw.braced_wall_portal_bolts import ASKS, bolt_cell, footed_panels
    from typehaus.emit.draw.framing_levels import jamb_studs
    from typehaus.emit.draw.framing_schedule import header_size, jamb_words, opening_words
    from typehaus.emit.draw.structural_common import feet_inches

    footed = footed_panels(model, lines)
    rows = [(opening_words(model, [p.opening]), " and ".join(p.panels), header_size(p.header),
             feet_inches(p.header.length_m),
             "Over the panels" if p.over else "At the jack studs",
             jamb_words(jamb_studs(p.wall, p.header)), bolt_cell(footed, p.panels),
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
        + ("" if all(p.over for p in rows) else
           " The figure runs the header over the panels; the framing drawn stops it at the jack "
           "studs. Settle which."),
        "Designer, before framing", key=portal_key(mark)) for mark, rows in found.items()]
