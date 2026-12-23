"""The permit checklist's open lines as items of the register: what to do, where, and who.

Lines nobody has said more about go one row to a part of the work, so a design at its start
reads as a few rows and not as the whole checklist.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import TYPE_CHECKING

from typehaus.emit.draw.issue_status import (
    BUILDING,
    HEADERS,
    SHEATHING,
    SURVEY,
    TRUSS_DESIGN,
    open_items,
    truss_design_item,
)
from typehaus.emit.draw.open_items import OpenItem

if TYPE_CHECKING:
    from typehaus.checks.jurisdiction import JurisdictionProfile
    from typehaus.checks.registry import CheckReport
    from typehaus.findings import Finding
    from typehaus.resolve.model import ResolvedModel

COVER, ENGINEERING = "general.cover", "schedule.engineering"

#: The lines another trade closes, by the cover's name for each: who, and when. The rest are
#: the designer's, before permit.
_CLOSED_BY = {
    SURVEY: "Land surveyor",
    "Truss uplift reactions and hold-down connections": "Truss supplier and engineer",
    "Grounding electrode: inspector to accept its contact with earth":
        "Electrician and inspector, before the pour",
    "Heat pump lines: confirm lengths and ports on the units delivered":
        "Mechanical contractor, before rough-in",
    "Concrete mix: supplier's aggregate and chloride records":
        "Ready-mix supplier, before the pour",
    "Handrail: bracket spacing from the maker": "Rail supplier, before ordering",
    "Slab fill deeper than 24 in: building official's approval":
        "Building official, before the pour",
}
_SIZES = ("Headers and beams with no published span table row on file: {}. State what each one "
          "carries, and the table row or the engineer's size that covers it.")
_NO_ANSWER = ("{trade} code items with no passing answer yet: {{}}. Show how each one meets the "
              "code, or that this house has none.")
_TO_CONFIRM = "{trade} items to confirm: {{}}."


def size_item(names: Sequence[str]) -> OpenItem:
    """Members whose size no table on file covers: one row for the house, however many sheets
    name some."""
    return OpenItem(_SIZES.format(", ".join(names)), "Beam supplier or engineer", row=HEADERS,
                    names=tuple(names), whole=_SIZES)


def checklist_items(model: ResolvedModel, report: CheckReport,
                    profile: JurisdictionProfile) -> Iterator[tuple[str, OpenItem]]:
    """The cover's three lists. An item's key is the name the cover prints."""
    from typehaus.checks import evaluate_permit_checklist

    surveyed = getattr(model.plan.project.site, "parcel_basis", None) == "survey"
    lists = open_items(evaluate_permit_checklist(report, profile), surveyed=surveyed)
    for name in lists.to_seal:
        item = OpenItem(f"{name}. Needs an engineer's review and seal.", "Engineer of record",
                        key=name, row=f"{name}, to seal")   # never one with a drawing's gaps
        yield COVER, item
        yield ENGINEERING, item
    for name in lists.maker:
        yield COVER, truss_design_item() if name == TRUSS_DESIGN else OpenItem(
            f"{name}. Needs the maker's design and seal.", "Truss supplier", key=name)
    for name in (*lists.unresolved, *lists.other):
        yield COVER, (_said_in_full(model, report, name)
                      or _line(name, lists.trades.get(name, BUILDING), name in lists.unresolved))


def _line(name: str, trade: str, blocking: bool) -> OpenItem:
    who = _CLOSED_BY.get(name, "Designer")
    rest = "No passing answer to this code item yet." if blocking else (
        "" if ":" in name else "To be confirmed.")
    text = f"{name}. {rest}".rstrip()
    if name in _CLOSED_BY or ":" in name or name == HEADERS:
        return OpenItem(text, who, key=name, broad=True, row=name)
    whole = (_NO_ANSWER if blocking else _TO_CONFIRM).format(trade=trade)
    return OpenItem(text, who, key=name, broad=True, row=whole, names=(_lower(name),),
                    whole=whole)


def _lower(name: str) -> str:
    return name[0].lower() + name[1:] if name[1:2].islower() else name


def _said_in_full(model: ResolvedModel, report: CheckReport, name: str) -> OpenItem | None:
    """The two lines whose findings say which walls and openings they are about."""
    from typehaus.findings import GATE_OK

    def raised(*ids: str) -> list[Finding]:
        return [f for f in report.findings if f.check_id in ids and f.result not in GATE_OK]

    if name == HEADERS:
        names = _headers(model, raised("structural.header_span"))
        return OpenItem(size_item(names).text, "Designer", key=name, row=name, names=names,
                        whole=_SIZES) if names else None
    if name == SHEATHING:
        walls = _walls(model, raised("structural.sheathing_edge_support"))
        return OpenItem("Wall sheathing: no framing is shown behind some vertical panel joints. "
                        "Put blocking behind each one, or show what backs it. Joints to check: "
                        f"{'; '.join(walls)}.", "Framer, before framing", key=name) \
            if walls else None
    return None


def _headers(model: ResolvedModel, findings: Sequence[Finding]) -> tuple[str, ...]:
    """``the header over D5a (hall)``: each by the opening it is over."""
    from typehaus.emit.draw.framing_schedule import opening_words

    openings = {o.tag for o in model.openings}
    said = []
    for tag in (tag for f in findings for tag in f.element_tags if tag in openings):
        mark, _space, room = opening_words(model, [tag]).partition(" ")
        said.append("the header over " + ("the opening" if mark == "Opening," else mark)
                    + (f" ({room.lower()})" if room else ""))
    return tuple(dict.fromkeys(said))


def _walls(model: ResolvedModel, findings: Sequence[Finding]) -> tuple[str, ...]:
    """``south wall, main floor, at the floor framing``, a wall's pieces once."""
    from typehaus.emit.draw.elevation import FACE_NAMES
    from typehaus.emit.draw.view_titles import storey_name
    from typehaus.resolve.compass import facade_name, wall_outward_normal

    by_tag = {wall.tag: wall for wall in model.walls}
    cladding = {tag for layout in model.sheet_layouts if layout.function == "cladding"
                and any(not b.backed for b in layout.vertical_breaks) for tag in layout.wall_tags}
    said = []
    for tag in (tag for f in findings for tag in f.element_tags if tag in by_tag):
        wall = by_tag[tag]
        side = FACE_NAMES[facade_name(wall_outward_normal(wall, model), model.plan.project.site)]
        said.append(f"{side} wall, {storey_name(wall.storey).lower()}, at the "
                    + ("foot of the siding" if tag in cladding else "floor framing"))
    return tuple(dict.fromkeys(said))
