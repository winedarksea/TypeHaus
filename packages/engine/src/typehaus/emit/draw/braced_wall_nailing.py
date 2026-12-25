"""What each braced panel's sheathing is and how it is nailed, off
``checks/structural/_r602_sheathing_nailing``; one no source settles is an open item."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import TYPE_CHECKING

from typehaus.checks.structural._r602_sheathing_nailing import (
    REPORT,
    TABLE,
    PanelNailing,
    panel_nailing,
)
from typehaus.checks.structural.portal_frames import PORTAL
from typehaus.emit.draw.braced_wall_portals import portal_key
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.emit.draw.section_keys import _words
from typehaus.emit.draw.typography import inches_fraction
from typehaus.hardware.catalog import hardware_by_model
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine

_REPORT_EDGES = ' Keep it 3/8" or more from the panel edge, and back every edge with framing.'


def _rows(model: ResolvedModel,
          lines: Sequence[SheetLine]) -> dict[tuple[str, PanelNailing], list[tuple[str, str]]]:
    """(method, nailing) -> the (line, panel) marks built that way."""
    walls = {wall.tag: wall for wall in model.walls}
    found: dict[tuple[str, PanelNailing], list[tuple[str, str]]] = {}
    for s in lines:
        for mark, grade in s.panels:
            for tag in grade.panel.wall_tags:
                method = grade.panel.method
                nailing = panel_nailing(model, walls[tag], method) if tag in walls else None
                if nailing is not None:
                    at = found.setdefault((method, nailing), [])
                    if (s.mark, mark) not in at:
                        at.append((s.mark, mark))
    return found


def _marks(lines: Sequence[SheetLine], at: Sequence[tuple[str, str]]) -> str:
    """Whole lines by their marks, else the panels."""
    whole, single = [], []
    for s in lines:
        mine = [panel for line, panel in at if line == s.mark]
        if mine and len(mine) == len(s.panels):
            whole.append(s.mark)
        else:
            single += mine
    said = [f"Line{'s' if len(whole) > 1 else ''} {', '.join(whole)}"] if whole else []
    return "; ".join(said + ([f"Panel{'s' if len(single) > 1 else ''} {', '.join(single)}"]
                             if single else []))


def _sheet(model: ResolvedModel, n: PanelNailing) -> str:
    name = _words(model, n.material_ref)
    rated = f", span rated {n.span_rating} or better" if n.span_rating else ""
    if n.foam_in > 0.0:
        return (f"{inches_fraction(n.thickness_in + n.foam_in)} foam-backed panel: "
                f"{inches_fraction(n.thickness_in)} {name} on {inches_fraction(n.foam_in)} foam")
    return f"{inches_fraction(n.thickness_in)} {name}{rated}"


def _nail(n: PanelNailing, plan) -> str:
    """An authored nail as the catalog sizes it; a table's in the table's own words."""
    if n.nail:
        return n.nail
    item = hardware_by_model(n.part, plan)
    name = item.name if item is not None else n.part
    size = re.search(r"([\d.]+) ?in x ([\d.]+) ?in", name)
    penny = re.search(r"\b\d+d common\b", name)
    if size and penny:
        return f'{penny[0]}, {inches_fraction(float(size[2]))} x {size[1]}"'
    return name


def _wood(n: PanelNailing) -> str:
    return n.other_framing.replace(" framing lumber", "")


def _gap_key(method: str, n: PanelNailing) -> str:
    return f"nailing.{method}.{n.material_ref}.{n.thickness_in:.3f}.{n.foam_in:.3f}.{n.gap}"


def nailing_table(model: ResolvedModel, lines: Sequence[SheetLine]) -> ScheduleTable | None:
    rows, notes = [], []
    found = _rows(model, lines)
    for (method, n), at in found.items():
        head = (_marks(lines, at), method, _sheet(model, n))
        if method == PORTAL:
            rows += [(_marks(lines, here), *head[1:], open_cell(portal_key(line)), "", "",
                      "")
                     for line in dict.fromkeys(line for line, _panel in at)
                     if (here := [pair for pair in at if pair[0] == line])]
        elif n.gap:
            rows.append((*head, open_cell(_gap_key(method, n)), "", "", ""))
        else:
            rows.append((*head, _nail(n, model.plan), f'{n.edge_in:g}"', f'{n.field_in:g}"',
                         n.source.replace("IRC 2018", "IRC")))
    if not rows:
        return None
    nailed = [n for (method, n), _at in found.items() if not n.gap and method != PORTAL]
    bites = dict.fromkeys((n.source, n.penetration_in) for n in nailed if n.penetration_in)
    notes += [f"{source.replace('IRC 2018', 'IRC')}: drive each nail {inches_fraction(bite)} or "
              "more into the framing." + (_REPORT_EDGES if source == REPORT else "")
              for source, bite in bites]
    if any(TABLE.split()[-1] in n.source for n in nailed):
        notes.append("Methods WSP, CS-WSP and CS-G nail exterior sheathing to IRC Table R602.3(3) "
                     "(IRC Table R602.10.4)." if any(m == "CS-G" for m, _n in found) else
                     "Methods WSP and CS-WSP nail exterior sheathing to IRC Table R602.3(3) "
                     "(IRC Table R602.10.4).")
    if any(method in ("CS-WSP", "CS-G") for method, _n in found):
        notes.append("Nail the sheathing above and below openings the same way.")
    notes += [f"{REPORT}, is for Douglas fir-larch framing; this framing is {wood}, so "
              f"each panel counts {factor:.2f} of its length. That is the designer's reading of "
              "the report's Table 2, note 3. The maker has not confirmed it."
              for wood, factor in sorted({(_wood(n), n.framing_factor) for n in nailed
                                          if n.other_framing})]
    return ScheduleTable("PANEL SHEATHING AND NAILING", (
        "PANELS", "METHOD", "SHEATHING", "NAIL", "EDGES O.C.", "FIELD O.C.", "SOURCE"),
        tuple(rows), tuple(notes))


def nailing_items(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[OpenItem]:
    items = []
    for (method, n), _at in _rows(model, lines).items():
        if method == PORTAL:
            continue  # its nailing is the portal frame item's
        if n.gap:
            items.append(OpenItem(
                f"Braced panels of {_sheet(model, n)} (method {method}): give the nail and its "
                f"edge and field spacing; {n.gap}.", "Designer, before framing",
                key=_gap_key(method, n)))
    return items
