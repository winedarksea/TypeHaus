"""Generic transitions: one binding per junction a library-assembly house has.

Opt-in. A house adds ``GENERIC_TRANSITIONS`` to its ``Library.transitions`` and every
boundary condition between library assemblies is bound, and between its own that state an
``Assembly.role``. Patterns name roles, never tags (``model/patterns.role_key``); an assembly
that states none stays unbound and ``integrity.condition_coverage`` says so. A row a house
has no joint for is silent (``Transition.catalog``); a house's own row for a joint goes
ahead of these.

Binding is first match, so order matters: the mixed exterior/partition row sits ahead of
the rim and shelf rows that would also match it. A role key lists each role once, in
alphabetical order, so ``@partition`` alone is a joint between partitions. No ``notes=``:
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

_GARAGE_SILL = (Continuity(control="water", from_face="concrete-ext", to_face="wrb-ext"),)

_ROWS = (
    # Openings. Starred: the egress window's buck and the sill pan, taped jambs and head
    # flashing of a framed opening are what a plan checker and the framer open.
    Transition(tag="TR-GEN-FOUNDATION-OPENING", title="Foundation opening",
               condition_pattern="opening_perimeter:*@foundation_wall*",
               overlay="foundation-window", star=True),
    Transition(tag="TR-GEN-FRAMED-OPENING", title="Framed opening",
               condition_pattern="opening_perimeter:*@exterior_wall*",
               overlay="window-head-jamb-sill", continuity=FRAMED_WALL, star=True),
    # A veneer wythe's reveal: the lintel and its head flashing. The frame behind it has the
    # framed opening's own sheet.
    Transition(tag="TR-GEN-VENEER-OPENING", title="Veneer opening",
               condition_pattern="opening_perimeter:*@veneer*"),
    # Sill gasket on the PT sill, waterproofing lapped under the WRB.
    Transition(tag="TR-GEN-FOUNDATION", title="Wall on foundation",
               condition_pattern="wall_foundation:@exterior_wall|@foundation_wall",
               overlay="basement-framed-wall", continuity=ON_FOUNDATION, star=True),
    # An exterior wall meeting a partition: a dormer cheek bearing on one below or running
    # on into the house as one. The partition sits inside the envelope, which passes it.
    # Ahead of the rim and shelf rows, which would also match.
    Transition(tag="TR-GEN-EXTERIOR-PARTITION", title="Exterior wall at a partition",
               condition_pattern="*:@exterior_wall|@partition", continuity=FRAMED_WALL),
    Transition(tag="TR-GEN-RIM-BAND", title="Rim band",
               condition_pattern="storey_stack:rim:*@exterior_wall*",
               overlay="rim-band-air-seal", continuity=RIM, star=True),
    Transition(tag="TR-GEN-STACK-SHELF", title="Stack shelf",
               condition_pattern="stack_width_change:*@exterior_wall*",
               overlay="stack-width-shelf", continuity=RIM),
    # A veneer wythe on its foundation ledge, or carried up past a floor line. It stands outside
    # the control layers, so nothing hands off here; its base flashing is a ``Flashing``.
    Transition(tag="TR-GEN-VENEER-FOUNDATION", title="Veneer on foundation",
               condition_pattern="wall_foundation:*@veneer*"),
    Transition(tag="TR-GEN-VENEER-STACK", title="Veneer at a floor line",
               condition_pattern="storey_stack:rim:*@veneer*"),
    Transition(tag="TR-GEN-VENEER-LEDGE", title="Veneer ledge",
               condition_pattern="stack_width_change:*@veneer*"),
    Transition(tag="TR-GEN-VENEER-EAVE", title="Veneer under the eave",
               condition_pattern="wall_roof:*@veneer*"),
    # Every partition-only junction: its opening, floor-line stack, width change and
    # in-line assembly change.
    Transition(tag="TR-GEN-INTERIOR", title="Interior partition",
               condition_pattern="*:@partition", suppress=True,
               suppress_reason=("a partition carries no control layer (gypsum and paint); its "
                                "openings and floor-line stacks are framing on the framing "
                                "plans, with nothing applied to detail")),
    Transition(tag="TR-GEN-PARTITION-ROOF", title="Partition to roof",
               condition_pattern="wall_roof:*@partition*", suppress=True,
               suppress_reason=("a partition under the roof has no eave and no control layer "
                                "to hand off; its top is framing on the framing plans")),
    # Vented eave: the wall's WRB runs up under the soffit and the roof's underlayment
    # takes the water over the drip edge; a vented eave hands off no air plane. The same
    # key holds a dormer's apron and cheeks against the roof (step and apron flashing).
    Transition(tag="TR-GEN-EAVE", title="Eave",
               condition_pattern="wall_roof:*@exterior_wall*", overlay="overhang-eave",
               continuity=(Continuity(control="water", from_face="wrb-ext",
                                      to_face="roof-underlayment"),),
               star=True),
    # A cold attic dormer or garage wall sits outside the envelope: its taped ZIP is a
    # WRB only, so a window and its own eave hand off water and nothing else.
    # Unstarred: a house without a dormer must not carry an unprintable starred sheet.
    Transition(tag="TR-GEN-DORMER-OPENING", title="Unheated wall opening",
               condition_pattern="opening_perimeter:*@unheated_wall*",
               overlay="window-head-jamb-sill",
               continuity=(Continuity(control="water", from_face="wrb-ext",
                                      to_face="wrb-ext"),)),
    Transition(tag="TR-GEN-DORMER-EAVE", title="Unheated wall eave",
               condition_pattern="wall_roof:*@unheated_wall*", overlay="overhang-eave",
               continuity=(Continuity(control="water", from_face="wrb-ext",
                                      to_face="roof-underlayment"),)),
    # An unconditioned attached garage (decision #171) is framed in the dormer's cold stack,
    # so its doors and eaves take the dormer rows; the frame sits on its frost wall on a
    # gasket. The R302.6 gypsum runs up the dwelling wall to the deck: fire, no control layer.
    Transition(tag="TR-GEN-GARAGE-SEPARATION", title="Garage separation at the roof deck",
               condition_pattern="wall_roof:*@lining*", suppress=True,
               suppress_reason=("the R302.6 board is a fire membrane, not a control layer: it "
                                "is cut to the deck and taped, drawn on the garage section")),
    Transition(tag="TR-GEN-GARAGE-SEPARATION-OPENING", title="Garage separation at a door",
               condition_pattern="opening_perimeter:*@lining*", suppress=True,
               suppress_reason=("the R302.6 board stops at the door's frame; the dwelling wall "
                                "behind it draws the opening")),
    # The garage frames on its own storey: its sill reads as a foundation joint, or as a
    # storey stack where the stem's envelope reading puts it there.
    Transition(tag="TR-GEN-GARAGE-FOUNDATION", title="Garage wall on frost wall",
               condition_pattern="wall_foundation:*@frost_wall*", overlay="basement-framed-wall",
               continuity=_GARAGE_SILL),
    Transition(tag="TR-GEN-GARAGE-STEM-STACK", title="Garage wall on frost wall (stack)",
               condition_pattern="storey_stack:rim:*@frost_wall*", overlay="basement-framed-wall",
               continuity=_GARAGE_SILL),
    Transition(tag="TR-GEN-GARAGE-STEM-LEDGE", title="Garage stem ledge under the slab",
               condition_pattern="stack_width_change:*@frost_wall*",
               overlay="basement-framed-wall", continuity=_GARAGE_SILL),
    # An insulated-form wall is its own frame: the pour takes the opening's buck and the roof's
    # plate. Everything else (a stem under framing, a stack, a ledge) is the garage's sill again.
    Transition(tag="TR-GEN-ICF-OPENING", title="Insulated-form wall opening",
               condition_pattern="opening_perimeter:*@icf_wall*", overlay="foundation-window"),
    Transition(tag="TR-GEN-ICF-EAVE", title="Insulated-form wall eave",
               condition_pattern="wall_roof:*@icf_wall*", overlay="overhang-eave"),
    Transition(tag="TR-GEN-ICF-SILL", title="Wall on insulated-form wall",
               condition_pattern="*@icf_wall*", overlay="basement-framed-wall",
               continuity=_GARAGE_SILL),
    # A glazed wall is one sheet in channels, with no control layer to hand off: its channel
    # at a frame, at the roof, and at what it stands on. A wall it runs into is the house's to
    # bind.
    Transition(tag="TR-GEN-GLAZED-OPENING", title="Glazed wall opening",
               condition_pattern="opening_perimeter:*@glazed_wall*"),
    Transition(tag="TR-GEN-GLAZED-EAVE", title="Glazed wall at the roof",
               condition_pattern="wall_roof:*@glazed_wall*"),
    Transition(tag="TR-GEN-GLAZED-FOUNDATION", title="Glazed wall on foundation",
               condition_pattern="wall_foundation:*@glazed_wall*"),
    Transition(tag="TR-GEN-GLAZED-STACK", title="Glazed wall at a floor line",
               condition_pattern="storey_stack:rim:*@glazed_wall*"),
    Transition(tag="TR-GEN-GLAZED-LEDGE", title="Glazed wall ledge",
               condition_pattern="stack_width_change:*@glazed_wall*"),
    Transition(tag="TR-GEN-RIDGE", title="Ridge", condition_pattern="roof_ridge:*"),
)

GENERIC_TRANSITIONS = tuple(row.model_copy(update={"catalog": True}) for row in _ROWS)
