"""What the set may claim about its engineering, read off the permit checklist and its seals.

One reading for the title block's second line and the cover's lists, so they cannot disagree.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_items import OpenItem
from typehaus.findings import GATE_OK, NO_FINDINGS, Authority

if TYPE_CHECKING:
    from typehaus.checks.permit import PermitChecklist, PermitChecklistItem

#: The cover: where the open items this module names are listed.
COVER = "G-001"

#: Engineering kinds a component maker designs and seals.
_MAKER_KINDS = frozenset({"rafter"})

SURVEY_LABEL = "Certified parcel survey"

#: Checklist labels in the words a homeowner or inspector uses. A label not here prints as is.
_PLAIN = {
    "Retaining walls outside the prescriptive path": "Retaining walls",
    "Deck and porch posts and their footings": "Deck and porch posts, with their footings",
    "Deck beams outside the beam span table": "Deck beams outside the code span table",
    "Wall bracing — braced wall lines, panels and end conditions":
        "Wall bracing: braced lines, panels and their ends",
    "Freestanding deck lateral resistance": "Sway resistance of the freestanding deck",
    "Roof diaphragm and shear panel load path": "Wind path through the roof deck to the walls",
    "Column reactions on a foundation wall top": "Columns bearing on foundation walls",
    "Fixed column base rotation (stiffness and sway)": "Fixed column bases, stiffness and sway",
    "Deck lateral tie to a concrete wall": "Deck ties to the concrete wall",
    "Cast column head joint (connector, shear, torsion)": "Connections at concrete column heads",
    "KDAT roof post (column, cap, base, anchor)": "Treated wood roof posts, caps and bases",
    "Isolation joint between separately founded pours":
        "Isolation joint between separate foundations",
    "Strip footing width and thickness": "Footings under point loads",
    "Roof framing outside the rafter span table": "Truss design and layout drawings",
    "Uplift connection capacity": "Truss uplift reactions and hold-down connections",
    SURVEY_LABEL: "Certified survey of the lot",
    "Electrode earth contact and rod resistance":
        "Grounding electrode: inspector to accept its contact with earth",
    "Refrigerant linesets": "Heat pump lines: confirm lengths and ports on the units delivered",
    "Concrete materials for the exposure class":
        "Concrete mix: supplier's aggregate and chloride records",
    "Headers up to 8' (IRC R602.7 tables) and wall roles":
        "Headers and beams: a published span table row for each size",
    "Wall sheathing joints on framing": "Wall sheathing: backing at some panel joints",
    "Stair handrails": "Handrail: bracket spacing from the maker",
    "Resolved-model and transition integrity":
        "Drawing check: a part that does not fit, or a joint with no detail",
    "Fill under floor slabs": "Slab fill deeper than 24 in: building official's approval",
}


#: Those a drawing also lists, or ``open_item_checks`` says in full, under the cover's own names.
SURVEY = _PLAIN[SURVEY_LABEL]
HEADERS = _PLAIN["Headers up to 8' (IRC R602.7 tables) and wall roles"]
SHEATHING = _PLAIN["Wall sheathing joints on framing"]
#: The roof-deck-and-shear-wall calculation, by one name on every sheet.
LATERAL = _PLAIN["Roof diaphragm and shear panel load path"]
BRACING = _PLAIN["Wall bracing — braced wall lines, panels and end conditions"]
TRUSS_DESIGN = _PLAIN["Roof framing outside the rafter span table"]


def truss_design_item() -> OpenItem:
    """The truss drawings nobody has yet, as every sheet and the register say it."""
    from typehaus.checks.code.mn_residential.profile import DEFAULT_PROFILE_NAME, get_profile

    rule = get_profile(DEFAULT_PROFILE_NAME).deferral_rule
    return OpenItem(
        "Truss design and layout: the supplier's sealed drawings are not in this set. Sending "
        "them after the permit needs the building official's approval first"
        + (f" ({rule})." if rule else "."), "Truss supplier", key=TRUSS_DESIGN)


BUILDING = "Building"
TRADES = {"Electrical": ("electrical.", ".NEC_", ".E3"),
          "Plumbing, heating and venting": ("mep.", ".MN_4714", ".M1", ".N1103", ".P2")}


@dataclass(frozen=True)
class OpenItems:
    """What is unresolved, sorted by who closes it. Names are plain words, in print order."""

    to_seal: tuple[str, ...] = ()       #: waits on the engineer of record
    maker: tuple[str, ...] = ()         #: the component maker's own sealed design
    unresolved: tuple[str, ...] = ()    #: a gating code item with no passing answer
    other: tuple[str, ...] = ()         #: open, and not holding the set
    seal_note: str = ""                 #: how the seals behind ``to_seal`` stand
    #: The part of the work each name belongs to, one of ``TRADES``.
    trades: Mapping[str, str] = field(default_factory=dict, compare=False, repr=False)


def _plain(item: PermitChecklistItem) -> str:
    name = _PLAIN.get(item.label, item.label)
    return f"{name} (seal out of date)" if item.stale else name


def _seal_note(items: list[PermitChecklistItem]) -> str:
    """Says no seal exists only where none does."""
    from typehaus.engineering.fingerprint import Freshness

    states = {state for item in items for state in (item.seal_states or {item.seal})}
    if states <= {Freshness.UNSEALED, None}:
        return "No licensed engineer has sealed them." if items else ""
    said = []
    if Freshness.STALE in states:
        said.append("A seal marked out of date was given before the design changed and does "
                    "not cover this set.")
    if states & {Freshness.UNPINNED, Freshness.UNPINNABLE}:
        said.append("A seal on file is not tied to this version of the design and is not "
                    "counted.")
    if Freshness.UNSEALED in states:
        said.append("Some items have no engineer's seal.")
    return " ".join(said)


def _trade(item: PermitChecklistItem) -> str:
    """The first of ``TRADES`` whose rules the line's first check reads."""
    first = item.check_ids[0] if item.check_ids else ""
    return next((trade for trade, marks in TRADES.items() if any(m in first for m in marks)),
                BUILDING)


def _by_maker(item: PermitChecklistItem) -> bool:
    kinds = {key.split("/")[0] for key in item.engineering_items}
    return bool(kinds) and kinds <= _MAKER_KINDS


def open_items(checklist: PermitChecklist, *, surveyed: bool = True) -> OpenItems:
    """The checklist's open lines, less optional ones no check answered.

    ``surveyed`` False lists the survey even where the house suppresses its check.
    """
    unsealed = checklist.unsealed
    settled = [item for item in checklist.items if item.detail != NO_FINDINGS
               and item.result not in GATE_OK and item.authority is not Authority.ENGINEERED]
    other = [_plain(i) for i in settled if not i.blocking]
    if not surveyed and _PLAIN[SURVEY_LABEL] not in other:
        other.insert(0, _PLAIN[SURVEY_LABEL])
    to_seal = [i for i in unsealed if not _by_maker(i)]
    return OpenItems(
        to_seal=tuple(_plain(i) for i in to_seal), seal_note=_seal_note(to_seal),
        maker=tuple(_plain(i) for i in unsealed if _by_maker(i)),
        unresolved=tuple(_plain(i) for i in checklist.items
                         if i.blocking and i.result not in GATE_OK),
        other=tuple(other), trades={_plain(i): _trade(i) for i in checklist.items})


def engineering_line(checklist: PermitChecklist, *, sealed_print: bool = False) -> str:
    """The title block's line under the issue purpose.

    ``sealed_print`` is ``haus print --sealed`` past its own gate. Only then may a sheet say
    it is sealed: a plain print leaves the certification lines blank.
    """
    def count(n: int, noun: str) -> str:
        return f"{n} {noun}{'' if n == 1 else 'S'}"

    if not checklist.ok:
        n = len(open_items(checklist).unresolved)
        return f"CODE REVIEW NOT COMPLETE - {count(n, 'CODE ITEM')} UNRESOLVED, SEE {COVER}"
    if not checklist.engineered:
        return "NO ENGINEERED ITEMS IN THIS SET"
    if not checklist.sealed:
        n = len(checklist.unsealed)
        state = "ENGINEERING SEAL OUT OF DATE" if checklist.stale_seals else (
            "ENGINEERING NOT SEALED")
        return f"{state} - {count(n, 'ITEM')} TO SEAL, SEE {COVER}"
    if not sealed_print:
        return f"ENGINEER'S SEALS ON FILE, NOT ON THIS PRINT - SEE {COVER}"
    return f"ENGINEERING SEALED - SEE {COVER}"
