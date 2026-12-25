"""The anchor bolts a portal frame needs in the pour under it: due before the concrete, so the
foundation sheet asks for them as well as the braced wall plan."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, NamedTuple

from typehaus.checks.structural import portal_frames
from typehaus.checks.structural.portal_frames import ASKS, FIGURE, FootedPanel
from typehaus.emit.draw.braced_wall_portals import portals
from typehaus.emit.draw.foundation_marks import foundation_marks, mark_list
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem, open_cell
from typehaus.emit.draw.view_index import view_index
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:
    from typehaus.emit.draw.braced_wall_marks import SheetLine


class Footed(NamedTuple):
    """A portal panel on concrete or masonry, by the sheet's names."""

    line: SheetLine
    panel: str
    marks: tuple[str, ...]        #: the foundation marks under its wall
    footed: FootedPanel


def footed_panels(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[Footed]:
    found = portals(model, lines)
    if not found:
        return []
    facts = memo(model, "portal plate facts", lambda: portal_frames.plate_facts(model))
    marks, out = foundation_marks(model).concrete, []
    for line in dict.fromkeys(portal.line.mark for portal in found):
        mine = [portal for portal in found if portal.line.mark == line]
        names = {panel.tags: (portal.line, name) for portal in mine
                 for name, panel in zip(portal.panels, portal.frame.panels, strict=True)}
        for row in portal_frames.footed_panels(model, [p.frame for p in mine], facts):
            sheet_line, name = names[row.panel.tags]
            under = tuple(dict.fromkeys(marks[tag] for tag in row.under))
            out.append(Footed(sheet_line, name, under, row))
    return out


def _key(line: SheetLine) -> str:
    return f"portal_bolts.{line.line.storey}.{line.mark}"


def bolt_cell(footed: Sequence[Footed], names: Sequence[str]) -> str:
    """What the drawings set in each of these panels' plates, and the item that asks for more."""
    said, short = [], None
    for item in footed:
        if item.panel in names:
            drawn = ", ".join(f"{n} {part}" for part, n in sorted(item.footed.drawn.items()))
            said.append(f"{item.panel}: {drawn or 'none'}")
            short = short if item.footed.bolted else _key(item.line)
    if not said:
        return "Not on concrete"
    return "; ".join(said) + (f". {open_cell(short)}" if short else "")


def bolt_items(model: ResolvedModel, lines: Sequence[SheetLine]) -> list[OpenItem]:
    found: dict[str, list[Footed]] = {}
    for item in footed_panels(model, lines):
        if not item.footed.bolted:
            found.setdefault(_key(item.line), []).append(item)
    out, index = [], view_index(model)
    level = {s.tag: primary.tag for primary, here in model.plan.levels() for s in here}
    for key, rows in found.items():
        line = rows[0].line
        where = index.cite(f"bracing.{level[line.line.storey]}")
        out.append(OpenItem(
            f"Portal frame panels {', '.join(r.panel for r in rows)}"
            f"{f' ({where})' if where else ''}, on {mark_list(m for r in rows for m in r.marks)}: "
            f"{FIGURE} asks for {ASKS} in each. The drawings do not show them. Add them, or "
            "settle another design.", "Designer, before the pour", key=key))
    return out


def house_bolt_items(model: ResolvedModel) -> list[OpenItem]:
    """Every level's, for the foundation sheet."""
    from typehaus.emit.draw.braced_wall_marks import sheet_lines

    return [item for primary, _here in model.plan.levels()
            for item in bolt_items(model, sheet_lines(model, primary.tag))]
