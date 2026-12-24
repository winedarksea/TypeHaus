"""Named spacing/pitch/tolerance rules for the hardware take-off (no inline literals).

Every operational constant the hardware quantities depend on lives here as a field of a
frozen sub-config, so a house (or a reviewer) can see and override the rule that produced a
count instead of hunting for a magic number in the derivation.
"""

from __future__ import annotations

from dataclasses import dataclass, field

FT_TO_M = 0.3048


@dataclass(frozen=True)
class ExteriorInsulationFastenerRules:
    """The screw grid holding furring/battens through continuous exterior insulation.

    Strips land on the framing under them, so the horizontal pitch is the framing o.c.;
    the vertical pitch is the fastener spacing *along* each strip. Walls and roofs share
    the grid — only the required screw length differs, because a roof carries far more
    exterior foam than a wall.
    """

    # Furring strips follow the stud/rafter o.c. they must land on.
    strip_spacing_in: float = 16.0
    # Fasteners along each strip.
    fastener_pitch_along_strip_in: float = 24.0
    # Minimum penetration into the structural member past the sheathing/foam sandwich.
    minimum_structural_embedment_in: float = 1.5
    # Layer functions a screwed-through-the-foam layer can carry: wall furring resolves as
    # furring, a vented roof batten as an air gap, and a nailbase top deck as sheathing —
    # the same structural screw through the same foam in all three cases. Which one of
    # several matches is THE screwed layer is not decided here — see
    # `fasteners.exterior_insulation_fastening`, which takes the outermost candidate whose
    # path back to the foam crosses only membranes. That is what keeps a roof's inboard ZIP
    # and a wall's inboard sheathing out of it, and stops a vent mat rolled over a nailbase
    # deck from stealing the screw the deck below it is actually held by.
    fastened_layer_functions: frozenset = frozenset({"furring", "airgap", "sheathing"})
    # A strip is only *structurally* screwed when it is held off the framing by continuous
    # insulation; a rainscreen batten straight over sheathing takes ordinary siding nails.
    insulation_layer_functions: frozenset = frozenset({"insulation"})
    structure_layer_functions: frozenset = frozenset({"structure"})


@dataclass(frozen=True)
class ExposedFastenerCladdingRules:
    """The screw schedule for a face-fastened (exposed-fastener) metal wall panel.

    A clipped or seamed panel has no schedule here at all: its fixings ride inside the $/SF
    cladding rate. Only a material carrying ``Material.exposed_fastener`` reaches these
    rules, and that flag is the double-billing guard.

    Two independent terms make the count. The FIELD grid is the panel screwed down onto its
    supports — one screw in each flat between major ribs, at every support crossing. The
    SIDELAP is a separate line of stitch screws down each panel-to-panel joint, which the
    field grid cannot see because the joint is not a support.
    """

    # PBR major ribs at 12 in o.c.; the screws land in the flats between them, so the rib
    # pitch is also the horizontal screw pitch.
    rib_pitch_in: float = 12.0
    # The support crossing — here the horizontal girt course, at 24" o.c.
    # **This is a rule default, not a reading of the band**, so it and the assembly's
    # ``FramingSpec.spacing`` have to be kept in step by hand. A house whose girts are not
    # at 24" and does not override this gets a field screw count for a wall it is not
    # building.
    support_pitch_in: float = 24.0
    # One panel's net coverage, which is the horizontal spacing of the sidelap joints.
    panel_coverage_in: float = 36.0
    # Stitch screws down a sidelap, between the supports: 24" o.c. is Metal Sales' PBR wall
    # approval (FL9482), with a 1/4-14 x 7/8" self-drilling lap screw.
    sidelap_stitch_pitch_in: float = 24.0
    # Panel + support embedment sets the screw length. The screw is meant to take the full
    # thickness of the nailer it lands in, not to stop part-way through it.
    panel_thickness_in: float = 0.02
    support_embedment_in: float = 1.4


@dataclass(frozen=True)
class SillPlateAnchorRules:
    """Anchorage of a wood sill plate to the concrete/ICF wall under it."""

    # MASA mudsill anchors run "roughly every 4 feet" along the plate.
    mudsill_anchor_pitch_ft: float = 4.0
    # IRC R403.1.6 — no plate piece is anchored by fewer than two anchors.
    minimum_anchors_per_run: int = 2
    # The end anchors sit in from the plate end: MASA needs 4" end distance (ESR-2555) and
    # R403.1.6 wants one within 12" of each end.
    end_distance_in: float = 6.0
    # Derived embedded strap holdowns land only at EXTERIOR foundation corners, one per
    # corner. Braced-panel ends and jambs are authored Connectors.
    holdowns_per_run_end: int = 1
    # An authored embedded holdown this close to a corner already ties it down.
    authored_holdown_standdown_in: float = 36.0
    # A non-bearing partition on the slab is pinned, not anchored (industry 24" o.c.).
    partition_pin_pitch_in: float = 24.0
    # Two run ends closer than this in plan are the same corner/butt joint.
    coincident_end_tolerance_in: float = 6.0


@dataclass(frozen=True)
class WallTieRules:
    """Uplift/continuity hardware in framed exterior walls."""

    # Member categories that run stud-to-plate and therefore take a tie.
    tied_stud_categories: frozenset = frozenset({"stud", "king", "corner"})
    # One tie per stud at the top plate; the bottom of the stud is developed through the
    # plate by the sill anchorage above, so it is not double-counted here.
    ties_per_stud: int = 1
    # Coil strap laps this far onto the wall above and below the floor band it crosses.
    coil_strap_lap_in: float = 16.0
    # Coiled strapping is bought by the coil, not the piece.
    coil_strap_coil_length_ft: float = 150.0
    # Junction kinds that read as a building corner for cross-floor strapping.
    corner_junction_kinds: frozenset = frozenset({"l"})
    # Strapping along the RUN between those corners. Corners alone gave catlin eight straps
    # for a three-storey house: two per 36 ft facade, with the middle thirty-two feet holding
    # the storey above it by nails through a rim board. Matched to the mudsill pitch on
    # purpose, so anchors, tie plates and straps share one 4 ft rhythm on the drawings.
    wall_strap_pitch_ft: float = 4.0
    minimum_straps_per_wall: int = 1


@dataclass(frozen=True)
class HangerDetectionRules:
    """How a hung (as opposed to bearing) framing connection is recognised.

    The condition is geometric — an end of a framed member lands *inside the depth* of a
    carrying beam rather than on top of it — so a hanger is billed from the resolved
    framing, never from a member's name.
    """

    # Members that carry other members in their depth.
    carrier_member_categories: frozenset = frozenset({"ridge_beam", "beam", "girder"})
    # Resolved solid categories that are also carriers (standalone beams, not framed).
    carrier_solid_categories: frozenset = frozenset({"beam"})
    # Members that can hang off a carrier.
    hangable_member_categories: frozenset = frozenset(
        {"joist", "rafter", "rim", "landing", "landing_framing", "stringer", "roof_truss"})
    # Floor-opening framing, read from ``model.floors`` only — a wall-opening header shares
    # the category and carries nothing hung. The cut joists hang on the header, and the
    # header ends hang on the trimmer packs.
    floor_opening_carrier_categories: frozenset = frozenset({"header", "trimmer"})
    floor_opening_hangable_categories: frozenset = frozenset({"header"})
    # What an opening carrier accepts: the same deck's cut joists and headers, nothing else.
    floor_opening_hung_categories: frozenset = frozenset({"joist", "header"})
    # A deck's joists and rims carry a stair's stringer heads, and nothing else: a joist
    # beside a joist is blocking, not a hanger.
    stair_head_carrier_categories: frozenset = frozenset({"joist", "rim"})
    stair_head_hung_categories: frozenset = frozenset({"stringer"})
    # A stair's own board its free stringers' heads hang on (``stairs/stringer_ends.py``).
    stair_head_connection: str = "stringer-head:"
    # An authored column carries the landing framing cut back to its faces
    # (``resolve/stairs/post_cuts.py``) on face-mount hangers, and nothing else.
    carrier_column_categories: frozenset = frozenset({"column"})
    column_hung_categories: frozenset = frozenset({"landing_framing"})
    # A member within this plan angle of its carrier runs ALONGSIDE it and never dies into
    # it, however close its end lands (a joist blocked to a flush beam, a rim on its line).
    parallel_reject_deg: float = 20.0
    # IRC R502.10, sawn lumber: hangers where a header spans more than 6 ft or a tail joist
    # runs more than 12 ft; shorter joints are end-nailed. Engineered decks always hang.
    sawn_header_hanger_over_ft: float = 6.0
    sawn_tail_hanger_over_ft: float = 12.0
    # A hung member's cut end stops short of the carrier centreline by about half the
    # carrier width; this bounds that gap (a 3-ply LVL is ~2.6" of it).
    end_gap_tolerance_in: float = 6.0
    # A member whose underside sits within this of the carrier top is *bearing on* it.
    bearing_seat_tolerance_in: float = 0.5


@dataclass(frozen=True)
class KneeBraceRules:
    """Knee braces are authored one element per *physical* brace, and billed the same way.

    A braced post takes one brace each side only where the beam continues past its post: at
    a beam *end* — every pillar of the balcony, and the common case for a deck — a single
    brace is all that fits in the beam's plane, and a post braced in two directions is two
    braces against two different members. Both are geometry the model already carries, so
    the take-off counts records rather than inferring a multiplier the plan cannot see.
    """

    # Pieces of knee-brace hardware per modeled brace. **Two**: the KBS1Z installation
    # instruction is one connector at EACH END of the brace: "For 2x knee brace, install
    # single KBS1Z on each end (see connection type 2)". The published F1 this catalog
    # records is measured through that pair, so billing one would order half the connection
    # the capacity assumes.
    #
    # It is a property of the hardware family, which is why it lives here beside the bolt
    # count rather than on the element: every brace in every house takes whatever the
    # catalogued part for ROLE_KNEE_BRACE takes.
    #
    # Two is also what a FACE-LAPPED brace (``KneeBrace.foot_lap``) takes, by a different
    # route and to the same number: its foot is bolted rather than strapped, and its head
    # butts an equal-width member, which is ER-280's connection type 1 — "install (2) KBS1Z
    # on each end of brace", both of them at that one end. The count does not move, so this
    # stays one rule; what moves is the BOLT part, and ``anchors.brace_bolt_rows`` splits on
    # it there.
    braces_per_location: int = 2
    # A 2x diagonal is through-bolted at each end — one 1/2" bolt per end. A second bolt per
    # end would split the 2x rather than strengthen the joint, so this is 2, not 4. A lapped
    # brace spends the same two at its foot, where the lap gives them the end distance
    # NDS Table 12.5.1 asks for.
    bolts_per_brace: int = 2


@dataclass(frozen=True)
class UpliftTieRules:
    """The bearing/post hardware that makes the uplift load path continuous.

    Its sibling ``HangerDetectionRules`` recognises a *hung* end; these recognise the ends
    that **bear**, which is every other end in the house and none of the same ones.
    """

    # A rafter roof seats on its rafters; a truss roof seats on the truss. One member per
    # truss (``resolve/framing/roof_gable.truss_member``) makes that one category rather
    # than the heel block it used to have to name: the member's own ends ARE its two
    # bearings, at the plate top, so this ties the right member at the right elevation
    # without the old caveat about top chords crossing the plate a foot up on their way to
    # the overhang. It also ties the two GABLE-END trusses, which had no heel block and so
    # went untied.
    tied_roof_categories: frozenset = frozenset({"rafter", "roof_truss"})
    # Floors tie the joist only. A rim closes the joist ends and a trimmer frames an
    # opening; neither lands on a bearing line of its own.
    tied_floor_categories: frozenset = frozenset({"joist"})
    # A ``JoistSpec.sill_tie`` restrains the concrete wall's top (Minn. R. 1309.0404), so
    # every member ending square on that sill takes one, a trimmer like a joist; a rim lies
    # along a wall, and its corner end is held by the return wall.
    sill_tied_floor_categories: frozenset = frozenset({"joist", "trimmer"})
    # Off: a joist on a wall plate is toe-nailed and pinned by the wall above; storey-to-storey
    # uplift is the band's CS16/LTP4, not a tie per joist (owner, 2026-09-16). Joists on beams
    # (decks) are still tied.
    tie_floor_joists_on_walls: bool = False
    # One tie per bearing joint. Two joists lapping over an interior bearing wall are one
    # joint: the lap is nailed and the tie holds the pair to the plate. Raise this to two
    # for a schedule that ties each member of a lap separately.
    ties_per_bearing: int = 1
    # How far above a support's top face a member's underside may sit and still be bearing
    # ON it. It has to admit the real conditions and reject a third: a birdsmouthed rafter
    # reads its seat, the plate top (``joints/bearing._member_ends``), and a joist landing on
    # a foundation wall sits a 1-1/2" sill plate above the concrete the wall solid stops at.
    # A HUNG member's underside is ~11-7/8" *below* its carrier's top, and the test is
    # one-sided, so no tolerance in this range can confuse the two.
    bearing_seat_tolerance_in: float = 3.0
    # Plan allowance where a support has no width of its own to measure (a beam solid).
    # A wall uses half its own thickness instead, which is the real landing area.
    bearing_plan_tolerance_in: float = 8.0
    # Two member ends closer than this in plan are the same bearing joint.
    coincident_bearing_tolerance_in: float = 6.0
    # One strap per beam end that lands on a post — not the matched pair. See
    # ``uplift.post_beam_strap_rows`` for why, and ``KneeBraceRules`` for the same lesson.
    straps_per_post_beam_joint: int = 1
    # Lateral tie plates along a bottom plate standing on a floor band.
    tie_plate_pitch_ft: float = 4.0
    minimum_tie_plates_per_wall: int = 2
    # A beam that bears on a wall for its WHOLE length has no two ends to tie, so it is tied
    # at a pitch instead. 4' is the rhythm the mudsill anchors, the tie plates and the wall
    # straps already share — three schedules a framer would otherwise have to hold separately.
    # Ends are always tied, so a 36' run at 4' o.c. is ten ties, not nine.
    continuous_bearing_pitch_ft: float = 4.0
    # A beveled ridge plate is screwed down, two per joist bay, staggered between the joists.
    ridge_plate_screws_per_bay: int = 2
    # Below this height a ``Post`` is a squash block, not a column: a short piece filling a
    # joist bay to carry a point reaction down to the concrete. It bears and that is all it
    # does, so it takes no base and no uplift connector. 2'-0" is DCA6-2015 p.10's own
    # threshold — the height above which a deck post needs bracing, i.e. where the industry
    # already says a stick starts behaving like a column. catlin's case is P-M-STRLAND-SE, a
    # 13.4" block under the stair landing's third corner (plan/storeys/main.py).
    blocking_max_height_ft: float = 2.0


@dataclass(frozen=True)
class GableEndTieRules:
    """Ties from a gable-end wall's top plate into the roof framing above it.

    **The gap this closes.** Every other leg of the uplift chain was derived and billed —
    rafter to plate, plate to stud, stud to sill, sill to pour — and the gable end had
    nothing at all. It is the classic out-of-plane wind failure in a house that has
    everything else tied, precisely because no rafter bears on it and so no bearing rule
    ever looks at it.

    A *schedule*, not a design: this says how many ties and where, at a spacing this house
    chose. It reads no wind field and compares nothing against the part's allowable — that
    is ``checks/structural`` work. The joint is lateral, not uplift, which is why the part is
    an LS30 angle (see ``library/hardware.LS30_GABLE_END_TIE``).
    """

    #: Along the gable wall's top plate. 48 in is the house's own module and matches the
    #: pitch ``UpliftTieRules.continuous_bearing_pitch_ft`` already uses along the ridge.
    tie_pitch_ft: float = 4.0
    #: Never fewer than this per gable wall, however short. A gable end with one tie in the
    #: middle is a hinge; both ends have to be caught.
    minimum_ties_per_wall: int = 2
    #: A trussed gable end takes no stud ties; its gable-end truss is held to the plate by
    #: this many LTP4s; uplift is the H2.5A at each heel. The truss carries the gable's
    #: lateral load.
    anchors_per_gable_truss: int = 1
    #: How far above its own top plate a wall must rise before it is a GABLE end rather than
    #: an eave wall. A wall carrying a rafter or truss bears at its plate and rises only the
    #: plate's own thickness; a gable end climbs toward the ridge. 12 in clears a double top
    #: plate plus a rim without catching one.
    minimum_rise_above_plate_in: float = 12.0


@dataclass(frozen=True)
class PartitionDeflectionRules:
    """The SDPW DEFLECTOR schedule at an interior partition's top plate.

    A partition's framing stops a set distance clear of the structure above it
    (``resolve/partition_top.py``) and a Strong-Drive SDPW spans that gap: a polymer sleeve
    holds the plate off the joist or rafter, so the deck deflects onto nothing while the
    wall is still braced laterally against out-of-plane load.

    **A schedule, not a design** — the same footing as :class:`GableEndTieRules`. It says
    how many screws and where; it grades nothing. Simpson DO publish allowables for this
    screw (IAPMO UES ER-192 Table 37, transcribed onto the catalog records) and a maximum
    spacing table with them, but this engine carries no interior-partition out-of-plane
    load to compare either against, so the comparison is not available to be made here.
    Every count below is well inside the published maximum spacing; grading that properly
    is a ``PublishedSpan``, and it is named in ``plans/TODO.md``.

    **The count is one screw per crossing, never a pitch along the plate**, because a screw
    has to land IN something. That splits three ways and the third is a blocking condition
    the model does not carry — see ``takeoff/partition_fasteners.py``.
    """

    #: The gap the sleeve sets, and the gap the plate was actually stopped at
    #: (``resolve/partition.DEFLECTION_GAP_M``). Stated again here because this module may
    #: not import ``resolve`` and because a schedule must be able to say what it assumed.
    #: Simpson define it as "the space between the top surface of the top plate and the
    #: lower surface of the supporting members", and warn that a 0" gap "may result in
    #: unintended loading of the partition wall" — which is the failure this whole rule is
    #: about (C-F-2025TECHSUP p. 100).
    design_gap_in: float = 0.75
    #: Into the supporting member, past the sleeve. **Published, not assumed**:
    #: C-F-2025TECHSUP p. 100 — "Minimum penetration into the supporting member shall be
    #: not less than 1/2 in for the SDPW14312 and SDPW14500. Minimum penetration into the
    #: supporting member for the SDPW19600 shall be not less than 3/4 in. Penetration
    #: length into the supporting member includes the point." One number here, and it is
    #: the LARGER of the two: this house lands on the SDPW19600 (see
    #: :attr:`built_up_plate_limit_in`), and 3/4 in is conservative for the 0.140 in ladder
    #: rather than wrong for it.
    minimum_embedment_in: float = 0.75
    #: One top-plate course, nominal 2x laid flat.
    single_plate_in: float = 1.5
    #: **The number that decides the part.** Simpson publish the SDPW14500's allowables and
    #: spacing "for the built-up top plate (maximum thickness 2-1/4 in) as well as the
    #: single nominal 2x top plate", and the SDPW19600's "for the double 2x top plate and
    #: thinner top plates" (C-F-2025TECHSUP p. 101). A double 2x is 3 in, so it is the 6 in
    #: / 0.195 in screw that is published for it — not the 5 in, which reaches the joint
    #: geometrically and is still the wrong row of the table.
    built_up_plate_limit_in: float = 2.25
    #: Beyond this the joint is not an SDPW joint at all: the 5 in and 6 in screws are
    #: published for gaps up to 1-1/2 in and the 3-1/2 in only to 3/4 in (ER-192 Table 37
    #: reads NA for the SDPW14312 at 1-1/2 in, and "cells with NA represent conditions that
    #: should not be built"). Outside it the row is refused and reported, never billed.
    maximum_gap_in: float = 1.5
    #: Where a crossing's screw stands: in from the plate's LOW edge, the side nearest the
    #: rafter above. A flat plate under a raked member closes toward its low edge, and the
    #: installer drives there. A stated placement, not a published one.
    crossing_edge_distance_in: float = 0.75
    #: How far below the design gap a measured crossing may read and still be that joint —
    #: float slack plus the sub-1/32" a rake accumulates over a 20' wall.
    gap_search_tolerance_in: float = 0.05
    #: Resolved floor-member categories a screw may land in. A trimmer is a joist line of
    #: the deck's own stock; the partition under it is the same joint.
    screwable_floor_categories: tuple = ("joist", "rim", "blocking", "trimmer")
    #: And roof-member categories. A rafter and the ridge/eave blocking between them.
    screwable_roof_categories: tuple = ("rafter", "blocking", "top_chord")
    #: |sin| between the wall axis and the member above, under which the two are PARALLEL
    #: and no crossing exists. ~5 degrees — the same bound ``joints/gable.py`` uses.
    parallel_axis_tolerance: float = 0.09
    #: How much of a parallel member has to stand over the plate before a screw can reach
    #: it. Less than this and the wall is between members, not under one.
    minimum_member_overlap_in: float = 1.0
    #: Along a wall that runs UNDER a parallel member: fencepost both ends, so a 12'-0"
    #: wall at 24" o.c. is seven screws and not six. The house module the tie plates,
    #: mudsill anchors and gable-end ties already share, halved — a top-plate splice is the
    #: joint this rhythm has to catch and it lands on the framing module.
    along_member_pitch_in: float = 24.0
    #: Screws per crossing. One: the plate cannot rotate about it, because the plate is
    #: continuous and caught at every crossing along its run.
    screws_per_crossing: int = 1
    #: ``StructuralRole`` value a wall may not carry and still be a partition, as a STRING.
    #: ``hardware`` is a leaf (``tests/test_package_leaves.py``) and may not import ``model``.
    excluded_structural_role: str = "bearing"


@dataclass(frozen=True)
class TreatedFramingFastenerRules:
    """The treated-framing nail ALLOWANCE (decision #105) — not a nailing schedule.

    Read off IRC Table R602.3(1): 3 nails at each end of a stick (joist to sill or top plate,
    toe nail, 3-8d; rim to joist, end nail), built-up plies face nailed in 2 rows at 16" o.c.
    (built-up headers, item 6). A treated sill that IS a wall's bottom plate takes each stud
    landing on it end nailed (stud to bottom plate, 2-16d); one under a floor takes the rim or
    blocking toe nailed at 6" o.c. plus 3 per joist end bearing on it. A connector-hung end
    overlaps its hanger's nails.
    """

    nails_per_end: int = 3
    ply_interface_rows: int = 2
    ply_nail_spacing_in: float = 16.0
    sill_stud_end_nails: int = 2
    sill_rim_toenail_spacing_in: float = 6.0
    sill_joist_categories: frozenset = frozenset({"joist", "sister_joist", "trimmer"})
    # Fastened elsewhere: girts, their blocks and closures (TLOK), and the boards a stair
    # wears (finish nailing). Stair spacers are excluded by connection, not category.
    excluded_categories: frozenset = frozenset({
        "strapping", "truss_block", "truss_blocking", "furring",
        "riser", "tread", "winder", "stair_subdeck", "stair_skirt", "stair_soffit"})
    # The construction-return kind a sill plate is resolved as.
    sill_return_kind: str = "bearing_plate"


@dataclass(frozen=True)
class HardwareTakeoffConfig:
    """The complete rule set behind :func:`typehaus.takeoff.hardware_takeoff`."""

    exterior_insulation_fasteners: ExteriorInsulationFastenerRules = field(
        default_factory=ExteriorInsulationFastenerRules)
    exposed_fastener_cladding: ExposedFastenerCladdingRules = field(
        default_factory=ExposedFastenerCladdingRules)
    sill_plate_anchors: SillPlateAnchorRules = field(default_factory=SillPlateAnchorRules)
    wall_ties: WallTieRules = field(default_factory=WallTieRules)
    hanger_detection: HangerDetectionRules = field(default_factory=HangerDetectionRules)
    knee_braces: KneeBraceRules = field(default_factory=KneeBraceRules)
    uplift: UpliftTieRules = field(default_factory=UpliftTieRules)
    gable_end_ties: GableEndTieRules = field(default_factory=GableEndTieRules)
    partition_deflection: PartitionDeflectionRules = field(
        default_factory=PartitionDeflectionRules)
    treated_framing: TreatedFramingFastenerRules = field(
        default_factory=TreatedFramingFastenerRules)
    # The construction-return take-off category that marks a wood sill plate on concrete.
    sill_plate_takeoff_category: str = "pt-sill-plate"


DEFAULT_HARDWARE_TAKEOFF_CONFIG = HardwareTakeoffConfig()
