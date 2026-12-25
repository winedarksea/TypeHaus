"""The ``Stair`` element."""

from __future__ import annotations

from pydantic import model_validator

from typehaus.model.base import Element
from typehaus.model.refs import PublishedSpan
from typehaus.model.registry import register_element
from typehaus.model.stair_spiral import SpiralSpec
from typehaus.model.stair_winders import WinderFramingSpec, WinderTurnSpec
from typehaus.quantities import Length, Point2D, inch


@register_element
class Stair(Element):
    """Rise derived from the two finished floors it joins; geometry is selected by ``layout``."""

    # The hole the flight comes up through, in the storey above. ``None`` for a run that
    # does not pass through a floor at all — a step-down within one storey, of which the
    # garage service stair is the reference case: five risers from the garage slab to the
    # house entry landing, no deck overhead, nothing to open. That case had to be authored
    # as a stack of ``Slab``s for want of this field, and a stack of slabs is invisible to
    # every stair check in the engine (``structural.stair_riser_uniformity`` and
    # ``code.R311_7_8_handrail`` both iterate ``model.stairs``), so a 5-riser flight with
    # no handrail drew no finding at all. A flight with no opening states its own
    # elevations below.
    floor_opening: str | None = None
    from_storey: str
    to_storey: str
    # Explicit absolute elevations, for a flight whose ends are not the two storeys' finished
    # floors. Authored together or not at all: ``base_elevation`` is the walking
    # surface the flight springs from and ``top_elevation`` the one it arrives at, both in
    # the project frame, exactly as a storey elevation is. Unset — the ordinary case — each
    # end is the finished floor there: deck, subfloor and covering (``resolve/stairs/ends``).
    base_elevation: Length | None = None
    top_elevation: Length | None = None
    # The pour the foot stands on, in place of ``base_elevation``: the base is derived from
    # its top where the first riser lands (a falling slab, ``resolve/stairs/foot.py``).
    foot_on: str | None = None
    # What the flight is built of. ``Stair`` carried no material at all: the generators
    # build ``FramedMember``s with hard-coded "2x12"/"2x8" profiles and passed no
    # ``material=``, so every stair in every house rendered — in the viewer, the sections
    # and the glTF alike — as the generic lumber the category palette paints. A pressure-
    # treated exterior flight beside a painted interior one was the same colour as it.
    # A catalog material ref (``kdat``, ``spf``); ``None`` keeps the category palette.
    material: str | None = None
    # An exterior composite wear surface and its PT carriage are different orders.
    # None preserves the framing material on the treads and the existing lumber bill.
    tread_material: str | None = None
    # Membrane over stepped bearing faces of straight stringer flights; bought by run.
    top_protection: str | None = None
    # A closed riser: the board's stock thickness, face on the riser line. ``None`` is an
    # open riser, graded by ``code.R311_7_5_1_open_risers``.
    riser_thickness: Length | None = None
    riser_material: str | None = None
    # A gypsum underside (``resolve/stair_undersides.py``); ``None`` leaves the framing exposed.
    underside_material: str | None = None
    underside_thickness: Length = inch(5 / 8)
    underside_unpainted: bool = False  # taped, no coat (``Room.unpainted``'s spelling)
    # The nosing at the arrival floor's edge (R311.7.5.3 counts it): a lip over the head
    # riser, tread-deep, projecting the flight's nosing. ``None`` falls back to
    # ``tread_material`` (an uncovered tread's), then the house ``MillworkStandard``'s tread
    # stock for a flight it scopes, else no stairhead nosing.
    head_nosing_material: str | None = None
    # Maximum support spacing, evenly divided across the width (per flight on a U; the
    # straight flight on a winder), including both edge stringers. None retains two edge
    # stringers. The outer stringers sit INSIDE ``width`` (inset half a ply), which stays
    # the clear tread width.
    stringer_spacing: Length | None = None
    # The raked carriage's section and stock: ``"2x12"`` is sawn and graded against DCA 6's
    # 6'-0" / 5" throat; anything else (``"1.75x11.875 LSL"``) is graded against
    # ``published_stringer_span`` (``checks/structural/stair_stringers.py``).
    stringer_profile: str = "2x12"
    stringer_material: str | None = None
    published_stringer_span: PublishedSpan | None = None
    # A straight flight's ends against concrete (``resolve/stairs/straight_ends.py``): the board
    # on the wall its stringers hang from, and the flat board behind the first riser.
    head_ledger: str | None = None
    foot_cleat: str | None = None
    # How the flight is carried: ``stringer`` (raked, notched stringers running the whole run)
    # or ``box`` (one framed box per tread, stacked). Straight flights only.
    #
    # ** A CUT STRINGER HAS TWO PRESCRIPTIVE LIMITS AND A BROAD SHALLOW FLIGHT BREAKS BOTH. **
    # DCA 6 Fig. 28 / IRC R507.13.1 cap the horizontal span at 6'-0" and the remaining
    # throat at 5". The throat is ``11.25 - R*T/hypot(R,T)``, and the intuition runs
    # backwards: a FLATTER pitch removes MORE material, because the notch depth is driven by
    # the long going. A terrace tier — a 6.8" rise on an 18"-24" going — lands near 4.7"-4.9"
    # and no 2x is wide enough to fix it (5" at 6.8:18 would want an 11.54" throat, so an
    # 11.25" 2x12 is 0.29" short and the next size is off every prescriptive table).
    #
    # A box tier sidesteps both: nothing is notched, so there is no throat, and each box
    # spans between its own footings rather than running the flight. It is how broad shallow
    # tiers are actually built — "essentially a mini deck, long and thin, just with joists in
    # between" — and DCA 6's hook is that an intermediate landing "must be designed and
    # constructed as a non-ledger deck using the details in this document", so the rims and
    # joists size off DCA 6's DECK tables and not off any stair table.
    #
    # Boxes resolve as ``landing_framing``, not ``stringer``: a tier IS a landing, and no
    # member of a box flight is a stringer. Checks that grade a carriage must not find one.
    #
    # ``cast`` is the third mode and it frames NOTHING. A poured concrete terrace has no
    # carriage to generate: each tier is a pour, authored as its own ``Slab`` with its own
    # outline, thickness, mix and elevation, because that is what a pour is and the model
    # already says it well. What stays on the ``Stair`` is the flight's CODE geometry — the
    # rise, the going, the width, the headroom, the guard it serves — which is exactly the
    # part a stack of slabs cannot state. So a cast flight is one element for the rule and n
    # elements for the concrete, and the members tuple is empty on purpose rather than by
    # omission. Grep the house for the tier tags before assuming a cast flight is unbuilt.
    carriage: str = "stringer"
    # The stock BOUGHT for this flight's walking surfaces — treads, winder panels and
    # landing decks alike. It is what says "1" of ply under 1/2" of carpet-over-cushion"
    # instead of the ordinary 1 1/2" tread board, and it is a takeoff fact. A separate
    # ``finish_material`` lowers its substrate and support by the covering's depth so the
    # completed walking faces stay on the design riser schedule. Every
    # layout honours it. ``None`` retains the 1 1/2" board.
    tread_thickness: Length | None = None
    # A covering over the tread, landing and riser substrates. Its installed depth comes
    # from Material.finish_thickness_in; the resolver keeps the finished step elevations.
    finish_material: str | None = None
    width: Length
    run_direction: str = "x"
    run_reversed: bool = False
    # ``straight`` | ``u_split_landing`` | ``u_level_landing`` | ``right_angle_winder`` |
    # ``spiral``.
    # The explicit vocabulary prevents a non-zero winder count from silently meaning a
    # particular turn shape.
    layout: str = "straight"
    # Relative to ascent. Required for a right-angle winder and a spiral. Optional for
    # either U landing layout, where it names the hand of the 180° turn: ``"right"`` (the
    # default) puts the springing flight in the lane nearest the ``start`` corner and the
    # arriving flight beyond the well partition, ``"left"`` mirrors the pair across the
    # well so the stair springs from the far lane and arrives in the near one.
    turn_direction: str | None = None
    winder_count: int = 0
    winder_turn: WinderTurnSpec | None = None
    winder_framing: WinderFramingSpec = WinderFramingSpec()
    # The kit geometry a ``spiral`` resolves from (``model/stair_spiral.py``).
    spiral: SpiralSpec | None = None
    start: Point2D | None = None
    # Walls the flight is permitted to bear on, beyond the ones the resolver picks by
    # geometry + structural role. This grants permission, never restricts it: a tag here
    # promotes an otherwise non-bearing wall to a valid host, and a tag that names no wall
    # on ``from_storey`` is an ``integrity.stair_bearing`` error.
    bearing_refs: tuple[str, ...] = ()
    # Depth of the turn landing (in the run direction) for either U layout.
    # ``None`` keeps the historical behaviour of reserving one stair width for the
    # 180° turn; authoring a value sets the platform depth and the flight run to suit.
    # IRC R311.7.6 requires 36" in the direction of travel; shorter values are floored
    # to 36" by the resolver. Cross-run width still matches the stair lane.
    landing_depth: Length | None = None
    # Optional newel stock; None omits the post for a self-supporting winder box stack.
    # The clear inner boundary belongs to winder_turn, independently of post size.
    newel_profile: str | None = "4x4"
    # A tread is deliberately wider than its step-to-step going: the default 1" nose overhangs
    # the riser below, leaving a 10" code-minimum going on an 11" physical board.
    # ``None`` is retained for source compatibility with older authored plans and resolves to
    # the defaults below.
    tread_depth: Length | None = None
    nosing_depth: Length | None = None

    @model_validator(mode="after")
    def validate_straight_ends(self) -> Stair:
        if (self.head_ledger or self.foot_cleat) and (
                self.carriage != "stringer" or self.layout != "straight"):
            raise ValueError("head_ledger and foot_cleat require a straight stringer stair")
        return self

    @model_validator(mode="after")
    def validate_stringer_top_protection(self) -> Stair:
        if self.top_protection and (self.carriage != "stringer" or self.layout != "straight"):
            raise ValueError("top_protection requires a straight stringer stair")
        return self
