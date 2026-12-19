"""Spatial & annotation elements: Room, Stair, Roof, GridAxis, Annotation, Fixture,
Furniture (→ 10, → 11)."""

from __future__ import annotations

from typing import Literal

from pydantic import field_validator, model_validator

from typehaus.model.assembly import Layer
from typehaus.model.base import Element
from typehaus.model.enums import (
    HUMIDITY_CLASS_DESIGN_RH,
    AlarmKind,
    HumidityClass,
    Occupancy,
    RoofForm,
)
from typehaus.model.floors import FinishZone
from typehaus.model.placeables import Location, Mount, require_placed_or_hosted
from typehaus.model.refs import (
    DiaphragmSpec,
    FollowRoof,
    PublishedCapacity,
    PublishedReaction,
    PublishedSpan,
)
from typehaus.model.registry import register_constructor, register_element
from typehaus.model.stair_winders import WinderFramingSpec, WinderTurnSpec
from typehaus.model.trim import EaveTrim
from typehaus.model.truss_order import SpecifiedReaction
from typehaus.model.tub_enclosure import TubEnclosureSpec
from typehaus.quantities import Length, Pitch, Point2D, inch


class WallLiningException(Element):
    """A per-wall override of a Room's wall lining (the sauna asymmetric case, #34)."""

    tag: str = "lining-exc"
    wall_ref: str
    lining: tuple[Layer, ...]


@register_element
class Room(Element):
    """Derived from the wall graph, then claimed by a seed point (→ 11 §Room)."""

    seed: Point2D
    occupancy: Occupancy
    conditioned: bool = True
    ceiling: Length | FollowRoof | None = None
    floor_finish: str | None = None
    finish_zones: tuple[FinishZone, ...] = ()
    wall_lining: tuple[Layer, ...] = ()  # overrides assembly default_lining on all faces
    wall_lining_exceptions: tuple[WallLiningException, ...] = ()
    # Overrides the derived ceiling — the deck's ``ceiling_below``, or the roof's
    # ``default_lining`` for a room with no deck above — on this room's ceiling plane.
    # Room side first, same convention as ``wall_lining``. Empty = no override, fall
    # through to the derived default.
    ceiling_lining: tuple[Layer, ...] = ()
    # The room owns its paint (``resolve/room_paint.py``). ``paint`` names the coating
    # material its faces take: it swaps an authored coat and is the coat added to bare
    # gypsum (None = the library's latex). ``unpainted`` strips coatings from its faces and
    # adds none, except an envelope wall's, whose paint is its vapour retarder.
    paint: str | None = None
    unpainted: bool = False
    # ** THE CEILING OF THIS ROOM IS DELIBERATELY OPEN, AND THIS IS THE SENTENCE THAT SAYS
    # SO. ** The owner's decision to live with exposed pipe and duct is a decision about a
    # ROOM, not about a run: it is taken once for the basement gym and it then covers every
    # service that crosses it, including the ones drawn after the decision. A per-run field
    # would have to be re-authored on each of them, and a run crossing three rooms would
    # have to state an answer for rooms whose owner never had an opinion about it.
    #
    # ** IT IS A REASON, NOT A FLAG. ** ``mep.run_in_finished_volume`` quotes it back in its
    # PASS message, so a reviewer reads the decision instead of a silence. A boolean here
    # would be a suppression wearing a schema, which is why the validator below refuses a
    # word, a "true", or a shrug: the only way to declare it is to say why.
    #
    # ** EXPOSED IS NOT UNGRADED. ** The check stops measuring the run against the room's
    # finished ceiling and starts measuring it against the headroom line
    # (``MepPreferences.exposed_service_headroom_ft``). Nothing about this field excuses a
    # pipe somebody walks into — ``code.R305_ceiling_height`` measures the STRUCTURE
    # overhead and has never seen a pipe at all.
    exposed_services: str | None = None
    # The mirror: why a room that WOULD take open services by its occupancy does not — a
    # walk-in closet somebody dresses in is ``STORAGE`` and a store room is too. Graded and
    # routed as finished (``mep.run_in_finished_volume``, the router's room price). A reason,
    # for the reason above.
    closed_to_services: str | None = None
    # How wet this room is run — a separate axis from `occupancy` (see HumidityClass).
    # It is what scopes the condensation walk and the humid-room checks to the RH a
    # bounding assembly actually faces, instead of the whole-house design figure.
    humidity_class: HumidityClass = HumidityClass.NORMAL
    # An explicit override of the class's design RH, for a room whose setpoint is its own
    # decision rather than the class default. Authored as a fraction (0.70 == 70%).
    design_relative_humidity: float | None = None
    # This room's own dry-bulb setpoint, where it is not the house's. Dew point is a
    # function of both numbers, so a room held warmer *and* wetter than the house — the
    # tropical case — cannot state only one of them and be analysed honestly. None means
    # the house's ``Preferences.interior_setpoint_f``.
    design_temperature_f: float | None = None
    # The plan's abbreviation (``MUD CL.``), printed only where the full name from the tag
    # finds no clear spot in the room (``emit/draw/plan_labels``). Schedules, IFC and the UI
    # keep the full name. None = never abbreviate.
    short_label: str | None = None

    @field_validator("short_label")
    @classmethod
    def _short_label_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Room.short_label is blank: omit it instead")
        return None if value is None else value.strip()

    @field_validator("exposed_services", "closed_to_services")
    @classmethod
    def _reason_is_a_sentence(cls, value: str | None) -> str | None:
        """A declaration nobody explained is a suppression, so refuse one at load time.

        The bar is deliberately low and deliberately not zero: a few words in a row. What
        it catches is the spellings a boolean would take — ``"true"``, ``"yes"``, ``"x"``,
        ``""`` — and the empty gesture of authoring the field and leaving it blank.
        """
        if value is None:
            return None
        reason = value.strip()
        if len(reason) < 12 or " " not in reason:
            raise ValueError(
                "Room.exposed_services / closed_to_services is a REASON, not a flag: "
                "write the sentence a reviewer should read "
                f"(e.g. 'owner accepts exposed service runs in the gym'), not {value!r}")
        return reason

    @model_validator(mode="after")
    def _paint_or_unpainted(self) -> Room:
        if self.paint is not None and self.unpainted:
            raise ValueError(f"Room {self.tag}: paint and unpainted contradict each other")
        return self

    @property
    def interior_design_relative_humidity(self) -> float | None:
        """The RH this room's bounding assemblies are analysed at, or None for house-wide.

        None is not "unknown": it means the room carries no humidity decision of its own,
        so the house's ``Preferences.interior_relative_humidity`` is the right number and
        the caller supplies it. Only a room that is deliberately run wet answers here.
        """
        if self.design_relative_humidity is not None:
            return self.design_relative_humidity
        return HUMIDITY_CLASS_DESIGN_RH.get(self.humidity_class)


@register_element
class Stair(Element):
    """Rise derived from storey elevations; geometry is selected by ``layout``."""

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
    # Explicit absolute elevations, for a flight whose rise is not the gap between two
    # storey data. Authored together or not at all: ``base_elevation`` is the walking
    # surface the flight springs from and ``top_elevation`` the one it arrives at, both in
    # the project frame, exactly as a storey elevation is. Unset — the ordinary case — the
    # rise stays ``to_storey.elevation - from_storey.elevation`` and nothing moves.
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
    # riser, tread-deep, projecting the flight's nosing. ``None`` falls back to the house
    # ``MillworkStandard``'s tread stock for a flight it scopes, else no stairhead nosing.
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
    # ``straight`` | ``u_split_landing`` | ``u_level_landing`` | ``right_angle_winder``.
    # The explicit vocabulary prevents a non-zero winder count from silently meaning a
    # particular turn shape.
    layout: str = "straight"
    # Relative to ascent. Required for a right-angle winder. Optional for a
    # either U landing layout, where it names the hand of the 180° turn: ``"right"`` (the
    # default) puts the springing flight in the lane nearest the ``start`` corner and the
    # arriving flight beyond the well partition, ``"left"`` mirrors the pair across the
    # well so the stair springs from the far lane and arrives in the near one.
    turn_direction: str | None = None
    winder_count: int = 0
    winder_turn: WinderTurnSpec | None = None
    winder_framing: WinderFramingSpec = WinderFramingSpec()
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
    def validate_stringer_top_protection(self) -> Stair:
        if self.top_protection and (self.carriage != "stringer" or self.layout != "straight"):
            raise ValueError("top_protection requires a straight stringer stair")
        return self


@register_element
class Roof(Element):
    """Constrained vocabulary — gable/shed first; zero overhang first-class (#29)."""

    form: RoofForm
    pitch: Pitch
    bearing_refs: tuple[str, ...]
    assembly: str
    overhang: Length | None = None
    # Per-edge overrides; edge names are plan-frame (project north), not true north.
    edge_overhangs: tuple[tuple[str, Length], ...] = ()
    ridge_direction: str = "x"
    # The published table row that answers this member's span, where one does: a PRESCRIPTIVE
    # read, so authoring one takes the requirement out of the engineering register
    # (``model/refs.PublishedSpan`` carries the drift guards).
    published_span: PublishedSpan | None = None
    # The published rows that answer this roof's UPLIFT connections, where they exist: a TUPLE
    # because a roof has one rafter span and as many uplift joints as bearing lines (an eave
    # tie against a code table, a ridge hanger against a maker's). Drift guards are in
    # ``model/refs.PublishedCapacity``; a roof that authors them takes its uplift capacity OUT
    # of the engineering register (``published.graded_against_published_capacity``).
    published_uplift: tuple[PublishedCapacity, ...] = ()
    # How a rafter roof's joists meet an authored ridge Beam: ``"hung"`` on face-mount hangers,
    # or ``"bearing"`` on the Beam as a double-beveled plate over a continuous wall; ``"board"``:
    # no Beam, a derived ridge board, its ceiling joists the ties (R802.3, framing/ridge_board).
    ridge_seat: Literal["hung", "bearing", "board"] = "hung"
    # A trussed roof's bearing reactions off the fabricator's sealed design, one row per
    # bearing — the demand ``structural.truss_reactions`` grades the chain below the heel at.
    published_reactions: tuple[PublishedReaction, ...] = ()
    # The reactions the ORDER specifies (``model/truss_order``): the chain below the heel is
    # graded against them now, and a published row is checked against them when it arrives.
    specified_reactions: tuple[SpecifiedReaction, ...] = ()
    # Which of the two ridge-axis ends may be a GABLE END, by compass name. A gable end
    # takes a drop/gable-end frame instead of a field truss, and SBCA's own definition is
    # that such a frame has continuous vertical support from the end wall or beam under its
    # bottom chord — it is not a truss and does not span.
    #
    # ``None`` derives both ends from that definition: a wall top plate running under the
    # end station makes it a gable end, and nothing under it makes it a field truss.
    # A tuple NARROWS the derived answer and can never widen it, which is the whole point —
    # authoring an end here cannot conjure a gable frame over thin air, but it can say "that
    # plate belongs to somebody else's building", which no geometry can tell. ``()`` is
    # therefore "neither end is mine": RF-BW-CANOPY's north end station lands on the garage's
    # W-G-S plate, and the canopy is required to share no gravity with the garage.
    gable_ends: tuple[str, ...] | None = None
    # Edge closure (fascia boards + soffit). Derived along every eave and rake from the
    # resolved roof plane, so it tracks a raised-heel lift instead of drifting from it.
    eave_trim: EaveTrim | None = None
    # The coil the formed edge trim and ridge cap are ordered in, when it is not the roofing's
    # own. Default ``None`` means "same stock as the panels" — why a rake trim on a
    # zero-overhang gable was invisible: it inherited the panel colour in both renderers, so
    # the one piece standing at the rake could not read as an edge. Naming a second material
    # here is the ordinary way a standing-
    # seam roof gets an accent trim, and it is a *product* choice, so it belongs on the roof
    # rather than in the resolver (the garage's white fascia must not follow the house's).
    edge_trim_material: str | None = None
    # Solid blocking between the rafters at a plumb-cut (zero-overhang, wall-borne) eave, as a
    # member profile ("2x6"). It stands on the plate against the sheathing and restrains each
    # rafter at its bearing. ``None`` = no blocking.
    eave_blocking: str | None = None
    # This deck is CLAIMED to act as a diaphragm — the horizontal member that carries a
    # frame's lateral load to the lines that resist it — and the SDPWS row plus the chords
    # and collector that claim rests on. Unset means the deck is sheathing and nothing more,
    # so no load may be shared through it and whatever line is directly loaded takes the
    # whole. See ``model/refs.DiaphragmSpec``.
    diaphragm: DiaphragmSpec | None = None


@register_element
class GridAxis(Element):
    """A structural grid line (drawn once, placed per Slice, → 11b)."""

    position: Point2D
    direction: str  # "x" | "y"
    label: str


@register_element
class Annotation(Element):
    """A shared annotation anchored once, placed per Slice (→ 11b §Slices)."""

    position: Point2D
    text: str
    leader_to: Point2D | None = None


@register_element
class Alarm(Element):
    """A smoke/CO/heat life-safety symbol associated with one room (M3)."""

    kind: AlarmKind
    room: str | None = None
    # The head's ``ElectricalDeviceType`` (product, size, IFC class). A catalog row, not a
    # ``DeviceKind``: ``kind`` stays the code axis. ``None`` = a generic 5" disc, unbilled.
    type_ref: str | None = None
    # The branch circuit the detector's primary power comes off. R314.4 wants alarms on an
    # unswitched circuit; naming it here is what lets `electrical.circuit_refs` reconcile the
    # alarms against the panel schedule the way it already does for every other consumer.
    # ``None`` = not yet assigned, which is a modelling gap rather than a battery-only alarm.
    circuit: str | None = None
    # Where the head actually mounts. ``None`` falls back to the hosted room's seed, which is
    # the right answer for a compact room. It is the wrong answer for the alarm IRC R314.3
    # puts "in the immediate vicinity of the bedrooms": that one is hosted by the big open
    # room the corridor is part of, so the seed would draw it out in the middle of the living
    # space instead of in the hall lobe outside the bedroom doors. An explicit position says
    # where the detector is without inventing a room to hang it on.
    position: Point2D | None = None


@register_element
class Fixture(Element):
    """A placed plumbing/equipment fixture (M3)."""

    type_ref: str
    # Nullable like every other placeable kind (Furniture/Appliance/Register/Equipment/
    # ElectricalDevice): the shared drag macros clear the claim when a drop lands outside a
    # resolvable room, so a required str made a legal UI move write unloadable source.
    # A fixture that ends up without a room is a check finding, not a load error.
    room: str | None = None
    position: Point2D | None = None  # None when location.attachment hosts it
    wall_ref: str | None = None  # drain-stack wall when services need a vertical chase
    drain_position: Point2D | None = None  # contractor override; default = position
    tub_enclosure: TubEnclosureSpec | None = None
    # The fixture this one is trim ON (a deck-mount tub filler on its bath). The authored
    # relation that pardons the two footprints overlapping in `advisory.fixture_overlap`.
    host_fixture_ref: str | None = None
    rotation: object | None = None  # Angle | None
    location: Location | None = None
    mount: Mount = Mount()

    @model_validator(mode="after")
    def _placed_or_hosted(self):
        require_placed_or_hosted(self)
        return self


@register_element
class Furniture(Element):
    """A placed furniture instance driving dashboards/overlays (M3, #49)."""

    type_ref: str
    position: Point2D | None = None  # None when location.attachment hosts it
    rotation: object | None = None  # Angle | None
    room: str | None = None
    # Fastening support, not a placement transform: e.g. a holder on a vanity side.
    host_fixture_ref: str | None = None
    location: Location | None = None
    mount: Mount = Mount()

    @model_validator(mode="after")
    def _placed_or_hosted(self):
        require_placed_or_hosted(self)
        return self


@register_element
class Appliance(Element):
    """A service-bearing free or wall-attached product, separate from plumbing fixtures.

    ``install_parts`` is the loose kit *this* installation carries, spelled the same way
    :class:`~typehaus.model.mep.PipeAccessory` spells it and billed through the same
    ``install_parts`` takeoff section. It is how a product whose accessories are not
    geometry still reaches the order: a disposer's 24V control loop is a power supply, a
    contactor, an enclosure, two buttons and a spool of cable — seven part numbers from
    three aisles, none of them a thing you can drag on a canvas. Modelling that loop as
    conduit and devices would be inventing routes nobody has decided; counting the parts is
    the true statement the model can make today.
    """

    type_ref: str
    position: Point2D | None = None  # None when location.attachment hosts it
    room: str | None = None
    rotation: object | None = None
    location: Location | None = None
    mount: Mount = Mount()
    wall_ref: str | None = None
    drain_position: Point2D | None = None
    # Open receiving PipeRun, with its opening at the first vertex. Its rim sets
    # the hose rough-in height. Fixture units belong on the branch after the trap.
    drain_receptor_ref: str | None = None
    install_parts: tuple[str, ...] = ()  # loose kit billed with this installation
    # Door hinge side as installed, seen from the front; None keeps the type's factory side.
    door_hinge: Literal["left", "right"] | None = None
    # The ElectricalDevice(s) its cords plug into, or the box it is hardwired at: the outlet
    # NEC 210.8(D) traces. Empty falls back to a receptacle within reach.
    plugs_into: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _placed_or_hosted(self):
        require_placed_or_hosted(self)
        return self


for _name, _obj in (
    ("Room", Room),
    ("Stair", Stair),
    ("Roof", Roof),
    ("GridAxis", GridAxis),
    ("Annotation", Annotation),
    ("Alarm", Alarm),
    ("Fixture", Fixture),
    ("Furniture", Furniture),
    ("Appliance", Appliance),
    ("WallLiningException", WallLiningException),
):
    register_constructor(_name, _obj)
