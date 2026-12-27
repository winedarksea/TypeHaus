"""Small reference / marker value types used across the schema.

These are the union arms and selector helpers the dialect exposes as constructors:
``FaceRef``/``face``, ``ToRoof``, ``FollowRoof``, ``Arch``, layer-span selectors
(``outside_of``/``inside_of``/``layers``), and opening position specs
(``from_node``/``centered``).
"""

from __future__ import annotations

from typing import Literal

from pydantic import model_validator

from typehaus.model.base import HausModel
from typehaus.model.diaphragm import DiaphragmDelivery as DiaphragmDelivery
from typehaus.model.diaphragm import DiaphragmSpec as DiaphragmSpec
from typehaus.model.diaphragm import ReceivingLine as ReceivingLine
from typehaus.model.layer_extent import LayerExtent
from typehaus.model.ply_fastening import PlyFastening
from typehaus.model.post_joints import CastInAnchor

# Re-exported, not defined here: refs.py is at the 500-line limit, so ``PublishedHole``
# lives in ``refs_holes.py`` and every reader still imports it from the one place the
# sibling published-read types are. The redundant alias is the explicit-re-export spelling
# ruff keeps (a bare import here has been autofixed away before).
from typehaus.model.refs_holes import PublishedHole as PublishedHole
from typehaus.quantities import Length


class FaceRef(HausModel):
    """Names an assembly face role (datum, alignment, drainage plane) — semantic, not
    a layer index (#44). e.g. ``face("sheathing-ext")``, ``face("stud-int")``,
    ``face("center")``."""

    role: str
    offset: Length | None = None


def face(role: str, offset: Length | None = None) -> FaceRef:
    return FaceRef(role=role, offset=offset)


class LayerMaterial(HausModel):
    """Swaps the material of ONE named layer on ONE wall, leaving the assembly alone.

    An assembly states the whole stack, materials included, so a wall that wants a
    different cladding *colour* without this — the same panel in a second coil colour, the
    same brick in a second body — needs a duplicate Assembly tag differing in one
    ``material_ref``. That duplicate is not free: it is a new key in every table keyed by
    assembly (``prices.toml``, the condition gates, the section goldens), all to say
    "same wall, different paint".

    Deliberately NOT a mapping: ``Wall`` is a movable element and must live in a
    ``# haus: editable`` file, and the dialect has no mapping literal
    (``source/dialect.py``). A tuple of these is dialect-legal and reads the same.

    It substitutes a material and nothing else — thickness, function, framing, banding and
    every derived geometry stay the assembly's. Use it for appearance; a layer that needs a
    different *thickness* or *function* is a different wall and wants its own assembly.

    With ``extent`` the swap covers only that band of the layer: the layer splits into two
    slot-mates (``resolve/layer_material_extent.py``), the band in ``material`` and the rest
    in the layer's own — abuse-resistant board on the lower 4' under plain gypsum.
    """

    layer: str      # Layer.name within the wall's assembly
    material: str   # Material.tag to use instead of that layer's material_ref
    extent: LayerExtent | None = None  # the band ``material`` covers; None -> whole layer


class ToRoof(HausModel):
    """Wall top constraint terminating against a roof plane (#43; resolves in M3)."""

    roof_ref: str


class FollowRoof(HausModel):
    """Room ceiling follows the interior finish face of a Roof system (#29; M3).

    ``flat_at`` caps it: a flat ceiling at that height above the storey datum (the
    ``Storey.default_ceiling_height`` convention) wherever the slope rises past it, hung on
    ceiling joists framed off ``flat_assembly`` (a Cape's sloped sides and flat middle).
    Where ``flat_assembly`` is insulated, the rafters over the flat get no fill of their own.
    """

    roof_ref: str
    flat_at: Length | None = None
    flat_assembly: str | None = None


class Arch(HausModel):
    """Arched opening head, for a masonry or concrete wall: nothing is framed to the curve
    (``integrity.arch_host``)."""

    rise: Length


# --- layer-span selectors for assembly variants (#35) ------------------------
class LayerSpan(HausModel):
    """Selects a contiguous layer span in the base assembly for substitution."""

    mode: str  # "outside_of" | "inside_of" | "between"
    anchor: str
    anchor_b: str | None = None


def outside_of(layer_name: str) -> LayerSpan:
    return LayerSpan(mode="outside_of", anchor=layer_name)


def inside_of(layer_name: str) -> LayerSpan:
    return LayerSpan(mode="inside_of", anchor=layer_name)


def layers(a: str, b: str) -> LayerSpan:
    return LayerSpan(mode="between", anchor=a, anchor_b=b)


# --- opening position along a wall -------------------------------------------
class OpeningPosition(HausModel):
    """Where an opening sits along its host wall."""

    mode: str  # "from_node" | "centered"
    node: str | None = None
    offset: Length | None = None


def from_node(node_tag: str, offset: Length) -> OpeningPosition:
    return OpeningPosition(mode="from_node", node=node_tag, offset=offset)


def centered() -> OpeningPosition:
    return OpeningPosition(mode="centered")


# --- embed spec for radiant floor heat (#39) ---------------------------------
class Embed(HausModel):
    mode: str  # "in_slab" | "under_subfloor"
    depth: Length | None = None


def in_slab(depth: Length) -> Embed:
    return Embed(mode="in_slab", depth=depth)


def under_subfloor() -> Embed:
    return Embed(mode="under_subfloor")


# --- a published manufacturer table, read as a prescriptive path -------------
class PublishedSpan(HausModel):
    """One row of a published span table, quoted onto the element it governs.

    **A published table is a prescriptive read, not engineering.** A reviewer opens the
    document, finds the row and the question is closed — which is the same act as reading
    IRC Table R602.7(1), and nothing an engineer needs to seal. The PBR cladding set the
    precedent: it stays out of the engineering register because ASC, Metal Panels Inc. and
    Homewood all publish a wall span table for it. What this type adds is that the read is
    now *in the model*, so the check can grade against it instead of reporting UNKNOWN and
    waiting for a seal that nobody owes.

    ``engineered()`` remains for what no table publishes.

    **Most of these fields are drift guards, and they are the point.** A quoted allowable
    is only true for the row it was read at. If the member is retyped, the spacing changes,
    the carried span grows or the check's own demand climbs past the row's load basis, the
    quotation stops describing this building — and the check must go UNKNOWN naming the
    mismatch rather than keep printing a PASS off a stale row.

    ** ``condition`` WAS CARRYING THE OTHER HALF OF THE ROW AS PROSE, AND PROSE IS NOT A
    GUARD. ** Four guards were machine-checkable and everything else a table assumes — dry
    service, a species and grade, a treatment, a bearing length, a deflection limit, whether
    the row is for load from one side or two — went into one free-text sentence that the
    check printed inside a PASS and compared against nothing. The balcony glulams are the
    case: their deck-guide row is dry-use, they stand in weather, and the read passed. Each
    of those is a field now, and ``published._drift`` compares every one it is given.

    ** AND AN AUTHORED GUARD THE CALLER CANNOT ANSWER IS A MISMATCH, NOT AGREEMENT. ** See
    ``published._drift``: a row that states a condition the check passed nothing for used to
    be indistinguishable from a row that matched.

    Not to be confused with ``Material.published_cladding`` (``PublishedCladdingLoad``,
    ``model/published_cladding.py``): a cladding row is a PRESSURE in two directions at a
    fastener spacing, not a span, so it is a sibling type — the ``PublishedCapacity``
    argument.
    """

    #: The document, edition, page and table title — enough for a reviewer to open it.
    source: str
    #: The row and column actually read, in the table's own words.
    table: str
    #: The member the row is for, spelled as the model spells it. The drift guard for a
    #: retype: a row for a 2-ply 14" LVL says nothing about the 2-ply 11-7/8" somebody
    #: swapped in.
    member: str
    #: The maximum span that row publishes.
    span: Length
    #: What the row assumes that this engine does not check — bearing conditions, trimmer
    #: count, deflection limits, dry service. Printed on the finding, because a prescriptive
    #: PASS whose conditions nobody stated is not a read, it is a claim.
    condition: str
    #: The row's load basis (LL+DL, or snow+DL). The check refuses to use the row when its
    #: own computed demand is higher.
    load_psf: float | None = None
    #: The o.c. spacing the row is indexed by, where it has one (rafters, joists).
    spacing: Length | None = None
    #: The carried span the row is indexed by, where it has one (a deck beam is tabulated
    #: against the joist span it picks up).
    carried_span: Length | None = None

    # --- the conditions that used to live inside ``condition`` as prose ------------------
    #: The edition of the document, where the source line does not already say it. A table
    #: renumbers between editions and a row quoted from one is not a row in the other.
    edition: str | None = None
    #: The page the row is on, for the reviewer who has to open it.
    page: str | None = None
    #: ``"dry"`` or ``"wet"`` — the service condition the row's allowables assume. **The one
    #: that makes the balcony glulams' read honest**: a dry-use deck-guide row says nothing
    #: about a beam standing in weather, and until this was a field the check printed the
    #: caveat and passed anyway.
    service_condition: str | None = None
    #: The species and grade the row is for — "24F-1.8E DF glulam", "No.2 SPF".
    species_grade: str | None = None
    #: The treatment the row assumes, where it assumes one — "none", "ACQ", "KDAT".
    treatment: str | None = None
    #: The minimum bearing length the row is published at.
    min_bearing_in: float | None = None
    #: The deflection limit the row was tabulated to — "L/360", "L/240". A span table is a
    #: deflection table as often as a strength one, and reading an L/240 row where L/360
    #: governs is the classic way a floor that "checks out" bounces.
    deflection_limit: str | None = None
    #: Whether the row is for a member loaded from BOTH sides. A beam tabulated with load on
    #: one side, used where load arrives on two, is carrying twice what the row assumed.
    loads_both_sides: bool | None = None
    #: The least notch throat a stringer row allows (Weyerhaeuser #9010: 5 3/4" at 11 7/8").
    min_throat_in: float | None = None
    #: A load table's Allowable Total Load in plf at ``span`` (centre to centre of supports,
    #: the plies already multiplied in). Read against the derived line load, not a psf.
    capacity_plf: float | None = None
    #: The same row's live-load column in plf (its deflection limit), where it has one.
    live_capacity_plf: float | None = None
    #: The member's allowable shear in lb, plies multiplied in: a uniform row cannot answer a
    #: point load near a support.
    shear_lb: float | None = None
    #: How a roof-joist row's high end is held: ``"bearing"`` on a wall or support beam, or
    #: ``"hung"`` off a beam's face. ``structural.rafter_span`` refuses a mismatch.
    high_end: Literal["bearing", "hung"] | None = None
    #: A fastener-spacing row's part number, top-plate condition and the gap column read.
    fastener: str | None = None
    top_plate: str | None = None
    gap_in: float | None = None
    #: The building width the row is verified at, in feet (a header guide's "structure width"
    #: column). Increase-only like ``carried_span``: a wider building drifts, a narrower is fine.
    structure_width_ft: float | None = None
    #: The row's own nails or screws joining a beam's plies (``takeoff/ply_fasteners``).
    ply_fastening: PlyFastening | None = None


class PublishedCapacity(HausModel):
    """One published FORCE — a connector's allowable, a code table's required resistance —
    quoted onto the element it governs.

    ** A SIBLING OF ``PublishedSpan``, NOT A FIELD ON IT, AND THE REASON IS THAT A FORCE IS
    NOT A SPAN. ** The two share a purpose: a published table is a prescriptive read, a
    reviewer opens the document and the question is closed, and putting the read IN THE MODEL
    is what lets a check grade against it instead of reporting UNKNOWN and waiting for a seal
    nobody owes. They share nothing else. A span is a length compared against a length; an
    uplift capacity is a force compared against a DEMAND this engine computes, and the guards
    that keep a quotation honest are therefore different guards — the wind basis it was read
    at, not the spacing and carried span a span row is indexed by.

    ``Roof.published_uplift`` is a TUPLE of these where ``Roof.published_span`` is one: a
    roof has one rafter span and as many uplift joints as it has bearing lines, and catlin's
    RF-HOUSE has two — the eave tie and the ridge hanger — which are different parts read
    from different documents.

    **Four fields are drift guards and they are the point**, the same discipline
    ``PublishedSpan`` carries. A quoted allowable is true for the row it was read at:

    * ``member`` — the retype guard. A row for an LSSR2.37Z says nothing about the part
      somebody swapped in.
    * ``spacing`` — where the row is indexed by one.
    * ``wind_speed_mph`` and ``exposure`` — the basis the REQUIRED force was looked up at. An
      increase in either invalidates the quotation; a decrease does not, because a row read
      at a harsher basis still covers a milder one.
    * ``demand_lb`` — the demand the reader had in hand when they judged the row adequate.
      The check refuses the row when its own computed demand climbs past it.

    Nothing here is an ``engineering_item``, and that is the entire mechanism: a check that
    grades against one of these produces a PASS a reviewer can confirm, and mints nothing for
    the seal register.
    """

    #: The document, edition, page and table title — enough for a reviewer to open it.
    source: str
    #: The row and column actually read, in the table's own words.
    table: str
    #: The part or member the row is for, spelled as the model spells it.
    member: str
    #: The allowable force that row publishes, pounds.
    capacity_lb: float
    #: What the row assumes that this engine does not check — fastener schedule, species,
    #: installation, load duration. Printed on the finding, because a prescriptive PASS whose
    #: conditions nobody stated is not a read, it is a claim.
    condition: str
    #: The demand the reader judged this row against, pounds. The check refuses the row when
    #: it computes more.
    demand_lb: float | None = None
    #: The o.c. spacing the row is indexed by, where it has one.
    spacing: Length | None = None
    #: The ultimate design wind speed the required force was read at, mph.
    wind_speed_mph: float | None = None
    #: The ASCE 7 exposure category the required force was read at.
    exposure: str | None = None


class PublishedReaction(HausModel):
    """One bearing reaction off a truss fabricator's SEALED design, quoted onto the roof.

    The fabricator's seal covers the component and stops at its heel; the reaction it
    publishes is the demand for everything below. Quoting it here lets
    ``structural.truss_reactions`` grade that chain against published connector allowables
    instead of the whole roof waiting on one deferral. It is an INTAKE, not a seal: the
    component design itself stays ``rafter/<roof>`` until ``engineering.toml`` records it.

    The load-basis fields are drift guards, the ``PublishedCapacity`` discipline: a reaction
    is true for the loads the design was run at. ``ground_snow_psf`` and ``drift_psf`` are
    the ones that matter here — a quote priced on the bare ground snow buys ordinary trusses
    under a roof-step drift.
    """

    #: The sealed design document — fabricator, job, revision — enough to open it.
    source: str
    #: The reaction-schedule row, in the document's own words.
    table: str
    #: The truss mark or profile the row is for.
    member: str
    #: Net uplift at this bearing, lb (ASD, as the fabricator publishes it).
    uplift_lb: float
    #: What the design assumes that this engine does not check.
    condition: str
    #: Gravity reaction at this bearing, lb, where published.
    gravity_lb: float | None = None
    #: Truss spacing the design was laid out at.
    spacing: Length | None = None
    #: Ground snow the design was run at, psf.
    ground_snow_psf: float | None = None
    #: Peak drift surcharge the design carries, psf; ``None`` means the row states none.
    drift_psf: float | None = None
    #: The ultimate wind speed and exposure the uplift was computed at.
    wind_speed_mph: float | None = None
    exposure: str | None = None
    #: The heel connector's published allowable — the first link below the reaction.
    connector: PublishedCapacity | None = None


class ShearPanelSpec(HausModel):
    """The SDPWS row a sheathed wall is CLAIMED to be built to, so it may be counted as a
    shear panel rather than as a wall that happens to have plywood on it.

    ** WHY THIS IS A CLAIM AND NOT A DERIVATION. ** An ``Assembly`` names a sheathing
    material and a thickness, and that is most of a shear wall and none of what governs one.
    The unit shear and the stiffness of a wood structural panel wall come out of AWC
    SDPWS Table 4.3A indexed on the FASTENER SCHEDULE — nail size, edge spacing, whether the
    panel edges are blocked — none of which this model records anywhere else. A wall with
    5/8" CDX on it and 16d nails at 12" is not the same element as the same wall with 8d at
    4", and nothing in the geometry tells them apart.

    So this is authored, with its source, the same way ``PublishedSpan`` is: a reviewer
    opens the table, finds the row, and the question is closed. What the engine adds is that
    the read is in the model, so a calculation can use it and a drift guard can refuse it.

    ** AUTHORING IT IS WHAT MAKES A WALL A LATERAL LINE. ** ``engineering/roof_moment.py``
    distributes a frame's shear between the lines that resist it, and a wall with no spec is
    NOT one — it takes no share, and whatever else resists takes the whole. That is the
    conservative default on purpose and it is the same contract ``Pad.cast_with`` keeps: the
    field cannot be used by accident, and leaving it off never makes a demand smaller.
    """

    #: Which ``Layer`` of the wall's assembly carries the shear, by name. The drift guard
    #: for a re-layered assembly: a row read for ``cdx-out`` says nothing about a wall whose
    #: sheathing layer was renamed or deleted.
    sheathing_layer: str
    #: The nail schedule, in the table's own words — size, edge spacing, field spacing and
    #: whether panel edges are blocked. Not parsed; printed, so the row can be checked.
    fastening: str
    #: The document, edition and table the two numbers below were read from.
    source: str
    #: The row's ASD unit shear capacity, plf — the tabulated nominal divided by the 2.0
    #: reduction SDPWS 4.3.3 applies for ASD, quoted at the value actually used.
    unit_shear_asd_plf: float
    #: ``G_a``, the apparent shear stiffness of the same row, kips/inch. This is the term
    #: that dominates a squat panel's deflection and the whole reason a distribution can be
    #: computed at all.
    apparent_stiffness_kips_per_in: float
    #: What acts as the panel's end post (chord) and how it is held down, in words. Prose
    #: because the boundary member of a panel is often a column the wall is built around
    #: rather than a stud the framing solver derives, and a reference that cannot resolve is
    #: worse than a sentence that can be read.
    chords: str = ""
    #: The two chord members BY TAG, where they are posts the panel is framed around. When
    #: set, the unit shear and aspect ratio are read over the chords' out-to-out length and
    #: the overturning over their centre-to-centre lever — not the wall's node-to-node run,
    #: which may oversail a chord (``engineering/lateral_lines.panel_chords_ft``).
    chord_refs: tuple[str, ...] = ()
    #: The end-post (chord) member and how many plies, for SDPWS 4.3.2's bending term.
    chord_member: str = "2x4"
    chord_plies: int = 2
    #: ``d_a`` — the total vertical elongation of the wall's anchorage at the design unit
    #: shear, inches. SDPWS's third term. It is authored rather than derived because it is a
    #: property of the hold-down, its anchor bolt and the crushing under the sill, and this
    #: model holds none of those.
    anchorage_slip: Length | None = None
    #: The hold-down at each end, as the MODEL STRING the hardware catalog knows it by —
    #: ``engineering/lateral_system`` looks its published uplift up, so a sentence here
    #: grades as no hold-down at all. Where it stands and what it ties to goes in ``chords``.
    #: ``None`` is not "no hold-down needed": it is a claim the overturning state must earn,
    #: and it cannot be earned without a number.
    holdown: str | None = None
    #: The bolt cast in under it, where its own report leaves that bolt out.
    holdown_anchor: CastInAnchor | None = None
    #: SDPWS Table 4.3.4's maximum height-to-width ratio for this construction.
    aspect_ratio_limit: float = 3.5


class HeadConnector(HausModel):
    """The published allowables of the part tying a column head to what it carries.

    ``engineering/column_head_joint.py`` grades against these and may not read the hardware
    catalog, so the house quotes them here (the ``FramingSpec.standoff_fastener_*``
    precedent) and ``integrity.head_connector_agrees`` checks every number against the
    catalog row for ``tie``. Not a ``PublishedCapacity``: that type mints no engineering
    item by design, and this one is read by one.
    """

    #: The tie's model string as the hardware catalog knows it (``"HETA20Z"``).
    tie: str
    #: Parts at the joint. A pair shares UPLIFT by symmetry; it never raises ``lateral_lb``.
    tie_count: int = 1
    #: The document rates the ``tie_count`` parts TOGETHER (Simpson's double-anchor tables):
    #: ``uplift_lb`` and ``lateral_lb`` are then the set's, credited once, never per part.
    set_rated: bool = False
    #: Published allowable uplift per part (per set when ``set_rated``), lb, at
    #: ``load_duration_factor``.
    uplift_lb: float | None = None
    #: Published allowable lateral per part, lb — the LOWER directional figure where two are
    #: published. ``None`` where the document publishes no lateral value at all.
    lateral_lb: float | None = None
    #: The C_D already inside the published values (1.6 = the wind increase).
    load_duration_factor: float = 1.0
    #: The bearing part under the beam soffit, and its plan size, inches.
    bearing: str | None = None
    bearing_width_in: float | None = None
    bearing_length_in: float | None = None
    #: The document, table and row the numbers were read from.
    source: str
    #: Where the document states its combined-load rule (a linear interaction of uplift and
    #: lateral), quoted. Set, the head grades that sum; ``None``, it prints it and says the
    #: document states no rule.
    interaction_rule: str | None = None

    @model_validator(mode="after")
    def _numbers_are_sane(self) -> HeadConnector:
        if not self.source.strip():
            raise ValueError("HeadConnector.source must name the document it was read from")
        if self.tie_count < 1 or self.load_duration_factor <= 0.0:
            raise ValueError("HeadConnector.tie_count and load_duration_factor must be positive")
        if self.set_rated and self.tie_count < 2:
            raise ValueError("HeadConnector.set_rated names a rated SET: tie_count must be >= 2")
        for name in ("uplift_lb", "lateral_lb", "bearing_width_in", "bearing_length_in"):
            value = getattr(self, name)
            if value is not None and value <= 0.0:
                raise ValueError(f"HeadConnector.{name} must be positive or None")
        if (self.bearing_width_in is None) != (self.bearing_length_in is None):
            raise ValueError("HeadConnector bearing_width_in and bearing_length_in are "
                             "authored together")
        return self


class InServiceMoisture(HausModel):
    """A connection's authored in-service moisture — what NDS 2018 Table 11.3.3's C_M reads.

    A reader grades an exterior connection WET (C_M 0.70) unless the part says otherwise;
    ``dry`` is a service-condition JUDGEMENT (in-service MC <= 19 %), so it says why.
    """

    #: ``"dry"`` or ``"wet"``.
    condition: Literal["dry", "wet"]
    #: Why: the exposure and the document relied on. Printed on the record.
    basis: str

    @model_validator(mode="after")
    def _basis_is_stated(self) -> InServiceMoisture:
        if not self.basis.strip():
            raise ValueError("InServiceMoisture.basis must say why the condition holds")
        return self
