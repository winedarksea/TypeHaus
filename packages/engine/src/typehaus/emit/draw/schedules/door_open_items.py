"""What is still open on the door schedule, each a short hold and who closes it.

The resolver words its gaps for whoever maintains the model. ``_HOLDS`` puts each one plainly;
gaps one drawing would answer share a hold, and an unlisted gap prints as written.
"""

from __future__ import annotations

import re

from typehaus.emit.draw.open_items import OpenItem, item_ref
from typehaus.emit.draw.schedules.opening_facts import (
    OUTSIDE,
    CodeFacts,
    join_marks,
    plain,
    side_names,
)

SUPPLIER = "Door supplier, before ordering"
OWNER = "Owner, before ordering"
#: The item of doors named by size and kind only.
PRODUCT = "door.product"
DESIGNER = "Designer, before ordering"


_SECTION = "the installed sill and jamb section is not received."
_UNRESOLVED = "the sill and floor edge are not resolved."
_PAN = "the installed sill pan and flashing section is not received."

#: The resolver's words -> the hold they come under, and who closes it.
_HOLDS: tuple[tuple[str, str, str], ...] = (
    ("section/installation variant is unverified", SUPPLIER, _SECTION),
    ("exact sill bearing and finish stops await section", SUPPLIER, _SECTION),
    ("exact sill bearing, finish stops and exterior approach support", SUPPLIER, _SECTION),
    ("does not establish installed sweep compression", SUPPLIER, _SECTION),
    ("factory jamb depth/hinge datum is undocumented", SUPPLIER, _SECTION),
    ("the prehung assembly on this sill", SUPPLIER, _SECTION),
    (r"its nose runs [\d.]+\" past", SUPPLIER, _SECTION),
    ("sill/leaf/jamb design envelopes are schematic", SUPPLIER, _SECTION),
    ("published leaf termination is missing", SUPPLIER, _SECTION),
    ("published jamb termination is missing", SUPPLIER, _SECTION),
    ("SureSill installed section and pan-to-sill sealant", SUPPLIER, _PAN),
    ("the pan's installed section, compatible apron bond", SUPPLIER, _PAN),
    ("silicone end-transition outlines", SUPPLIER, _PAN),
    ("stock HeadFlash outline", SUPPLIER, _PAN),
    (r"foam-bed tread: the PVC sheet.*with the pan, Trex and .+? is a", SUPPLIER,
     "the sheet, drainage board and sealant of the step outside are not confirmed."),
    ("joint cover: the product", SUPPLIER, "the cover over the joint outside is not selected."),
    ("approach plate span and section are schematic", SUPPLIER,
     "the section and published load of the approach plate outside are not stated."),
    ("approach plate and draining bearing strips need", DESIGNER,
     "the support and anchors of the approach plate outside are not designed."),
    ("interior is open below the raised rough sill", DESIGNER,
     "the closure below the raised rough sill is not shown."),
    ("adjacent walking surface or finish thickness is missing", OWNER,
     "the finished floor on one side is not stated."),
    ("exact exterior sill/track or leaf-mounted bottom-seal section", OWNER,
     "no sill or bottom seal is selected."),
    ("documented guide/track installation is unspecified", OWNER,
     "the floor guide or track is not selected."),
    ("compatible flooring trim or documented transition is unspecified", OWNER,
     "the trim between the two floors is not selected."),
)
_NO_FIRE = "neither a solid core nor a fire rating is stated (R302.5.1)."
_NO_U = "the U-factor is not stated."
_SUPPLIER = re.compile("supplier|section|catalog|confirm|compatib")


def said(model, message: str) -> tuple[str, str]:
    """Who closes ``message``, and the hold."""
    for pattern, who, hold in _HOLDS:
        if re.search(pattern, message):
            return who, hold
    who = SUPPLIER if _SUPPLIER.search(message) else OWNER
    return who, plain(model, message).rstrip(".") + "."


def door_open_items(model, openings, spec_of, marks, facts: CodeFacts, fire_text, lacks_u,
                    ) -> list[OpenItem]:
    """One item to a hold."""
    found: dict[tuple[str, str], list] = {}

    def add(opening, who: str, text: str) -> None:
        found.setdefault((who, text), []).append(marks.get(opening.tag))

    for opening in openings:
        spec, assembly = spec_of[opening.tag], opening.doorway
        if spec is None:
            add(opening, OWNER, "no door type is chosen.")
        if assembly is None:
            add(opening, OWNER, _UNRESOLVED)
        for message in assembly.conflicts if assembly else ():
            add(opening, DESIGNER, "CONFLICT: " + plain(model, message).rstrip(".") + ".")
        for message in assembly.unknown if assembly else ():
            add(opening, *said(model, message))
        if lacks_u(opening) and OUTSIDE in side_names(model, opening, facts.garage):
            add(opening, SUPPLIER, _NO_U)
        if opening.tag in facts.garage and not fire_text(spec):
            add(opening, OWNER, _NO_FIRE)

    items = [OpenItem(f"{join_marks(group)}: {text}", who, key=_key(who, text))
             for (who, text), group in found.items()]
    if bare := [marks.get(o.tag) for o in openings if (spec := spec_of[o.tag]) is not None
                and not getattr(spec, "product_ref", None)]:
        items.append(OpenItem(f"{join_marks(bare)}: no door product is chosen.", OWNER,
                              key=PRODUCT))
    return items


def _key(who: str, text: str) -> str:
    return f"door.{who}: {text}"


#: The item of the exterior doors with no U-factor.
U_FACTOR = _key(SUPPLIER, _NO_U)


def fire_item() -> str:
    """The open item of a garage door with no core or rating stated."""
    return item_ref(_key(OWNER, _NO_FIRE))


def edge_items(model, assembly) -> str:
    """``open item 14``: what the floor edge of one door waits on."""
    if assembly is None:
        return item_ref(_key(OWNER, _UNRESOLVED))
    return item_ref(*(_key(*said(model, message)) for message in assembly.unknown))
