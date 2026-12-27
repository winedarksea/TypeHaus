"""Two-tier floor model + soffits + radiant heat (#21, #40, #39); Slab: slabs.py."""

from __future__ import annotations

from typing import Literal

from pydantic import model_validator

from typehaus.model.assembly import Layer
from typehaus.model.base import Element, HausModel
from typehaus.model.enums import FloorOpeningPurpose, LayerFunction, RadiantSystem
from typehaus.model.published_web import PublishedWebOpenings
from typehaus.model.refs import Embed, PublishedHole, PublishedSpan
from typehaus.model.registry import register_constructor, register_element
from typehaus.model.sheathing_nailing import SheathingNailing
from typehaus.model.slabs import Slab, SlabThermalBreak
from typehaus.model.truss_order import TrussOrder
from typehaus.quantities import Length, Point2D, inch


class JoistSpec(HausModel):
    """Framing spec for a FloorSystem deck. Bearing refs are wall/beam tags."""

    member: str = "11.875 I-joist"
    spacing: Length | None = None  # o.c.; defaults to 16" at the solver
    direction: str = "x"  # "x" | "y" — joist span direction in the plan frame
    bearing_refs: tuple[str, ...] = ()
    # Species group, for a deck: IRC Table R507.6 is species-split, and None reads its most
    # restrictive (redwood/cedar) row.
    species: Literal["southern_pine", "df_hf_spf", "redwood_cedar"] | None = None
    # Extra full-span joist lines at these perpendicular coordinates (project frame), in the
    # field's own member: continuous backing for an attachment that runs WITH the joists.
    # Not a sister (``JoistReinforcement``). Must stand at least 6" off every regular line,
    # or it would share that joist's derived tie (``joints/bearing.py``'s 6" grid).
    extra_lines: tuple[Length, ...] = ()
    # Regular lines moved off the module, as (laid station, new station) pairs in the same
    # perpendicular coordinate: a truss nudged clear of a riser. The line keeps its index,
    # so its child key and ties follow it. A station matching no laid line, or a move out
    # of the field or within 6" of another line, is refused (``integrity.floor_line_move``).
    line_overrides: tuple[tuple[Length, Length], ...] = ()
    # Overhang past the two outermost bearing lines (a balcony/porch deck cantilevers its
    # joist tips beyond the beam so the decking covers them). None = flush ends.
    cantilever: Length | None = None
    # Per-end overrides, for a deck whose two ends are not alike: the porch runs from a
    # concrete sill (flush) out over its back-beam line to the house gap (a 17" overhang),
    # and one symmetric scalar cannot say that — it either overshot the concrete wall to
    # the south or fell short of the deck edge to the north. Each defaults to ``cantilever``.
    # "start"/"end" are the low/high ends along the joist span direction.
    cantilever_start: Length | None = None
    cantilever_end: Length | None = None
    # Catalog material for the two rim (band) boards alone, when the band is a *finished*
    # face rather than framing hidden behind a skin — an exposed deck band painted with the
    # posts it sits over, say. ``None`` (the ordinary case) leaves the rims coloured by
    # category and billed on the bare profile key. It is deliberately
    # narrower than a whole-system material: the joists behind the band are still bare
    # lumber, and saying so per member is the only honest way to bill the paint.
    rim_material: str | None = None
    # Low/high extensions along the rim, beyond the edge-joist axes. This permits
    # the band to reach an edge joist face when the field outline names its axis.
    rim_end_extensions: tuple[Length, Length] | None = None

    # The band board's own SECTION, where the derived 1 1/4" rim is not enough stick. A rim
    # under a *bearing* line is a squash block a hundred feet long: the load crossing it is
    # not the deck's own but whatever stands on the plate above — a story-and-a-half's
    # rafter plate over the attic deck, a wall stacking over a floor — and 1 1/4" of OSB
    # band has no business carrying it in crush. ``None`` keeps the derived
    # ``1.25x<depth> rim``, which is right for a band that only caps joist ends.
    #
    # Authored, not derived, and deliberately so: deciding "this rim is under a bearing
    # line" would mean the engine knowing what stacks two storeys above it, and being wrong
    # in either direction is worse than a field. The section is the engine's to carry; the
    # reason is the house's to state.
    rim_member: str | None = None
    # The maker's published web openings, trim and stock for an open-web floor-truss deck
    # (``PublishedWebOpenings``). ``resolve/open_web.py`` derives one ``OpenWebShape`` per
    # truss from it, and ``mep.open_web_panel`` grades each crossing against the opening it
    # lands in. Unauthored is UNKNOWN naming the floor, never a pass: a truss's layout is a
    # shop drawing, and the engine invents none.
    web_openings: PublishedWebOpenings | None = None
    # End bearing this deck's members take on a *shared* bearing line, as (ref, length)
    # pairs. A line two decks land on from opposite sides is one plate split between them,
    # and the split is a design decision, not a derivation: both products need 1 3/4"
    # minimum, but a truss's published reaction rises with its seat (J12: 3,000 / 3,500 /
    # 4,000 lb at 1 3/4 / 3 1/2 / 5 1/2"), so it takes the larger share of a 2x6 plate.
    # Authoring the number here moves this deck's joist ends off the ref's *near* structure
    # face by exactly that much — the face its joists approach — so the two decks' authored
    # bearings have to add up to the plate or the pair does not meet. Only a shared line
    # reads this: an unshared end bearing already runs its joists to the framing face behind
    # the rim (resolve/floors.py ``_end_coords``), and an interior line the deck spans over
    # is not an end at all.
    end_bearing: tuple[tuple[str, Length], ...] = ()
    # The catalog model tying each joist end seated on a CONCRETE wall's sill (Minn. R.
    # 1309.0404: joists connected to the sill "with an approved connector ... with listed
    # capacity meeting the top of wall reaction"). Ends on framed plates keep the house's
    # ``UpliftTieRules`` toe-nail rule. ``code.MN_1309_0404_wall_top`` grades the count.
    sill_tie: str | None = None
    sill_ties_per_end: int = 1
    # ``sill_tie``s at each footnote f blocking station where this field runs PARALLEL to a
    # foundation wall, laid along the edge member clear of the block at ``station_tie_pitch``
    # (``joints/wall_top.station_tie_points``). Derived only where a station exists.
    station_ties: int = 0
    station_tie_pitch: Length = inch(6)
    # The field's outermost parallel line at the low ("lo") / high ("hi") perpendicular edge
    # laid as a stock rim board (``1.25x<depth> rim``) instead of the field member: a gable
    # end, where the edge line stands on a wall and spans nothing. Emitted as ``rim``
    # members keyed ``edge-rim-*`` (``resolve/model.EDGE_RIM_PREFIX``).
    edge_rims: tuple[Literal["lo", "hi"], ...] = ()
    # The board those edge rims are, as ``library/rim_boards`` names it ("1.3E TimberStrand LSL").
    # None is no product named, and then no maker's header row is read for one.
    edge_rim_board: str | None = None
    # WHERE AN EDGE RIM'S SPLICE IS. Two floor fields meeting at a bearing line each derive an
    # edge rim ending at the seam, so the joint stands on the seam; the crew runs one board
    # past it. ``edge_rim_extend`` lengthens this field's edge rim past the field's low / high
    # END (along the joist axis) onto the neighbour's edge; the neighbour's ``edge_rim_trim``
    # shortens its own rim by the same stretch, so the splice stands where the extension ends
    # (TJ-8000 p.5: at least 12" beyond a rim-header opening, ``structural.rim_header``).
    edge_rim_extend: tuple[Length, Length] | None = None
    edge_rim_trim: tuple[Length, Length] | None = None

    @model_validator(mode="after")
    def validate_rim_extensions(self):
        if self.rim_end_extensions and any(v.meters < 0 for v in self.rim_end_extensions):
            raise ValueError("rim end extensions must be nonnegative")
        for pair in (self.edge_rim_extend, self.edge_rim_trim):
            if pair and any(v.meters < 0 for v in pair):
                raise ValueError("edge rim extend/trim must be nonnegative")
        if self.station_ties > 0 and not self.sill_tie:
            raise ValueError("station_ties names no part: set sill_tie")
        return self

class PlyFastening(HausModel):
    """How a multi-ply beam's plies are fastened together, read against the maker's
    top-loaded schedule (``band_header``: Weyerhaeuser TJ-9000 p.30)."""

    fastener: Literal["10d", "12d-16d", "screw"]
    rows: int
    spacing: Length
    faces: Literal["one", "both"] = "one"


class FillerBlock(HausModel):
    """The block filling an I-joist's web recess where a member is fastened to its side,
    read against the maker's table (TJ-4000 p.28 *Filler and Backer Block Sizes*)."""

    stock: str
    nails: int
    nail: str = "0.131 x 3"


class JoistReinforcement(HausModel):
    """Extra joist plies sistered under a concentrated load, plus solid blocking.

    A post landing mid-span — worse, out on a cantilever — is carried by one 1 1/2" joist
    unless something is added under it. Authoring the reinforcement here rather than as
    loose members keeps the *intent* ("this point load is answered") in the plan: the
    resolver derives the geometry, the take-off bills it, and
    ``structural.cantilever_point_load`` reads it as the mitigation it is.

    ``at`` is a plan point, not a joist index — the joist line nearest it is the one that
    gets the plies, so a post that moves 2" does not silently reinforce its neighbour.
    ``member`` defaults to the deck's own joist member (a sister is the same stock).
    """

    at: Point2D
    plies: int = 3  # total plies at the line, the authored joist included
    member: str | None = None  # None = the deck's own JoistSpec.member
    blocking: bool = True  # solid blocking out to the joist line on each side
    # Plan coordinates along the joist axis the plies run between; None = the whole line.
    # A flush header in the band over a wall opening is the case (``Door.header_in_band``).
    extent: tuple[Length, Length] | None = None
    source: str | None = None
    # A flush band header's ply fastening and its filler to the I-joist beside it.
    fastening: PlyFastening | None = None
    filler: FillerBlock | None = None


class BearingPanel(HausModel):
    """The solid panel in one bay of a bearing line's blocking course, where a point load needs
    a stock other than the joists' own. ``at`` is a plan point in that bay, on the line.
    ``resolve/floor_blocking`` raises an ERROR where no such block is laid."""

    at: Point2D
    member: str  # e.g. "1.25x11.875 rim"
    source: str | None = None


class Strongback(HausModel):
    """A continuous on-edge member across an open-web field's bottom chords, through one web
    opening at ``at`` (a station along the joist axis); it stiffens the floor against bounce.
    Each perp station in ``omit_bays`` cuts the bay containing it, for a run crossing there.
    """

    at: Length
    member: str = "2x6"
    omit_bays: tuple[Length, ...] = ()
    source: str | None = None


class DeckLayer(HausModel):
    material_ref: str
    thickness: Length
    # Counted per sheet at the joist spacing (``takeoff/sheathing_nails.py``, decision #147).
    nailing: SheathingNailing | None = None


class FloorOpeningLid(HausModel):
    """The fireblock sheet made a floor: ledgers on the framed edges carry it.

    Ledgers run on each trimmer/header face, cut round the runs (``resolve/opening_lid.py``);
    the deck reads as walkable across the hole and the room's finish carries over it.
    """

    ledger_profile: str  # e.g. "2x4", on edge, top under the sheet
    fastening: str


@register_element
class FloorOpening(Element):
    """First-class opening in a FloorSystem; referenced by tag from a Stair (#21)."""

    outline: tuple[Point2D, ...]
    purpose: FloorOpeningPurpose = FloorOpeningPurpose.STAIR
    # Authored support intent for opening edges.  The framing resolver never assumes
    # that a nearby partition can receive cut joists.
    bearing_refs: tuple[str, ...] = ()
    #: The runs this hole was framed FOR, by tag — the same field and the same statement as
    #: ``RoughOpening.penetration_for``. ``mep.riser_through_deck`` reads it: a riser
    #: standing in a deck is a defect unless a void contains it, and a void somebody framed
    #: on purpose for that run is the strongest form of saying so. A STAIR or a CHASE
    #: contains a riser geometrically and needs no names; this is for the hole that exists
    #: only because a pipe goes through it.
    penetration_for: tuple[str, ...] = ()
    #: A riser from the joist cavity into the wall above cuts the deck, but never
    #: reaches the room below. Keep that room's ceiling continuous when False.
    cuts_ceiling_below: bool = True
    #: The finish run across the joist band on every edge, well side first — gypsum
    #: closing the truss ends and trimmers from the ceiling below to the joist tops. The
    #: outline stays the finished hole; the framing steps back by this stack's thickness.
    lining: tuple[Layer, ...] = ()
    #: R302.11 fireblock closing the hole in the deck plane, top-down from the deck top:
    #: layer 0 is the sheet, flush with the subfloor; mineral wool packs below it. Its
    #: penetrations are derived from the runs (``resolve/opening_fireblock.py``).
    fireblock: tuple[Layer, ...] = ()
    #: Material sealing each penetration's annulus through the fireblock.
    fireblock_sealant: str | None = None
    #: The maker's ALLOWABLE HOLES row for this opening's header (e.g. Boise VERSA-LAM). Absent,
    #: a run bored through an LVL header is UNKNOWN (``mep.run_through_floor_member``); present,
    #: it is graded against the row, as ``RoughOpening.published_hole`` is for a wall header.
    published_hole: PublishedHole | None = None
    #: Ledgers under ``fireblock``'s sheet; the hole then counts as floor.
    lid: FloorOpeningLid | None = None

    @model_validator(mode="after")
    def validate_lid(self):
        if self.lid is not None and not (
                self.fireblock and self.fireblock[0].function is LayerFunction.SHEATHING):
            raise ValueError(f"{self.tag}: a lid needs a fireblock whose layer 0 is a sheet")
        return self


class FloorOpeningEdgeInterval(HausModel):
    """One low-to-high station interval on a rectangular floor-opening edge.

    The edge names deliberately use the opening box's fixed compass vocabulary: plan-frame
    (project north, +y), never true north.  A pocket
    closure is a narrow stair-well exception, so it must not grow a second arbitrary-line
    geometry language beside ``FloorOpening.outline``.
    """

    edge: Literal["west", "east", "south", "north"]
    start: Length
    end: Length


@register_element
class FloorOpeningPocketClosure(Element):
    """An enclosed, non-walkable pocket immediately beside a stair floor opening.

    This is evidence for one and only one conclusion: the named interval is enclosed and
    therefore is not an open stair-well side.  Furniture is intentionally absent from the
    relation; a bookcase may occupy the pocket, but only walls and guards can close it.
    A ``guard_refs`` Railing (a 36" guard on this deck) closes a side as a wall does.
    ``source`` records the construction decision a reviewer must be able to find.
    """

    opening_ref: str
    edge_interval: FloorOpeningEdgeInterval
    wall_refs: tuple[str, ...]
    pocket_outline: tuple[Point2D, ...]
    source: str
    guard_refs: tuple[str, ...] = ()


@register_element
class FloorSystem(Element):
    """Per-storey structural deck: joists, subfloor, ceiling-below, and openings (#21).

    Its total depth feeds the storey elevation delta — one source of truth for
    floor-to-floor rise."""

    #: What plans call this surface; None derives a word from its use.
    printed_name: str | None = None
    joists: JoistSpec
    # Absolute joist-top datum for a local deck whose finished boards must meet a
    # threshold independently of the containing storey's structural floor datum.
    top_elevation: Length | None = None
    # No tilt field: a joist field on a ``Beam.top_rise_end`` beam takes each joist end's z
    # from that bearing, and its deck is the plane through them (``resolve/floor_tilt.py``).
    # Sistered plies + blocking under concentrated loads (a post bearing on the deck).
    # Empty is the ordinary case: a deck with no point load on it needs none.
    reinforcements: tuple[JoistReinforcement, ...] = ()
    strongbacks: tuple[Strongback, ...] = ()  # resolve/floor_strongbacks.py
    bearing_panels: tuple[BearingPanel, ...] = ()  # resolve/floor_blocking.py
    subfloor: DeckLayer | None = None
    # The ceiling hung under this deck's joists, room side first (furring, membrane,
    # finish — same "interior -> exterior" convention as ``Assembly.default_lining``).
    # Empty means no ceiling is authored below this deck at all (open-to-structure).
    ceiling_below: tuple[Layer, ...] = ()
    openings: tuple[str, ...] = ()  # FloorOpening tags
    # What this deck *is*, structurally. "floor" is an interior floor: the 40 psf live +
    # dead residential floor tables in ``checks/structural/checks.py`` grade it. "deck" is an
    # exterior walking surface on posts and beams, which IRC R507 / AWC DCA6 govern instead —
    # different span tables, plus post, footing and guard rules that an interior floor has no
    # equivalent of. Nothing derives this from geometry: a freestanding deck and an interior
    # floor both resolve to joists on bearings, so the distinction has to be authored.
    service: Literal["floor", "deck"] = "floor"
    # Optional explicit footprint. When given, the joist field is scoped to this outline's
    # perpendicular extent instead of the storey's whole wall bbox — needed for a deck that
    # frames a freestanding sub-structure sharing a storey with the main building. A rectangle:
    # any other shape is refused (``integrity.floor_outline``).
    outline: tuple[Point2D, ...] = ()
    #: **The SHEET, where it is not the joist field.** ``outline`` scopes the framing and the
    #: subfloor follows it, bearing line to bearing line — which is right for a plywood deck
    #: and wrong for a plank that oversails its rim. The breezeway's composite decking runs
    #: 2 3/4" past the rim at each end onto ``D-M-ENTRY``'s and ``D-G-SERVICE``'s thresholds,
    #: which is what a deck board does and what those two doors open onto; widening
    #: ``outline`` to say so would lay a JOIST on each new edge, straight through the posts.
    #: ``JoistSpec.cantilever*`` cannot help either — a bearing line is a span boundary, so a
    #: cantilever is a joist-AXIS quantity by construction, and this oversail is on the
    #: perpendicular one.
    #:
    #: So: an authored sheet polygon that wins outright, the direct analogue of ``outline``
    #: above and of ``Slab.top_elevation``. It replaces the derived corners and nothing else —
    #: ``deck_voids``, ``deck_z0_m``, ``deck_z1_m`` and the joist solver are all untouched.
    #: Empty means the sheet is the joist field, which is every other deck in the house.
    #:
    #: **Bound it against the framing you are asking it to reach.**
    #: ``UpliftTieRules.bearing_plan_tolerance_in`` (hardware/config.py, 8") is how far
    #: ``structural.uplift_path`` will look for a member's tie; a sheet oversailing further
    #: than that finds neither a derived tie nor a hanger and FAILs every member under it.
    #: ``structural.subfloor_oversail`` grades exactly that.
    subfloor_outline: tuple[Point2D, ...] = ()
    iic: int | None = None  # empirical lookup (#50)
    # Self-adhered membrane over the joist and rim TOPS — butyl "joist tape" and its kin.
    # A catalog material ref, so the house prices it and the engine ships no number for it.
    #
    # It is not a ``DeckLayer``: a subfloor is a sheet spanning the joist field and bills by
    # the square foot, while this follows each stick and bills by the lineal foot. Modelling
    # it as a thin layer would put a 6" strip's price on the whole deck's area.
    #
    # Two jobs, on an exterior deck: it keeps water out of the fastener holes and off the
    # end grain, and — where the decking or the flashing is aluminium over copper-treated
    # lumber — it is the dielectric that stops the treatment corroding the metal (AWC DCA6
    # warns against that contact outright). ``None`` is bare framing, which is every
    # interior floor.
    top_protection: str | None = None
    # The joist maker's span-table row for this field, where one is read (``Slab``'s field,
    # same drift guards). ``structural.ijoist_span`` grades it in place of its own table.
    published_span: PublishedSpan | None = None
    # A truss field's order criteria: bearing centres and the loads beyond the published
    # row's uniform one (``model/truss_order``), printed on S-001 and graded nowhere else.
    truss_order: TrussOrder | None = None
    source: str | None = None


class SoffitOpening(HausModel):
    """A framed hole through a soffit's ladder — a service hatch, not a duct penetration.

    ** IT IS THE FRAMING THAT NEEDS THIS FIELD, NOT THE DRAWING. ** A hatch drawn as a
    placeable in the ceiling below is already expressible (a ``Furniture`` access panel),
    and until this existed that is all a soffit hatch was: a lid in a plane, with the
    generator laying its rungs straight through the hole underneath it. Nothing reported
    the rung standing in the opening, because nothing compared them — so the model asserted
    a panel that could not be opened.

    Naming the opening here instead makes ``resolve/framing/soffit.py`` cut the rungs it
    crosses and frame headers along the box between the two bounding stations, which is
    what a carpenter does and what the take-off should carry. It is deliberately NOT a
    duct penetration: a duct leaves a soffit through its END (the ``along`` clip in
    ``duct_occupants`` is built on exactly that), and a hole in a ladder rail is a
    different article with a different check.

    ``outline`` is an axis-aligned rectangle in the same plan frame as ``Soffit.outline``,
    and it is the CLEAR opening — the hole a hand goes through, not the panel that covers
    it. The panel is its own placeable and is free to be larger by its frame's flange.
    """

    tag: str
    outline: tuple[Point2D, ...]


@register_element
class Soffit(Element):
    """Storey-level dropped ceiling; polygon may span rooms (#40)."""

    outline: tuple[Point2D, ...]
    drop: Length | None = None
    underside_elevation: Length | None = None
    framing: object | None = None  # FramingSpec | None (avoids import cycle)
    # Opposing wall tags, low then high across the rectangle's short axis. The resolved
    # room-facing finishes determine the width; the authored outline still sets its run.
    width_between_walls: tuple[str, str] | None = None
    # Framed holes through the ladder — access hatches. See SoffitOpening: authoring one
    # is what makes the generator cut the rungs it crosses and head them off, instead of
    # laying lumber straight through a panel drawn below it.
    openings: tuple[SoffitOpening, ...] = ()


@register_element
class FloorHeat(Element):
    """Zone-level radiant heat on a Slab/FloorSystem (#39). No routing solver."""

    zone: tuple[Point2D, ...] | None = None
    room_ref: str | None = None
    system: RadiantSystem = RadiantSystem.HYDRONIC
    spacing: Length | None = None
    embed: Embed | None = None
    stat: Point2D | None = None
    sensors: tuple[Point2D, ...] = ()
    # Connected electric input, when the mat is sized. Left None the output is unknown and the
    # mat contributes nothing to its zone's heating capacity — never inferred from area, since
    # a guessed W/ft2 would move a sizing verdict on an assumption the author never made.
    watts: float | None = None
    # What the finished floor DELIVERS to the room, Btu/h per square foot of heated zone —
    # a different quantity from ``watts``, which is what the cable DRAWS. The two are not
    # convertible: a mat draws its nameplate whatever it is under, while what reaches the
    # room is set by the covering, the floor surface temperature the covering tolerates and
    # the operative temperature of the room. Schluter publishes the relation as a curve of
    # ΔT between those two, and a reading off it is the authored number here. Never
    # defaulted and never derived from ``watts``: the derivation would silently assume the
    # cable's whole draw arrives in the room, which is the optimistic error in exactly the
    # calculation (``mep.room_heat_source``) that decides whether a radiant floor can be a
    # room's only heat.
    delivered_btuh_per_ft2: float | None = None
    # The ElectricalDevice thermostat this zone answers to. Named, the zone derives its two
    # raceways — sensor and cold lead (→ resolve/floor_heat_leads.py) — and the thermostat
    # takes a ``flush_raceway`` box.
    thermostat_ref: str | None = None


class FinishZone(HausModel):
    """An in-room floor-finish override zone (tile inlay, hearth pad) (#21)."""

    outline: tuple[Point2D, ...]
    material_ref: str


for _name, _obj in (
    ("JoistSpec", JoistSpec),
    ("JoistReinforcement", JoistReinforcement),
    ("BearingPanel", BearingPanel),
    ("PlyFastening", PlyFastening),
    ("FillerBlock", FillerBlock),
    ("DeckLayer", DeckLayer),
    ("FloorOpening", FloorOpening),
    ("FloorOpeningLid", FloorOpeningLid),
    ("FloorOpeningEdgeInterval", FloorOpeningEdgeInterval),
    ("FloorOpeningPocketClosure", FloorOpeningPocketClosure),
    ("FloorSystem", FloorSystem),
    ("Slab", Slab),
    ("SlabThermalBreak", SlabThermalBreak),
    ("Soffit", Soffit),
    ("SoffitOpening", SoffitOpening),
    ("FloorHeat", FloorHeat),
    ("FinishZone", FinishZone),
):
    register_constructor(_name, _obj)
