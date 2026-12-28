"""Foundation & structural elements (#27 — schema in M1, sheets in M3)."""

from __future__ import annotations

from typing import Literal

from pydantic import model_validator

from typehaus.model.base import Element, HausModel
from typehaus.model.column_top import ColumnTop
from typehaus.model.drain_column import DrainColumn
from typehaus.model.elements import PlanSide, Wall
from typehaus.model.enums import ConnectorKind, RailingKind
from typehaus.model.post_joints import BoltedSaddle, CastInAnchor
from typehaus.model.rebar import ReinforcementSpec
from typehaus.model.refs import FaceRef, HeadConnector, InServiceMoisture, PublishedSpan
from typehaus.model.registry import register_constructor, register_element
from typehaus.model.snow_retention import SnowRetentionSpec
from typehaus.model.srw_chart import SrwChartSection
from typehaus.model.surface_mount import SurfacePostMount
from typehaus.quantities import Length, Point2D, inch

#: How a handrail end is finished (R311.7.8.2): see ``Railing.start_termination``.
RailTermination = Literal["wall_return", "newel", "safety_terminal", "open"]


class SrwDrainageZone(HausModel):
    """Free-draining aggregate the maker specifies behind the unit (AB's "wall rock").

    Graded as the near-heel part of a two-zone trial wedge (``engineering/srw_gravity``);
    ``width`` is measured square to the face, ``source`` names the page for both numbers.
    """

    width: Length
    friction_angle_deg: float
    source: str


class SegmentalWallSpec(HausModel):
    """A dry-stacked segmental retaining-wall unit, as its maker publishes it.

    Every field is a number off a product sheet, and ``source`` names the sheet. Absent
    fields are not defaulted: the calculation says what it used instead and why.
    ``published`` is a chart row the maker publishes for this unit; it is REFUSED in code
    unless its guards are answered (drainage layer, batter, cap, no taller wall within 2H),
    and even then it corroborates the free body, never replaces it.
    """

    #: The product literature — document, edition, page.
    source: str
    #: Face batter from vertical, degrees (the unit's setback per course). None = unstated.
    batter_deg: float | None = None
    #: Unit depth, face to tail. None = the assembly's STRUCTURE layer thickness.
    unit_depth: Length | None = None
    #: In-place unit weight including any core infill, pcf.
    unit_weight_pcf: float | None = None
    #: The maker's course-to-course interface shear capacity, lb/ft of wall.
    interface_shear_lb_per_ft: float | None = None
    #: The cap unit, as the maker names it. A published chart assumes one.
    cap: str | None = None
    #: A published gravity-wall chart row for this unit — see the class docstring.
    published: PublishedSpan | None = None
    #: The section that row assumes (cap, buried course, wall rock, drain, compaction). A wall
    #: carrying it takes the chart path (``engineering/srw_chart``), not an engineered item.
    chart: SrwChartSection | None = None
    #: The drainage aggregate behind the unit. None = the native soil is at the face.
    drainage_zone: SrwDrainageZone | None = None


class EndRestraint(HausModel):
    """Partial rotational fixity a spanning member's monolithic end joints deliver.

    One scalar: ``fixity`` is α in ``M_end = α wL²/12`` — 0 is a simple span, 1 fully fixed.
    It is a CLAIM the author derates from ``elastic_fixity``, an estimate of what the joint
    would give elastically; the engine grades the claim and prints both.

    **A calculation may credit this for SERVICEABILITY only.** Strength stays graded at
    α = 0, so a joint softer than claimed costs deflection and never capacity — which is what
    makes an authored stiffness safe to read at all. What the fixity ADDS (the negative
    moment, and what the support receives) is graded at the claim and again at
    ``elastic_fixity``, so the support is never asked to be stiffer than it is graded for.

    ``effective_width`` is how wide a band of the support the end moment spreads over
    (``b + 2t`` for a beam framing into a wall). ``source`` names the hand-worked section.
    """

    fixity: float
    elastic_fixity: float | None = None
    effective_width: Length | None = None
    source: str | None = None


@register_element
class FoundationWall(Wall):
    """A Wall in every structural sense, distinguished by kind.

    Carries explicit top/bottom elevations for the walkout/sunken-garden condition."""

    top_elevation: Length | None = None
    bottom_elevation: Length | None = None
    # Height of backfill retained against this wall with no balancing fill on the other side —
    # the span IRC Table R404.1.2(1) is indexed on. Authored only where the derived value
    # (grade down to the footing) is not the real condition: a wall backfilled part way, or
    # one with a slab bearing against its inside face. Left None it is derived — see
    # checks/structural/foundation.py.
    unbalanced_fill: Length | None = None
    #: The side the retained soil stands on, as a plan word (project north): where an
    #: off-centre footing's heel is. None takes the outdoor side of the closed wall loop the
    #: wall is part of; a straight or L-shaped yard wall has no loop and states it here. The
    #: assembly's own faces do not read it.
    retained_side: PlanSide | None = None
    # An engineer's design for this wall, verbatim. Same escape hatch as Door.header_spec:
    # an authored spec IS the design, so the prescriptive table stops applying and the check
    # reports PASS citing it rather than FAIL demanding what is already in hand.
    engineering_spec: str | None = None
    # The vertical reinforcement actually specified for this wall, verbatim — e.g.
    # '#6 @ 38" o.c.'. IRC Table R404.1.2(8) answers what a wall NEEDS; this records what it
    # HAS, and the check compares them. Left None where the table's cell reads NR, since
    # there is nothing to record.
    vertical_reinforcement: str | None = None
    #: The steel this pour actually contains, STRUCTURED — the graded input wherever it is
    #: authored. See :class:`~typehaus.model.rebar.ReinforcementSpec`; the free-text field
    #: beside it stays for the drawing, and ``integrity.reinforcement_spec_agrees`` raises an
    #: ERROR where the two disagree.
    reinforcement: ReinforcementSpec | None = None
    # Whether the wall is permanently braced top and bottom — a slab or footing key at the
    # base, a floor diaphragm at the head. This is not a detail, it is the precondition for
    # the whole prescriptive path: IRC Table R404.1.2(8) presumes it (footnote g), and
    # R404.1.1 sends a wall retaining more than 48" WITHOUT it to an engineered design, as
    # R404.4 does for a free-standing retaining wall. Unauthored, a wall retaining 4' or more
    # is UNKNOWN rather than assumed braced — the assumption is the unsafe direction.
    #
    # ``"base"`` is a THIRD state and not a flavour of ``"unsupported"``: restrained against
    # translation at the base, free at the top. It is what a retaining wall standing in a
    # closed loop of cast concrete has — the sunken garden's court, where the two side walls
    # face each other across a strut and their thrusts cancel through it. It must NEVER reach
    # Table R404.1.2(8): footnote g's presumption is bracing top *and* bottom, and a
    # base-only wall falling through to the table would collect a prescriptive PASS with no
    # engineering behind it at all. ``checks/structural/foundation.py::_grade_one`` routes it
    # to the R404.4 handoff beside ``"unsupported"``, and it stays in
    # ``engineering/retaining_wall``'s suite.
    lateral_support: Literal["top_and_bottom", "unsupported", "base"] | None = None
    # The tag of the element that closes the base restraint — for ``lateral_support="base"``,
    # the cross-member whose presence makes the loop a loop and whose removal breaks it.
    #
    # **Authored, never derived** (``*_ref`` is the repo convention), and the pair is checked
    # both ways: a ``"base"`` wall without this ref, or this ref without ``"base"``, is a
    # half-authored claim, and a half-authored claim is the shape a free pass arrives in.
    # Naming it does not GRANT the restraint either — ``engineering/retaining_system`` goes
    # and verifies that the named element is a real member of the same closed structural loop
    # and reports INCOMPLETE when it is not.
    base_restraint_ref: str | None = None
    #: What a segmental (SRW) unit wall is built of — the inputs `engineering/segmental_wall`
    #: reads off the product literature. None on every cast wall.
    srw: SegmentalWallSpec | None = None
    #: Partial end fixity a SPANNING wall (a grade beam) gets from monolithic end joints.
    #: None is the honest default and means a simple span. Credited for serviceability only.
    end_restraint: EndRestraint | None = None
    #: A SPANNING wall carrying a masonry wythe: how far the drawing lets that wythe be set
    #: off its modelled bearing line. The veneer beam grades its torsion at the modelled
    #: eccentricity PLUS this, so the tolerance printed is the one the record holds to.
    bearing_tolerance: Length | None = None


class CrushedStoneSpec(HausModel):
    """The stone a crushed-stone footing is built of — 2024 IRC R403.4.1's requirements.

    **One field per requirement, and that is the point.** R403.4.1 states five separate
    things about the material and its placement, and a checker has to answer each of them
    by name. Rolling them into one ``aggregate`` string the way ``FootingBedding`` does
    would mean reading a gradation out of a substring, which is guessing — the very reason
    ``FootingBedding.non_frost_susceptible`` exists as its own boolean beside that string.

    The defaults ARE R403.4.1's own numbers, so an author who states nothing states the
    code minimum and the check grades it as such. An author who states something weaker is
    then visible, which is the only reason a defaulted field is worth having here.
    """

    #: "shall meet ASTM C33" — the gradation standard, named rather than described.
    gradation: str = "ASTM C33"
    #: "the maximum size stone not to exceed 1/2 inch".
    max_size: Length = inch(0.5)
    #: "the minimum stone size not to be smaller than 1/16 inch".
    min_size: Length = inch(1.0 / 16.0)
    #: "shall be angular in nature".
    angular: bool = True
    #: "shall be free from organic, clayey or silty soils".
    free_of_fines: bool = True
    #: "consolidated using a vibratory plate in not greater than 8-inch lifts". Two fields,
    #: because they are two things that can be wrong: an 8" lift tamped by boot is not this,
    #: and neither is a vibratory plate run over 18" of stone at once.
    lift_thickness: Length = inch(8)
    consolidation: str = "vibratory plate"


@register_element
class Footing(Element):
    """Strip/spread footing auto-following its parent's geometry (→ IfcFooting)."""

    under: str  # wall or post tag
    width: Length  # the diameter where ``plan_shape`` is "round"
    depth: Length
    #: Under a post: a formed square, or a round one (an augered bell). Ignored under a wall.
    plan_shape: Literal["square", "round"] = "square"
    #: What the footing is MADE OF. "crushed_stone" is 2024 IRC R403.5, which
    #: permits a consolidated crushed-stone
    #: footing under a NONRETAINING cast-in-place foundation complying with R404.1.3 — the
    #: stone itself specified by R403.4.1 and sized by Table R403.4. It is a discriminator
    #: on ``Footing`` rather than a new element class ON PURPOSE: a stone footing is still
    #: a footing, it is still under a wall, it still has a width and a depth and a bearing
    #: plane, and every one of the six ``isinstance(el, Footing)`` consumers must keep
    #: seeing it. A parallel class would have dropped nine elements out of all of them
    #: silently. It is not ``FootingBedding`` either: that is a bearing-PREP annotation
    #: with no width, no reinforcement and no assembly, which never carries a load path.
    material: Literal["concrete", "crushed_stone"] = "concrete"
    #: The stone, when ``material`` is "crushed_stone". Unset on a stone footing means the
    #: author named no stone, which ``code.R403_5_crushed_stone_footings`` reports rather
    #: than filling in — R403.4.1 is a specification and an unspecified stone meets none of
    #: it. Ignored on a concrete footing.
    stone: CrushedStoneSpec | None = None
    #: The wall it carries is placed in the SAME pour: no cold joint at the footing top. A
    #: claim the house makes and the crew owes (an STHD's embedment may then run on into the
    #: footing, C-C-2026 p. 66). ``False``: a cold joint, as every stem is formed.
    cast_with_wall: bool = False
    #: The steel this pour actually contains. Unset means this model does not say — which
    #: for a footing is the ordinary case and a legal one: ACI 318-19 §14.1.4 permits PLAIN
    #: concrete in a footing (unlike §14.1.5 for a column), so a missing spec grades as plain
    #: and reports OK or OVER rather than INCOMPLETE.
    reinforcement: ReinforcementSpec | None = None

    # What the strip is made of. Unset stays "plain concrete" — the resolved solid carries
    # no assembly, ``structural_solids_takeoff`` groups it bare and prices it out of
    # ``vocabulary/trades``' hardcoded category row, and nothing moves. That is right for most
    # footings and wrong for the one that matters: an insulated footing form (EPS faces
    # around a concrete core) is the FPSF answer to a shallow-cover condition.
    assembly: str | None = None
    # What the strip is centred on. "axis" — the parent wall's raw node line — is the
    # historical behaviour and stays the default. It is only right where the wall is
    # centred on its own axis; under an ``alignment=face(...)`` wall the section sits to
    # one side of the node line, and a strip centred there runs out from under it. "wall"
    # centres on the midline of the *resolved* layer band instead, which is the wall the
    # concrete is actually poured as, giving a symmetric toe either side.
    center_on: Literal["axis", "wall"] = "axis"
    #: Signed displacement of the footing's centre off the line ``center_on`` picks, square
    #: to the wall, **in the resolver's own frame**: positive along the LEFT-hand normal of
    #: the wall's ``start_node`` -> ``end_node`` direction, which is the same ``left``/
    #: ``right`` frame ``resolve/geometry.rect_between`` already lays the strip out in.
    #:
    #: **What it is for.** A retaining wall's footing is not a bearing footing: the toe and
    #: the heel do different jobs, and the width that fixes one is rarely the width that
    #: fixes the other. A centred strip is the wrong shape for both and the only shape this
    #: model could state — so the sunken garden's court could buy eccentricity margin only
    #: by growing its footings symmetrically, which walks the OUTBOARD edge into the raised
    #: garden's apron. With an offset the same concrete goes where it is free: 6" toward the
    #: court, toe 4'-0" / heel 3'-0", outboard edge exactly where the 7'-0" strip left it.
    #:
    #: Ignored for a post-hosted footing, which has no axis to be square to.
    #:
    #: The frame is geometric and deliberately not structural: it says which way, not which
    #: side is the toe. ``engineering/retaining_basis._geometry`` resolves toe from heel with
    #: ``FoundationWall.retained_side``, else the storey's winding, and refuses (INCOMPLETE)
    #: rather than guess where an offset is authored and neither answers.
    offset: Length | None = None
    #: How far the strip runs on past its wall's ``start_node`` / ``end_node``, along the
    #: axis (negative trims). For a bearing point beyond the host's own run — a jamb pack at
    #: the end of a framed wall that has no footing of its own. Ignored under a post.
    start_extension: Length | None = None
    end_extension: Length | None = None
    # Where the underside bears, for a footing that does NOT hang off the thing above it.
    # A strip footing's top follows its wall's bottom and a post-hosted spread footing's
    # top was pinned to the storey datum, which is right for a pad poured in the same lift
    # as the slab and wrong for the other way a column gets founded: an augered shaft with
    # a belled base, where the bell bears at frost depth and the sonotube above it simply
    # gets longer. That was inexpressible — the only way to reach 42" was ``depth=42"`` at
    # the *bell's* width, which draws a 30"x30"x42" prism and bills 1.41 cy where 0.20 cy
    # of extra shaft gets built. ``Pad`` has carried exactly this field for exactly this
    # reason ("at frost depth, typically"); a Footing under a Post now can too. The hosted
    # Post follows, because ``_resolve_post`` reads its support's top — so authoring this
    # means also lengthening the post by the same amount, or its top leaves its beam.
    #
    # Ignored for a wall-hosted footing: there the wall's underside IS the datum, and two
    # sources for one elevation is how they disagree.
    bottom_elevation: Length | None = None


@register_element
class Pad(Element):
    """Isolated pad / thickened slab (→ IfcFooting)."""

    outline: tuple[Point2D, ...]
    thickness: Length
    bottom_elevation: Length | None = None
    #: The steel this pour actually contains. Unset means this model does not say — which
    #: for a footing is the ordinary case and a legal one: ACI 318-19 §14.1.4 permits PLAIN
    #: concrete in a footing (unlike §14.1.5 for a column), so a missing spec grades as plain
    #: and reports OK or OVER rather than INCOMPLETE.
    reinforcement: ReinforcementSpec | None = None

    # What the pad is made of — the same field, and the same "unset stays plain concrete"
    # default, that ``Footing`` above carries. A Pad had no way to name an assembly at all
    # until 2026-09-03, which meant it had no way to name a MIX: ``resolve/concrete``
    # reaches a ConcreteSpec through the assembly's structure layer, so every Pad in every
    # house returned None, fell back to the presumptive f'c, and was invisible to
    # ``structural.concrete_mix_matches_exposure`` no matter what the house authored. A pour
    # this model cannot describe is a pour it cannot grade.
    assembly: str | None = None
    #: The pours this one is cast MONOLITHICALLY with — footing, slab or foundation-wall
    #: tags, placed in the same excavation on the same plane at the same time.
    #:
    #: ** THIS IS THE ONE THING A `Pad` COULD NOT SAY, AND IT IS WHY SOME BASES HAD TO STAY
    #: `Footing`. ** A Pad's whole premise is that it stands alone in the soil with its own
    #: bearing area under its own column, which is what `structural.concrete_interference`
    #: grades it as: anything an isolated pour shares volume with is a collision, because
    #: nothing was ever going to be poured with it. A pier base cast against the building's
    #: strip footing breaks that premise without being a defect — it is ordinary
    #: construction, and the lap is the joint rather than a clash.
    #:
    #: **Empty is not "no lap allowed", it is "nobody has declared one"**, and that is the
    #: conservative default on purpose: a pad that laps something it has not named is still a
    #: FAIL, so this field cannot be used by accident and cannot silence a real collision. It
    #: is a CLAIM about how the concrete is placed, and it carries obligations the check
    #: prints rather than grades: that the pour really is monolithic (ACI 318-19 Table
    #: 22.9.4.2 credits shear friction at 1.4λ for concrete placed monolithically against
    #: 0.6λ for an unroughened cold joint), and that reinforcement runs continuous through
    #: the intersection where there is any (§14.1.4(a)).
    #:
    #: ** IT BUYS NO BEARING AREA BY ITSELF, AND SINCE 2026-09-19 THAT IS A DIFFERENT
    #: SENTENCE FROM "IT NEVER CAN". ** This paragraph used to end "that is a seal's work"
    #: and stop, which read as a refusal in principle. What it was actually refusing is the
    #: SIDE EFFECT: declaring a lap must not quietly make every other pad in the house
    #: eligible for weaker checks. ``structural.deck_footing_size`` still reads this pad's
    #: OWN outline and nothing else, because IRC R403.1.1 sizes a pier footing on "the
    #: tributary load and allowable soil pressure" — an independent area calculation granting
    #: no credit from a neighbour, and the IRC is silent on overlapping footings entirely.
    #:
    #: The union becomes creditable in exactly one place and only under an explicit second
    #: claim, ``resists_base_moment`` below: ``engineering/column_base.py`` will then grade
    #: the pour as the COMBINED footing it is (ACI 336.2R's own definition, ACI 318-19
    #: §13.3.4), with eccentricity, bearing and overturning computed on the union's real
    #: area, centroid and section modulus. §13.3.4.3's actual bite is the UNIFORM-pressure
    #: assumption, and nothing here makes one: the distribution is the rigid-body linear one,
    #: and where the resultant leaves the union's kern the record refuses to publish a
    #: pressure at all rather than extrapolating a trapezoid past where it describes
    #: anything.
    #:
    #: ** A POUR NAMED HERE HAS TO BE CONCRETE, AND ON THIS HOUSE ONE OF THEM STOPPED BEING
    #: SO. ** ``Footing.material`` is a discriminator, and catlin's nine garage strip footings
    #: were retyped to consolidated crushed stone (IRC R403.5) on 2026-09-15 — four days
    #: after three pier pads declared they were cast monolithically with them. Stone cannot be
    #: cast with anything. The combined-footing path refuses any named pour that is not
    #: concrete, by name, rather than quietly adding its area.
    #:
    #: It is deliberately not on `Footing`: a Footing that carries a wall is already out of
    #: this check's scope through `under`, and a wall-less one that is cast with something
    #: else is a Pad by any other name.
    cast_with: tuple[str, ...] = ()
    #: ** THE CLAIM THAT THIS PAD, AND NOT THE BURIED SHAFT, IS WHAT TURNS THE COLUMN'S BASE
    #: MOMENT AROUND. ** An embedded shaft and a spread base are ALTERNATIVE load paths for
    #: one moment, never additive ones: a shaft that turns in soil sheds its moment into
    #: lateral bearing along its buried length, and a pad resists by bearing precisely because
    #: the shaft above it does not. Adding them counts the same moment twice, and the split
    #: between them is a soil-structure stiffness problem this engine does not solve.
    #:
    #: So ``engineering/column_base.py`` grades ONE of them and reports the other as evidence,
    #: and this field is what chooses — never the engine, and above all never whichever of the
    #: two happens to pass. Unset (the default) grades the embedment, which is what a column
    #: standing in open ground on a small pad actually has. Set, it grades the spread
    #: mechanism on this pad's footprint, or on the union with everything ``cast_with`` names
    #: where those pours resolve and are concrete.
    resists_base_moment: bool = False



class DrainTile(HausModel):
    """Drain-tile product spec for a FootingBedding — what the bare ``drain_tile: bool``
    cannot say: pipe size/material, sock, and where the run discharges. A detail slice
    and the take-off read this; the bool keeps meaning merely "one exists"."""

    diameter: Length
    material: str = "perforated corrugated HDPE"
    sock: bool = True  # filter-fabric sock over the perforations
    discharge: str | None = None  # "daylight" | "sump" | free-text run note
    # The washed-rock surround the tile floats in. Optional because a bedding that only says
    # "there is a tile" is a legitimate level of detail; when authored, the perimeter-drain
    # detail draws these instead of the pinned reference dimensions it had to inline while
    # the model had nowhere to put them (``emit/draw/detail_components/config.py``).
    rock_width: Length | None = None
    rock_depth: Length | None = None


@register_element
class FootingBedding(Element):
    """Excavation/bedding prep beneath a strip Footing — or beneath a wall that has none.

    Digs an extra ``undercut`` below the host's underside for a seated washed-stone
    bed on non-woven geotextile (no-slip) with a drain tile — breaks direct footing-to-wet-
    clay contact (thermal loss) and drains the bearing surface. ``perimeter_insulation``
    continues the foundation wall's exterior rigid foam down over the footing sides;
    ``cast_foam_in_aggregate`` optionally casts foam into the stone itself for a further
    thermal cut. Never resizes/moves the host — an annotation + bearing-prep record.

    ``host_ref`` names a Footing, or a FoundationWall that is founded on the bed itself:
    a dry-stacked SRW retaining wall beds its base course straight onto a compacted
    levelling pad and has no concrete under it at all. Both cases are the same excavation
    and the same order of stone, which is why they are the same element and not two.
    """

    host_ref: str  # Footing tag, or FoundationWall tag for a wall founded on the bed
    undercut: Length  # additional depth dug below the host's underside
    # Band width for a wall-hosted bed, which a levelling pad runs wider than the block it
    # carries (6" past each face is the usual SRW rule). ``None`` beds the host's own
    # footprint, which is always what a footing-hosted bedding wants.
    width: Length | None = None
    aggregate: str = "ASTM C33 #57 washed crushed stone"
    #: How the crew prepares the ground and places the stone, printed on the foundation sheet
    #: after the bed's marks. ``None`` prints nothing: the sheet never invents a method (#218).
    placement: str | None = None
    # Is that aggregate section non-frost-susceptible? NFS is a *gradation* claim — under
    # an ASTM D422 sieve analysis, less than 6% by mass passing the #200 sieve — and it is
    # authored here rather than derived, because ``aggregate`` above is free text and
    # reading a soil classification out of a substring is guessing (the same reason
    # ``emit/draw/elevation_finish._recipe_for`` wants two authored fields instead of one
    # string to match on). ``None`` therefore means nobody has stated it, and an unstated
    # section counts for nothing.
    #
    # It matters because ASCE 32 treats a *well-drained* NFS layer's thickness as counting
    # toward the design frost depth — soil replacement — and IRC R403.1.4.1 admits a
    # foundation "constructed in accordance with ASCE 32" as one of its listed
    # frost-protection methods (MN Rules 1309.0403 keeps it). So a footing whose concrete
    # stops short of frost depth can still be protected, by the stone under it reaching
    # down instead. ``structural.frost_depth`` counts a section only where this is True
    # *and* the bed drains — by its tile, into its own soakaway course, or through
    # continuous stone into a soakaway bed it names (``discharge_ref``). An undrained NFS
    # layer is not what ASCE 32 describes.
    non_frost_susceptible: bool | None = None
    #: Internal friction angle of the compacted section, degrees, from a named source. A
    #: segmental wall slides at tan φ of the weaker of this and the ground under it
    #: (``engineering/segmental_wall``); ``None`` falls back to IBC Table 1806.2's coefficient.
    friction_angle_deg: float | None = None
    geotextile: bool = True
    drain_tile: bool = True
    # Optional product spec for the tile above; None keeps the bool's bare annotation.
    drain_tile_spec: DrainTile | None = None
    #: Where a PIPELESS bed's stone lets go (``drain_tile=False``): the tag of a soakaway bed
    #: its stone is continuous with. Open-graded stone is its own drain; ``drainage.tile_lead``
    #: checks the continuity, and it is the drainage ``structural.frost_depth`` reads for a
    #: bed with no tile and no course. A tiled bed names its outlet on the tile instead.
    discharge_ref: str | None = None
    perimeter_insulation: Length | None = None
    cast_foam_in_aggregate: bool = False
    #: A flood course: more stone BELOW the drained section, "allowed to flood". It stores
    #: water while the soil takes it and is NEVER counted as frost section — ``undercut``
    #: stays the drained section ``structural.frost_depth`` reads. ``None`` = no course.
    soakaway_depth: Length | None = None
    #: Void fraction of the stone (#57 washed ~0.40). Storage is unknown without it.
    void_ratio: float | None = None
    #: Native soil's saturated infiltration rate under the course, in/hr (the RainGarden
    #: precedent), and whether it was ``"presumed"`` from a soil class or ``"measured"``.
    infiltration_in_per_hr: float | None = None
    infiltration_basis: str = "presumed"
    #: What feeds the course, and where it spills when full — Drywell's fields, legal only
    #: with a ``soakaway_depth`` or on a pipeless bed draining into one (``discharge_ref``):
    #: that bed's stone is the course's own body. ``overflow_invert`` is the lip.
    inlet_refs: tuple[str, ...] = ()
    overflow_ref: str | None = None
    overflow_invert: Length | None = None
    #: Free-draining stone against the host wall's soil face (``resolve/wall_column.py``).
    wall_column: DrainColumn | None = None


@register_element
class FrenchDrain(Element):
    """A stone-filled interceptor trench with a tile in it, on an authored plan path.

    Distinct from the tile a :class:`FootingBedding` runs: that one is *derived* from the
    excavation it sits in and always follows a footing, while this is a run somebody put
    where the water goes — across a slope, along a retaining wall, out to daylight. It is
    what the code below grade drains *to* rather than part of a bearing detail.

    ``invert`` is the trench floor at the run's start; the round tile inside follows its
    fall on the same stone bedding allowance as footing tile. ``discharge_ref`` names
    where it lets go — a ``Drywell``, a
    ``Sump``, or nothing when it daylights.
    """

    path: tuple[Point2D, ...]  # plan centreline, start → discharge end
    invert: Length             # trench floor elevation AT THE START of the path
    trench_width: Length
    trench_depth: Length
    tile: DrainTile | None = None
    discharge_ref: str | None = None
    #: The trench floor at the **discharge end**, where the run has fall. ``None`` means the
    #: run is authored dead level, which is what every french drain in this engine was until
    #: 2026-09-14 — ``invert`` was one scalar and the resolver extruded the whole trench at
    #: it. A level interceptor is a real thing and stays legal; what was not legal, and was
    #: unsayable, is a run that falls, which is most of them.
    #:
    #: Below ``invert`` is downhill. The pair is authored rather than a slope because an
    #: invert is a survey quantity and a slope is a consequence of two of them: authoring the
    #: slope makes the far end a derived number nobody can shoot, and the far end is exactly
    #: what has to match whatever it discharges into.
    end_invert: Length | None = None
    #: Where this run lets go when its **primary** receiver cannot take the water — a well
    #: that has filled, a frozen outlet, a pump with no power. ``None`` means there is no
    #: fallback, which is a legitimate design and an answerable question; it is not the same
    #: fact as ``discharge_ref``, and one field could never carry both.
    overflow_ref: str | None = None
    #: The elevation at which that fallback engages: the lip water has to reach before it
    #: goes the other way. ``None`` with an ``overflow_ref`` set means the fallback is at the
    #: run's own invert — the two share a level and water takes whichever it finds.
    overflow_invert: Length | None = None

    @property
    def falls(self) -> bool:
        """True where the run has an authored fall. A level run is not a broken one."""
        return self.end_invert is not None


@register_element
class Drywell(Element):
    """An aggregate-filled soakaway: a hole that takes water faster than it arrives.

    Where a :class:`FrenchDrain` moves water sideways, a drywell holds it while the soil
    takes it, which is why it is a volume (diameter × depth of stone) rather than a run. Its
    ``inlet_refs`` name what feeds it — leaders, french drains, a footing's tile.
    """

    position: Point2D
    diameter: Length
    depth: Length  # of stone, measured down from the top of the well
    aggregate: str = "ASTM C33 #57 washed crushed stone"
    geotextile: bool = True  # fabric-wrapped, or the surrounding soil silts the voids shut
    inlet_refs: tuple[str, ...] = ()
    # Top of stone. A soakaway is dug from the ground, not from a floor, so this defaults to
    # site grade rather than to the storey datum — a drywell outside the garage authored on
    # the basement storey would otherwise start at the basement floor.
    top_elevation: Length | None = None
    #: Where the water goes when the well is **full** — the thing a soakaway has no answer
    #: for on its own. A drywell's whole design is that the soil takes water faster than it
    #: arrives; when it does not, the water backs up through whatever stone is connected to
    #: it and leaves by a route nobody drew. Naming the route is the difference between a
    #: fallback and a hope.
    overflow_ref: str | None = None
    #: The elevation the well has to fill to before that fallback engages. Defaults to the
    #: top of stone, which is where a full well is.
    overflow_invert: Length | None = None


@register_element
class Post(Element):
    """A point structural member (→ IfcColumn)."""

    position: Point2D
    size: str = "6x6"
    height: Length | None = None
    # Tag of what the post bears on — a pad/footing/slab, or a wall the post stands on top
    # of (the balcony pillars bear on the masonry porch railing). Unset hangs the post's
    # top at its storey datum instead.
    supported_by: str | None = None
    assembly: str | None = None  # optional finish assembly (e.g. paint) for render/IFC material
    # Tag of the wall this post deliberately stands *inside* — the suite's tudor timbers
    # sit in W-S-W3's stud line, proud to the drywall face. The framer cuts the plates and
    # studs around such a post, a joint the box IR cannot express, so
    # ``structural.member_interference`` clears the post against exactly this wall's
    # framing and no other. Authored, never guessed (same doctrine as flush-framed beams):
    # a post that merely crashes into a wall it never named is still reported.
    #
    # The field is **geometric and only geometric**. It does not say the post's base joint is
    # developed by the wall: a post standing in a stud line on an authored base still buys its
    # own part and is still graded for its uplift link (the breezeway canopy columns stand in
    # W-BW-SCREEN *and* on ABU66SS over cast piers). Consumers key that exemption on the
    # joint — ``tags_covered_by`` — never on this field alone.
    # ``supported_by`` naming the same wall: studs ADDED to it, standing on its uncut sole.
    within_wall: str | None = None
    # Tag of the Equipment this post is a stand leg under (a heat pump's stand), and the
    # ``Product`` the stand is, whose ``rated_load_lb`` is held against the type's ``weight_lb``.
    carries: str | None = None
    product_ref: str | None = None
    # The reinforcing cage in a CAST post, verbatim — e.g. '(4) #5 vertical, #3 ties @ 10"
    # o.c.'. Same contract as FoundationWall.vertical_reinforcement (records what the member
    # HAS, so a check can compare it against what the code requires), but **the spec shape is
    # different and deliberately so**: a wall's bars are stated as a SPACING because the wall
    # is billed per foot of length, while a column's are stated as a COUNT because the cage
    # is a discrete thing that either has four bars in it or does not. ACI 318-19 §10.6.1.1
    # bounds the count (0.01Ag to 0.08Ag) and §10.7.3.1 sets its floor at four within
    # circular ties, and neither question can be asked of a spacing.
    #
    # Left None on a wood post, where it means nothing, and on a plain cast PEDESTAL, which
    # ACI 318-19 §14.1.3(d) permits to have no steel at all. Left None on a cast COLUMN it is
    # not a silence the engine may fill: §14.1.5 does not permit a plain concrete column at
    # any stress, so ``engineering/deck_post.py`` reports INCOMPLETE naming this field rather
    # than assuming a sonotube "probably" has bars in it.
    vertical_reinforcement: str | None = None
    #: The steel this pour actually contains, STRUCTURED — the graded input wherever it is
    #: authored. See :class:`~typehaus.model.rebar.ReinforcementSpec`; the free-text field
    #: beside it stays for the drawing, and ``integrity.reinforcement_spec_agrees`` raises an
    #: ERROR where the two disagree.
    reinforcement: ReinforcementSpec | None = None
    #: ** THE OWNER'S §1806.3.4 CALL, IN THEIR OWN WORDS. ** IBC 2018 §1806.3.4 permits an
    #: isolated pole's lateral bearing to be DOUBLED where the structure "is not adversely
    #: affected by a 1/2-inch motion at the ground surface due to short-term lateral loads".
    #: Whether half an inch of sway at grade harms what stands on THIS column is a judgement
    #: about the structure above and never a soil property, so ``engineering/column_base.py``
    #: refuses to make it: it runs §1807.3.2.1 at ``S1`` and at ``2 S1`` and reports
    #: INCOMPLETE wherever the two ends disagree. This field is how a house answers, and it
    #: is shaped on ``Pad.resists_base_moment`` above — it CHOOSES, and it is never the
    #: engine choosing, and above all never whichever of the two happens to pass.
    #:
    #: ** PROSE, NOT A BOOL, AND AN EMPTY ONE IS REFUSED. ** A claim that makes a demand
    #: smaller has to be graded or it is not a claim, and the failure mode a bare flag has is
    #: the stale declaration: set once against a structure that has since changed, carrying
    #: nothing a reader could use to notice. The basis states what tolerates the motion and
    #: on whose statement, and ``column_base`` prints it into the citation — a reader may
    #: never see a passing embedment without learning §1806.3.4 was invoked and why.
    #:
    #: ** WHAT THE ENGINE STILL GRADES. ** §1806.3.4 has a clause the engine CAN check:
    #: "due to SHORT-TERM lateral loads". ``_Pier`` separates its wind base moment from its
    #: R301.5 guard-push moment, so the governing case is known — both of those are
    #: short-term and qualify. A sustained lateral case (an earth surcharge, say) does not,
    #: and the claim is REFUSED there, naming why, rather than silently honoured.
    isolated_pole_basis: str | None = None
    #: The published allowables of the part tying this column's HEAD to the beam it carries,
    #: quoted from the maker's document. Read by ``engineering/column_head_joint.py``; ``None``
    #: on a column that is no lateral system, and INCOMPLETE on one that is.
    head_connector: HeadConnector | None = None
    #: An assembly the post is DESIGNED to wear but is not built with (a deferred wrap): the
    #: wind face is read off it (``engineering/roof_lateral.drag_width_ft``); nothing draws
    #: or bills it, which ``assembly`` alone still does.
    design_assembly: str | None = None
    #: A cast round post's finished top edge and reveal ring (``resolve/column_top.py``).
    top: ColumnTop | None = None


@register_element
class Beam(Element):
    """An axis structural member; a valid bearing ref for JoistSpec (→ IfcBeam)."""

    start_node: str
    end_node: str
    size: str = "3.5x11.875 LVL"
    bearing_refs: tuple[str, ...] = ()
    # Start/end portions projecting beyond the roof-bearing run. Physical beam geometry
    # and its post bearings retain the full length; roof edges and trusses use this run.
    roof_bearing_insets: tuple[Length, Length] | None = None
    # A LEDGER: the tag of the wall this beam is bolted flat against. It is continuously
    # supported, so beam span, post and tributary checks skip it and
    # ``structural.deck_ledger`` grades the attachment. Author ``top_elevation`` flush with
    # the joist tops so the joists hang on it (``joints/hung.py``).
    ledger_on: str | None = None
    # What an engineer still has to design here, for a reader of the plan. No check reads it.
    engineering_note: str | None = None
    # How a steel beam is kept from rusting: what IRC R703.8.3 asks of a veneer's lintel
    # (``structural.veneer_lintel``). None: not stated.
    coating: Literal["galvanized", "stainless", "corrosion-resistant",
                     "rust-inhibitive paint"] | None = None
    datum: FaceRef | None = None
    # The published table row that answers this member's span, where one does. A
    # manufacturer's table is a PRESCRIPTIVE read — a reviewer opens the document and the
    # question is closed — so authoring one here takes the requirement out of the
    # engineering register rather than into it. See ``model/refs.PublishedSpan``, which
    # carries the drift guards that stop a quotation outliving the model it was read for.
    # A deck beam's row is indexed by the joist span it picks up: that is ``carried_span``.
    published_span: PublishedSpan | None = None
    # Project-frame absolute top of the beam, overriding the derived bearing-stack drop.
    # The resolver normally hangs a beam a joist depth below its storey datum, which it
    # infers from the FloorSystem that bears on it. A beam that carries no joists but must
    # still sit low — the balcony E-W girts bolt to the pillar faces *under* beams whose own
    # tops are already dropped — has no such inference available, and authoring it into a
    # FloorSystem's bearing_refs to borrow the drop would claim joists it does not carry.
    top_elevation: Length | None = None
    #: **The one field that turns this prism into a tilted member.** The END node's top,
    #: measured RELATIVE to the start node's — positive raises the far end. Unset (the
    #: default) is the flat beam every other member here is.
    #:
    #: A *rise*, not a second absolute elevation, and that is the whole design: the start
    #: top is already answered two ways — authored on ``top_elevation``, or derived by
    #: ``resolve/envelope.py::_bearing_stack_drops`` from the deepest joist bearing on this
    #: beam — and a second absolute would have to pick one of them and would silently
    #: disagree with the other. A rise composes with both, and the bearing-stack derivation
    #: that shortens the posts under the beam keeps working untouched.
    #:
    #: **This is not a chamfer and cannot be done with one.** A chamfer is a corner bevel; a
    #: drainage fall is the whole member out of level. Nor is it a ``Wedge``: a wedge is a
    #: rip whose DEPTH changes, which is what you build when the member under it must stay
    #: level, and stacking one on a beam only moves the interference up to the joists.
    #:
    #: A tilted beam resolves through ``SolidSweep`` rather than as a prism — see
    #: ``_resolve_beam``. ``outline``/``z0_m``/``z1_m`` still carry the whole run's plan
    #: silhouette and Z extent, so consumers that know nothing of sweeps read a box that
    #: contains the member instead of a box beside it.
    #:
    #: **The catlin case, and why nothing caught it.** ``SPEC.rear_pillar_rise_in`` raises the
    #: balcony's rear pillar row 2" so the deck falls south at 0.21 in/ft. The rise reached
    #: the posts — ``_resolve_post`` shortens rather than overrides precisely to preserve it —
    #: and stopped there, because a ``Beam`` was a flat extrusion. All three rear column tops
    #: ran 2" up INSIDE the beams they carry, at 0 FAIL: ``structural.concrete_interference``
    #: is scoped to isolated pours and nothing grades a column tangent to a beam.
    top_rise_end: Length | None = None
    # Optional finish assembly (paint/stain), same contract as Post.assembly: the resolver
    # forwards it to the beam's solid so render/IFC read the finish instead of the bare
    # per-category palette colour. Unset leaves the beam its structural wood colour.
    assembly: str | None = None
    # Self-adhered membrane over the beam's top face — the same field, and the same reasons,
    # as ``FloorSystem.top_protection``; see that docstring. A built-up beam is the member
    # that wants it most: every ply seam is an open joint running the beam's whole length.
    top_protection: str | None = None
    #: The steel of a CAST beam (``resolve/assembly_material.is_cast_beam``); a wood beam
    #: carrying one is an integrity finding. Top/bottom roles run along the beam (``-y``).
    reinforcement: ReinforcementSpec | None = None


def is_ledger(element: object) -> bool:
    """A Beam bolted to a wall face (``Beam.ledger_on``): continuously supported, not spanning."""
    return isinstance(element, Beam) and bool(element.ledger_on)


@register_element
class Dowel(Element):
    """A fiberglass (GFRP) rebar dowel tying two footings across a thermal break.

    The house and the sunken-garden footings share a compacted bed; where they abut, GFRP
    dowels pin them together *through* a rigid-foam block so the connection transfers shear
    without bridging heat. ``foam_thickness`` / ``foam_psi`` describe the XPS block the
    dowel passes through — resolved as its own solid
    so the thermal break reads in the model, IFC, and take-off."""

    position: Point2D  # plan center of the dowel span (midpoint of the break)
    axis: str = "y"  # "x" | "y": the direction the dowel bar runs across the break
    length: Length  # embedment-to-embedment span across the joint
    diameter: Length  # bar diameter (e.g. #5 GFRP ≈ 0.625")
    elevation: Length  # bar centerline, project-frame absolute
    count: int = 1  # bars in the row
    spacing: Length | None = None  # o.c. spacing when count > 1 (perpendicular to axis)
    connects: tuple[str, ...] = ()  # the two footing tags doweled together
    foam_thickness: Length | None = None  # XPS thermal-break block thickness (along axis)
    foam_height: Length | None = None  # block height (defaults to footing thickness)
    #: Block length ALONG the joint. Unset derives it from the bar row
    #: (``row_span + 8 x diameter``, min 12"), which is right when the dowels are the whole
    #: of the joint — a 12" wall's end face, say. It is wrong wherever the block is a
    #: continuous thermal break that the bars merely pass through: the break's length is the
    #: length of the two pours' shared FACE, and it has nothing to do with how many bars
    #: cross it. Catlin's closure found this the hard way — a 21" block derived off three
    #: bars, sitting in an 84" footing-to-footing joint, with 63" of solid concrete either
    #: side of it and no check anywhere that grades a thermal break for continuity.
    foam_length: Length | None = None
    foam_psi: float = 40.0  # XPS compressive rating
    #: XPS compressive modulus, psi, off the board's datasheet. This and the bar's values
    #: below are a record for the engineer: no check grades a doweled joint
    #: (``thermal_break_transfer`` reads an ``IsolationBoard``).
    foam_modulus_psi: float | None = None
    #: The board's datasheet, named — the rating and modulus come off it.
    foam_source: str | None = None
    #: The GFRP bar's published values, per bar at ``diameter`` (ASTM D7957 datasheet):
    #: transverse shear (ASTM D7617) and guaranteed tensile load, lb, and tensile modulus,
    #: psi. ``bar_source`` names the document.
    bar_shear_lb: float | None = None
    bar_tensile_lb: float | None = None
    bar_modulus_psi: float | None = None
    bar_source: str | None = None


class CompliantLayer(HausModel):
    """A soft layer set in series with an ``IsolationBoard`` whose sheet publishes a MAXIMUM
    stress at a stated strain (ASTM D1056 grades a range). While the court's largest possible
    closure strains it no further than ``at_strain``, no board stress can exceed ``max_psi``,
    whatever the foam's modulus — the thrust is graded at that bound (free body §11l)."""

    material: str
    thickness: Length  # part of the board's ``thickness``, not added to it
    max_psi: float
    at_strain: float
    source: str


@register_element
class IsolationBoard(Element):
    """A compressible board cast between two separately founded pours — a pure isolation
    joint with nothing crossing it. Resolves as one ``thermal_break`` solid tagged as itself.

    ``axis`` is the direction the THICKNESS runs (across the joint); ``length`` runs along
    it. ``connects`` names the pour cast against it first and the element it bears on.
    ``psi`` / ``modulus_psi`` / ``source`` are the product's published rating, modulus and
    sheet — ``thermal_break_transfer`` grades the board and its thrust off them.
    """

    position: Point2D  # plan centre of the board, mid-thickness
    axis: str = "y"
    thickness: Length
    height: Length
    length: Length
    elevation: Length  # board centre, project-frame absolute (as ``Dowel.elevation``)
    connects: tuple[str, ...] = ()
    material: str = "xps"
    psi: float = 40.0
    modulus_psi: float | None = None
    #: True where no sheet publishes a modulus and ``modulus_psi`` is an estimate whose basis
    #: ``source`` states — the record flags it and adds a sensitivity row on E.
    modulus_estimated: bool = False
    source: str | None = None
    #: The ``Annotation`` that sequences the pours either side. Set, the fresh-concrete row
    #: reads the head off the court element's OWN top; ``None`` grades a monolithic pour.
    placement_sequence_ref: str | None = None
    #: True where the court face is cast against a stripped blockout and the board is set
    #: into the slot afterwards: no pour presses on it, so nothing is locked in. Default
    #: False is the conservative case (the board is a form face). True needs
    #: ``placement_sequence_ref`` — the annotation that says so on the drawing.
    formed_and_stripped: bool = False
    #: True where the board (and any tie across the joint) goes in AFTER the court's
    #: retained sides are backfilled, cut to its as-built slot: the backfill's sliding is
    #: spent before the joint exists. Needs ``placement_sequence_ref``, which prints it.
    set_after_backfill: bool = False
    #: The stress cap in series with the foam; ``None`` grades the foam's own spring.
    compliant: CompliantLayer | None = None


@register_element
class Connector(Element):
    """Modeled connection hardware — joist hangers, hurricane ties, knee braces, post bases.

    A first-class element with a small resolved solid at its connection point
    (→ IfcMechanicalFastener / IfcDiscreteAccessory), and named refs to the members it
    joins."""

    kind: ConnectorKind
    snow_retention: SnowRetentionSpec | None = None
    position: Point2D
    #: Connector center, project-frame absolute. S-5-N/Mini without an elevation
    #: require a roof in connects and seat on its resolved pan and seam.
    elevation: Length | None = None
    #: Flat strap seated on this roof's structural top plane, length parallel to its ridge.
    #: The roof supplies elevation and pitch; this does not assert that nailing wood exists.
    roof_mount: str | None = None
    size: str = ""  # product model, e.g. "APVKB", "H2.5A", "LUS28", "ABU66"
    connects: tuple[str, ...] = ()  # member/wall/post tags the hardware joins
    source: str | None = None  # design specification for custom fabricated hardware
    #: Optional in-plane run direction ("x" | "y") — the part's own orientation at the joint.
    #:
    #: Read by ``KneeBrace``-style geometry and, since 2026-09-15, by ``_resolve_connector``,
    #: which turns the marker box by it exactly as ``connector_markers`` turns every derived
    #: marker. ``None`` means "this part claims no orientation" and draws project-square, so
    #: setting it is always an addition of information and never a silent move.
    #:
    #: Set it where the orientation is a BUILDABILITY constraint rather than a drawing
    #: preference — an ABU stirrup's two side plates landing on the faces a face-mount hanger
    #: needs is the worked example (catlin ``CN-SG-BASE-R2``/``-F2``). ``-x``/``-y`` turn
    #: a one-sided part (a face plate) onto the opposite face.
    axis: str | None = None
    #: A POST_BASE landing on concrete WITHOUT a cast-in anchor bolt.
    #:
    #: Simpson publish an ABU's uplift and lateral values *through* a 5/8" anchor the base
    #: does not include, and ESR-1622 §5.8 then puts that anchor's own design outside the
    #: report. Set this False and the base is a bearing-and-standoff device only: download
    #: passes through the plate into the pour, which is bearing and needs no anchor, and the
    #: joint claims NO uplift and NO lateral. ``takeoff/uplift_joints.post_base_anchor_rows``
    #: stops billing the bolt and ``checks/structural/uplift_path`` stops reporting an uplift
    #: path that is not there.
    #:
    #: Only where the demand is gravity (a 3-1/2" slab has no depth for the bolt).
    anchored: bool = True
    anchor: CastInAnchor | None = None  #: the bolt under a POST_BASE; ``None`` = not stated
    saddle: BoltedSaddle | None = None  #: a POST_CAP's bolts, where no report rates the part
    #: Authored in-service moisture; ``None`` reads as wet on an exterior tie (``deck_tie``).
    service: InServiceMoisture | None = None

    def hanger_spec_pair(self, plan) -> tuple[str, str] | None:
        """``(carrier, floor)`` when this JOIST_HANGER names a ``FloorSystem`` and one carrier.

        Such a connector is a spec, not one part at one point: every derived hung end of that
        floor in that carrier takes ``size``. It draws no marker and bills no unit itself.
        """
        from typehaus.model.floors import FloorSystem

        if self.kind is not ConnectorKind.JOIST_HANGER or len(self.connects) != 2:
            return None
        floors = {e.tag for e in plan.all_elements() if isinstance(e, FloorSystem)}
        first, second = self.connects
        if (second in floors) == (first in floors):
            return None
        return (first, second) if second in floors else (second, first)


@register_element
class PlateTie(Element):
    """The metal tie across a cut top plate that IRC R602.6.1 asks for.

    **A spec, not a solid.** It resolves to no geometry and bills no unit of its own — it is
    the model's way of saying "this cut plate has its strap", which is the one fact
    ``mep.run_through_plate`` needs and had no vocabulary for. R602.6.1 does not forbid a
    top plate cut past 50% of its width; it *permits* it WITH a galvanized 16 ga x 1 1/2"
    tie lapping 6" past the opening each way on eight 10d nails a side. Without somewhere to
    record the tie, the check could only ever say UNKNOWN, and 13 permanent UNKNOWNs in
    front of every reader teaches people to skip the unknowns.

    The engine reads this and never writes it: introducing a strap to make a route legal is
    a structural redesign and belongs to a person (``resolve/mep_bores`` states the tie as a
    *remedy*, never applies it).

    ``covers`` names the runs whose penetrations this tie spans. Empty means "every cut in
    this wall's top plate", which is what a single detail note on a wall means in practice.
    """

    wall: str  # the wall whose top plate is tied
    covers: tuple[str, ...] = ()  # run tags this tie spans; () = every cut in that wall
    product: str = ""  # e.g. "Simpson PSPN516Z" (PSPN58Z is too short)
    gauge: float = 0.054  # sheet thickness, inches — 16 ga is R602.6.1's floor
    width: Length = inch(1.5)
    lap: Length = inch(6)  # past the opening, each way


@register_element
class KneeBrace(Element):
    """A 45-degree diagonal brace stiffening a post/beam joint (→ IfcMember/BRACE).

    The structural element is the wood diagonal; ``connector`` names the hardware that
    fastens it (a Simpson Outdoor Accents APVKB, say), which resolves as a small marker at
    the upper end. One element per *physical* brace — a post braced in both plan directions
    carries two of them — so the take-off counts braces rather than multiplying a per-joint
    rule that only holds where a beam continues past its post.

    Geometry is the 45-degree triangle a carpenter cuts: the brace leaves the post *face*
    (never its centre — an embedded end reads as a member clash) and runs ``leg`` out along
    ``axis``/``direction`` while rising the same ``leg`` to ``soffit_elevation``. That soffit
    is authored rather than derived because the members a post is braced to need not share
    an elevation: the balcony's N-S braces land on the beam soffit and its E-W braces a rail
    depth lower.

    ``position`` is the **braced post's plan centre**. A brace that does not run in its
    post's own plane says so with ``plane_offset`` + ``foot_lap``, never by moving
    ``position`` off the post — author the offset point instead and the geometry still
    resolves, the section still looks right, and the foot quietly leaves the post with
    nothing to bear on; see ``plane_offset``.
    """

    position: Point2D  # braced post's plan centre
    soffit_elevation: Length  # underside of the member braced to, project-frame absolute
    leg: Length  # horizontal run; equal to the rise at 45 degrees
    axis: str = "y"  # "x" | "y": the plan direction the brace runs from the post
    direction: int = 1  # +1 / -1 sense along ``axis``
    member: str = "2x6"  # the diagonal's own nominal profile
    post_size: str = "6x6"  # braced post's section, so the brace starts at its face
    connector: str = "APVKB45-6"  # hardware model at the joint
    assembly: str | None = None  # optional finish assembly (paint), same contract as Post.assembly
    connects: tuple[str, ...] = ()  # post + beam/girt tags the brace joins
    #: The brace's own plane, offset from the post's centre and measured **square to**
    #: ``axis`` — signed along +y for an ``axis="x"`` brace, along +x for an ``axis="y"`` one.
    #:
    #: A brace is not always in its post's plane. The balcony's E-W braces rise into
    #: ``BM-SG-RAIL-R/F``, which are face-bolted to the *inboard* face of each pillar row —
    #: half a post plus half a rail, 3 1/2", off the post axis. A brace can be coplanar with
    #: that rail, or it can bear on the post's side face, and it cannot be both. Reaching
    #: across would skew it in plan, and no flat 45-degree stabiliser strap wraps a skewed
    #: joint. **Coplanar wins**: the thrust then lands in the rail's own plane, bending it
    #: about its strong axis with no eccentricity, where a brace offset from that plane would
    #: twist a member already at l_e/d 80 about its weak one.
    #:
    #: Offsetting the plane costs the foot its bearing, so it comes with ``foot_lap``.
    plane_offset: Length | None = None
    #: A **face-lapped** foot: instead of butting the post face, the foot runs this far back
    #: past it, lying flat on the post's adjacent face and through-bolted there. It is the
    #: other half of ``plane_offset`` — an offset brace has no post material in front of its
    #: end to bear on, so it laps the post and the bolts carry the joint.
    #:
    #: Set it to the post's own width to lap the full face (the balcony's case: 5 1/2" of 2x6
    #: lying diagonally across a 6x6's inboard face, ~7 3/4" of brace length over it).
    #: ``None`` keeps the bearing contract in the class docstring, which is what an in-plane
    #: brace — every N-S one here — actually does.
    #:
    #: It moves geometry only. The bolt schedule the lap implies is
    #: ``hardware/config.KneeBraceRules``' business and the capacity is NDS Ch. 12's,
    #: neither of which this field decides.
    foot_lap: Length | None = None
    #: A licensed engineer's lateral design for this brace, cited. Verbatim the contract
    #: ``FoundationWall.engineering_spec`` carries and for the same reason: an authored,
    #: external, stamped design IS the design, and ``structural.lateral_racking`` stands down
    #: to a PASS quoting it, exactly as ``checks/structural/foundation.py::_grade_one`` stands
    #: down from IRC R404.4's tables. Until one exists the check reports UNKNOWN with its own
    #: worked demand-to-capacity ratio, which is a screening calculation and says so.
    #:
    #: **Nothing in this repository may author this field on its own arithmetic.** It is the
    #: record of a document that exists outside the model, and a value invented to silence an
    #: UNKNOWN would convert an open question into a fabricated pass — the one failure mode
    #: the tri-state exists to prevent.
    engineering_spec: str | None = None


@register_element
class Wedge(Element):
    """A tapered framing shim: a rip that grows from a feather to a crown (→ IfcMember).

    The breezeway's drainage wedges are the case this exists for. A ``Beam`` is a prism, so
    a member whose depth changes along its run cannot be one — but ``FramedMember`` already
    carries ``z0_end_m``/``z1_end_m``, and ``member_box`` already builds the raked
    hexahedron a tapered band needs. So the wedge is authored here, resolves to one raked
    stick of lumber, and is ordered, cut and counted like any other piece of wood.

    Geometry is the triangle a carpenter rips: the piece starts ``run`` long at
    ``position`` — the **thick** end, ``rise`` deep — and feathers to nothing at the far end
    along ``axis``/``direction``. A pair back to back on one member therefore makes a crown,
    which is exactly how a flat roof is given its fall.
    """

    position: Point2D  # the thick (crown) end, in plan
    base_elevation: Length  # underside of the wedge, project-frame absolute
    run: Length  # horizontal run from the crown to the feathered end
    rise: Length  # depth at the crown; zero at the far end
    axis: str = "x"  # "x" | "y": the plan direction the taper runs
    direction: int = 1  # +1 / -1 sense along ``axis``
    member: str = "2x4"  # the stock the taper is ripped from
    assembly: str | None = None  # optional finish assembly, same contract as Post.assembly


@register_element
class Railing(Element):
    """A first-class guard rail framed from posts + rails along a plan path (→ IfcRailing).

    The metal fascia-mounted balcony guard is modeled here rather than approximated as a
    parapet wall. The resolver frames posts at ``post_spacing`` o.c. along ``path`` plus
    ``rail_count`` horizontal rails, all riding at ``base_elevation`` (the deck top)."""

    type_ref: str | None = None  # product identity; geometry remains shared by kind/path
    path: tuple[Point2D, ...]  # guard line, >= 2 plan points
    kind: RailingKind = RailingKind.METAL_FASCIA_MOUNT
    height: Length  # guard height above the deck
    base_elevation: Length  # deck top, project-frame absolute
    post_spacing: Length  # posts o.c. along the path
    post_size: str = "2x2"  # nominal post cross-section
    rail_count: int = 2  # horizontal rails (top + bottom)
    # "fascia" | "surface" | "wall" | "post" | "panel" — "post" hangs the rail on brackets off
    # another railing's nearest posts and draws no posts of its own; "panel" is a board fixed
    # at its ends: no posts, and no rail when ``rail_count`` is 0.
    mount: str = "fascia"
    # A ``mount="panel"`` infill stops at this level; the board is cut level under an
    # obstruction.
    panel_top_elevation: Length | None = None
    # Fascia brackets (``RailingType.fascia_bracket_*``): the fascia's outer face stands this
    # far outboard of ``path``, and the bracket top this far below ``base_elevation``.
    fascia_face_offset: Length | None = None
    fascia_ref: str | None = None  # Fascia tag; its host supplies the resolved deck plane.
    # Set, the fascia board stops at each bracket and a pad of this material, the board's own
    # thickness and depth, stands in the gap (a bracket does not bear on cellular PVC).
    fascia_pad_material: str | None = None
    fascia_bracket_drop: Length | None = None
    # Tag of another railing whose post stands at this end: this one draws no post there and
    # its rails terminate on that one (one post, one base). Its end must be on that station.
    # Or a structural ``Post``: a path drawn into it is cut at its face; a bracket per rail there.
    start_post_ref: str | None = None
    end_post_ref: str | None = None
    # Neither preserves generic surface posts. One bearing for every station, or one per
    # station (shared ends included); rails still follow the nosing line, not the bearings.
    surface_post_mount: SurfacePostMount | None = None
    surface_post_mounts: tuple[SurfacePostMount, ...] = ()
    assembly: str | None = None  # optional finish assembly for render/IFC material
    # --- guard vs handrail (R311.7.8, R312.1.3) ------------------------------------------
    # A Railing was only ever a *guard*: a plan path with a height, framed into posts and
    # rails. That is the right model for a balcony edge and the wrong one for a stair, where
    # the code asks two further questions a guard cannot answer — is there something to hold
    # onto, and can a 4" sphere pass through what is under it.
    #
    # Every field below is optional and defaulted, so existing authoring loads unchanged and
    # a house that says nothing gets UNKNOWN rather than a fabricated verdict.
    role: Literal["guard", "handrail", "guard_and_handrail"] = "guard"
    serves_stair: str | None = None  # Stair tag; None for a floor-edge guard
    # Keep stair panels straight when posts stand beyond the end nosings on landings.
    extend_stair_rake: bool = False
    # Handrail top above the *nosings*, which is not the same datum as ``height`` (the guard
    # height above the deck). R311.7.8.1 wants 34"-38" measured from the nosing line.
    top_height: Length | None = None
    # R311.7.8.3 graspability: "type-I" (circular 1-1/4"-2", or equivalent perimeter),
    # "type-II" (the shaped profile with a finger recess), or a product name.
    graspable_profile: str | None = None
    continuous: bool = True  # R311.7.8.2: the full length of the flight, no interruption
    # R311.7.8.2: each end returns (to the wall), or stops at a newel post or safety
    # terminal. A plain end cap is "open". ``None`` = not stated → UNKNOWN.
    start_termination: RailTermination | None = None
    end_termination: RailTermination | None = None
    # Optional authored wall anchors for angled returns to a jamb. The graspable rail
    # still ends at `path`; targets must have solid support within the return's reach.
    start_return_target: Point2D | None = None
    end_return_target: Point2D | None = None
    # One-based bracket station -> rail-to-anchor drop for an authored tall standoff.
    # Unlisted stations retain the standard wall bracket; no mounting height is guessed.
    bracket_drop_overrides: tuple[tuple[int, Length], ...] = ()
    infill: Literal["balusters", "panel", "cable", "mesh"] | None = None
    # R312.1.3: the largest opening the infill admits. For balusters this is the clear gap
    # between them, which is *not* ``post_spacing`` — that is the structural post rhythm.
    baluster_spacing: Length | None = None
    # --- per-part finish (→ resolve/railings/parts.py) -----------------------------------
    # A guard is rarely one material: a glass balcony rail is aluminium posts, an aluminium
    # cap and a glass lite, and ``assembly`` can only say one thing about all three. Each of
    # these names a catalog ``Material`` for one part; ``None`` falls to the product type's
    # own default, then to today's ``assembly`` behaviour, so authoring nothing changes
    # nothing. The alpha byte of an authored ``#RRGGBBAA`` colour is what makes an infill
    # read as glass, in both the .glb and the live viewer.
    post_material: str | None = None
    rail_material: str | None = None
    infill_material: str | None = None
    # A self-closing leaf in a guard line, drawn closed so R312 still reads a continuous guard.
    # It opens toward the surface it serves, so a push from the far side needs no tool or key
    # (R310.4); a ladder's exit through a guard must land on one (code.R310_1_storey_egress).
    gate: bool = False

    @model_validator(mode="after")
    def validate_post_mounts(self):
        if self.surface_post_mount is not None and self.surface_post_mounts:
            raise ValueError(f"{self.tag}: give surface_post_mount or surface_post_mounts")
        return self

    @property
    def has_surface_mounts(self) -> bool:
        return self.surface_post_mount is not None or bool(self.surface_post_mounts)

    def post_mount(self, station: int) -> SurfacePostMount | None:
        return (self.surface_post_mounts[station] if self.surface_post_mounts
                else self.surface_post_mount)


@register_element
class GlazingPanel(Element):
    """A flat translucent sheet spanning a frame — multiwall polycarbonate, glass, acrylic.

    Not a :class:`~typehaus.model.elements.Window`: a window is an *opening* cut in a host
    wall and framed by it. This is the sheet itself, standing free in a post-and-beam frame
    with no wall to host it — the enclosure of a breezeway, a canopy, a lean-to. It is also
    not a ``Slab`` with a glazing assembly, because a Slab is pinned to its storey datum and
    a canopy panel sits at whatever absolute elevation its rafters put it.

    ``plane`` picks the extrusion:

    * ``"horizontal"`` — ``outline`` is the panel's footprint, lying flat with its top at
      ``top_elevation`` and its underside a ``thickness`` below.
    * ``"vertical"`` — ``outline`` is the panel's *run* in plan (two or more points), stood
      up from ``base_elevation`` to ``top_elevation`` and given ``thickness`` across the run.

    Sheet economy is a real design constraint for these (they come in 4'x8' stock and cutting
    them is waste), so the take-off bills them by area *and* by whole sheets.
    """

    outline: tuple[Point2D, ...]
    thickness: Length
    top_elevation: Length
    plane: Literal["horizontal", "vertical"] = "horizontal"
    base_elevation: Length | None = None  # vertical panels; required when plane="vertical"
    assembly: str | None = None
    # Safety glazing. A breezeway enclosure and a canopy are both R308.4 hazardous
    # locations by construction — a free-standing sheet at walking height is the case the
    # section was written for — so this is the one place the flag is nearly always true.
    tempered: bool = False


@register_element
class SolarPanel(Element):
    """One PV module lying on a roof plane, mounted on standing-seam clamps.

    Not a :class:`GlazingPanel`: that element is axis-flat (horizontal or vertical) while
    a module lies *in the roof plane* — the resolver computes its four tilted corners from
    the referenced roof's pitch, standing it ``standoff`` off the plane (clamp + rail
    height) with ``thickness`` across it. ``origin`` is the module's ridge-side corner
    with the smallest along-ridge coordinate; the module runs ``width`` along the ridge
    and ``length`` down the slope (both measured in the panel plane, so the plan
    projection of ``length`` is foreshortened by the pitch).

    The clamps are separate ``Connector(STANDING_SEAM_CLAMP)`` elements so the hardware
    take-off counts them like every other modeled connector.
    """

    roof_ref: str  # ResolvedRoof tag, e.g. "RF-HOUSE"
    origin: Point2D  # ridge-side, min-along-ridge corner (plan frame)
    width: Length  # along-ridge module edge (69.4" landscape)
    length: Length  # down-slope module edge, in the panel plane (44.6")
    thickness: Length  # module depth (1.2")
    standoff: Length = inch(3)  # clamp + rail height off the roof plane
    watts: float = 0.0  # nameplate DC watts — summed by the solar take-off
    product: str = ""
    # Series string this module belongs to (e.g. "STR-W"). Modules in a string share a
    # conductor pair, so string is what the Voc sums and the RSD grouping are computed
    # over; "" means the array is not broken into declared strings yet.
    string: str = ""
    # Rated open-circuit voltage at STC, and the same voltage temperature-corrected to the
    # site's design low. ``voc_cold`` is authored rather than derived because the
    # correction needs a temperature coefficient and a design temperature that are both
    # datasheet/jurisdiction facts, not model geometry — and it is the ONLY Voc the 80V
    # rapid-shutdown grouping may be computed from (rated Voc understates it badly in MN).
    voc: float | None = None
    voc_cold: float | None = None
    # Short-circuit current at STC (datasheet); 690.8(A)(1)(a) takes 125% of it, 690.45 sizes
    # the array EGC from the assumed OCPD that gives.
    isc: float | None = None
    # A SunSpec rapid-shutdown receiver is fitted to this module. False on a
    # module means it must be covered by a group whose summed ``voc_cold`` stays under the
    # 690.12 limit.
    rsd: bool = False


for _name, _obj in (
    ("DrainTile", DrainTile),
    ("FoundationWall", FoundationWall),
    ("EndRestraint", EndRestraint),
    ("Footing", Footing),
    ("GlazingPanel", GlazingPanel),
    ("SolarPanel", SolarPanel),
    ("Pad", Pad),
    ("FootingBedding", FootingBedding),
    ("FrenchDrain", FrenchDrain),
    ("Drywell", Drywell),
    ("Post", Post),
    ("Beam", Beam),
    ("Dowel", Dowel),
    ("IsolationBoard", IsolationBoard),
    ("Connector", Connector),
    ("PlateTie", PlateTie),
    ("KneeBrace", KneeBrace),
    ("Wedge", Wedge),
    ("Railing", Railing),
):
    register_constructor(_name, _obj)
