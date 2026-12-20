"""Generic transitions: one binding per junction a library-assembly house has (→ 11b).

Opt-in. A house built from the library's ``HOUSE_WALL_*`` / ``FOUNDATION_WALL_*`` / ``INT_*``
/ roof assemblies adds ``GENERIC_TRANSITIONS`` to its ``Library.transitions`` and every
boundary condition between them is bound. Patterns name assembly *families*, so a variant
that swaps one house wall for another stays covered; an assembly outside them stays
unbound and ``integrity.condition_coverage`` says so.

Binding is first match, so order matters: the mixed exterior/partition row sits ahead of
the rim and shelf rows that would also match it. Condition keys sort their assemblies, so
``HOUSE_*`` and ``FOUNDATION_*`` always come before ``INT_*`` in a pair. No ``notes=``:
a notes file belongs to the house. Faces are named for what carries the control:
``wrb-ext`` is the taped ZIP face or the housewrap, whichever the wall has.
"""

from __future__ import annotations

from typehaus.model.views import Continuity, Transition

#: A framed exterior wall's planes run on through the junction unbroken.
FRAMED_WALL = (
    Continuity(control="air", from_face="wrb-ext", to_face="wrb-ext"),
    Continuity(control="water", from_face="wrb-ext", to_face="wrb-ext"),
    Continuity(control="thermal", from_face="stud-cavity", to_face="stud-cavity"),
)

#: Floor line: the WRB laps over the band; the band's own insulation carries the heat line
#: (closed-cell foam over a foundation, batts at an upper floor).
RIM = (
    Continuity(control="air", from_face="wrb-ext", to_face="wrb-ext"),
    Continuity(control="water", from_face="wrb-ext", to_face="wrb-ext"),
    Continuity(control="thermal", from_face="stud-cavity", to_face="rim-insulation"),
)

#: Foundation to frame: foundation waterproofing -> sill gasket -> WRB lapped over the sill;
#: the foundation's insulation meets the rim's.
ON_FOUNDATION = (
    Continuity(control="air", from_face="waterproofing-ext", to_face="wrb-ext"),
    Continuity(control="water", from_face="waterproofing-ext", to_face="wrb-ext"),
    Continuity(control="thermal", from_face="foundation-insulation", to_face="rim-insulation"),
)

GENERIC_TRANSITIONS = (
    # Openings. Starred: the egress window's buck and the sill pan, taped jambs and head
    # flashing of a framed opening are what a plan checker and the framer open.
    Transition(tag="TR-GEN-FOUNDATION-OPENING", title="Foundation opening",
               condition_pattern="opening_perimeter:*FOUNDATION_WALL_*",
               overlay="foundation-window", star=True),
    Transition(tag="TR-GEN-FRAMED-OPENING", title="Framed opening",
               condition_pattern="opening_perimeter:*HOUSE_WALL_*",
               overlay="window-head-jamb-sill", continuity=FRAMED_WALL, star=True),
    # Sill gasket on the PT sill, waterproofing lapped under the WRB.
    Transition(tag="TR-GEN-FOUNDATION", title="Wall on foundation",
               condition_pattern="wall_foundation:FOUNDATION_WALL_*|HOUSE_WALL_*",
               overlay="basement-framed-wall", continuity=ON_FOUNDATION, star=True),
    # An exterior wall meeting a partition: a dormer cheek bearing on one below or running
    # on into the house as one. The partition sits inside the envelope, which passes it.
    # Ahead of the rim and shelf rows, which would also match.
    Transition(tag="TR-GEN-EXTERIOR-PARTITION", title="Exterior wall at a partition",
               condition_pattern="*HOUSE_WALL_*|INT_*", continuity=FRAMED_WALL),
    Transition(tag="TR-GEN-RIM-BAND", title="Rim band",
               condition_pattern="storey_stack:rim:*HOUSE_WALL_*",
               overlay="rim-band-air-seal", continuity=RIM, star=True),
    Transition(tag="TR-GEN-STACK-SHELF", title="Stack shelf",
               condition_pattern="stack_width_change:*HOUSE_WALL_*",
               overlay="stack-width-shelf", continuity=RIM),
    # Every partition-only junction: its opening, floor-line stack, width change and
    # in-line assembly change. `*:INT_*` needs INT first, so a pair is all partitions.
    Transition(tag="TR-GEN-INTERIOR", title="Interior partition",
               condition_pattern="*:INT_*", suppress=True,
               suppress_reason=("a partition carries no control layer (gypsum and paint); its "
                                "openings and floor-line stacks are framing on the framing "
                                "plans, with nothing applied to detail")),
    Transition(tag="TR-GEN-PARTITION-ROOF", title="Partition to roof",
               condition_pattern="wall_roof:*INT_*", suppress=True,
               suppress_reason=("a partition under the roof has no eave and no control layer "
                                "to hand off; its top is framing on the framing plans")),
    # Vented eave: the wall's WRB runs up under the soffit and the roof's underlayment
    # takes the water over the drip edge; a vented eave hands off no air plane. The same
    # key holds a dormer's apron and cheeks against the roof (step and apron flashing).
    Transition(tag="TR-GEN-EAVE", title="Eave",
               condition_pattern="wall_roof:*HOUSE_WALL_*", overlay="overhang-eave",
               continuity=(Continuity(control="water", from_face="wrb-ext",
                                      to_face="roof-underlayment"),),
               star=True),
    # A cold attic dormer (DORMER_WALL_*) sits outside the envelope: its taped ZIP is a
    # WRB only, so a window and the dormer's own eave hand off water and nothing else.
    # Unstarred: a house without a dormer must not carry an unprintable starred sheet.
    Transition(tag="TR-GEN-DORMER-OPENING", title="Dormer window",
               condition_pattern="opening_perimeter:*DORMER_WALL_*",
               overlay="window-head-jamb-sill",
               continuity=(Continuity(control="water", from_face="wrb-ext",
                                      to_face="wrb-ext"),)),
    Transition(tag="TR-GEN-DORMER-EAVE", title="Dormer eave",
               condition_pattern="wall_roof:*DORMER_WALL_*", overlay="overhang-eave",
               continuity=(Continuity(control="water", from_face="wrb-ext",
                                      to_face="roof-underlayment"),)),
    Transition(tag="TR-GEN-RIDGE", title="Ridge", condition_pattern="roof_ridge:*"),
)
