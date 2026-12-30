"""ResolvedModel — the IR between the validated PlanModel and the emitters.

Whole-building, not per-storey: storeys resolve in the shared project-north frame and are
placed at derived elevations, so sections/details cut across storeys.
All coordinates are canonical SI meters. These are plain frozen dataclasses (not Pydantic)
— they are engine-internal IR, never authored or serialized as source.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.model.access_door import AccessDoorFrame
from typehaus.model.assembly import Layer
from typehaus.model.enums import ConditionKind
from typehaus.model.lite_row import LiteRow
from typehaus.model.plan import PlanModel
from typehaus.resolve.door_sizing import DoorSizing
from typehaus.resolve.layout_lines import ResolvedLayoutLine
from typehaus.resolve.model_door_products import BypassDoorPlacement, CasedDoorSpec
from typehaus.resolve.model_ducts import ResolvedDuctPart, ResolvedDuctSupport
from typehaus.resolve.model_earthwork import ResolvedExcavation, ResolvedWallColumn
from typehaus.resolve.model_eave_sealing import ResolvedEaveSealingRun
from typehaus.resolve.model_sheet_layout import ResolvedSheetLayout
from typehaus.resolve.model_trim import (
    ResolvedBaseRun,
    ResolvedDoorCasing,
    ResolvedDrywallTrim,
    ResolvedPassageWrap,
    ResolvedWallEnd,
)
from typehaus.resolve.model_wall_skin import WallSkinExtension
from typehaus.resolve.model_window_returns import ResolvedWindowReturn
from typehaus.resolve.model_window_seat import WindowSeat
from typehaus.resolve.opening_hand import OpeningHand
from typehaus.resolve.rebar.records import ResolvedRebarSet
from typehaus.resolve.roof_planes import RoofJunction, RoofPlane

if TYPE_CHECKING:
    from typehaus.model.placeable_frame import PlaceableFrame
    from typehaus.model.placeables import Mount
    from typehaus.model.published_web import PublishedWebOpenings
    from typehaus.resolve.alarm_heads import ResolvedAlarmHead
    from typehaus.resolve.appliance_vents import ResolvedApplianceVent
    from typehaus.resolve.clear_zones import ResolvedClearZone
    from typehaus.resolve.connector_geometry.embedded_straps import EmbeddedStrap
    from typehaus.resolve.device_boxes import ResolvedDeviceBox
    from typehaus.resolve.doorway import DoorwayAssembly  # it imports this module
    from typehaus.resolve.electrical_labels import ResolvedElectricalLabel
    from typehaus.resolve.equipment_hangers import ResolvedEquipmentHanger
    from typehaus.resolve.floor_ends import FloorEnds
    from typehaus.resolve.floor_tilt import DeckPlane
    from typehaus.resolve.framing.dormer_overframe import OverframedDormer
    from typehaus.resolve.framing.roof_opening import RoofOpening
    from typehaus.resolve.geometry_ir import GeometryModel, GMesh, GPrism
    from typehaus.resolve.grounding import ResolvedGrounding
    from typehaus.resolve.jamb_fill import ResolvedJambFill
    from typehaus.resolve.led_leads import ResolvedLedLead
    from typehaus.resolve.linesets import ResolvedLineset
    from typehaus.resolve.model_attic_access import ResolvedAtticAccess
    from typehaus.resolve.model_window_well import ResolvedWindowWell
    from typehaus.resolve.mount_blocks import ResolvedMountBlock
    from typehaus.resolve.open_web import OpenWebShape
    from typehaus.resolve.plant_models import PlantPrototype
    from typehaus.resolve.shower_enclosures import ResolvedShowerEnclosure
    from typehaus.resolve.slab_dish import DishSurface
    from typehaus.resolve.stacked_ladder import LadderLine
    from typehaus.resolve.stairs.spiral_geometry import ResolvedSpiral
    from typehaus.resolve.stairs.winder_geometry import WinderLayout
    from typehaus.resolve.suspension_anchors import ResolvedSuspensionAnchor
    from typehaus.resolve.wall_abutment import WallAbutment
    from typehaus.resolve.wall_penetrations import ResolvedWallPenetration

# A polygon ring: list of (x, y) in meters. Layer polygons are simple rings.
Ring = list[tuple[float, float]]
# One polygon of a finished floor: ``(outline, holes)`` (→ resolve/room_finish.py).
FinishPart = tuple[Ring, tuple[Ring, ...]]

# One point of a swept run's 3D path, and one point of its section (→ resolve/sweep.py).
Vec3 = tuple[float, float, float]
Vec2 = tuple[float, float]


@dataclass(frozen=True)
class ResolvedLayer:
    """One assembly layer resolved to a plan polygon at a wall."""

    name: str
    material_ref: str
    function: str
    thickness_m: float
    polygon: Ring
    control: frozenset[str] = frozenset()
    # Insulation in a STRUCTURE layer's framing bays: shares that layer's polygon and adds
    # no wall depth. Consumers must not treat it as a band of its own (→ CavityFill).
    is_cavity: bool = False
    # For a cavity layer, the name of the STRUCTURE layer whose bays it fills.
    cavity_host: str | None = None
    # Absolute vertical extent of this layer, when its assembly bands it (``Layer.extent``:
    # a protection panel above grade, a splash course at the base). ``None`` means "the
    # wall's own extent", which is what every full-height layer says and what every layer
    # said before banding existed. Consumers should read :meth:`band` rather than these two
    # fields, so the fallback lives in exactly one place.
    z0_m: float | None = None
    z1_m: float | None = None
    # The split row this layer is one region of (``Layer.slot``). Layers sharing a slot are
    # regions of ONE row: they occupy a single slice of the wall depth between them, so only
    # the first of them may be counted toward the wall's thickness. ``None`` — every layer
    # in every assembly authored before slots existed — is a row of its own.
    slot: str | None = None
    run_span_m: tuple[float, float] | None = None
    # An instance cut keeps the original assembly-layer link for framing and quantities.
    source_layer_name: str | None = None
    # The *unresolved* ``Layer.extent`` that produced ``z0_m``/``z1_m``, as
    # ``((datum, offset_m) | None, (datum, offset_m) | None)`` — bottom, then top.
    # ``z0_m``/``z1_m`` are absolute and therefore stale the moment the wall's own extent
    # moves: ``extend_walls_to_platform`` grows a wall *after* its layers are resolved, and
    # a band frozen against the pre-lift top refused to follow, including a "run it out"
    # ``top=None`` band, which resolves to the old ``z1`` rather than staying ``None``.
    # Keeping the recipe beside the answer lets :func:`typehaus.resolve.layer_bands.reband`
    # re-resolve it against the wall's new elevations without a plan lookup.
    band_spec: tuple[tuple[str, float] | None, tuple[str, float] | None] | None = None
    # Which way the BOARDS of a board finish run — ``"horizontal"`` | ``"vertical"``, or
    # ``None`` where the question does not arise (any layer that is not a board finish, and a
    # board finish with no furring behind it to derive from).
    #
    # Boards land perpendicular to the furring they are fastened to, because that is where
    # the fastener has to reach: the sauna and plant-room liners both strap horizontally with
    # 1x4 (``FramingSpec(direction="horizontal")``) precisely so a vertical T&G board's
    # concealed flange lands on strapping rather than between studs. So this is derived, never
    # authored — the fact was already in the assembly, it just had nowhere to go. Carried on
    # the resolved layer because ``FramingSpec`` itself does not survive into ``model.json``,
    # and the viewer is where a board direction is finally visible.
    board_run: str | None = None
    # Whether the assembly gives this layer a ``FramingSpec`` — i.e. the band is really
    # sticks at a spacing, and the solver has emitted the members to prove it. ``FramingSpec``
    # itself does not survive into ``model.json``, and the 3-D viewer is the one consumer that
    # draws bands and members together, and it skips the furring and stud bands it draws as
    # members: a prism over them hid the sticks and sealed the vent gap (→ ui builders/walls.ts).
    framed: bool = False
    # A FURRING band framed as horizontal courses: butt-cut at an L (``sheathing_corner``).
    courses: bool = False
    # Optional viewer lens authored on the source assembly layer; distinct from bid trade.
    view_trade: str | None = None
    # Optional display skin; depth and takeoff accounting keep the nominal layer envelope.
    surface_mesh: GMesh | None = None
    # A ``Material.coating``: zero depth, a zero-width ring on its host face. Emitters draw
    # it as a skin (``resolve/coatings.coating_skin_ring``), never as a solid.
    coating: bool = False
    # A coating's authored film (its ``thickness_m`` is 0): the drawing legend quotes it.
    film_m: float = 0.0
    # A finish standing on a falling pour: the pour's top as ABSOLUTE z (``lift`` is the
    # elevation). The layer's bottom is the higher of this and its band floor
    # (``resolve/layer_seat.py``).
    bottom_plane: DeckPlane | None = None

    def band(self, wall: ResolvedWall) -> tuple[float, float]:
        """This layer's absolute (z0, z1), falling back to the wall's where unbanded."""
        return (wall.z0_m if self.z0_m is None else self.z0_m,
                wall.z1_m if self.z1_m is None else self.z1_m)

    @property
    def is_banded(self) -> bool:
        """Whether this layer states an extent of its own rather than the wall's."""
        return self.z0_m is not None or self.z1_m is not None


@dataclass(frozen=True)
class JunctionIncident:
    """One wall endpoint participating in a resolved plan junction."""

    wall_tag: str
    endpoint: str  # "start" | "end"
    direction: tuple[float, float]  # node -> wall interior
    assembly: str
    # Absolute elevation extent (metres) of this wall. Two incidents whose extents do not
    # overlap are different bearing tiers of the same plan node — a masonry guard stacked on
    # a concrete porch wall is one plan point but two independent junctions, not a five-way.
    z0_m: float = 0.0
    z1_m: float = 0.0


@dataclass(frozen=True)
class ResolvedJunction:
    """Topology decision shared by layer geometry, framing, diagnostics, and emitters."""

    node_tag: str
    storey: str
    point: tuple[float, float]
    kind: str  # "open_end" | "collinear" | "l" | "t" | "x" | "butt" | "complex"
    incidents: tuple[JunctionIncident, ...]
    through_walls: tuple[str, ...] = ()
    branch_walls: tuple[str, ...] = ()
    framing_owner: str | None = None
    supported: bool = True
    diagnostic: str | None = None
    # At an L: the wall whose sheathing runs through the corner; the other's edge butts its
    # back. See ``resolve/sheathing_corner.py``; defaults to ``framing_owner``.
    sheathing_through: str | None = None


@dataclass(frozen=True)
class SeatCut:
    """A low-end birdsmouth: where a rafter's underside is cut flat to bear on a plate.

    ``heel`` is the plan point of the plumb heel cut, on the plate's OUTER face. The seat runs
    ``seat_run_m`` from there toward the member's far end, flat at ``plate_top_z_m``, to where
    the underside meets the plate; the notch at the heel is that run times the slope.
    ``bearing_run_m`` is the plate's own width along the rafter, heel to inside face — the
    most the seat may run (``resolve/rafter_seat.py``, decision #109).
    """

    plate_top_z_m: float
    heel: tuple[float, float]
    seat_run_m: float
    bearing_run_m: float | None = None


@dataclass(frozen=True)
class TrussShape:
    """What a truss ENVELOPE cannot say about the truss inside it.

    One member per truss states the bearings and the plate-top/ridge extent, and nothing
    else: the chords, webs and heel are the fabricator's plate layout. These are the three
    facts that are the *designer's*, not the plant's, so a drawing of the truss can put its
    top chords where the roof actually put them:

    * ``heel_m`` — top of bearing to top of top chord at the outside face of bearing, which
      is the member's own end (decision #108). The number ``roof_geometry.truss_heel_lift_m``
      anchored the deck plane on.
    * ``tail_lo_m`` / ``tail_hi_m`` — the eave overhang past each bearing, in plan, past
      ``p0`` and ``p1`` respectively. The tails are part of the truss the plant ships; they
      are outside the member because the member's ENDS are its bearings, which is where the
      uplift take-off ties it down.
    * ``gable`` — a drop truss, infilled with verticals at stud spacing rather than a web
      pattern, and sheathed like a wall.
    """

    heel_m: float
    tail_lo_m: float
    tail_hi_m: float
    gable: bool = False


#: Child-key prefix of a floor's edge line laid as a rim board (``JoistSpec.edge_rims``).
EDGE_RIM_PREFIX = "edge-rim-"


def on_joist_line(member) -> bool:
    """A floor member standing on one of the field's parallel lines: a joist or an edge rim."""
    return member.category == "joist" or member.child_key.startswith(EDGE_RIM_PREFIX)


@dataclass(frozen=True)
class FramedMember:
    """A framing member as a lightweight record (no geometry kernel) until emit (risk 6)."""

    parent_uid: str
    child_key: str  # e.g. "stud-007", "plate-top", "header-D101"
    category: str  # "stud" | "plate" | "king" | "jack" | "cripple" | "header" | "sill"
    #                | "joist" | "rim" | "strapping" | "blocking"
    profile: str  # nominal size, e.g. "2x6"
    # Placement as a 2D segment in the plan frame + a z extent; emit builds the solid.
    p0: tuple[float, float]
    p1: tuple[float, float]
    z0_m: float
    z1_m: float
    length_m: float
    # A raked member has different lower/upper elevations at its second endpoint.
    # ``None`` preserves the ordinary prismatic member convention.
    z0_end_m: float | None = None
    z1_end_m: float | None = None
    # Plan-frame axis a vertical member (p0 == p1) is oriented along — e.g. a stud's
    # wall direction — so the UI can place its cross-section without reaching back to
    # the host wall. ``None`` for horizontal/sloped members, which carry their own
    # axis in p0->p1.
    orient: tuple[float, float] | None = None
    # Free-form connection annotation (e.g. "ridge:adjustable-slope-hanger") for the
    # 2D detail pipeline to bind later. Geometry stays a plain box; no seat cuts here.
    connection: str | None = None
    # Catalog material ref, for members that are a *skin* rather than lumber: the wall's
    # skin above its plate carries the layer's material, the derived trim its board material.
    # Without it both emitters fall back to the category palette, which paints a standing-seam
    # cladding band the same generic grey as a plywood one. A wall whose ``layer_materials``
    # restocks its stud layer carries it on the stud line (``framing/stud_stock.py``) so the
    # takeoff bills it apart. ``None`` for ordinary framing, coloured by category as before.
    material: str | None = None
    # Visibility trade this member belongs to when its *category* alone would file it
    # elsewhere. A fascia is the case this exists for: it is envelope trim by category, but
    # it is also a board nailed to the rafter tails that the carpenter frames — so it has to
    # appear under a framing view toggle as well as with the roof skin it finishes.
    # ``None`` = the consumer's category-derived default.
    trade: str | None = None
    # A walking surface whose plan shape is not a swept board (notably a winder).  The normal
    # member axis remains for framing/bearing, while every visual/export consumer uses this
    # explicit footprint when present.
    plan_outline: Ring | None = None
    # The riser face this tread serves — the ``going * i`` line a stair plan marks. The
    # member axis is the board's *centreline*, half a going past this line, so drawing the
    # axis put a (going − nosing)/2 sliver at one end of every flight and (going + nosing)/2
    # at the other against full-going interiors: uniform steps that read as non-uniform.
    # ``None`` for anything that is not a straight tread (a winder's axis IS its fan line).
    riser_line: tuple[tuple[float, float], tuple[float, float]] | None = None
    # The birdsmouth, when this member has one. ``geometry_members.member_solid`` reads it and
    # nothing else does: its guard is a single attribute read, because it sits on the hot path.
    seat: SeatCut | None = None
    # A true cross-section for formed metal (the pitched drip edge), as a convex ring in the
    # run's (left-normal, up) frame, metres, measured from the axis at ``z0_m``. The box
    # fields still bound it, so box-only readers stay conservative; ``member_solid`` sweeps it.
    section_ring: tuple[tuple[float, float], ...] | None = None
    # Formed metal the profiled skin laps over (→ ``ResolvedSolid.under_skin``).
    under_skin: bool = False
    # A cut member's side silhouette: (run from p0, absolute elevation), swept across
    # plan_width_m. Keeps plate miters and corner clips identical in every renderer.
    elevation_profile: tuple[tuple[float, float], ...] | None = None
    # Stock blank spanning the cut's long points; length_m remains the structural axis.
    cut_length_m: float | None = None
    # Purchased stock before a rip; profile describes the built member.
    stock_profile: str | None = None
    start_connection: str | None = None
    # Held up along its WHOLE length rather than reaching between supports — derived from the
    # bearings actually reaching, never assumed from a category. Two things read it and they
    # are why it names the fact rather than either consequence: the takeoff buys such a member
    # in ordinary stock lengths and splices it over a bearing point (no over-length special
    # order, no crane), and the uplift pass ties it down at a pitch instead of at two ends,
    # because it does not have two ends in any meaningful sense. Catlin's 36' ridge is the
    # case — it bears on W-A-C1/C1B/C2 end to end.
    continuously_supported: bool = False
    # The member's plan width, when its own vertical extent cannot say which way it was laid.
    # ``plan_cross_section_m`` classifies flat-vs-on-edge from that extent, and a **tapered**
    # rip is neither: a wedge 1" deep at its crown matches neither a 2x4's 1.5" width nor its
    # 3.5" depth, so it would draw as a 1.5" ribbon on edge. This is the same class of escape
    # hatch as ``plan_outline`` / ``orient`` / ``material`` — an authored fact the derivation
    # cannot reach. ``None`` keeps the derived classification, which is right for every
    # prismatic member.
    plan_width_m: float | None = None
    # The truss inside the envelope, on a ``roof_truss`` member and nothing else. Read by the
    # viewer, which draws chords/webs the model does not resolve; ``None`` everywhere else.
    truss: TrussShape | None = None
    # The web layout of an open-web floor truss (stock, TrimEnds, chase, Warren pockets),
    # derived from ``JoistSpec.web_openings`` (``resolve/open_web.py``); ``None`` elsewhere.
    web: OpenWebShape | None = None
    # The authored opening this member was framed around — a header naming its door, so a
    # consumer can reach the opening's own ``published_hole`` chart. ``child_key`` stays
    # ``header-0``: it is a per-wall index and every section golden is keyed on it, which is
    # why the tag rides beside it rather than inside it.
    opening_tag: str | None = None
    # A winder's LEADING edge — the nosing its grain runs along, which the millwork blank is
    # measured off. Not ``riser_line``: every plan draws that, and a winder marks its fan line.
    nosing_line: tuple[tuple[float, float], tuple[float, float]] | None = None
    # The hardware ROLE whose product ships this member (a pocket kit's split studs). It is
    # drawn and cleared like any member and billed with the kit, never as lumber.
    supplied_by: str | None = None
    # Profiled closure skin shared by the interactive viewer and portable 3D export.
    surface_mesh: GMesh | None = None
    # Pick/inspect key shared by the sticks of one physical part (a drip edge's four legs):
    # records stay separate for billing; the viewer selects them as one.
    group: str | None = None
    # A girt block's one screw, ``(x, y, z)``: on its stick, not always the block's centre
    # (``resolve/girt_screws.py``).
    screw: tuple[float, float, float] | None = None
    # Both ends ``(x, y, z0)`` of the whole girt board this is a part of, where a board runs past
    # this wall (``resolve/girt_runs.py``). ``None``: the member is the board.
    board: tuple[tuple[float, float, float], tuple[float, float, float]] | None = None


@dataclass(frozen=True)
class ResolvedWall:
    """A wall resolved to per-layer polygons + framing + elevation extent."""

    uid: str
    tag: str
    storey: str
    assembly: str
    axis: tuple[tuple[float, float], tuple[float, float]]  # (start, end) in meters
    layers: tuple[ResolvedLayer, ...]
    z0_m: float
    z1_m: float
    is_foundation: bool = False
    members: tuple[FramedMember, ...] = ()
    # ``ToRoof`` walls retain their full bounding height in ``z1_m`` for consumers
    # that only understand prisms, while these endpoint elevations carry the actual
    # raked top for framing, sections, and the interactive model.
    top_z0_m: float | None = None
    top_z1_m: float | None = None
    # A raked end wall's framing stops this far under the deck: at the underside of a sawn end
    # rafter over it, or under the outlookers of a laddered rake beside one
    # (``framing/roof_rakes``). The body still reaches the deck.
    rake_plate_drop_m: float = 0.0
    # The outlookers' depth where a laddered rake passes over this wall: the girts' rake
    # nailer stops under them (``framing/furring``).
    rake_ladder_m: float = 0.0
    # Platform framing (#43): an exterior/bearing wall runs base level → next level, so one
    # IfcWall covers the floor band and Revit/SketchUp read a continuous envelope. The
    # *framing* still stops at the double top plate — the band above it is rim board and
    # joists, not studs — so that elevation is carried separately here. ``None`` means the
    # wall is not extended and its framing tops out at ``z1_m``/``top_z*_m`` as before.
    plate_top_z_m: float | None = None
    # The mirror image, and for the mirror-image reason (#43): a framed wall's *body* —
    # sheathing, CI, WRB, cladding — runs down over the mudsill and rim board and laps the
    # foundation's protection panel, which is what is built (notes/basement_to_framed_wall
    # _detail.md). Its *framing* does not move: bottom plate, studs and opening sills stay
    # on the storey datum, which is the elevation kept here. ``None`` means the wall was not
    # extended down and its base is ``z0_m`` as before.
    plate_base_z_m: float | None = None
    # Where the bottom plate stands when it is not the sill datum: the subfloor (or cap) top
    # of a platform storey, written by ``plate_seat.apply_plate_seats`` (decision #110).
    # ``None`` means the plate sits on ``base_ref_z_m``.
    plate_seat_z_m: float | None = None
    # Gable walls under a wrapped Image II eave: ``roof_image_ii_eave.HeadCap`` lines the
    # body's top stays under where its layers run out past the axis into the eave stack.
    head_caps: tuple = ()
    # Where a rainscreen cavity BEGINS at this wall's base, its starter girt stands this far
    # above the base so no KDAT sits on the aluminium Z (``rainscreen_closures``).
    girt_starter_rise_m: float = 0.0
    # Bottoms of the girt courses behind this wall's cladding panel joints
    # (``rainscreen_strips.apply_band_joints``).
    panel_joint_girts_m: tuple[float, ...] = ()
    # The storey's ``vertical_datum`` is a stud face, so plans dimension to it, not sheathing.
    stud_datum: bool = False

    @property
    def base_ref_z_m(self) -> float:
        """The wall's sill/band datum — what a sill height or a band elevation is measured from.

        ``ResolvedOpening.sill_m``, ``WallBacking.elevation`` and paneling bands are stated up
        from the storey datum, not from where the cladding stops. Every consumer that adds a
        sill to an elevation reads this rather than ``z0_m``, so extending a wall down over
        the rim moves its skin without moving a single window (→ ``plate_base_z_m``). Where
        the bottom plate physically sits is :attr:`frame_base_z_m`.
        """
        return self.z0_m if self.plate_base_z_m is None else self.plate_base_z_m

    @property
    def frame_base_z_m(self) -> float:
        """Where the bottom plate sits: plates, studs, cripples, kings, girt courses.

        A wall seated on a subfloor (``plate_seat_z_m``) sits above :attr:`base_ref_z_m`
        while its sills and backing bands stay on the datum.
        """
        return self.base_ref_z_m if self.plate_seat_z_m is None else self.plate_seat_z_m

    @property
    def thickness_m(self) -> float:
        """Total wall depth. Cavity layers sit inside their host and add nothing."""
        return sum(ly.thickness_m for ly in self.depth_layers())

    def depth_layers(self) -> tuple[ResolvedLayer, ...]:
        """The layers that occupy their own slice of the wall depth, interior→exterior.

        A cavity layer sits inside its host's bays. The second and later regions of a
        ``Layer.slot`` sit at a different *elevation* in a slice the first region already
        holds — a brown plinth and a lapis field are one 3 5/8" wythe, not two.
        """
        seen: set[str] = set()
        out: list[ResolvedLayer] = []
        for layer in self.body_layers():
            if layer.slot is not None:
                if layer.slot in seen:
                    continue
                seen.add(layer.slot)
            out.append(layer)
        return tuple(out)

    def layer_depth_m(self, name: str, face: str = "interior") -> float:
        """How far one layer's NEAR face stands in from ``face``.

        ``"interior"`` measures from the room-side finish face and ``"exterior"`` from the
        outermost one; in both readings the answer is the wall a recess opening on that face
        has to get through before it reaches this layer, which is what
        :func:`~typehaus.resolve.geometry_walls.cuts_layer` compares a blind depth against.
        """
        if face == "exterior":
            total = sum(layer.thickness_m for layer in self.depth_layers())
            inner = self.layer_inner_depth_m(name)
            named = next((layer for layer in self.layers if layer.name == name), None)
            thickness = 0.0 if named is None or named.is_cavity else named.thickness_m
            return max(0.0, total - inner - thickness)
        return self.layer_inner_depth_m(name)

    def layer_inner_depth_m(self, name: str) -> float:
        """How far one layer's INNER face stands in from the room-side finish face.

        The depth a blind :class:`ResolvedOpening` is measured against, in the same frame:
        ``depth_layers()`` runs interior→exterior, so the running sum before a layer is the
        wall it has in front of it. A name that is not a depth-bearing layer's — the second
        region of a ``Layer.slot``, which shares the first's slice — answers with the slot's
        own depth rather than the whole wall.
        """
        slots = {layer.slot: layer.name for layer in self.depth_layers()
                 if layer.slot is not None}
        for layer in self.layers:
            if layer.name != name:
                continue
            # A cavity occupies no depth of its own — it is insulation in its host's bays —
            # so it stands exactly where its host does. Asking for it by name otherwise
            # falls through to "the whole wall", which would leave the batt drawn across a
            # blind recess that has taken its studs out.
            if layer.is_cavity and layer.cavity_host:
                name = layer.cavity_host
            elif layer.slot is not None:
                name = slots.get(layer.slot, name)
            break
        depth = 0.0
        for layer in self.depth_layers():
            if layer.name == name:
                return depth
            depth += layer.thickness_m
        return depth

    def body_layers(self) -> tuple[ResolvedLayer, ...]:
        """Every layer with a solid of its own, interior→exterior.

        The sibling of :meth:`depth_layers`, and the distinction matters. *Depth* counts a
        ``Layer.slot``'s regions once, because a brown plinth and a lapis field are one
        3 5/8" wythe. *Bodies* counts them all, because they sit at different elevations and
        each is a real course of brick.

        Cavity fill is excluded from both — it shares its host's polygon, so a solid there
        would only z-fight (→ ``geometry_walls.layer_solids``).
        """
        return tuple(layer for layer in self.layers if not layer.is_cavity)


@dataclass(frozen=True)
class ResolvedOpening:
    uid: str
    tag: str
    host_wall: str
    type_ref: str | None
    width_m: float
    height_m: float
    sill_m: float
    center_along_m: float  # distance from wall start along the axis
    # Preserve the authored semantic category at the resolved interchange boundary.
    # `is_door` remains for existing framing/check consumers, but cannot distinguish a
    # bare rough void from a window for IFC and visualization consumers.
    kind: str  # "door" | "window" | "rough_opening"
    is_door: bool
    framing_required: bool = True
    swing_clearance: Ring = ()
    # Where the non-structure layers' cut starts under a seated exterior door (the datum,
    # ``plate_seat.door_skin_sill_m``). ``None`` means ``sill_m``.
    skin_sill_m: float | None = None
    # A leafless hole with a sill that still lands on its rooms' floors (``resolve/passage_seat``).
    seated_passage: bool = False
    framing_bumper: Ring = ()
    # Arched head: semicircular/segmental rise above the rectangular jamb height. 0 = square
    # head. The opening's total height_m already includes this rise (straight run = height -
    # rise), so an 8'-tall opening with a 4' rise is a 4' rectangle capped by a 4' semicircle.
    arch_rise_m: float = 0.0
    # The tags of the runs this hole exists FOR (``RoughOpening.penetration_for``).
    # Only ``mep.run_through_opening`` reads it, and only to exempt that one pairing.
    penetration_for: tuple[str, ...] = ()
    # A pocket door's leaf parks inside the wall beside the opening. ``pocket_run_m`` is how
    # far that cavity runs past the rough opening and ``pocket_sign`` which way along the
    # wall axis (+1 toward the host's end node). Both are 0 for every other operation.
    #
    # The framed opening is ``width_m + pocket_run_m`` here (about 2W + 1") while ``width_m``
    # stays the clear opening. What cuts, checks or bills *structure* adds the pocket.
    pocket_run_m: float = 0.0
    pocket_sign: int = 0
    frame_start_support_wall: str | None = None
    frame_end_support_wall: str | None = None
    # ``RoughOpening.depth``: how far a BLIND hole runs in from the room-side finish face.
    # ``None`` is a through hole, which is every door, every window and every rough opening
    # authored before blind ones existed.
    depth_m: float | None = None
    # ``RoughOpening.depth_from``: which face ``depth_m`` is measured from, and so which
    # side the recess opens on. Meaningless while ``depth_m`` is ``None``.
    depth_from: str = "interior"
    # Resolved handing (``resolve/opening_hand``), as signs along the host axis. Unflipped:
    # hinge on the END-node jamb, leaf sweeps toward the wall's left normal. ``hand`` is the
    # same thing in plan words.
    flip_hinge: bool = False
    flip_swing: bool = False
    bifold_panels: int = 4  # ``DoorType.bifold_panels``
    hand: OpeningHand = OpeningHand()
    doorway: DoorwayAssembly | None = None
    cased_product: CasedDoorSpec | None = None
    bypass_door: BypassDoorPlacement | None = None
    access_frame: AccessDoorFrame | None = None  # ``DoorType.access_frame``
    # ``DoorType.leaf_thickness`` when stated; None keeps the 45 mm schematic leaf.
    leaf_thickness_m: float | None = None
    lite_row: LiteRow | None = None  # ``DoorType.lite_row``
    # A flashed window's unit envelope inside the RO (``resolve/opening_flashing``).
    window_seat: WindowSeat | None = None
    frame_material_ref: str | None = None
    leaf_material_ref: str | None = None
    # ``WindowType.frame_face_width`` / ``sash_face_width``; None / 0 is the schematic frame.
    frame_face_width_m: float | None = None
    sash_face_width_m: float = 0.0
    frame_head_face_width_m: float | None = None
    frame_sill_face_width_m: float | None = None
    lites: int = 1
    mullion_face_width_m: float | None = None
    effective_frame_material_ref: str | None = None
    effective_leaf_material_ref: str | None = None
    # A typed door's leaf, unit, RO and clear passage (``resolve/door_sizing``).
    sizing: DoorSizing | None = None
    # ``WindowCasing``, 0 for none. A door's frame ends on the same proud plane.
    casing_width_m: float = 0.032
    casing_proud_m: float = 0.019
    # The siding kit's receivers trim it (``cladding_trim/opening_kit.py``): no casing drawn.
    kit_trimmed: bool = False

    @property
    def is_blind(self) -> bool:
        """A recess with a back, rather than a hole through the wall."""
        return self.depth_m is not None

    @property
    def is_leafless_through(self) -> bool:
        """A bare hole right through the wall, no leaf, cut for no run."""
        return self.kind == "rough_opening" and self.depth_m is None and not self.penetration_for

    @property
    def is_passage(self) -> bool:
        """A doorway people walk through: a door, or a leafless floor-level through hole.
        ``is_door`` still means "has a leaf" to framing, schedules and checks.
        ``seated_passage`` is only known from the rooms stage on."""
        return self.is_door or (self.is_leafless_through
                                and (self.sill_m <= 1e-9 or self.seated_passage))


@dataclass(frozen=True)
class ResolvedConstructionReturn:
    """A pre-framing construction-rule return (#45): the physical membrane / foam / liner /
    masonry lap that closes a resolved junction, plus the overlay metadata a detail recipe
    needs.

    Emitted by :mod:`typehaus.resolve.construction` from a ``PlanModel.construction_rules``
    entry — authoring a :class:`~typehaus.model.assembly.ConstructionRule` is enough to get
    the record + BOM + overlay. It is documentation geometry, not render geometry: no
    ``ResolvedSolid`` is emitted (a correctly-placed return duplicates the mitred layer
    polygon its host wall already draws; a sill nothing frames is the exception,
    ``resolve/sill_solids``), but the record is serialized to ``model.json`` and
    emitted as an ``IfcCovering``. It bills through
    :func:`typehaus.takeoff.construction_returns_takeoff` (honouring ``takeoff_category``),
    and carries the element tags + lap / sealant / flashing / thermal-continuity an overlay
    recipe binds to. It never mutates construction geometry: a Transition *documents* it
    (via ``documents_rules``), keyed to the existing boundary condition named here.
    """

    uid: str
    tag: str  # the ConstructionRule tag, e.g. "CR-CONC-TO-FRAMED-SILL"
    storey: str
    kind: str  # rule.kind: "bearing_plate" | "blocking" | ...
    applies_to: str  # the rule.applies_to predicate that matched
    takeoff_category: str | None
    material_ref: str
    # Participating wall/junction tags — what the overlay recipe anchors to.
    element_tags: tuple[str, ...]
    outline: Ring
    z0_m: float
    z1_m: float
    thickness_m: float  # the returning material's depth (strip width in plan)
    length_m: float  # the run of the return (lineal take-off quantity)
    # Overlay metadata for the detail recipe (worker V3 binds these):
    lap_m: float  # the authored return/lap dimension
    thermal_continuity: bool = False
    air_vapor_continuity: bool = False
    sealant: str | None = None
    flashing: str | None = None
    returning_layer: str | None = None  # name of the layer that turns the corner
    # The sill-seal under a bearing plate: which product, and its compressed in-place
    # thickness. Set by ``resolve/construction_sills.py`` (which picks the product from the
    # wall — peel-and-stick where the plate joint is the air barrier's crossing, plain foam
    # where it is only a capillary break); None on every other kind of return.
    # ``takeoff/anchors.sill_gasket_rows`` bills these by the lineal foot, one row per
    # product — NOT ``construction_returns_takeoff``, whose 1:1 invariant with
    # ``model.construction_returns`` a second row would break.
    gasket_product: str | None = None
    gasket_thickness_m: float | None = None
    # The existing derived boundary-condition key this return documents (stacking /
    # assembly-change), so an overlay can join return -> condition -> Transition.
    condition_key: str | None = None


@dataclass(frozen=True)
class SolidSweep:
    """A closed section profile carried along a 3D polyline — the run *is* one solid.

    The prism IR can only extrude a plan ring straight up, so everything that rakes or
    slopes had to be chopped into level pieces: one band per 1-1/2" of a handrail's fall
    (a straight 13-ft bar came out as 292 solids), and a drain stair-stepped into three
    level stacks. A run is one thing and one purchase, so this says so directly.

    ``path`` is >= 2 project-frame points in metres with no repeats; ``profile`` is the
    section in the leg's local ``(right, up)`` frame, closed implicitly like every other
    ring in the IR. :mod:`typehaus.resolve.sweep` owns the mitre, the frame convention and
    the developed length, and ``ui/src/three/tubeGeometry.ts`` mirrors it vertex for vertex.
    ``vertical_up`` is a vertical leg's carried up (→ ``sweep.leg_frame``); ``None`` = +Y.
    """

    path: tuple[Vec3, ...]
    profile: tuple[Vec2, ...]
    vertical_up: Vec3 | None = None


@dataclass(frozen=True)
class ResolvedSolid:
    """A resolved horizontal or below-grade solid with a plan outline.

    Slabs, pads, and footings all use this compact representation.  Keeping their
    outline in the shared IR makes the model.json, glTF, IFC, and energy consumers
    agree on the same geometry instead of each rebuilding it from authored inputs.
    """

    uid: str
    tag: str
    storey: str
    category: str  # "slab" | "footing" | "pad"
    outline: Ring
    z0_m: float
    z1_m: float
    assembly: str | None = None
    voids: tuple[Ring, ...] = ()
    # The material the *authored* element named, for solids that name one directly instead of
    # through an assembly (the trim-run family: gutter, drip edge, downspout, glazing trim).
    # A framed member has carried its material ref since it was introduced; a solid could only
    # say "I am category gutter", so a gutter ordered in a second coil colour had no way to
    # say so and rendered the palette's mill aluminium in both renderers.
    material: str | None = None
    # Manufacturer part number for a solid that IS a purchased part rather than a shape cut
    # from stock — the connector family, whose marker box is otherwise unidentifiable in the
    # viewer ("connector · CN-BW-KBS-2" says nothing about which Simpson part is called for).
    # Billing still runs off the authored element (takeoff/anchors.py), never off this.
    product: str | None = None
    # A run — a handrail, a drain, a raceway — carried as one swept solid rather than as a
    # stack of level bands. When set, ``outline``/``z0_m``/``z1_m`` still carry the plan
    # silhouette and Z extents of the *whole* run, so every consumer that has not been
    # taught about sweeps (the plan sheet's railing polylines, the take-off's centroid)
    # degrades to something honest instead of breaking.
    sweep: SolidSweep | None = None
    # A dimensioned purchased part whose folded shape cannot be a plan prism.
    body_mesh: GMesh | None = None
    # A MARKER for a part billed elsewhere: never measured, never cut, never bid. The 500-odd
    # derived connectors are the case — located by ``typehaus.joints``, billed by part number
    # from ``takeoff/hardware.py``, and drawn here only so a person can see them.
    #
    # Deliberately orthogonal to ``category``, not folded into it. ``category`` answers *what
    # trade, what colour, what label*; this answers *is this a thing to measure*, and the two
    # are independent — a derived marker and an authored connector are the same family and
    # the same colour and only one of them has a volume worth billing. Folding them together
    # would need a second category for every family that can be either, and
    # ``SOLID_CATEGORY_TRADE`` would grow a four-way explosion to say one bit.
    #
    # Consumers that MEASURE must skip it — ``structural_solids_takeoff``, the bid packages,
    # the section and plan drawings. IFC skips generic markers but exports dimensioned
    # body_mesh parts. Consumers that DRAW must not skip them: glTF,
    # model.json and the viewer are the whole point.
    derived: bool = False
    # Formed metal the profiled skin laps over; the viewer draws it a step behind the skin.
    # Orthogonal to ``category`` for the reason ``derived`` gives.
    under_skin: bool = False
    # Flashing keeps its source opening/brace addressable without borrowing its identity.
    host_ref: str | None = None
    # Purchased formed trim uses its catalog key in product; length distinguishes
    # the installed piece from the stock blank that must be ordered.
    trim_length_m: float | None = None
    trim_stock_length_in: float | None = None
    # Pick/inspect key shared by the solids of one physical part (a gutter's three boards).
    group: str | None = None
    # A falling pour (``resolve/slab_fall.py``): the lift of top AND bottom off ``z1_m`` /
    # ``z0_m``, which stay the low edge's. Flat readers see the low point; readers that
    # follow the floor call ``top_at``.
    top_plane: DeckPlane | None = None
    # A dish piece (``resolve/slab_dish.py``, #148): top and bottom drop under ``z1_m`` /
    # ``z0_m``, which stay the rim's.
    dish: DishSurface | None = None

    @property
    def lifts(self) -> bool:
        """Whether the top departs from ``z1_m`` anywhere (a fall or a dish)."""
        return self.top_plane is not None or self.dish is not None

    def lift_at(self, x: float, y: float) -> float:
        """How far top and bottom stand off ``z1_m`` / ``z0_m`` at plan ``(x, y)``."""
        return ((self.top_plane.lift(x, y) if self.top_plane is not None else 0.0)
                + (self.dish.lift(x, y) if self.dish is not None else 0.0))

    def top_at(self, x: float, y: float) -> float:
        """Top at plan ``(x, y)``: ``z1_m``, moved where the solid falls or dishes."""
        return self.z1_m + self.lift_at(x, y)


@dataclass(frozen=True)
class SoffitWallContact:
    """Wall-backed interval of one outline edge, in metres from that edge's start."""

    edge_index: int
    start_m: float
    end_m: float
    wall_ref: str


@dataclass(frozen=True)
class SoffitFinishPanel:
    """Physical board; its prism is shared by exports, sections and takeoff."""

    key: str
    prism: GPrism
    area_m2: float


@dataclass
class ResolvedSoffit:
    """Service envelope and construction of a dropped ceiling.

    The matching ResolvedSolid preserves the enclosure for mechanical and ceiling-height
    queries. finish_panels carry the actual board; members carry the independently visible
    framing. Wall contacts coordinate the two without inventing concealed returns.
    """

    uid: str
    tag: str
    storey: str
    outline: Ring
    z0_m: float  # underside of the finished soffit
    z1_m: float  # the ceiling plane it hangs from
    framing: object | None = None  # FramingSpec | None (model/floors.py Soffit.framing)
    # Framed holes through the ladder, each an authored ``SoffitOpening``'s ring in the
    # same plan frame as ``outline``. Carried here rather than re-read from the plan so
    # the framing stage, the check and the emitters all see one list.
    openings: tuple[tuple[str, Ring], ...] = ()
    members: list[FramedMember] = field(default_factory=list)
    wall_contacts: tuple[SoffitWallContact, ...] = ()
    finish_panels: tuple[SoffitFinishPanel, ...] = ()


@dataclass(frozen=True)
class ResolvedCeiling:
    """A room's resolved ceiling construction — the layer stack checks and takeoff read.

    The room's own finished plane is also emitted as a ``ResolvedSolid`` (category
    "ceiling") when it resolves a flat extent, exactly the ``ResolvedSoffit`` /
    ``ResolvedSolid`` split above: that record is what a renderer draws, this one is what
    a check or a takeoff reads without re-deriving the layer stack (room override, else
    the covering deck's ``ceiling_below``, else the room's roof's ``default_lining``).

    ``z0_m``/``z1_m`` are None for a room whose ceiling follows a sloped/vaulted roof
    (``Room.ceiling=FollowRoof(...)``) — there is no single flat plane to state; its sloped
    board is a derived ``ResolvedSolid`` from ``resolve/roof_linings.py``.
    """

    uid: str
    tag: str
    storey: str
    room_ref: str
    outline: Ring
    z0_m: float | None
    z1_m: float | None
    layers: tuple[Layer, ...]


@dataclass(frozen=True)
class ResolvedRoof:
    """A constrained gable/shed roof derived from its bearing-wall envelope."""

    uid: str
    tag: str
    storey: str
    form: str
    footprint: Ring
    # The rafter-top (deck) plane at the footprint edge — NOT the plate top. A
    # rafter-framed roof rises ``deck_rise_m`` above its bearing (only the birdsmouth
    # sinks below the plate); a truss roof's eave is lifted by its raised heel.
    eave_z_m: float
    ridge_z_m: float
    ridge_direction: str
    assembly: str
    surface_area_m2: float
    members: tuple[FramedMember, ...] = ()
    # Top of the bearing-wall plates the roof seats on (None when bearing is unknown).
    bearing_z_m: float | None = None
    # Per-layer plan setbacks from the footprint edge, one dict per above-structure
    # layer: {"layer": name, "west": m, "east": m, "south": m, "north": m}. Computed by
    # resolve/roof_layer_setbacks.py from the golden eave detail's clip rules; consumed by BOTH
    # the glTF emitter and the three.js viewer (ui/src/three/roofGeometry.ts).
    layer_edge_setbacks: tuple = ()
    layer_surface_meshes: tuple[tuple[str, GMesh], ...] = ()
    # The sloped planes (resolve/roof_planes.py); a dormer cuts its host's and clips its own
    # (resolve/roof_intersection.py, decision #160). ``junctions`` are the host's derived
    # valley/sidewall/headwall lines; ``clip_planes`` keep a dormer above its host's deck;
    # ``host_roof`` names that host.
    planes: tuple[RoofPlane, ...] = ()
    junctions: tuple[RoofJunction, ...] = ()
    clip_planes: tuple[tuple[float, float, float], ...] = ()
    host_roof: str | None = None
    # The deck's sloped area where an overframed dormer kept it (None: ``surface_area_m2``).
    deck_area_m2: float | None = None


@dataclass(frozen=True)
class StairFinishPart:
    """One separately rendered stair covering, never a framing/takeoff member."""

    key: str
    role: str
    material_ref: str
    outline: Ring
    z0_m: float
    z1_m: float


@dataclass(frozen=True)
class StairUnderside:
    """One gypsum board under a stair (``resolve/stair_undersides.py``); drawn as its member.

    ``role`` is ``flight`` | ``landing`` (the faces ``OverheadIndex`` reads) | ``return`` |
    ``face``. The board's underside runs ``z_start_m`` at ``run_axis[0]`` to ``z_end_m`` at
    ``run_axis[1]``. ``free_edges`` are the outside arrises (3D segments) that take bead.
    """

    key: str
    role: str
    material_ref: str
    thickness_m: float
    area_m2: float
    outline: Ring
    run_axis: tuple[tuple[float, float], tuple[float, float]]
    z_start_m: float
    z_end_m: float
    coating: str | None
    room: str | None
    free_edges: tuple[tuple[tuple[float, float, float], tuple[float, float, float]], ...] = ()


@dataclass(frozen=True)
class ResolvedStair:
    """A code-sized stair and its generated framing members."""

    uid: str
    tag: str
    storey: str
    to_storey: str
    outline: Ring
    riser_count: int
    riser_height_m: float
    tread_depth_m: float
    run_direction: str
    run_reversed: bool
    layout: str
    turn_direction: str | None
    winder_count: int
    members: tuple[FramedMember, ...]
    # Physical board depth, nosing projection, and riser-to-riser going are distinct.  Older
    # synthetic tests can omit the two new fields while production resolver output always fills
    # them.
    going_depth_m: float = 0.0
    nosing_depth_m: float = 0.0
    # Where the flight actually springs from and arrives at, in the project frame. These were
    # always the two storey elevations, so every rule re-derived them from ``storey`` and
    # ``to_storey`` and was right to. A flight that states its own rise —
    # ``Stair.base_elevation`` / ``top_elevation``, for a step-down within one storey — breaks
    # that: the garage service stair runs from the slab at -2'-10" to a threshold at 0'-0"
    # with ``from_storey == to_storey``, and a rule re-deriving its rise from the storey table
    # grades it against the top of an ICF stem it has nothing to do with. ``None`` on a
    # synthetic stair built without the resolver; callers fall back to the storey table there.
    base_elevation_m: float | None = None
    arrival_elevation_m: float | None = None
    finish_material: str | None = None
    finish_thickness_m: float = 0.0
    finish_parts: tuple[StairFinishPart, ...] = ()
    winder_turn: WinderLayout | None = None
    undersides: tuple[StairUnderside, ...] = ()
    spiral: ResolvedSpiral | None = None  # set exactly when ``layout == "spiral"``


@dataclass(frozen=True)
class ResolvedFireblock:
    """A chase's fireblock (``resolve/opening_fireblock.py``): holes derived from the runs."""

    opening_tag: str
    storey: str
    floor_tag: str
    #: ``(material ref, thickness m, net area m²)`` per layer, top-down.
    layers: tuple[tuple[str, float, float], ...]
    #: ``(run tag, annulus perimeter m)`` for each run through the sheet.
    penetrations: tuple[tuple[str, float], ...]
    #: Narrowest sheet left between two holes or a hole and the edge; ``None`` with no hole.
    min_web_m: float | None
    #: The run pair (or run and "edge") that sets ``min_web_m``.
    min_web_between: tuple[str, ...] = ()


@dataclass(frozen=True)
class ResolvedFloor:
    """A framed floor deck: joists generated from a FloorSystem's JoistSpec (M3).

    One joist line per spacing position across the deck, split into spans at each
    bearing line."""

    uid: str
    tag: str
    storey: str
    direction: str  # joist span direction: "x" | "y"
    members: tuple[FramedMember, ...]
    # The subfloor sheet riding on top of the joists — the surface people actually stand on.
    # Empty when the FloorSystem declares no ``subfloor`` layer. ``deck_voids`` are its floor
    # openings (stair wells), which the deck is cut by and the joists were already clipped to.
    deck_outline: Ring = ()
    deck_voids: tuple[Ring, ...] = ()
    # Bottom/top of the deck sheet at the datum — the storey (or ``top_elevation``) joist top.
    deck_z0_m: float = 0.0
    deck_z1_m: float = 0.0
    #: A deck on TILTED bearings is a plane, not a level (``resolve/floor_tilt.py``): its
    #: lift above ``deck_z0_m``/``deck_z1_m`` at a plan point. ``None`` is level. Read it
    #: through ``deck_top_at``/``deck_top_range``, never the two scalars alone.
    deck_plane: DeckPlane | None = None
    deck_material_ref: str | None = None
    # Where the joists stop and what they are seated on at the two outermost bearing lines
    # (``resolve/floor_ends.py``). Carried on the resolved record rather than re-derived by
    # every reader: the bearing check grades these seats and the fabrication report prints
    # them, and neither may reach a different answer than the members were cut to.
    ends: FloorEnds | None = None
    #: Runs crossing a bearing-line blocking bay that its 2x6 pass-through box cannot clear
    #: (``resolve/floor_blocking.py``); ``mep.run_through_blocking`` fails each.
    blocking_conflicts: tuple = ()
    #: Tags of the walls that pass through this deck — framing base under its soffit,
    #: framing top over its sheet, footprint inside its outline (``resolve/through_deck.py``,
    #: decision #78). Their cuts are already in ``deck_voids``; the tags are carried because
    #: ``structural.through_deck_clearance`` grades exactly the pairs the saw was run for,
    #: and a check that re-derived the set could reach a different one.
    through_walls: tuple = ()
    #: ``(tag, ring)`` for each ``FloorOpening(purpose=CHASE)`` this deck is cut by — the
    #: same shape ``ResolvedSoffit.openings`` carries, and here for the same reason. A chase
    #: and a stair well frame identically and are both in ``deck_voids``, so by the time a
    #: reader sees a void it can no longer tell a shaft a trade is meant to use from a hole
    #: somebody walks down. ``routing/corridors.chase_corridors`` needs exactly that
    #: distinction to offer a riser lane, and re-reading the plan for it would put an
    #: authored-model read inside the router.
    chases: tuple[tuple[str, Ring], ...] = ()
    #: ``(tag, ring, run tags)`` for each ``FloorOpening`` that names the runs it was framed
    #: for. Carried beside ``chases`` for the same reason and with the opposite emphasis: a
    #: chase is a shaft any trade may use and is recognised by its geometry, while this hole
    #: exists only because THESE runs pass through it and a different run standing in it is
    #: still a defect. ``mep.riser_through_deck`` is the reader.
    penetrations: tuple[tuple[str, Ring, tuple[str, ...]], ...] = ()
    #: ``(opening tag, well-face area m², face coating)`` per ``FloorOpening.lining``, the
    #: coating as the rooms resolve it (``room_paint.lining_coating``); its solids are in
    #: ``model.solids`` as ``opening_lining`` (``resolve/opening_lining.py``).
    linings: tuple[tuple[str, float, str | None], ...] = ()
    #: The deck's ``PublishedWebOpenings`` where its ``JoistSpec`` states one; ``None`` where
    #: it does not. Carried rather than re-read off the plan because ``checks`` and
    #: ``routing/obstacles`` need it and may not reach a ``PlanModel``. Each truss's own
    #: layout is ``FramedMember.web``.
    web_openings: PublishedWebOpenings | None = None
    #: ``(tag, ring)`` per lidded ``FloorOpening`` (``resolve/opening_lid.py``) and per HATCH
    #: (its purchased lid). Still in ``deck_voids`` (the subfloor is cut), but walkable.
    lids: tuple[tuple[str, Ring], ...] = ()

    @property
    def open_voids(self) -> tuple[Ring, ...]:
        """``deck_voids`` less the lids: the holes a foot or a floor finish falls into."""
        lidded = [ring for _tag, ring in self.lids]
        return tuple(v for v in self.deck_voids if v not in lidded)

    def deck_lift_at(self, x: float, y: float) -> float:
        return 0.0 if self.deck_plane is None else self.deck_plane.lift(x, y)

    def deck_top_at(self, x: float, y: float) -> float:
        """Top of the deck sheet at plan ``(x, y)``."""
        return self.deck_z1_m + self.deck_lift_at(x, y)

    def deck_bottom_at(self, x: float, y: float) -> float:
        return self.deck_z0_m + self.deck_lift_at(x, y)

    def deck_lift_range(self, points=None) -> tuple[float, float]:
        """(min, max) lift over ``points`` (default: the deck outline). A plane's extremes
        over a polygon are at its vertices, so a region's ring is enough."""
        if self.deck_plane is None:
            return 0.0, 0.0
        ring = list(points) if points is not None else list(self.deck_outline)
        lifts = [self.deck_plane.lift(p[0], p[1]) for p in ring] or [0.0]
        return min(lifts), max(lifts)

    def deck_top_range(self, points=None) -> tuple[float, float]:
        lo, hi = self.deck_lift_range(points)
        return self.deck_z1_m + lo, self.deck_z1_m + hi

    def deck_bottom_range(self, points=None) -> tuple[float, float]:
        lo, hi = self.deck_lift_range(points)
        return self.deck_z0_m + lo, self.deck_z0_m + hi


@dataclass(frozen=True)
class ResolvedFloorOpeningPocketClosure:
    """A validated stair-opening pocket closure: walls, and guards on the deck.

    Kept separate from ``ResolvedFloor`` because one deck can hold several independent
    stair wells.  The only consumer is R312 stair-well edge coverage.
    """

    uid: str
    tag: str
    storey: str
    opening_ref: str
    edge: str
    start_m: float
    end_m: float
    wall_refs: tuple[str, ...]
    pocket_outline: Ring
    source: str
    guard_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class ResolvedBrace:
    """A resolved diagonal brace: its raked wood member(s), hosted for identity.

    Framing members are always carried by a host record — a wall, floor, roof or stair —
    because every consumer needs a storey to file them under and one owning uid to make
    them pickable. A brace belongs to none of those, so it hosts itself rather than
    borrowing a floor whose ``members`` bounding box other consumers read as deck extent.

    A :class:`~typehaus.model.structure.Wedge` is the second tenant, and for the same reason:
    a tapered shim on a rafter belongs to no wall, floor, roof or stair either. ``kind``
    keeps the two apart for every consumer that labels them.
    """

    uid: str
    tag: str
    storey: str
    members: tuple[FramedMember, ...]
    #: What this record actually is — ``"brace"`` or ``"wedge"``. The record and
    #: ``ResolvedModel.braces`` keep the name ``brace`` (acknowledged debt: the second tenant
    #: arrived after the name did), so this is what an emitter and the 3D Inspector label the
    #: thing by. Without it six drainage shims read as knee braces.
    kind: str = "brace"


@dataclass(frozen=True)
class ResolvedFloorHeat:
    """A resolved radiant zone with its plan footprint and transparent wire estimate."""

    uid: str
    tag: str
    storey: str
    system: str
    zone: Ring
    spacing_m: float
    wire_length_m: float


@dataclass(frozen=True)
class ResolvedFinishZone:
    """An in-room floor-finish override — a tile inlay, a hearth pad (→ model FinishZone)."""

    outline: Ring
    material_ref: str
    area_m2: float
    # The tag of the element the zone was DERIVED from — a slab whose own top face is the
    # finished floor (``Slab.floor_finish``). None for a zone authored on the room, which is
    # its own reason. Carried so the Inspector and the takeoff can say *why* a band of a room
    # is a different finish than the room is.
    source_ref: str | None = None
    # The zone net of the deck voids at its level; ``area_m2`` is their area.
    parts: tuple[FinishPart, ...] = ()


@dataclass(frozen=True)
class ResolvedPanelingTrim:
    """One cut board, shared by renderers and the purchased trim takeoff."""

    kind: str
    material_ref: str
    outline: Ring
    z0_m: float
    z1_m: float
    length_m: float
    width_m: float
    thickness_m: float


@dataclass(frozen=True)
class ResolvedPaneling:
    """One wall's share of a ``WallPaneling`` band (→ model/paneling.py).

    A room-scoped paneling resolves to one record per bounding wall it covers, area
    already net of the openings that punch the band — so the takeoff sums, it never
    re-intersects. ``band_z0_m``/``band_z1_m`` are wall-local, measured up from the wall
    base (the room floor), matching ``ResolvedOpening.sill_m``.

    A *line*-scoped paneling resolves the same way, one record per member wall, and its
    band is measured from the line's base instead — so a facade band crossing a storey
    line still arrives here as per-wall records in each wall's own frame, and every
    downstream consumer sums exactly as it did.
    """

    uid: str
    tag: str
    storey: str
    # The room the band belongs to, or ``None`` when it belongs to ``layout_line``.
    room: str | None
    wall_tag: str
    material_ref: str
    area_m2: float
    band_z0_m: float
    band_z1_m: float
    run_m: float
    replaces_wall_finish: bool
    # Its original finish has already been cut from layer geometry and quantities.
    finish_replaced_in_geometry: bool = False
    # The layout line the band belongs to, or ``None`` for the room-scoped path.
    layout_line: str | None = None
    # The band as drawable geometry: a plan rectangle on the wall's room-side face, plus the
    # absolute elevations it spans.
    #
    # ``outline`` is empty and the elevations ``None`` only where the band could not be placed
    # (a wall whose axis is degenerate). Consumers must treat that as "no geometry", never as
    # a zero-area band: the area above is still right and still bills.
    #
    # NOTE ``outline`` is the GROSS rectangle (run x thickness), the one ``area_m2`` was
    # measured on before its openings were subtracted. What gets DRAWN is ``pieces``.
    outline: Ring = ()
    z0_m: float | None = None
    z1_m: float | None = None
    thickness_m: float = 0.0
    # The drawable band net of its openings: ``(outline, z0_m, z1_m)`` per piece, absolute
    # elevations. A band stands proud of the wall, so drawing the gross rectangle laid the
    # study's walnut straight across D-M-STUDY.
    pieces: tuple[tuple[Ring, float, float], ...] = ()
    trim_pieces: tuple[ResolvedPanelingTrim, ...] = ()
    # A sheet-backed treatment retains the existing base, built out over its backing.
    retains_baseboard: bool = False


@dataclass(frozen=True)
class ResolvedWindowStool:
    """One window's interior sill board, sized (→ model/millwork.py).

    ``depth_m`` is ``None`` when the window type authors no ``frame_depth``: the derivation
    has an unknown term, so the stool reports UNKNOWN and carries no depth rather than
    guessing one (#32). ``return_m`` and ``frame_depth_m`` are the derivation's two terms,
    carried so a schedule can show its own arithmetic instead of asserting a number.
    """

    uid: str
    tag: str
    storey: str
    window_ref: str
    wall_tag: str
    assembly: str
    material_ref: str
    thickness_m: float
    length_m: float          # finished length: rough opening width + 2 x horn
    depth_m: float | None    # finished depth, front edge to back
    overhang_m: float
    horn_m: float
    profile: str
    # Interior finish face -> window mount plane, off the host wall's own layers. This is
    # why the four host assemblies give four different stool depths, and why nothing here
    # is authored per window.
    return_m: float | None
    frame_depth_m: float | None
    # The third term: how far the unit stands proud of that plane (``WindowSeat.proud_m``).
    proud_m: float = 0.0
    # True when derived from the house's ``MillworkStandard`` rather than authored as its
    # own ``WindowStool``. An authored stool always wins for its window.
    derived: bool = True
    # One radius per ``window_stool_ring`` vertex (``countertop_edges.stool_corner_radii``):
    # the front corners and the shoulder notches. Empty = square.
    corner_radii_m: tuple[float, ...] = ()
    # How far inside the rough opening the shoulder notches sit: a fabricated stool wraps
    # the finished drywall return (→ countertop_edges.stool_wrapping_return). 0 = the RO.
    notch_inset_m: float = 0.0
    # ``WindowType.sill_rail_height`` / ``sash_overlap``: None/0 seat on the drawn rail.
    sill_rail_m: float | None = None
    sash_overlap_m: float = 0.0
    inward_sash_bottom_m: float | None = None


@dataclass(frozen=True)
class ResolvedCountertop:
    """One fabricated slab over a run of base cabinets (→ model/millwork.py).

    ``outline`` is the slab in plan — the union of each host's covered rectangle, grown by
    the front overhang — and ``area_m2`` is its area, which is what the fabricator quotes
    and what the estimate multiplies. Neither is authored anywhere: move a cabinet and both
    move with it, which is the whole reason this element exists.

    ``unsupported_overhang_m`` is the cantilever past the carcass. ``support`` says what
    carries it, and the two together are all ``advisory.countertop_overhang`` reads.
    """

    uid: str
    tag: str
    storey: str
    room: str | None
    hosts: tuple[str, ...]
    material_ref: str
    thickness_m: float
    depth_m: float
    length_m: float
    overhang_m: float
    unsupported_overhang_m: float
    support: str
    profile: str
    outline: Ring
    area_m2: float
    cutouts: tuple[Ring, ...] = ()
    # The fixture each cutout belongs to, in ``cutouts`` order.
    cutout_refs: tuple[str, ...] = ()
    holes: tuple[ResolvedCountertopHole, ...] = ()
    # Fabrication edges (``resolve/countertop_edges.py``): one kind per outline edge i
    # (outline[i] -> outline[i+1]), one radius per vertex, and the edges whose probes
    # disagreed (graded by ``advisory.countertop_fabrication``). ``area_m2`` stays the
    # square-cornered area: a yard quotes the rectangle.
    corner_radius_m: float = 0.0  # authored, for exposed convex corners
    edge_kinds: tuple[str, ...] = ()
    corner_radii_m: tuple[float, ...] = ()
    mixed_edges: tuple[int, ...] = ()


@dataclass(frozen=True)
class ResolvedCountertopHole:
    """A drilled hole through a countertop, placed from a fixture's ``countertop_holes``."""

    center: tuple[float, float]
    diameter_m: float
    purpose: str
    fixture_ref: str


@dataclass(frozen=True)
class ResolvedShelf:
    """One bay's worth of identical shelf boards inside a :class:`ResolvedShelfBank`."""

    bay_index: int
    width_m: float
    depth_m: float | None
    clear_height_m: float
    count: int


@dataclass(frozen=True)
class ResolvedShelfBank:
    """A run of shelves in one case, bay by bay (→ model/millwork.py).

    ``depth_m`` is ``None`` only when the bank authors none and its host resolves to
    neither a wall pocket nor a placeable footprint — UNKNOWN, not a default depth.
    """

    uid: str
    tag: str
    storey: str
    host: str
    host_kind: str  # "wall" | "placeable"
    material_ref: str
    thickness_m: float
    depth_m: float | None
    profile: str
    procurement: str
    shelves: tuple[ResolvedShelf, ...]
    part: str = ""


@dataclass(frozen=True)
class ResolvedRoom:
    uid: str
    tag: str
    storey: str
    occupancy: str
    conditioned: bool
    # The finish face: the axis cell minus every wall layer on the storey (wall_faces.py).
    clear_face: Ring
    area_m2: float
    floor_finish: str | None
    # The raw wall-axis cell. Ownership ("which room is this point in") reads this, so a
    # point inside a wall still belongs to a room (resolve/room_lookup.py).
    axis_face: Ring = ()
    # Authored in-room overrides of ``floor_finish``. ``Room.finish_zones`` had no field here
    # at all, so a FinishZone written in plan source was silently dropped at resolve and
    # reached no viewer, emitter or takeoff. ``area_m2`` is the zone clipped to the room, so
    # a takeoff can subtract it from the room's field finish without re-intersecting.
    finish_zones: tuple[ResolvedFinishZone, ...] = ()
    # Finish covers the clear face less zones/voids/fixtures, plus doorway reveals.
    # ``area_m2`` stays the gross room area; takeoff bills these net finish parts.
    field_finish: tuple[FinishPart, ...] = ()
    field_area_m2: float = 0.0
    # Physical fixture installation footprints; coatings may continue beneath them.
    floor_finish_exclusions: tuple[FinishPart, ...] = ()
    # --- derived head and glazing ----------------------------------------------------------
    # ``clear_height_m`` is floor to the LOWEST thing over the room — deck, slab, or SOFFIT.
    # The soffit is the part that was missing everywhere: ``ceiling_over._is_ceiling_deck``
    # admits a FloorSystem and a non-walking Slab and nothing else, so a dropped duct box
    # was invisible to every question about head height. ``None`` where nothing derivable is
    # overhead — a room under a roof rather than a deck answers through
    # ``roof_headroom_areas`` instead, which is an area question, not a single height.
    #
    # ``glazed_area_m2`` / ``operable_glazed_area_m2`` are the room's glass and the part of
    # it that opens — **two areas, not a ratio, and neither pre-multiplied by a code
    # factor**. R303.1 states two independent tests (8% glazed, 4% openable with operable
    # units at half) and both must stay expressible; the halving is the check's, not the
    # model's. ``None`` means a window type did not resolve, which is not the same fact as
    # zero glazing and must not be flattened into it.
    #
    # ``head_limited_area_m2`` is ``area_m2`` with the part a roof rakes below 5'-0" of clear
    # head taken off (R304.3 / ANSI Z765). It is NOT a substitute for ``area_m2``: the floor
    # under a rake is still sheathed, finished and heated, so every takeoff, finish and
    # energy consumer must keep reading ``area_m2``. This is the number for the question
    # "how big is this room" — catlin's attic pocket answers 134 sf to the first and 6 sf to
    # the second, and the second one is the true one.
    clear_height_m: float | None = None
    soffit_area_m2: float = 0.0
    head_limited_area_m2: float | None = None
    glazed_area_m2: float | None = None
    operable_glazed_area_m2: float | None = None
    # The authored sentence from ``Room.exposed_services`` — this room's ceiling is
    # deliberately left open and its services are meant to be seen. Carried through
    # verbatim because ``mep.run_in_finished_volume`` quotes it in its PASS: a reviewer
    # reads the decision, not a silence. ``None`` is the ordinary finished ceiling.
    exposed_services: str | None = None
    # ``Room.closed_to_services``: a storage room graded and routed as finished.
    closed_to_services: str | None = None


@dataclass(frozen=True)
class BoundaryCondition:
    """A derived boundary condition keyed for Transition matching."""

    kind: ConditionKind
    assemblies: tuple[str, ...]
    detail: str
    element_tags: tuple[str, ...]
    key: str  # canonical string form for matching + enumeration


@dataclass(frozen=True)
class ResolvedPipeRun:
    """One validated plumbing run — a routed 3D polyline.

    ``z_m`` carries the absolute project-frame invert at every path vertex (None when the
    run was authored with no elevations at all); ``z_start_m``/``z_end_m`` remain for the
    consumers that only need the endpoints. ``length_m`` is developed 3D length —
    vertical drops (repeated plan point, different z) count."""

    uid: str
    tag: str
    storey: str
    system: str
    path: Ring
    diameter_m: float
    z_start_m: float | None
    z_end_m: float | None
    length_m: float
    serves: tuple[str, ...] = ()  # ``PipeRun.serves``: the fixtures/head this run carries
    sanitary: bool = True
    # A lineset (#139): liquid OD, multi port, and the lagged bundle's enclosing circle.
    liquid_diameter_m: float | None = None
    outdoor_port: str | None = None
    bundle_diameter_m: float | None = None
    z_m: tuple[float, ...] | None = None  # per-vertex absolute inverts, len == len(path)
    wall_refs: tuple[str | None, ...] = ()  # host wall per segment; () -> none declared
    material: str | None = None
    finish: str | None = None      # applied coating, e.g. "lacquered" over copper
    insulation: str | None = None  # pipe-insulation spec, billed by the foot; None -> bare
    freeze_protection: str | None = None  # heater cable, billed by the foot beside it


@dataclass(frozen=True)
class ResolvedDrainCleanout:
    uid: str
    tag: str
    storey: str
    pipe_ref: str
    position: tuple[float, float]
    fitting_z_m: float
    cap_position: tuple[float, float]
    cap_z_m: float
    direction: str
    access: str
    wall_ref: str | None
    clear_width_m: float
    clear_depth_m: float
    accessible: bool
    diameter_m: float
    system: str = "drain"  # "storm" on a downspout's riser


@dataclass(frozen=True)
class ResolvedPipeAccessory:
    """A supply device located on its run or a fixture's physical connection.

    ``z_m`` is absolute project-frame like every other resolved z: authored elevations are
    storey-relative, and where none was authored the resolver has already substituted the
    host run's elevation (interpolated for an arrestor tee). A fixture-mounted device
    uses its connection origin for ``position`` /
    ``z_m`` and carries the outward connection axis in ``direction``; its solid owns the
    full body bounds, which need not be centred on that origin."""

    uid: str
    tag: str
    storey: str
    kind: str
    position: tuple[float, float]
    z_m: float
    pipe_ref: str | None = None
    # The host run's system ("water_cold"/"water_hot"/…) and bore, copied at resolve so a
    # check or a schedule row does not have to re-find the run to size the device.
    system: str | None = None
    diameter_m: float | None = None
    serves: tuple[str, ...] = ()
    accessible: bool = False
    room: str | None = None
    wall_ref: str | None = None
    model: str = ""
    install_parts: tuple[str, ...] = ()
    fixture_ref: str | None = None
    product_ref: str | None = None
    direction: tuple[float, float, float] | None = None


@dataclass(frozen=True)
class ResolvedSolarPanel:
    """One PV module as a tilted box on its roof plane.

    ``corners_bottom``/``corners_top`` are matching counter-clockwise (in plan) rings of
    four 3D points in metres — the module underside (standoff off the roof plane) and its
    face. Every emitter (IFC faceted shell, glTF triangles, viewer geometry) reads these
    same corners, so the tilt math lives in resolve/solar.py alone."""

    uid: str
    tag: str
    storey: str
    roof_ref: str
    corners_bottom: tuple[tuple[float, float, float], ...]
    corners_top: tuple[tuple[float, float, float], ...]
    watts: float
    product: str = ""
    # Electrical identity of the module, carried through unchanged from the authored
    # SolarPanel (→ model/structure.py): series string, rated and cold-corrected Voc, and
    # whether a SunSpec RSD receiver is fitted. The solar takeoff and the 690.12 check
    # read these; the tilt math ignores them.
    string: str = ""
    voc: float | None = None
    voc_cold: float | None = None
    isc: float | None = None
    rsd: bool = False


@dataclass(frozen=True)
class ResolvedConduitRun:
    """One raceway trunk: plan polyline + absolute end elevations, developed length.

    ``length_m`` is the pull length — plan length plus the vertical rise between the two
    end elevations (the run rises at its last point; → model/mep.py ConduitRun)."""

    uid: str
    tag: str
    storey: str
    path: Ring
    trade_size_m: float
    z_start_m: float | None
    z_end_m: float | None
    length_m: float
    from_ref: str | None = None
    to_ref: str | None = None
    # ``Service`` value, or None for a capped spare (→ model/mep.py ConduitRun.service).
    service: str | None = None
    #: Project-frame absolute height at every path vertex, when the run AUTHORS one
    #: (→ model/mep.py ConduitRun.elevations). ``None`` means the model holds two end
    #: elevations and a drawing convention — a **schematic profile**, which
    #: ``mep_queries.conduit_vertical_profile`` will still reconstruct and which a check
    #: must report as a coverage gap rather than grade as placed.
    z_m: tuple[float, ...] | None = None
    #: Interior ``path`` indices authored as pull boxes (→ model/mep.py ConduitRun).
    pull_points: tuple[int, ...] = ()
    #: ``RacewayMaterial`` value: ``emt`` | ``ent`` | ``pvc``.
    material: str = "emt"
    #: Circuit tags pulled through it (→ model/mep.py ConduitRun.circuits).
    circuits: tuple[str, ...] = ()
    #: None for an authored run. A derived one names its reason: ``nm_sleeve`` (a surface
    #: box's drop, resolve/device_boxes.py), ``fh_sensor`` / ``fh_cold_lead`` (a floor-heat
    #: thermostat's raceways, resolve/floor_heat_leads.py). Not a trunk: no conductors, no
    #: data reach, no bend grading.
    derived: str | None = None
    #: Cast into concrete by design (a slab sensor tube): no sleeve, no straps.
    cast_in: bool = False
    #: A derived NM sleeve stopped under this run short of the ceiling, by ``unsleeved_m``
    #: (→ resolve/device_drops.py; graded by ``electrical.nm_sleeve_reach``).
    stops_under: str | None = None
    unsleeved_m: float = 0.0


@dataclass(frozen=True)
class ResolvedLightRun:
    """One linear luminaire run: plan polyline, mounted height, developed length.

    A ``ResolvedConduitRun`` sibling. ``z_m`` is the project-frame absolute height of the
    authored ``Mount``; ``z_path_m`` is the height at every ``path`` vertex (``z_m`` plus
    the run's ``rise``), and ``length_m`` is the developed length along that slope
    (→ model/mep.py LightRun)."""

    uid: str
    tag: str
    storey: str
    path: Ring
    z_m: float
    length_m: float
    type_ref: str
    circuit: str | None = None
    psu_ref: str | None = None
    controlled_by: tuple[str, ...] = ()
    room: str | None = None
    z_path_m: tuple[float, ...] = ()  # per path vertex; empty reads as level at z_m

    soffit_ref: str | None = None
    emission_side: str = "left"
    #: ``shadow_gap`` where the run sits in a gypsum ceiling or soffit board's edge reveal
    #: and the house has a shadow-gap profile (→ resolve/drywall_led.py); ``z_m`` is then
    #: the board's room face. ``section`` is that profile's swept parts, ``(key, quad)`` with
    #: quad corners ``(across toward the emission side, drop below z)``; empty is the
    #: surface channel (→ resolve/geometry.light_run_parts).
    profile: str = "surface"
    section: tuple[tuple[str, tuple[tuple[float, float], ...]], ...] = ()
    #: The ceiling solid or soffit the shadow-gap reveal is cut from, or the Sill to Soffit
    #: trim a surface run is hosted on (→ resolve/trim_led.py).
    host_ref: str | None = None
    #: The reveal's width, cut from the host board (shadow gap only).
    aperture_m: float | None = None
    #: LED construction (decision #137, → resolve/led_sections.py): the channel the
    #: section was built from, which way it opens, and the rigid modules filling the run
    #: (``spans_m``: each module's (start, end) along the developed length; empty is one
    #: continuous piece). ``end_caps`` sweeps the ``endcap`` part past each open end.
    channel_ref: str | None = None
    aperture: str | None = None
    modules_m: tuple[float, ...] = ()
    spans_m: tuple[tuple[float, float], ...] = ()
    end_caps: bool = False
    #: The 24 V wiring (→ resolve/led_leads.py): its controller and the fed path end.
    controller_ref: str | None = None
    feed: str | None = None

    def vertex_z(self) -> list[float]:
        return list(self.z_path_m) if self.z_path_m else [self.z_m] * len(self.path)


@dataclass(frozen=True)
class ResolvedSleeve:
    """A cast-in-place sleeve, plus how far it sits from the fixture's expected drain point.

    ``host_slab`` keeps its historical name but may now be any concrete host —
    ``host_category`` says which ("slab" | "footing" | "wall"), or "framed_wall" for a
    sleeve set through a framed wall's sheathing and outboard layers. ``axis`` is "vertical"
    for a through-slab drop, "horizontal" for a foundation-wall/rim crossing whose
    centerline sits at ``center_z_m``."""

    uid: str
    tag: str
    storey: str
    host_slab: str
    center: tuple[float, float]
    pipe_d_m: float
    sleeve_d_m: float
    z0_m: float
    z1_m: float
    serves_fixture: str | None
    expected_center: tuple[float, float] | None  # None -> UNKNOWN, not silent PASS
    offset_m: float | None
    axis: str = "vertical"
    host_category: str = "slab"
    center_z_m: float | None = None  # horizontal sleeves: absolute centerline elevation
    purpose: str = "drain"
    # A framed-wall sleeve ("framed_wall" host): its own bore length, and the seal and
    # annulus insulation it states. Cast sleeves leave all three None.
    length_m: float | None = None
    seal: str | None = None
    insulation: str | None = None
    serves_duct: str | None = None  # the DuctRun a framed-wall seal is for


@dataclass(frozen=True)
class ResolvedDrainTile:
    """A ``DrainTile`` spec flattened to SI, carried on the bedding that runs it.

    The bare ``drain_tile: bool`` says only that one exists, which left the take-off billing
    every tile on the project as one undifferentiated run of pipe and the perimeter-drain
    detail with nowhere to read a size from. Everything downstream groups and draws on this.
    """

    diameter_m: float
    material: str
    sock: bool
    discharge: str | None
    rock_width_m: float | None
    rock_depth_m: float | None


@dataclass(frozen=True)
class ResolvedFootingBedding:
    """Bedding prep resolved against its host — a footing solid, or the wall founded on it."""

    uid: str
    tag: str
    storey: str
    host: str  # Footing tag, or the wall tag when the bed is what the wall stands on
    outline: Ring
    # ``z0_m`` is the DRAINED section's bottom — what frost reads. A soakaway course hangs
    # below it to ``soakaway_z0_m``; anything measuring stone (takeoff, stone bodies, the
    # 3D and IFC) reads ``stone_z0_m``. A consumer that misses the course fails safe.
    z0_m: float  # bottom of the drained, frost-counted section
    z1_m: float  # top of bedding == footing underside
    aggregate: str
    geotextile: bool
    drain_tile: bool
    perimeter_insulation_m: float | None
    cast_foam_in_aggregate: bool
    # None where the bedding only carries the bool — see ResolvedDrainTile.
    drain_tile_spec: ResolvedDrainTile | None = None
    # The authored non-frost-susceptible gradation claim — see FootingBedding. None = not
    # stated, which is not the same as False and never counts toward a frost depth.
    non_frost_susceptible: bool | None = None
    # Bottom of the flood course under the drained section; None = no course.
    soakaway_z0_m: float | None = None
    void_ratio: float | None = None
    infiltration_in_per_hr: float | None = None
    infiltration_basis: str = "presumed"
    #: A pipeless bed's authored outlet: the soakaway bed its stone drains into.
    discharge_ref: str | None = None
    #: A footing's face out to its pipe's centre; 0 where the bed has no footing to run beside.
    tile_offset_m: float = 0.0
    #: ``outline`` widened to hold that pipe, for what draws the stone; None = ``outline``.
    stone_ring: Ring | None = None

    @property
    def drawn_outline(self) -> Ring:
        return self.stone_ring or self.outline

    @property
    def in_drainage(self) -> bool:
        """Takes part in drainage: runs a tile, floods a course, or drains into one."""
        return (self.drain_tile or self.soakaway_z0_m is not None
                or self.discharge_ref is not None)

    @property
    def stone_z0_m(self) -> float:
        """The bottom of ALL the stone — the excavation floor."""
        return self.soakaway_z0_m if self.soakaway_z0_m is not None else self.z0_m


@dataclass(frozen=True)
class ResolvedDuct:
    """A validated duct run — bay occupancy/bearing-crossing derived by ``resolve.mep``."""

    uid: str
    tag: str
    storey: str
    system: str
    path: Ring
    width_m: float
    depth_m: float
    routing: str
    floor_ref: str | None
    crossings: tuple[tuple[float, float], ...]  # bearing-line crossing points
    conflicts: tuple[str, ...]  # non-empty -> structural FAIL, named per conflict
    depth_ok: bool  # duct depth fits within the joist depth
    design_cfm: float | None = None  # authored intent, echoed for the duct schedule
    # Round section, when the run has one. ``width_m``/``depth_m`` are then both the
    # diameter, so every consumer that measures a duct against a bay, a soffit or a sheet
    # keeps working without asking which shape it is; this field is what the *takeoff* and
    # the sweep need, because a 6" round and a 6x6 rectangular are two different orders.
    diameter_m: float | None = None
    # Absolute project-frame centreline elevation per path vertex, mirroring
    # ``ResolvedPipeRun.z_m``. Never None: where the run authors nothing the resolver
    # derives one z from its joist bay, its soffit or the storey datum, so a consumer never
    # has to re-derive it.
    z_m: tuple[float, ...] = ()
    # Developed length, plan run plus every rise: what the BOM bills.
    length_m: float = 0.0
    material: str | None = None
    insulation: str | None = None
    lining: str | None = None
    soffit_ref: str | None = None
    #: (x, y, z) of each turn ``DuctRun.adjustable_elbows`` makes with the adjustable elbow.
    adjustable_points: tuple[tuple[float, float, float], ...] = ()


@dataclass(frozen=True)
class StackEdge:
    """A derived vertical wall-line stack edge (lower ↔ upper) (#43)."""

    lower_wall: str
    upper_wall: str
    overlap_m: float
    width_change: bool


@dataclass(frozen=True)
class ResolvedCanvasObject:
    """Resolved physical-space geometry for a free or wall-attached placeable."""

    uid: str
    tag: str
    storey: str
    domain: str
    kind: str
    type_ref: str | None
    room: str | None
    position: tuple[float, float]
    z_m: float
    rotation_degrees: float
    footprint: Ring
    # The body's absolute z band (bottom, top); the top is None when the type states no height.
    body_z0_m: float | None = None
    body_z1_m: float | None = None
    body_mesh: GMesh | None = None
    required_clearances: tuple[Ring, ...] = ()
    recommended_clearances: tuple[Ring, ...] = ()
    attachment_wall: str | None = None
    attachment_face: str | None = None
    host_fixture_ref: str | None = None
    # Tag of the furniture group this object belongs to — the anchor's own tag, shared by the
    # anchor and every occupant of its zone (→ resolve/placeable_groups). ``None`` when the
    # object stands alone. Group members do not encroach on each other's recommended
    # clearance, and a UI that drags a table can drag its chairs with it.
    placement_group: str | None = None
    # The circuit that feeds this object, for the placeables that consume power
    # (ElectricalDevice, Equipment, Register); ``None`` for a sofa. Carried so the UI can
    # answer "which circuit is this outlet on?" from the selection, without re-deriving the
    # panel schedule in the browser.
    circuit: str | None = None
    # The *authored* mount, carried alongside the resolved ``z_m`` it produced. An editor needs
    # both: z_m to draw the object, the mount to show (and write back) the height someone
    # actually typed — "46 in above this floor" survives a storey datum change, 2.34 m does not.
    mount: Mount | None = None
    # A hung luminaire's cable: top of its body to the surface plumb above it, and that
    # surface's tag (→ resolve/suspension.py). Negative when the body runs through it;
    # ``None`` for anything not hung, or hung under nothing the model resolved.
    suspension_m: float | None = None
    suspended_from: str | None = None
    #: A seat on several ropes: ``(x, y, cable_m)`` per hang point, x/y in the item's frame.
    #: ``suspension_m`` is then the shortest of them. Empty for a single point at the centre.
    suspension_points: tuple[tuple[float, float, float], ...] = ()
    model_frame: PlaceableFrame | None = None


@dataclass(frozen=True)
class ResolvedPlant:
    """One plant a bed or a specimen resolved to (``resolve/landscape.py``)."""

    tag: str
    type_ref: str
    position: tuple[float, float]
    ground_z_m: float
    height_m: float
    spread_m: float
    source_ref: str  # the Plant or PlantingBed tag
    accent: bool = False
    training: str = "free"
    # The drawn model (``resolve/plant_models.py``): which prototype in
    # ``ResolvedModel.plant_models``, turned and scaled into place. ``uid`` is the uid of the
    # plant's bounding solid, which is what a click on the model selects.
    uid: str = ""
    storey: str = ""
    model_ref: str = ""
    rotation_rad: float = 0.0
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    material_by_role: tuple[tuple[str, str], ...] = ()


@dataclass
class ResolvedModel:
    plan: PlanModel
    clear_zones: list[ResolvedClearZone] = field(default_factory=list)
    walls: list[ResolvedWall] = field(default_factory=list)
    junctions: list[ResolvedJunction] = field(default_factory=list)
    openings: list[ResolvedOpening] = field(default_factory=list)
    solids: list[ResolvedSolid] = field(default_factory=list)
    construction_returns: list[ResolvedConstructionReturn] = field(default_factory=list)
    roofs: list[ResolvedRoof] = field(default_factory=list)
    # Roof openings framed round a dormer (resolve/framing/roof_opening.py, R802.9).
    roof_openings: list[RoofOpening] = field(default_factory=list)
    # Dormers built on their host's deck (resolve/framing/dormer_overframe.py).
    overframed_dormers: list[OverframedDormer] = field(default_factory=list)
    # Taller-wall faces an attached building covers (resolve/wall_abutment.py).
    wall_abutments: list[WallAbutment] = field(default_factory=list)
    stairs: list[ResolvedStair] = field(default_factory=list)
    floors: list[ResolvedFloor] = field(default_factory=list)
    # A wall over a wall along a floor's joists, station by station (→ resolve/stacked_ladder.py).
    stacked_ladders: list[LadderLine] = field(default_factory=list)
    fireblocks: list[ResolvedFireblock] = field(default_factory=list)
    floor_opening_pocket_closures: list[ResolvedFloorOpeningPocketClosure] = field(
        default_factory=list
    )
    soffits: list[ResolvedSoffit] = field(default_factory=list)
    plants: list[ResolvedPlant] = field(default_factory=list)
    plant_models: dict[str, PlantPrototype] = field(default_factory=dict)
    braces: list[ResolvedBrace] = field(default_factory=list)
    floor_heat: list[ResolvedFloorHeat] = field(default_factory=list)
    rooms: list[ResolvedRoom] = field(default_factory=list)
    ceilings: list[ResolvedCeiling] = field(default_factory=list)
    panelings: list[ResolvedPaneling] = field(default_factory=list)
    # Interior millwork: derived stools and shelf banks (→ resolve/millwork.py).
    window_stools: list[ResolvedWindowStool] = field(default_factory=list)
    window_returns: list[ResolvedWindowReturn] = field(default_factory=list)
    shelf_banks: list[ResolvedShelfBank] = field(default_factory=list)
    countertops: list[ResolvedCountertop] = field(default_factory=list)
    # Clear jamb-bay replacements share their net area with foam and batt takeoff.
    jamb_fills: list[ResolvedJambFill] = field(default_factory=list)
    # Derived base and door casing off the house's ``TrimStandard`` (→ resolve/interior_trim.py).
    base_runs: list[ResolvedBaseRun] = field(default_factory=list)
    door_casings: list[ResolvedDoorCasing] = field(default_factory=list)
    # Exposed panel rib ends at each eave and how they close (→ resolve/roof_eave_rib_ends.py).
    eave_sealing_runs: list[ResolvedEaveSealingRun] = field(default_factory=list)
    # Drywall beads and shadow-gap LED reveals off the house's DrywallStandard (#103).
    drywall_trims: list[ResolvedDrywallTrim] = field(default_factory=list)
    wall_ends: list[ResolvedWallEnd] = field(default_factory=list)
    # Structural sheathing laid sheet by sheet (#146, ``resolve/sheet_layout.py``).
    sheet_layouts: list[ResolvedSheetLayout] = field(default_factory=list)
    # Wall skin above the plate (#184, ``resolve/roof_edge.py``) and its own sheets, kept out
    # of ``sheet_layouts`` so bracing never reads a panel over a truss. Read via ``skin_of``.
    wall_skin_extensions: list[WallSkinExtension] = field(default_factory=list)
    skin_sheet_layouts: list[ResolvedSheetLayout] = field(default_factory=list)
    # A leafless through opening's wrap, one record per gypsum face (#122).
    passage_wraps: list[ResolvedPassageWrap] = field(default_factory=list)
    conditions: list[BoundaryCondition] = field(default_factory=list)
    stack_edges: list[StackEdge] = field(default_factory=list)
    # Derived wall-line chains (#43), built from the *authored* plan in the first stage:
    # ``topology`` reads a wall's line while it resolves that wall. Never exported.
    layout_lines: list[ResolvedLayoutLine] = field(default_factory=list)
    pipe_runs: list[ResolvedPipeRun] = field(default_factory=list)
    drain_cleanouts: list[ResolvedDrainCleanout] = field(default_factory=list)
    pipe_accessories: list[ResolvedPipeAccessory] = field(default_factory=list)
    sleeves: list[ResolvedSleeve] = field(default_factory=list)
    ducts: list[ResolvedDuct] = field(default_factory=list)
    # Derived off the house's DuctStandard (#114): parts and hangers (→ resolve/duct_parts.py).
    duct_parts: list[ResolvedDuctPart] = field(default_factory=list)
    duct_supports: list[ResolvedDuctSupport] = field(default_factory=list)
    conduits: list[ResolvedConduitRun] = field(default_factory=list)
    # Derived device boxes, one per boxed wall device (→ resolve/device_boxes.py, #93).
    device_boxes: list[ResolvedDeviceBox] = field(default_factory=list)
    # A shower's door in world space and its free swing (→ resolve/shower_enclosures.py, #152).
    shower_enclosures: list[ResolvedShowerEnclosure] = field(default_factory=list)
    # Derived NEC labels, one record per label (→ resolve/electrical_labels.py).
    electrical_labels: list[ResolvedElectricalLabel] = field(default_factory=list)
    # One head per Alarm: point and body for viewer/GLB/IFC (→ resolve/alarm_heads.py).
    alarm_heads: list[ResolvedAlarmHead] = field(default_factory=list)
    light_runs: list[ResolvedLightRun] = field(default_factory=list)
    # Derived 24 V leads off the house's LedStandard (→ resolve/led_leads.py, #137).
    led_leads: list[ResolvedLedLead] = field(default_factory=list)
    linesets: list[ResolvedLineset] = field(default_factory=list)  # → resolve/linesets.py, #139
    appliance_vents: list[ResolvedApplianceVent] = field(default_factory=list)
    # Metal-wall crossings and exterior mounts (→ resolve/wall_penetrations.py, #142).
    wall_penetrations: list[ResolvedWallPenetration] = field(default_factory=list)
    mount_blocks: list[ResolvedMountBlock] = field(default_factory=list)
    # Below-grade escape wells (→ resolve/window_wells.py, #172).
    window_wells: list[ResolvedWindowWell] = field(default_factory=list)
    # Ceiling hatches into a truss attic (→ resolve/attic_accesses.py, #173).
    attic_accesses: list[ResolvedAtticAccess] = field(default_factory=list)
    solar_panels: list[ResolvedSolarPanel] = field(default_factory=list)
    footing_beddings: list[ResolvedFootingBedding] = field(default_factory=list)
    # Pour slab uid -> (authored outline, authored voids, voids after the clip): the floor a
    # slab clipped at its footings still presents (→ resolve/slab_clip.py).
    slab_floor_plans: dict[str, tuple[Ring, tuple[Ring, ...], tuple[Ring, ...]]] = field(
        default_factory=dict)
    # Earthwork beside and around the beds (→ resolve/wall_column.py, resolve/excavation.py).
    wall_columns: list[ResolvedWallColumn] = field(default_factory=list)
    excavations: list[ResolvedExcavation] = field(default_factory=list)
    canvas_objects: list[ResolvedCanvasObject] = field(default_factory=list)
    # Hang points and the joist line each framed (→ resolve/suspension_anchors.py).
    suspension_anchors: list[ResolvedSuspensionAnchor] = field(default_factory=list)
    equipment_hangers: list[ResolvedEquipmentHanger] = field(default_factory=list)
    # Every solid the building contributes, built once so the emitters only serialize it.
    # ``resolve_preview`` (the drag-overlay path) skips the stage.
    geometry: GeometryModel | None = None
    # Bars, one set per reinforced host. NOT framed members: ``all_members()`` never has one.
    rebar: list[ResolvedRebarSet] = field(default_factory=list)
    # Every placed STHD, as drawn (→ resolve/connector_geometry/embedded_straps.py).
    embedded_straps: list[EmbeddedStrap] = field(default_factory=list)
    # Electrodes, bonds and bonding systems (→ resolve/grounding.py, decision #123).
    grounding: ResolvedGrounding | None = None
    # Per-stage resolve timings in milliseconds, for the UI's `perf` payload.
    timings: dict[str, float] = field(default_factory=dict)
    # Tag -> element, across the collections ``index_by_tag`` lists, first wins; any other
    # record answers None. ``resolve()``'s last step, or a later stage would leave it stale.
    _tag_index: dict[str, object] = field(default_factory=dict, repr=False, compare=False)
    # The derived thermal boundary (~40 ms, read many times in one check pass), cached by
    # ``envelope_geometry(model)`` on first ask. Not serialized, not compared.
    _envelope_geometry: object | None = field(default=None, repr=False, compare=False)

    def index_by_tag(self) -> None:
        """Build ``_tag_index``. Call once, after every resolve stage has run."""
        index: dict[str, object] = {}
        for collection in (
            self.clear_zones, self.walls, self.openings, self.solids, self.construction_returns,
            self.roofs,
            self.stairs, self.floors, self.soffits, self.braces, self.floor_heat, self.rooms,
            self.panelings, self.window_stools, self.shelf_banks, self.countertops,
            self.base_runs, self.door_casings,
            self.pipe_runs, self.drain_cleanouts, self.pipe_accessories, self.sleeves, self.ducts,
            self.conduits, self.light_runs, self.solar_panels, self.footing_beddings,
            self.canvas_objects, self.excavations,
        ):
            for element in collection:
                tag = getattr(element, "tag", None)
                if tag is not None and tag not in index:
                    index[tag] = element
        self._tag_index = index

    def by_tag(self, tag: str) -> object | None:
        """The element ``index_by_tag`` filed under ``tag``; walls alone before it has run
        (a hand-built model in a test)."""
        if self._tag_index:
            return self._tag_index.get(tag)
        return self.wall(tag)

    def wall(self, tag: str) -> ResolvedWall | None:
        if self._tag_index:
            element = self._tag_index.get(tag)
            return element if isinstance(element, ResolvedWall) else None
        return next((w for w in self.walls if w.tag == tag), None)

    def all_members(self) -> list[FramedMember]:
        out: list[FramedMember] = []
        for w in self.walls:
            out.extend(w.members)
        for stair in self.stairs:
            out.extend(stair.members)
        for floor in self.floors:
            out.extend(floor.members)
        for roof in self.roofs:
            out.extend(roof.members)
        for brace in self.braces:
            out.extend(brace.members)
        for soffit in self.soffits:
            out.extend(soffit.members)
        return out
