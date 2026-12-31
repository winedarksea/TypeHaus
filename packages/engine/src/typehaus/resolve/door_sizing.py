"""A door's four widths: leaf, unit, rough opening and clear passage (the door-sizing study).

``DoorType.width``/``height`` is the NOMINAL leaf (decision 1). The RO is the product's
published one, else derived from the leaf and the house's ``TrimStandard`` (decision 2),
unless the opening holds its current framing (decision 6). One equation both derives an RO
and checks that a leaf fits one:

    rough_w = leaf_w + 2(a + g)            (+ g at a pair's meeting stiles)
    rough_h = finish + f + leaf_h + g + a      (from the opening's base)

``finish`` is the build-up from the opening's base to the finished floor: the subfloor sheet
and covering on a joisted storey (``resolve/door_floor_finish``). ``f`` is the RO's floor
allowance, NOT the undercut: an interior door is a stock prehung cut down on site, so the
slab is cut to hang at its undercut (``door_undercut_m``) in whatever RO it is framed into,
and ``leaf_cut_m`` records the cut (an 80" slab in the 81.51" RO at 1/2" loses 0.11").

A bypass or bifold set is sold by its finished opening, which its track sets: the RO is that
plus the jamb allowance each side and at the head, with no leaf gap or undercut. A
``BypassDoorSpec`` publishes it: nominal less the leaves' overlap, leaf + ``head_over_leaf``.
A published RO measured to the finished floor (``OpeningSize.datum``) is raised by the build-up.

The jamb depth is the wall's finish-to-finish depth. Against ``TrimStandard.jamb_stock_depths``
it is ripped from the next stock up, or extended from the deepest; a door its ``DoorTrim``
hangs on a flat jamb (``jamb_material_ref``) is milled to the depth in one piece. A type with
its own ``jamb_depth`` is extended from that, in the ``jamb_material_ref`` stock.

A pure function of its arguments: no model, no house load.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from typehaus.model.enums import DoorOperation
from typehaus.model.opening_size import FIT_TOLERANCE_M as _FIT_TOLERANCE_M
from typehaus.model.opening_size import PREHUNG_SHIM_M

_IN = 0.0254
# Therma-Tru 2026 Arch 1.29-1.30 "Hinged Clear Opening": a flat 2-11/16" under the slab at
# every single-leaf size (2/8 -> 29-5/16", 3/0 -> 33-5/16"); a pair loses it per leaf.
CLEAR_DEDUCTION_M = (2 + 11 / 16) * _IN
CLEAR_DEDUCTION_BASIS = "estimated: Therma-Tru deduction (2026 Arch 1.29-1.30)"


@dataclass(frozen=True)
class CasedDoorDefaults:
    jamb_allowance_m: float = 0.0254  # 3/4-inch board plus 1/4-inch shim
    jamb_thickness_m: float = 0.01905
    casing_reveal_m: float = 0.0047625
    leaf_gap_m: float = 0.003
    leaf_thickness_m: float = 0.045
    stop_projection_m: float = 0.013
    stop_depth_m: float = 0.0095
    # The factory prehung undercut, where neither the type nor the TrimStandard states one.
    undercut_m: float = 0.5 * _IN
    # RO derivation only: leaf + this + gap + jamb is the derived RO over the finished
    # floor (81.51" for an 80" leaf), which the house frames. It does not hang the leaf.
    rough_floor_allowance_m: float = 0.010
    pocket_slot_gap_m: float = 0.003
    track_height_m: float = 0.020
    track_depth_m: float = 0.025
    room_probe_m: float = 0.15
    raised_sill_m: float = 0.05
    # Estimated: a retail bypass/bifold set fits a finished opening of its nominal width
    # and nominal height + 1/2" (no sourced track hardware yet).
    track_head_m: float = 0.5 * _IN
    # A stock jamb this much deeper than the wall is set as-is; the casing bridges it.
    jamb_proud_m: float = 0.125 * _IN


CASED_DOOR_DEFAULTS = CasedDoorDefaults()


@dataclass(frozen=True)
class DoorSizing:
    """Every dimension in metres. ``ResolvedOpening.width_m`` is ``passage_w_m`` and its
    ``height_m`` is ``rough_h_m``; for every door but a pocket ``passage_w_m`` IS the RO."""

    nominal_w_m: float  # as ordered (DoorType.width)
    nominal_h_m: float
    leaf_w_m: float  # the leaf drawn: nominal, or inferred from a held RO
    leaf_h_m: float
    unit_w_m: float | None  # published prehung unit
    unit_h_m: float | None
    rough_w_m: float  # framed RO; a pocket's is its whole cassette
    rough_h_m: float
    passage_w_m: float  # the modelled void
    clear_w_m: float | None  # R311.2 clear width; None for a door that does not swing
    clear_h_m: float | None
    # The RO the nominal leaf needs: equals ``rough_*`` unless the opening is held.
    required_w_m: float
    required_h_m: float
    required_basis: str
    jamb_allowance_m: float
    leaf_gap_m: float
    floor_finish_m: float  # opening base to finished floor (subfloor + covering)
    held: bool
    fits: bool  # the unit (or leaf) fits a published RO; a held RO is exempt
    basis: tuple[tuple[str, str], ...]
    # Finish face to finish face, and the stock jamb it is cut from; None where the door
    # carries no stock jamb (trimless, pocket, bookcase, exterior, overhead).
    jamb_depth_m: float | None = None
    jamb_stock_m: float | None = None
    # A full-depth flat jamb milled from this stock (``DoorTrim.jamb_material_ref``).
    jamb_material_ref: str | None = None
    # The stock of the extension on a unit's own jamb (``DoorType.jamb_depth``).
    extension_material_ref: str | None = None
    # The host's finish-to-finish depth, kept where no stock jamb is (a KD frame's throat).
    wall_depth_m: float | None = None
    # The gap the leaf hangs at over the higher finished floor, and what comes off the stock
    # slab's bottom on site to get it in this RO (0 where it fits uncut).
    undercut_m: float = 0.0
    leaf_cut_m: float = 0.0
    # The pocket frame kit sized for this door: (manufacturer, name, part number or None).
    pocket_kit: tuple[str, str, str | None] | None = None

    @property
    def jamb_rip_m(self) -> float:
        """How much a stock jamb is ripped down to the wall; 0 if set as-is or extended."""
        if self.jamb_depth_m is None or self.jamb_stock_m is None:
            return 0.0
        excess = self.jamb_stock_m - self.jamb_depth_m
        return excess if excess > CASED_DOOR_DEFAULTS.jamb_proud_m else 0.0

    @property
    def jamb_extension_m(self) -> float:
        """The strip added to the deepest stock jamb to reach the wall's far face."""
        if self.jamb_depth_m is None or self.jamb_stock_m is None:
            return 0.0
        return max(self.jamb_depth_m - self.jamb_stock_m, 0.0)

    @property
    def installed_unit(self) -> tuple[float, float] | None:
        """The published unit, unless a held RO (smaller than it) stands in its place."""
        if self.unit_w_m is None or self.unit_h_m is None or self.held:
            return None
        return self.unit_w_m, self.unit_h_m

    @property
    def frame_w_m(self) -> float:
        return self.rough_w_m

    @property
    def pocket_run_m(self) -> float:
        return self.rough_w_m - self.passage_w_m

    def basis_of(self, name: str) -> str:
        return dict(self.basis).get(name, "")


def _inches(value_m: float) -> str:
    return f'{value_m / _IN:g}"'


def door_undercut_m(door_type, trim_standard=None) -> float:
    """The leaf's hung undercut: the type's, else the house's ``DoorUndercut``, else default."""
    if getattr(door_type, "undercut", None) is not None:
        return door_type.undercut.meters
    house = getattr(trim_standard, "door_undercut", None)
    return house.hung.meters if house is not None else CASED_DOOR_DEFAULTS.undercut_m


def stated_leaf_thickness_m(door_type) -> float | None:
    """The slab thickness the type states, else None (the schematic default applies)."""
    stated = getattr(door_type, "leaf_thickness", None)
    return stated.meters if stated is not None else None


def leaf_thickness_m(door_type) -> float:
    """The slab's thickness as the type states it, else the schematic default."""
    stated = getattr(door_type, "leaf_thickness", None)
    return stated.meters if stated is not None else CASED_DOOR_DEFAULTS.leaf_thickness_m


def _site_cut(door_type) -> bool:
    """A stock interior slab hung in a wood jamb, which the carpenter cuts to fit."""
    return (not door_type.exterior and not door_type.factory_frame
            and door_type.jamb_depth is None
            and door_type.bookcase_door is None
            and door_type.operation in (DoorOperation.SWING, DoorOperation.DOUBLE_SWING,
                                        DoorOperation.POCKET))


def _clear_width(door, door_type, leaf_w: float) -> tuple[float | None, str]:
    operation = door_type.operation
    pair = operation == DoorOperation.DOUBLE_SWING
    if operation not in (DoorOperation.SWING, DoorOperation.DOUBLE_SWING):
        return None, "does not swing"
    catalog = door_type.catalog_dimensions
    bookcase = door_type.bookcase_door
    leaves = 1 if (not pair or door_type.center_post) else 2
    single = leaf_w / 2 if pair else leaf_w
    if door_type.clear_passage is not None:
        clear, basis = door_type.clear_passage.meters, "authored"
    elif bookcase is not None and bookcase.clear_passage_width is not None:
        clear, basis = bookcase.clear_passage_width.meters, "authored: bookcase product"
    elif catalog is not None and catalog.clear_width_90 is not None:
        clear, basis = catalog.clear_width_90.meters, "published"
        if pair and door_type.center_post:
            clear, basis = clear / 2, "published, active leaf only (centre post)"
    else:
        clear, basis = leaves * (single - CLEAR_DEDUCTION_M), CLEAR_DEDUCTION_BASIS
    # A leaf stopped short of 90 degrees still crosses the opening by leaf * cos(angle).
    angle = float(getattr(door, "maximum_opening_degrees", 90.0) or 90.0)
    if angle < 90.0:
        clear -= leaves * single * math.cos(math.radians(angle))
        basis += f", at its {angle:g} degree stop"
    return clear, basis


def _clear_height(door, door_type, rough_h: float, a: float,
                  floor_finish: float) -> tuple[float | None, str]:
    operation = door_type.operation
    if operation not in (DoorOperation.SWING, DoorOperation.DOUBLE_SWING):
        return None, "does not swing"
    catalog = door_type.catalog_dimensions
    if catalog is not None and catalog.clear_height is not None:
        return catalog.clear_height.meters, "published"
    installation = getattr(door, "exterior_installation", None)
    sill = getattr(installation, "sill_design", None) if installation else None
    # The threshold sits on its seat at least (``resolve/exterior_door_sill``).
    threshold = (sill.seat_height.meters + sill.threshold_height.meters
                 if sill is not None else 0.0)
    floor = max(threshold, floor_finish)
    what = "threshold" if threshold >= floor_finish and threshold > 0 else "finished floor"
    head_stop = rough_h - a - CASED_DOOR_DEFAULTS.stop_projection_m
    return head_stop - floor, f"computed: {what} to head stop"


def door_sizing(door, door_type, trim_standard=None, kit=None,
                floor_finish_m: float = 0.0, wall_depth_m: float | None = None) -> DoorSizing:
    """Size one door. ``door`` is the authored ``Door``; ``kit`` a pocket frame kit
    (``StructuralHardware``) or None; ``floor_finish_m`` the build-up from the opening's base
    to the finished floor, the higher side; ``wall_depth_m`` its host's finish-to-finish."""
    d = CASED_DOOR_DEFAULTS
    if trim_standard is not None:
        a = trim_standard.jamb_allowance.meters
        derived = f"derived: {_inches(a)} jamb allowance"
    else:
        a = d.jamb_allowance_m
        derived = f"derived: {_inches(a)} default jamb allowance (no TrimStandard)"
    g = d.leaf_gap_m
    operation = door_type.operation
    pair = operation == DoorOperation.DOUBLE_SWING
    track = operation in (DoorOperation.SLIDE, DoorOperation.BIFOLD)
    framed = track or door_type.access_frame is not None
    undercut = 0.0 if framed else door_undercut_m(door_type, trim_standard)
    bypass = getattr(door_type, "bypass_door", None)
    overlap = bypass.overlap.meters if bypass is not None else 0.0
    if track:
        over_leaf = bypass.head_over_leaf.meters if bypass is not None else d.track_head_m
        side, head = 2 * a, floor_finish_m + over_leaf + a
        hang = head
    else:
        side = 2 * (a + g) + (g if pair else 0.0)
        head = floor_finish_m + d.rough_floor_allowance_m + g + a
        hang = floor_finish_m + undercut + g + a
    nominal_w, nominal_h = door_type.width.meters, door_type.height.meters
    catalog = door_type.catalog_dimensions
    unit_w = catalog.unit_width.meters if catalog else None
    unit_h = catalog.unit_height.meters if catalog else None
    published = door_type.rough_opening
    pocket = operation == DoorOperation.POCKET
    basis: dict[str, str] = {"leaf": "nominal"}
    if unit_w is not None:
        basis["unit"] = "published"

    # The RO this nominal leaf needs, before any hold.
    passage = nominal_w
    if operation == DoorOperation.OVERHEAD:
        rough_w, rough_h = nominal_w, nominal_h
        basis["rough"] = "ordered by opening"
    elif published is not None:
        rough_w, rough_h = published.width.meters, published.height.meters
        basis["rough"] = "published RO"
        if published.datum == "finished_floor":
            rough_h += floor_finish_m
            basis["rough"] += ", from the finished floor"
    elif pocket:
        rough_w, rough_h, basis["rough"] = _pocket_rough(nominal_w, nominal_h, kit, head,
                                                        floor_finish_m, derived)
    elif bypass is not None:
        rough_w, rough_h = nominal_w - overlap + side, nominal_h + head
        basis["rough"] = (f"{derived}, finished opening = nominal - {_inches(overlap)} overlap "
                          f"x leaf + {_inches(bypass.head_over_leaf.meters)} "
                          f"(published: {bypass.product_ref or 'bypass set'})")
    else:
        rough_w, rough_h = nominal_w + side, nominal_h + head
        basis["rough"] = derived + (
            f", finished opening = nominal + {_inches(d.track_head_m)} head "
            "(estimated: retail set, no sourced track)" if track else "")
    if not pocket:
        passage = rough_w
    required_w, required_h, required_basis = rough_w, rough_h, basis["rough"]
    leaf_w, leaf_h = nominal_w, nominal_h

    held = getattr(door, "held_rough_opening", None)
    if held is not None and operation != DoorOperation.OVERHEAD:
        # The hold keeps today's void; the leaf drawn is what fits it.
        passage, rough_h = held.width.meters, held.height.meters
        if pocket:
            rough_w = passage + _pocket_run(passage, kit)
            leaf_w = passage - 2 * (a + g)
        else:
            rough_w = passage
            leaf_w = passage - side + overlap
        leaf_h = rough_h - hang
        basis["rough"] = "held"
        basis["leaf"] = "inferred from the held RO"

    cut = 0.0
    if held is None and _site_cut(door_type):
        # What fits between the hung undercut and the head jamb; a pocket's track hangs too.
        fits_h = rough_h - hang - (d.track_height_m if pocket else 0.0)
        if fits_h < leaf_h - _FIT_TOLERANCE_M:
            cut, leaf_h = leaf_h - fits_h, fits_h
            basis["leaf"] = (f"stock slab cut {cut / _IN:.2f}\" on site to its "
                             f"{_inches(undercut)} undercut")

    fits = True
    if held is None and published is not None:
        need_w = (unit_w if unit_w is not None else leaf_w) + 2 * PREHUNG_SHIM_M
        need_h = (unit_h if unit_h is not None else nominal_h) + PREHUNG_SHIM_M
        fits = (need_w <= rough_w + _FIT_TOLERANCE_M and need_h <= rough_h + _FIT_TOLERANCE_M)

    clear_w, basis["clear_w"] = _clear_width(door, door_type, leaf_w)
    clear_h, basis["clear_h"] = _clear_height(door, door_type, rough_h, a, floor_finish_m)
    jamb_depth, jamb_stock = _jamb(door, door_type, trim_standard, wall_depth_m)
    flat = (trim_standard.jamb_material_for(getattr(door, "tag", None))
            if jamb_stock is not None and hasattr(trim_standard, "jamb_material_for") else None)
    extension = None
    if jamb_stock is not None and door_type.jamb_depth is not None:
        if jamb_depth > jamb_stock:
            extension = flat
        flat = None
        basis["jamb"] = (f"derived: wall finish to finish, from the unit's own "
                         f"{_inches(jamb_stock)} jamb")
    elif flat is not None:
        jamb_stock = jamb_depth
        basis["jamb"] = f"derived: wall finish to finish, a flat {flat} jamb milled to depth"
    elif jamb_stock is not None:
        basis["jamb"] = f"derived: wall finish to finish, cut from {_inches(jamb_stock)} stock"
    return DoorSizing(
        nominal_w_m=nominal_w, nominal_h_m=nominal_h, leaf_w_m=leaf_w, leaf_h_m=leaf_h,
        unit_w_m=unit_w, unit_h_m=unit_h, rough_w_m=rough_w, rough_h_m=rough_h,
        passage_w_m=passage, clear_w_m=clear_w, clear_h_m=clear_h,
        required_w_m=required_w, required_h_m=required_h, required_basis=required_basis,
        jamb_allowance_m=a,
        leaf_gap_m=g, floor_finish_m=floor_finish_m, held=held is not None, fits=fits,
        basis=tuple(basis.items()), jamb_depth_m=jamb_depth, jamb_stock_m=jamb_stock,
        jamb_material_ref=flat, extension_material_ref=extension,
        wall_depth_m=wall_depth_m, undercut_m=undercut,
        leaf_cut_m=cut, pocket_kit=_kit_identity(kit, nominal_w) if pocket else None)


def _kit_identity(kit, nominal_w: float) -> tuple[str, str, str | None] | None:
    """No catalogued part number at this width is None, never the kit's own tag."""
    if kit is None:
        return None
    numbers = getattr(kit, "part_number_by_length_in", None) or {}
    return kit.manufacturer, kit.name, numbers.get(round(nominal_w / _IN))


def _jamb(door, door_type, trim_standard, wall_depth_m) -> tuple[float | None, float | None]:
    """``(jamb depth, stock it is cut from)`` for a door hung on a wood interior jamb."""
    stocks = sorted(s.meters for s in getattr(trim_standard, "jamb_stock_depths", ()))
    operation = door_type.operation
    if door_type.jamb_depth is not None:
        stocks = [door_type.jamb_depth.meters]
    if (wall_depth_m is None or not stocks or door_type.trimless or door_type.factory_frame
            or door_type.bookcase_door is not None
            or getattr(door, "exterior_installation", None) is not None
            or operation in (DoorOperation.POCKET, DoorOperation.OVERHEAD)):
        return None, None
    stock = next((s for s in stocks if s >= wall_depth_m - _FIT_TOLERANCE_M), stocks[-1])
    return wall_depth_m, stock


def _pocket_run(passage_m: float, kit) -> float:
    """How far the cassette runs past the passage: the kit's published RO, else 2W + 1"."""
    published = None
    if kit is not None:
        published = kit.rough_opening_in_by_length_in.get(round(passage_m / _IN))
    if published is not None:
        return published * _IN - passage_m
    return passage_m + 1.0 * _IN


def _pocket_rough(leaf_w: float, leaf_h: float, kit, head: float, floor_finish: float,
                  derived: str) -> tuple[float, float, str]:
    rough_w = leaf_w + _pocket_run(leaf_w, kit)
    over = getattr(kit, "rough_opening_head_over_leaf_in", None) if kit else None
    if over is not None:
        return rough_w, floor_finish + leaf_h + over * _IN, f"pocket kit {kit.model}"
    basis = f"pocket kit {kit.model}, height {derived}" if kit else f"pocket 2W + 1\", {derived}"
    return rough_w, leaf_h + head, basis
