"""Interior millwork — the solid-hardwood pieces a mill cuts, not a lump allowance.

Deliberately *not* ``model/trim.py``: that module's docstring scopes it to envelope edge
runs along a deck or roof edge (fascia, gutter, drip), and an interior stool has nothing to
do with that responsibility (AGENTS.md §1.1). This parallels ``model/paneling.py`` — one
interior-finish concept, in its own file.

Two derived-geometry elements and one declaration:

* :class:`WindowStool` — the interior sill board returning from the window frame to the
  room. Its ``depth`` is normally ``None`` and **derived from the host wall**, because the
  house's windows are *outie*: they sit in a mount plane 6" outboard of the sheathing, and
  ``notes/outie_window_truss_detail.md`` records that no window here carries a depth
  dimension at all — the plane follows the outermost furring layer. An authored stool depth
  would silently drift the first time the wall's foam or girt depth moved, which is exactly
  the failure ``EaveTrim`` exists to prevent on the roof side.
* :class:`ShelfBank` — a run of shelves in one case, bay by bay. A shelf is board stock cut
  to a finished size; a placeable carcass's *symbol* shelves are display geometry built from
  a hard-coded literal (``model/placeable_symbols/_families.py``) and bill nothing.
* :class:`Countertop` — the work surface over a run of base cabinets. Hosted on the
  placeables it covers, so its plan area is *derived* from the run rather than authored:
  a counter is the one piece of millwork whose quantity is a consequence of the layout,
  and a hand-figured square footage in a price file goes stale the first time a cabinet
  moves. It is not drawn — see ``resolve/millwork.py`` for why.
* :class:`TrimStandard` — interior base, door casing and stair skirts, declared once and
  derived per room, per door face and per flight (``resolve/interior_trim.py``).
* :class:`MillworkStandard` — declared once, derived many. It states the default stool
  material/thickness/overhang/horn and the *scope* of which windows get a stool, so 39
  near-identical elements never have to be authored, while a per-window ``WindowStool``
  override stays available.

``MillworkStandard`` is an ``Element`` rather than a bare ``HausModel`` for one reason:
``EaveTrim`` nests inside the ``Roof`` it trims, and interior millwork has no such host.
Authoring it as an element is what lets it live in a ``# haus: editable`` file with a uid
``haus fmt`` mints, like everything else the UI can reach. Exactly one per plan; a second is
an ``integrity.millwork_standard`` error rather than a silent precedence rule.
"""

from __future__ import annotations

from typing import Literal

from pydantic import model_validator

from typehaus.model.base import Element, HausModel
from typehaus.model.door_undercut import DoorUndercut
from typehaus.model.enums import ShelfProcurement
from typehaus.model.registry import register_constructor, register_element
from typehaus.model.window_install import WindowCasing
from typehaus.quantities import Length


@register_element
class WindowStool(Element):
    """The interior sill board under one window, plus its horns.

    ``depth`` is the *finished* board depth, front edge to back edge. Leave it ``None``
    (the normal case) and the resolver derives it from the host wall:

        depth = (interior finish face -> window mount plane) - frame_depth + overhang

    The mount plane is the outer face of the wall's outermost ``FURRING`` layer — the
    cladding nailer the flanges bear on. ``WindowType.frame_depth`` is the only term of
    that sum nothing else in the model knows; absent it the stool reports UNKNOWN and
    carries no depth rather than guessing one (#32).
    """

    window_ref: str
    material_ref: str
    thickness: Length
    # How far the finished board stands proud of the finished interior wall face.
    overhang: Length
    # How far the board runs past the rough opening on EACH side (the horn). Total finished
    # length is the opening width plus twice this.
    horn: Length
    # Finished depth, front edge to back. None = derive from the host wall (the default and
    # the point of the element).
    depth: Length | None = None
    # What the mill runs: "S4S", "eased", "bullnose", ... A stool's front edge is the one
    # part of it anybody touches, so it is a real instruction and not decoration.
    profile: str = "eased"
    # Radius on the two exposed front (horn) corners; None = square (``haus countertops``).
    corner_radius: Length | None = None
    # A fabricated picture frame: head and jambs of this material glued to the stool, in
    # place of the wall's gypsum return (``resolve/window_returns.py``). Thickness defaults
    # to the stool's.
    return_material_ref: str | None = None
    return_thickness: Length | None = None


class ShelfBay(HausModel):
    """One bay of a shelf bank: its clear width, its clear height, its shelf count.

    Per-bay rather than a bank-wide spacing because a raked or stepped case does not divide
    evenly — the attic study's five bays step from a 7'-6" case top down to 4'-6", and a
    uniform spacing would put a shelf through the rake.

    ``shelf_count`` is the number of HORIZONTAL BOARDS in the bay, the case top included:
    the top of a built-in case is cut from the same stock, at the same width, on the same
    day, and a schedule that left it out would under-order every bay by one board.
    ``width`` is the CLEAR width between the bay's partitions — the length a shelf is cut
    to — not the bay's pitch.
    """

    width: Length
    clear_height: Length
    shelf_count: int


@register_element
class ShelfBank(Element):
    """A run of shelves in one case — a built-in pocket or a placeable carcass.

    ``host`` names either a wall tag (a built-in, whose pocket depth is derived from the
    wall's own layers) or a placeable tag (a carcass, whose depth is derived from the
    furniture type's footprint). ``depth`` overrides that derivation, which is what a
    17-1/2" shelf in a 24"-deep pantry needs: a shelf deeper than the available board
    width would otherwise silently become an edge glue-up.
    """

    host: str
    bays: tuple[ShelfBay, ...]
    material_ref: str
    thickness: Length
    # Finished depth, front edge to back. None = derive from the host wall pocket or the
    # carcass footprint depth.
    depth: Length | None = None
    profile: str = "S4S"
    # Optional part name in the milling schedule's location column, as on FurnitureCut.
    part: str = ""
    # A factory shelf panel can be an independent material order or already included with
    # its host cabinet/system.  Only an explicit custom-milled bank is sent to the sawyer.
    procurement: ShelfProcurement = ShelfProcurement.PURCHASED_SEPARATELY


@register_element
class Countertop(Element):
    """The work surface over a run of base cabinets — one fabricated slab, one material.

    ``hosts`` names the placeables this slab covers, in run order. It is AUTHORED rather
    than grown from adjacency alone, and the reference house is why: its peninsula's north
    face butts the east run's south face, so a purely geometric walk would hand the
    fabricator one L-shaped slab crossing two orientations, two depths and — after the
    overhang decision below — two materials. Which cabinets share a slab is a fabrication
    judgement (seam placement, slab yield, a material change at the knee), exactly as a
    routed pipe is a judgement (``typehaus/routing``). What the resolver *does* derive is
    everything a judgement cannot state honestly: the run's contiguity (a named gap is an
    error, not a silently longer top), the slab polygon, its area, and the cantilever.

    ``depth`` is the finished depth front edge to back. Leave it ``None`` — the normal case
    — and it derives as the host's carcass depth plus ``overhang``, which is what a top on a
    run against a wall is. Author it only where the slab deliberately stops short of the
    footprint, or runs past it: the reference house's peninsula top is 40" deep over a 24" box,
    15" of it a bracketed seating cantilever behind the bases.

    ``unsupported_overhang`` is how much of that depth cantilevers past the box. ``None``
    derives it as ``depth - carcass depth``, which is right for a top that starts at the
    carcass back; author it for a slab that hangs off the box's back, or sits entirely off it,
    where a derivation would report the wrong side or zero.

    ``cantilever_side="back"`` hangs that cantilever behind the hosts' BACK face instead: a
    peninsula whose drawers open to the kitchen seats its stools on the far side.

    ``cantilever_length`` hangs that cantilever along only the first stretch of the run,
    measured from ``hosts[0]``; the rest of the slab stops at ``depth - unsupported_overhang``.
    One notched slab, not two meeting along the knee: a seam on the cantilever line is
    the weakest place in the stone.

    An authored ``length`` shorter than the run trims the last host; a longer one carries
    the slab past the last host's far end, over an end panel or the support it lands on.
    An L host (a type with a ``footprint_shape``) takes the slab over its whole L, with
    ``overhang`` on the faces inside its bounding box and no ``depth``/``length`` override.
    """

    hosts: tuple[str, ...]
    # Fixture tags with a local FixtureType.countertop_cutout; holes move with fixtures.
    # Gross slab area remains the fabrication/takeoff quantity.
    cutouts: tuple[str, ...] = ()
    material_ref: str
    thickness: Length
    # How far the finished slab stands proud of the carcass face it covers. The ordinary
    # 1"-ish oversail past a door, not the knee: that is ``unsupported_overhang``.
    overhang: Length
    # Finished depth, front edge to back. None = carcass depth + overhang.
    depth: Length | None = None
    # Finished length along the run. None = the run's own extent, which is the point.
    length: Length | None = None
    # None = derived (depth - carcass depth, floored at zero).
    unsupported_overhang: Length | None = None
    # Which host face the cantilever stands off: "front" (the doors) or "back".
    cantilever_side: Literal["front", "back"] = "front"
    # How far along the run, from ``hosts[0]``, the cantilever extends. None = all of it.
    cantilever_length: Length | None = None
    # What carries the cantilever: "none" (the slab alone), "corbels", "brackets",
    # "steel-plate". A supported overhang is not a cantilever, and the fabricators' limits
    # are cantilever limits — so this field is the difference between a finding and none,
    # which is why it is a stated fact rather than an inference from a bracket nobody drew.
    support: str = "none"
    # What the fabricator runs on the exposed edge: "eased", "bullnose", "mitred", ...
    profile: str = "eased"
    # Radius on exposed convex corners (both edges finished); None = every corner square.
    # Authored, inside corners also take the material's stress-relief radius
    # (``resolve/countertop_edges.py``).
    corner_radius: Length | None = None


class StairLandingMillwork(HausModel):
    """How a stair landing's finish boards and exposed nosing are made.

    The landing is a floor stack: ``field_thickness`` of T&G over ``subfloor_thickness``,
    which sets its deck depth and so where its framing sits; it may be thicker or thinner
    than the flight's treads. The nosing is a stock-style
    landing tread (Stairtek NSWO3548 is the pattern): ``nosing_depth`` wide, rabbeted to the
    field thickness and grooved for its tongue, with a lip that drops to the flight's own
    tread thickness over the riser below. The lip thickness is read off the flight, never
    authored, so every visible nosing matches.
    """

    stair_refs: tuple[str, ...]
    field_material_ref: str
    field_thickness: Length
    subfloor_thickness: Length
    board_face_width: Length
    board_coverage_width: Length
    nosing_material_ref: str
    nosing_depth: Length
    nosing_profile: str = "landing tread"

    @property
    def stack_thickness_m(self) -> float:
        return self.field_thickness.meters + self.subfloor_thickness.meters

    @model_validator(mode="after")
    def widths_are_buildable(self) -> StairLandingMillwork:
        if not self.stair_refs or len(set(self.stair_refs)) != len(self.stair_refs):
            raise ValueError("landing millwork needs unique stair_refs")
        if (self.field_thickness.meters <= 0 or self.subfloor_thickness.meters < 0
                or self.nosing_depth.meters <= 0
                or self.board_face_width.meters <= 0
                or self.board_coverage_width.meters <= 0
                or self.board_coverage_width.meters > self.board_face_width.meters):
            raise ValueError(
                "landing board widths must be positive and coverage cannot exceed face")
        return self


@register_element
class MillworkStandard(Element):
    """The house's millwork defaults, declared once for its scoped derived work.

    ``stool_assemblies`` / ``stool_rooms`` are the scope: a window gets a derived stool when
    its host wall's assembly tag is listed (and, when ``stool_rooms`` is non-empty, when the
    wall bounds one of those rooms). ``landing_deck`` separately declares the board courses
    and nosing for its named stair landings. Empty scopes derive nothing — a house that has
    not opted in gets no stools or landing cut lists.
    """

    stool_material_ref: str
    stool_thickness: Length
    stool_overhang: Length
    stool_horn: Length
    stool_profile: str = "eased"
    stool_assemblies: tuple[str, ...] = ()
    stool_rooms: tuple[str, ...] = ()
    # Which stairs get hardwood treads, and of what. A ``Stair`` carries no finish material
    # — a tread is a ``FramedMember`` with a deck profile, and which flight is oak and which
    # is carpet lived only in a ``prices.toml`` comment. Naming it here is the same promotion
    # the shelf bays get: from prose nothing can check to data the schedule reads. Empty
    # scopes no stair, which is what a house with no hardwood treads should say.
    tread_material_ref: str | None = None
    tread_stairs: tuple[str, ...] = ()
    # The closed risers of the same ``tread_stairs``.
    riser_material_ref: str | None = None
    # Explicit landing finish construction. Empty means the older whole-surface row for
    # stairs that have not declared field boards and a separate nosing.
    landing_deck: StairLandingMillwork | None = None
    # Furniture occurrences that each model one solid rectangular board with the
    # closet-board symbol. Cut sizes and stock derive from the type; pricing stays in
    # placeables. Explicit scope keeps ordinary wood-colored furniture out of the mill.
    board_furniture_refs: tuple[str, ...] = ()
    # The widest board the supply can produce. An owner-supply fact, not an engine constant
    # and not a price, so it belongs in the house exactly as ``prices.toml`` numbers do
    # (plans/01-decisions.md #28). ``takeoff/hardwood.py`` reads it for the ``layup`` column:
    # a finished width past this cannot come off one board.
    max_board_width: Length


class StairSkirt(HausModel):
    """A raked skirt board on each wall-backed side of the named flights.

    Bought and billed by the LF with the base and casing. It goes up first: the treads,
    risers and side stringers butt it, so each moves ``thickness`` inboard on a skirted side.
    Landings take ordinary base (``resolve/interior_trim_landing.py``), not a level skirt.
    """

    stair_refs: tuple[str, ...]
    material_ref: str
    thickness: Length
    board_width: Length

    @model_validator(mode="after")
    def sizes_are_buildable(self) -> StairSkirt:
        if not self.stair_refs or min(self.thickness.meters, self.board_width.meters) <= 0:
            raise ValueError("a stair skirt needs stair_refs and a positive board size")
        return self


class TrimStock(HausModel):
    """One trim stock's real size where it differs from the ``TrimStandard``'s: retail MDF
    1x4 is 11/16", FJ pine 23/32". ``stock_length`` is the board the supply sells this stock
    in, beating the standard's (a 1x12 skirt blank that needs a 10' board)."""

    material_ref: str
    thickness: Length | None = None
    stock_length: Length | None = None


class RoomTrim(HausModel):
    """A trim stock for named rooms — their base and the casing face inside them — that
    differs from the house's (a sauna's rot-proof species, say). Sizes stay the standard's.
    ``casing_material_ref`` gives the casing a stock of its own; unset, it takes the base's."""

    rooms: tuple[str, ...]
    material_ref: str
    casing_material_ref: str | None = None


class DoorTrim(HausModel):
    """A casing stock for named doors, beating any ``RoomTrim``: an accent on one face.
    ``room`` picks the face by the room it looks into; None cases both faces.
    ``casing_width`` is a one-off face width where the house's will not fit.
    ``jamb_material_ref`` hangs the door on a full-depth flat jamb of that stock, milled to
    the wall's depth, in place of a stock jamb ripped or extended. On a type with its own
    ``DoorType.jamb_depth`` it is the stock of the extension (a sauna's cedar)."""

    doors: tuple[str, ...]
    room: str | None = None
    material_ref: str
    casing_width: Length | None = None
    jamb_material_ref: str | None = None


@register_element
class TrimStandard(Element):
    """The house's interior base and door casing, declared once and derived per room/door.

    One per plan (a second is an ``integrity.trim_standard`` error). Separate from
    ``MillworkStandard`` so a house can take trim without declaring stools.

    Procurement is the material: a ``requires_custom_milling`` stock sends the boards to
    ``haus millwork``; a store-bought one is priced by the LF. ``material_ref`` is the
    casing; the base is ``base_material_ref`` when authored (else the casing's stock), and a
    ``RoomTrim`` overrides both per room (or each, with its ``casing_material_ref``); a
    ``DoorTrim`` overrides one door's casing, per face, ahead of both.
    Casing legs sit ``jamb_allowance - reveal`` inside the rough opening
    (``ResolvedOpening.width_m``), so the allowance is the shim plus the jamb:
    house-authored, because it is the door supplier's fact and not the engine's.
    """

    material_ref: str
    thickness: Length
    base_height: Length
    casing_width: Length
    reveal: Length
    jamb_allowance: Length
    # A clipped casing leg narrower than this is dropped rather than scribed to a sliver.
    min_leg_width: Length
    profile: str = "S4S"
    # Conditioned, floor-finished rooms that still take no base or casing (a mechanical
    # room, a workshop). Unconditioned and unfinished rooms are out already.
    excluded_rooms: tuple[str, ...] = ()
    # Doors that take no applied casing on either face (a utility door: jamb and drywall).
    uncased_doors: tuple[str, ...] = ()
    # ``(door, room)``: the one face looking into ``room`` is uncased (a drywall return).
    uncased_faces: tuple[tuple[str, str], ...] = ()
    base_material_ref: str | None = None
    room_trims: tuple[RoomTrim, ...] = ()
    door_trims: tuple[DoorTrim, ...] = ()
    # The board length the supply sells (8', say): ``haus millwork`` packs the cut pieces
    # into boards this long. An owner-supply fact like ``max_board_width``. None sizes each
    # board to the longest piece, which is what a sawyer milling to order would cut.
    stock_length: Length | None = None
    stair_skirt: StairSkirt | None = None
    window_casing: WindowCasing = WindowCasing()  # outside, round every window on a clad wall
    # Per-stock dressed thickness and board length; a stock not listed takes ``thickness``
    # and ``stock_length``.
    stocks: tuple[TrimStock, ...] = ()
    # Stock interior jamb depths (4 9/16", 6 9/16"): a door's derived jamb depth is ripped
    # from the next one up, or extended from the deepest. () derives no jamb.
    jamb_stock_depths: tuple[Length, ...] = ()
    # The leaf's hung undercut and its allowed range; ``DoorType.undercut`` beats ``hung``.
    door_undercut: DoorUndercut | None = None

    def _room_trim(self, room: str) -> RoomTrim | None:
        return next((o for o in self.room_trims if room in o.rooms), None)

    def _stock(self, material_ref: str | None) -> TrimStock | None:
        return next((stock for stock in self.stocks if stock.material_ref == material_ref),
                    None)

    def thickness_for(self, material_ref: str | None) -> Length:
        """The dressed thickness of ``material_ref``'s boards."""
        stock = self._stock(material_ref)
        return stock.thickness if stock is not None and stock.thickness else self.thickness

    def stock_length_for(self, material_ref: str | None) -> Length | None:
        """The board length ``material_ref`` is bought in."""
        stock = self._stock(material_ref)
        return (stock.stock_length if stock is not None and stock.stock_length
                else self.stock_length)

    def base_material_for(self, room: str) -> str:
        """The base stock in ``room``: its ``RoomTrim``, else the house base."""
        override = self._room_trim(room)
        if override is not None:
            return override.material_ref
        return self.base_material_ref or self.material_ref

    def _door_trim(self, room: str | None, door: str | None) -> DoorTrim | None:
        if door is None:
            return None
        return next((d for d in self.door_trims if door in d.doors
                     and d.room in (None, room)), None)

    def casing_width_for(self, room: str | None, door: str | None) -> Length:
        """The casing face width on ``door``'s face in ``room``."""
        accent = self._door_trim(room, door)
        if accent is not None and accent.casing_width is not None:
            return accent.casing_width
        return self.casing_width

    def is_uncased(self, door: str, room: str | None = None) -> bool:
        """Whether ``door`` takes no casing (on its face in ``room``, when given)."""
        return door in self.uncased_doors or (door, room) in self.uncased_faces

    def jamb_material_for(self, door: str | None) -> str | None:
        """The flat-jamb stock ``door`` is hung on, if a ``DoorTrim`` names one."""
        return next((d.jamb_material_ref for d in self.door_trims
                     if door in d.doors and d.jamb_material_ref), None)

    def casing_material_for(self, room: str, door: str | None = None) -> str:
        """The casing stock on ``door``'s face in ``room``: DoorTrim, RoomTrim, house."""
        accent = self._door_trim(room, door)
        if accent is not None:
            return accent.material_ref
        override = self._room_trim(room)
        if override is not None:
            return override.casing_material_ref or override.material_ref
        return self.material_ref

    def material_refs(self) -> tuple[str, ...]:
        """Every stock this standard names, casing first."""
        refs = [self.material_ref, self.base_material_ref,
                *(ref for override in self.room_trims
                  for ref in (override.material_ref, override.casing_material_ref)),
                *(ref for accent in self.door_trims
                  for ref in (accent.material_ref, accent.jamb_material_ref)),
                self.stair_skirt.material_ref if self.stair_skirt is not None else None]
        return tuple(dict.fromkeys(ref for ref in refs if ref))

    @model_validator(mode="after")
    def dimensions_are_positive(self) -> TrimStandard:
        if min(self.thickness.meters, self.base_height.meters,
               self.casing_width.meters) <= 0 or self.reveal.meters < 0:
            raise ValueError(f"{self.tag}: trim thickness, height and width must be positive")
        if self.stock_length is not None and self.stock_length.meters <= 0:
            raise ValueError(f"{self.tag}: stock_length must be positive")
        if any(d.casing_width is not None and d.casing_width.meters <= 0
               for d in self.door_trims):
            raise ValueError(f"{self.tag}: a door's casing_width must be positive")
        sizes = [size for stock in self.stocks for size in (stock.thickness, stock.stock_length)
                 if size is not None] + list(self.jamb_stock_depths)
        if any(size.meters <= 0 for size in sizes):
            raise ValueError(f"{self.tag}: trim stock sizes must be positive")
        return self


for _name, _obj in (
    ("TrimStock", TrimStock),
    ("WindowStool", WindowStool),
    ("ShelfBay", ShelfBay),
    ("ShelfBank", ShelfBank),
    ("Countertop", Countertop),
    ("StairLandingMillwork", StairLandingMillwork),
    ("MillworkStandard", MillworkStandard),
    ("TrimStandard", TrimStandard),
    ("StairSkirt", StairSkirt),
    ("RoomTrim", RoomTrim),
    ("DoorTrim", DoorTrim),
):
    register_constructor(_name, _obj)
