"""What is still open on the door schedule, as requests a supplier can answer.

The resolver words its gaps for whoever maintains the model. ``_ASKS`` puts each one plainly,
and everything one party can answer with one drawing is one row; an unlisted gap prints as
written, so none is lost.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from typehaus.emit.draw.schedules.opening_facts import (
    OUTSIDE,
    CodeFacts,
    join_marks,
    plain,
    side_names,
)

SUPPLIER = "Door supplier, before the order"
OWNER = "Owner, before the door order"
DESIGNER = "Designer, before the door order"


@dataclass(frozen=True)
class _Topic:
    """One drawing or answer: ``lead`` opens the row, its asks follow."""

    lead: str
    who: str


_SECTION = _Topic("send a section drawing of the door as it will be installed, at the sill and "
                  "the jamb. It must show ", SUPPLIER)
_PAN = _Topic("send the sill pan and flashing details as they will be installed. State ", SUPPLIER)

#: The resolver's words -> the drawing that answers them, and the plain request; ``{1}`` is
#: the pattern's own group.
_ASKS: tuple[tuple[str, _Topic | str, str], ...] = (
    ("section/installation variant is unverified", _SECTION,
     "which sill and bottom seal come with the door"),
    ("exact sill bearing and finish stops await section", _SECTION,
     "where the sill bears and where the finish floors stop"),
    ("exact sill bearing, finish stops and exterior approach support", _SECTION,
     "where the sill bears, where the finish floors stop and what carries the step outside"),
    ("does not establish installed sweep compression", _SECTION,
     "how far the bottom sweep compresses and where the hinges sit in the jamb"),
    ("factory jamb depth/hinge datum is undocumented", _SECTION,
     "the depth of the factory jamb and where the hinges sit in it"),
    ("the prehung assembly on this sill", _SECTION,
     "the door prehung on this sill with its wide sill extender"),
    (r"its nose runs ([\d.]+\") past", _SECTION,
     "what carries the {1} of sill extender that runs past the wall framing"),
    ("sill/leaf/jamb design envelopes are schematic", _SECTION,
     "the factory profiles of the sill, leaf and jamb, with their seals"),
    ("published leaf termination is missing", _SECTION, "how far above the sill the leaf stops"),
    ("published jamb termination is missing", _SECTION, "where the jamb stops at the sill"),
    ("SureSill installed section and pan-to-sill sealant", _PAN,
     "the section of the SureSill pan and the sealant between the pan and the sill"),
    ("the pan's installed section, compatible apron bond", _PAN,
     "the section of the pan, what bonds the apron to it and the sealant between the pan and "
     "the sill"),
    ("silicone end-transition outlines", _PAN,
     "how the silicone end pieces fit and what bonds them"),
    ("stock HeadFlash outline", _PAN, "how the head flashing fits and what bonds it"),
    (r"foam-bed tread: the PVC sheet.*with the pan, Trex and (.+?) is a", SUPPLIER,
     "the step outside. Name the PVC sheet, the drainage board and the sealant. Confirm that "
     "each is compatible with the sill pan, the Trex board and {1}."),
    ("joint cover: the product", SUPPLIER,
     "the cover over the joint outside. Name the product, its slip rating and how its seat is "
     "fastened. Water must drain through to the slot below."),
    ("approach plate span and section are schematic", SUPPLIER,
     "the approach plate outside. State its section, its span and its published load."),
    ("approach plate and draining bearing strips need", DESIGNER,
     "design the support and anchors of the approach plate and its bearing strips. The exterior "
     "insulation and the plywood buck cannot carry them."),
    ("interior is open below the raised rough sill", DESIGNER,
     "the inside is open below the raised rough sill. Show how it is closed."),
    ("adjacent walking surface or finish thickness is missing", OWNER,
     "the finished floor on one side is not stated."),
    ("exact exterior sill/track or leaf-mounted bottom-seal section", OWNER,
     "no sill or bottom seal is selected."),
    ("documented guide/track installation is unspecified", OWNER,
     "the floor guide or track is not selected."),
    ("compatible flooring trim or documented transition is unspecified", OWNER,
     "the trim between the two floors is not selected."),
)
_SUPPLIER = re.compile("supplier|section|catalog|confirm|compatib")


def said(model, message: str) -> tuple[_Topic | str, str]:
    """Who or what answers ``message``, and the request."""
    for pattern, topic, ask in _ASKS:
        if match := re.search(pattern, message):
            return topic, ask.replace("{1}", match.group(1)) if match.groups() else ask
    who = SUPPLIER if _SUPPLIER.search(message) else OWNER
    return who, plain(model, message).rstrip(".") + "."


def door_open_items(model, openings, spec_of, marks, facts: CodeFacts, fire_text, lacks_u,
                    ) -> list[tuple[str, str]]:
    """``(item, who closes it)``, one row to a drawing or an answer."""
    found: dict[tuple[_Topic | str, str], list] = {}

    def add(opening, who: _Topic | str, text: str) -> None:
        found.setdefault((who, text), []).append(marks.get(opening.tag))

    for opening in openings:
        spec, assembly = spec_of[opening.tag], opening.doorway
        if spec is None:
            add(opening, OWNER, "no door type is chosen.")
        if assembly is None:
            add(opening, OWNER, "the sill and floor edge are not resolved.")
        for message in assembly.conflicts if assembly else ():
            add(opening, DESIGNER, "CONFLICT: " + plain(model, message).rstrip(".") + ".")
        for message in assembly.unknown if assembly else ():
            add(opening, *said(model, message))
        if lacks_u(opening) and OUTSIDE in side_names(model, opening, facts.garage):
            add(opening, SUPPLIER, "the U-factor is not stated.")
        if opening.tag in facts.garage and not fire_text(spec):
            add(opening, OWNER, "neither a solid core nor a fire rating is stated (R302.5.1).")

    rows: list[tuple[str, str]] = []
    for topic in (_SECTION, _PAN):
        asks = {text: set(group) for (who, text), group in found.items() if who is topic}
        if asks:
            every = set().union(*asks.values())
            parts = [text if group == every else f"{text} ({join_marks(group)})"
                     for text, group in asks.items()]
            rows.append((f"{join_marks(every)}: {topic.lead}{'; '.join(parts)}.", topic.who))
    return rows + [(f"{join_marks(group)}: {text}", who)
                   for (who, text), group in found.items() if isinstance(who, str)]
