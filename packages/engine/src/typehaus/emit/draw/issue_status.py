"""What the set may claim about its engineering, read off the permit checklist and its seals.

One reading for the title block's second line and the cover's lists, so they cannot disagree.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.emit.draw.open_item_subjects import subject_of
from typehaus.emit.draw.open_items import OpenItem
from typehaus.findings import GATE_OK, NO_FINDINGS, Authority

if TYPE_CHECKING:
    from typehaus.checks.permit import PermitChecklist, PermitChecklistItem
    from typehaus.jurisdictions import JurisdictionProfile
    from typehaus.resolve.model import ResolvedModel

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
    "Exposed wood roof post (column, cap, base, anchor)": "Treated wood roof posts, caps and bases",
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
    "Other model errors": "Design check: a part that does not fit, or a joint with no detail",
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


def deferral_words(profile: JurisdictionProfile | None) -> str:
    """The rule a later truss submittal waits on, in brackets after a space; "" for none."""
    return f" ({profile.deferral_rule})" if profile is not None and profile.deferral_rule else ""


def truss_design_item(profile: JurisdictionProfile | None) -> OpenItem:
    """The truss drawings nobody has yet, as every sheet and the register say it."""
    return OpenItem(
        "Truss design and layout: the supplier's sealed drawings are not in this set. Sending "
        f"them after the permit needs the building official's approval first"
        f"{deferral_words(profile)}.", "Truss supplier", key=TRUSS_DESIGN)


@dataclass(frozen=True)
class OpenItems:
    """What is unresolved, sorted by who closes it. Names are plain words, in print order."""

    to_seal: tuple[str, ...] = ()       #: waits on the engineer of record
    maker: tuple[str, ...] = ()         #: the component maker's own sealed design
    unresolved: tuple[str, ...] = ()    #: a gating code item with no passing answer
    other: tuple[str, ...] = ()         #: open, and not holding the set
    set_aside: tuple[str, ...] = ()     #: those of any list the house set a finding aside on
    seal_note: str = ""                 #: how the seals behind ``to_seal`` stand
    #: The subject each name belongs to (``open_item_subjects``).
    subjects: Mapping[str, str] = field(default_factory=dict, compare=False, repr=False)


def _plain(item: PermitChecklistItem, model: ResolvedModel | None = None) -> str:
    """The line's name; with a ``model``, of the part that waits on a seal and no more."""
    name = _PLAIN.get(item.label, item.label)
    if model is not None and name in (BRACING, LATERAL):
        name = _under_roofs(name, item, model)
    if item.set_aside and name != SURVEY:   # the survey line already says what is missing
        name += f": {item.set_aside} result{'' if item.set_aside == 1 else 's'} set aside"
    return f"{name} (seal out of date)" if item.stale else name


def _under_roofs(name: str, item: PermitChecklistItem, model: ResolvedModel) -> str:
    """Bracing is engineered only where it carries the wind of a roof acting as one deck: every
    other braced line is the code's own table and waits on nobody."""
    from typehaus.emit.draw.view_titles import roof_name

    kinds = [key.partition("/") for key in item.engineering_items]
    roofs = {roof.tag for roof in model.roofs}
    if not kinds or any(kind != "lateral_system" or tag not in roofs for kind, _s, tag in kinds):
        return name
    under = " and ".join(dict.fromkeys(roof_name(model, tag).lower() for *_k, tag in kinds))
    return (f"Wall bracing: only the walls that brace the {under}" if name == BRACING
            else f"{name}: {under} only")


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
    if any(item.set_aside for item in items):
        said.append("A seal does not cover a result set aside.")
    return " ".join(said)


def _by_maker(item: PermitChecklistItem) -> bool:
    kinds = {key.split("/")[0] for key in item.engineering_items}
    return bool(kinds) and kinds <= _MAKER_KINDS


def open_items(checklist: PermitChecklist, *, surveyed: bool = True,
               model: ResolvedModel | None = None) -> OpenItems:
    """The checklist's open lines, less optional ones no check answered.

    ``surveyed`` False lists the survey even where the house suppresses its check.
    """
    unsealed = checklist.unsealed
    settled = [item for item in checklist.items if item.detail != NO_FINDINGS
               and item.result not in GATE_OK
               and item.authority is not Authority.ENGINEERED]   # those are in ``unsealed``
    other = [_plain(i) for i in settled if not i.blocking]
    if not surveyed and _PLAIN[SURVEY_LABEL] not in other:
        other.insert(0, _PLAIN[SURVEY_LABEL])
    to_seal = [i for i in unsealed if not _by_maker(i)]
    return OpenItems(
        to_seal=tuple(_plain(i, model) for i in to_seal), seal_note=_seal_note(to_seal),
        maker=tuple(_plain(i) for i in unsealed if _by_maker(i)),
        unresolved=tuple(_plain(i) for i in checklist.items
                         if i.blocking and i.result not in GATE_OK),
        other=tuple(other), set_aside=tuple(dict.fromkeys(
            name for i in checklist.items if i.set_aside
            for name in (_plain(i), _plain(i, model)))),
        subjects={_plain(i): subject_of(i.check_ids) for i in checklist.items})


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
