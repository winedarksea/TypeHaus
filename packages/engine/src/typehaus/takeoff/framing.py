"""Sheet-good and framing takeoffs derived from resolved framing and authored assemblies."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from functools import lru_cache

from typehaus.resolve.framing.profiles import _RE_PANEL, cross_section
from typehaus.resolve.framing.tables import LUMBER_STOCK_FT
from typehaus.resolve.geometry import polygon_area
from typehaus.resolve.geometry_ir import signed_volume
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.sill_solids import framed_on_the_pour
from typehaus.resolve.soffits import SOFFIT_LINING_THICKNESS
from typehaus.resolve.strap_braces import STRAP_CATEGORY
from typehaus.resolve.sweep import sweep_length_m
from typehaus.takeoff.fabrication import FABRICATED_SHAPES
from typehaus.takeoff.labels import _fraction_in
from typehaus.takeoff.sheet_rips import rip_stock
from typehaus.takeoff.solid_sections import structure_facts
from typehaus.takeoff.steel import steel_member_tags

_M2_TO_FT2 = 10.7639104167
_M_TO_FT = 3.280839895013123
_M3_TO_FT3 = 35.3146667215
_FT3_PER_CUBIC_YARD = 27.0

# Stock lengths a dimensional-lumber order is placed in; a member is charged to the shortest
# stock it can be cut from, and anything past the longest stock rounds up to the next 2 ft.
_STOCK_LENGTHS_FT = LUMBER_STOCK_FT
#: Precision-end-trimmed (PET) studs: the yard's pre-cut stock for the 8', 9' and 10' wall
#: (one bottom plate, two top). A full-height stud that fits one is bought as it, not cut
#: from the next whole-foot stick — a 9' wall's stud cut from a 10' leaves 15" of offcut.
_PRECUT_STUD_FT = tuple(inches / 12.0 for inches in (92.625, 104.625, 116.625))
#: Full-height members only; jacks and cripples are cut to their opening.
_PRECUT_CATEGORIES = ("stud", "king", "corner")
_PRECUT_PROFILES = ("2x4", "2x6")
#: Plain framing lumber and LSL studs come pre-cut; treated or appearance stock does not.
_PRECUT_MATERIALS = ("", "spf", "lsl")
# Floor-truss stock comes in 2' increments (TrimJoist J12: 4'-24'), each end trimmable up
# to 12" of its OSB TrimEnd; ``resolve/open_web.py`` derives the same stock per truss.
_TRUSS_STOCK_INCREMENT_FT = 2
_TRUSS_STOCK_MIN_FT = 4
# ``[plies-]TxW`` — a leading built-up ply count is optional; a trailing name (LVL, rim,
# I-joist) is ignored. Board-foot rollup is only reported when this matches.
_PROFILE_RE = re.compile(r"^(?:(\d+)-)?(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)")


def _order_length_ft(length_ft: float, profile: str | None = None,
                     precut: bool = False) -> float:
    """Round a cut length up to the stock length it would be purchased in.

    ``precut`` puts the PET stud lengths on the ladder ahead of the next whole foot.

    A FABRICATED member is not milled dimensional lumber and never rides the stock ladder.
    A ``floor_truss`` is bought in 2' stock and trimmed up to 12" at each end, so any
    length orders at its next 2' increment (a 17'-11" truss is 18' stock, a stair-clipped
    10'-0.7" one is 12'). A ``roof_truss`` has no trimmable stock at all — it is designed and
    plated to one span — so it always buckets at its own length.
    """
    shape = None if profile is None else cross_section(profile).shape
    if shape in FABRICATED_SHAPES:
        if shape == "floor_truss":
            inc = _TRUSS_STOCK_INCREMENT_FT
            if length_ft >= _TRUSS_STOCK_MIN_FT:  # a shorter piece is blocking, not truss stock
                return int(math.ceil(length_ft / inc - 1e-9)) * inc
        return int(math.ceil(length_ft - 1e-9))
    ladder = sorted((*_STOCK_LENGTHS_FT, *_PRECUT_STUD_FT)) if precut else _STOCK_LENGTHS_FT
    for stock in ladder:
        if length_ft <= stock + 1e-6:
            return stock
    return int(math.ceil(length_ft / 2.0)) * 2


def stock_label(length_ft: float) -> str:
    """``16'``, or ``104 5/8" PET`` for a pre-cut stud."""
    if length_ft in _PRECUT_STUD_FT:
        return f"{_fraction_in(length_ft * 12.0)} PET"
    return f"{length_ft:g}'"


def _lf(total: float) -> float:
    """Ordered lineal feet: whole feet stay an int, so a PET-free row reads as it always did."""
    total = round(total, 1)
    return int(total) if total == int(total) else total


#: A cut this short — half the shortest stock or less — is nested: several of them come out
#: of one stick, which is what a framer does with blocking, cripples and the 8" truss-wall
#: blocks. Charging each its own 8' stick is the failure this exists to stop: 1,660 blocks
#: at 8" is 1,107 lineal feet of wood ordered as 13,280. Anything longer than the threshold
#: cannot reliably pair with a second piece, so it still buys its own stick — the
#: conservative reading, and the one that leaves every long-member row exactly as it was.
_NEST_FRACTION = 0.5
#: Saw kerf lost at each cut when several pieces come off one stick. 1/8" — a framing blade.
_KERF_FT = 0.125 / 12.0


#: The longest stick a spliceable member is bought in. Not a stock limit — 16 ft and 20 ft are
#: both on the ladder — but a HANDLING one: this is the piece two people carry up a wall and
#: set without a lift. A 14"-deep LVL ply runs about 7.7 lb per foot, so a 20-footer is 153 lb
#: a ply and a 12-footer is 92 lb, and the whole reason to splice a continuously supported beam
#: is to keep a crane off the job. 12 ft also divides catlin's 36 ft ridge exactly three ways,
#: with no waste and no odd stick, which is luck rather than design — the cap is set by what a
#: pair of framers can lift, and the arithmetic happens to be kind here.
_MAX_SPLICE_PIECE_FT = 12
#: A wall plate is joined over a stud (IRC R602.3.2 laps the top plates 24" min), so a run past
#: the longest stock is bought in stock sticks; it is light, so its cap is the ladder's top.
#: A girt/strap is joined over a block or stud and a rim over a joist on its sill, the same way.
_PLATE_CATEGORY = "plate"
_JOINED_ON_SUPPORT = (_PLATE_CATEGORY, "strapping", "rim")
_MAX_PLATE_PIECE_FT = _STOCK_LENGTHS_FT[-1]


@lru_cache(maxsize=128)
def _splice_into_stock(length_ft: int,
                       max_piece_ft: int = _MAX_SPLICE_PIECE_FT) -> tuple[int, ...]:
    """Stock lengths that cover a spliceable run, fewest ordered feet then fewest pieces.

    A member supported along its whole length can be butt-spliced over any bearing point, so
    it does not have to be bought as one long stick. Pieces are capped at
    ``_MAX_SPLICE_PIECE_FT``: every extra joint lands over bearing and costs nothing
    structurally, while a stick over the cap costs a lift. 36 ft of ridge is three 12s.

    Greedy longest-first would be wrong often enough to matter (21 ft greedily is 12+12 = 24
    ordered; the answer is 12+10 = 22), so this is a small exact DP over whole feet: cover at
    least ``length_ft`` minimising ordered feet, breaking ties on piece count. Splices STAGGER
    between plies on a built-up member — a detail note, not a quantity, because the lineal feet
    are the same either way.
    """
    ladder = tuple(s for s in _STOCK_LENGTHS_FT if s <= max_piece_ft)
    best: list[tuple[int, int, tuple[int, ...]]] = [(0, 0, ())] * (length_ft + 1)
    for target in range(1, length_ft + 1):
        best[target] = min(
            (best[max(0, target - stock)][0] + stock,
             best[max(0, target - stock)][1] + 1,
             (*best[max(0, target - stock)][2], stock))
            for stock in ladder)
    return best[length_ft][2]


def _bucket_cut_lengths(lengths: list[float], profile: str | None,
                        spliceable: bool = False,
                        max_piece_ft: int = _MAX_SPLICE_PIECE_FT,
                        precut: bool = False) -> Counter:
    """The stock sticks one ``(profile, category, material)`` group is actually bought in.

    Long pieces bucket one-for-one. Short ones are packed first-fit-
    decreasing into the shortest stock, kerf included, so the order reflects the sticks a
    framer carries to the saw rather than one per cut. A fabricated member (a floor or roof
    truss) is never nested: it is made to its length, and two of them do not come off one
    blank.

    ``spliceable`` is the third case and the newest: a member the model has derived to be
    ``continuously_supported`` is bought in stock lengths and joined on site, rather than
    ordered as a single over-length stick that needs a crane and a freight charge. The lineal
    feet do not change — the order sheet and the lift do.
    """
    buckets: Counter = Counter()
    stock = _STOCK_LENGTHS_FT[0]
    fabricated = profile is not None and cross_section(profile).shape in FABRICATED_SHAPES
    nestable: list[float] = []
    own_stick: list[float] = []
    for cut_ft in lengths:
        if not fabricated and cut_ft <= stock * _NEST_FRACTION + 1e-9:
            nestable.append(cut_ft)
        else:
            own_stick.append(cut_ft)
    for cut_ft in own_stick:
        whole = _order_length_ft(cut_ft, profile, precut)
        if spliceable and cut_ft > max_piece_ft + 1e-6:
            pieces = _splice_into_stock(int(math.ceil(cut_ft - 1e-9)), max_piece_ft)
            # Splicing wins ties and loses when it costs wood. A 36' run is three 12s either
            # way, so it splices; a 13' one is a single 14' stick against 8+8, so it does not.
            # Without this the cap would turn a one-foot overshoot into three feet of offcut
            # to avoid a lift nobody needed.
            if sum(pieces) <= whole:
                for piece in pieces:
                    buckets[piece] += 1
                continue
        buckets[whole] += 1
    remaining: list[float] = []
    for cut_ft in sorted(nestable, reverse=True):
        need = cut_ft + _KERF_FT
        for index, left in enumerate(remaining):
            if left >= need - 1e-9:
                remaining[index] = left - need
                break
        else:
            remaining.append(stock - need)
    if remaining:
        buckets[stock] += len(remaining)
    return buckets


def _board_feet_per_ft(profile: str) -> float | None:
    """Nominal board-feet per lineal foot for a dimensional/built-up profile, or None.

    A ``panel`` profile is not dimensional lumber and has no board-foot figure, whatever it
    is made of: a board foot is 144 cubic inches of SAWN stock, and neither a sheet good nor
    a coil trim band nor a sprayed foam return is bought that way. ``_PROFILE_RE`` matches
    the leading ``6x0.375`` of ``"6x0.375 panel"`` perfectly happily, which is how 156 window
    bucks came to carry 93 board feet, so the panel grammar is asked FIRST.
    """
    # ``_RE_PANEL`` is the profile grammar's own pattern for a swept sheet good; spelling it
    # a second time here is how two readings of one question drift apart.
    if _RE_PANEL.match(profile) is not None:
        return None
    match = _PROFILE_RE.match(profile)
    if match is None:
        return None
    plies = int(match.group(1)) if match.group(1) else 1
    thickness, width = float(match.group(2)), float(match.group(3))
    return plies * thickness * width / 12.0


def framing_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Full framing bill of materials: every resolved member grouped by size AND type.

    One row per (profile, category) — e.g. ``2x6`` / ``stud`` — carrying the piece count,
    the summed cut length, the stock length that count is ordered in, and the per-stock
    length buckets a framer or estimator actually buys against. Nothing is silently dropped:
    ``model.all_members()`` is the complete resolved member set (walls, floors, roofs,
    stairs, braces), so the pieces here reconcile 1:1 with what the 3D model frames.
    """
    from typehaus.takeoff.ceiling_framing import ceiling_lining_members
    from typehaus.takeoff.stairs import cast_stair_members, separate_stair_wear_members

    wear_members = {(m.parent_uid, m.child_key)
                    for m in (*separate_stair_wear_members(model),
                              *cast_stair_members(model))}
    materials = {material.tag: material for material in model.plan.library.materials}
    cuts: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    # Continuous support is a property of the member; ordering is a property of the group. A
    # group orders as spliceable only when EVERY member in it is — one member that spans,
    # sharing a profile and a category with ones that do not, would otherwise be silently
    # bought in pieces it cannot be built from.
    splice: dict[tuple[str, str, str], bool] = {}
    # A girt board that runs through a wall joint is one stick, though each wall owns its part.
    boards: dict[tuple, float] = defaultdict(float)
    # A framed ceiling lining is billed here as the sticks it is (→ takeoff/ceiling_framing).
    # Of the skin above a plate only the girt return is lumber; the rest bills by area (#184).
    returns = [ext.member for ext in model.wall_skin_extensions if ext.function == "furring"]
    for member in (*model.all_members(), *returns, *ceiling_lining_members(model)):
        # A stair skirt is a bought trim board, billed by the LF in ``interior_trim``.
        if (member.category in ("stair_subdeck", "stair_skirt", "stair_soffit")
                or (member.category == "hanger" and member.connection
                    and member.connection.startswith("winder-box-rim:"))):
            continue
        if (member.parent_uid, member.child_key) in wear_members:
            continue  # separately specified wear boards bill by area in sheet_goods
        if member.category == STRAP_CATEGORY:
            continue  # steel strap: hardware, billed in takeoff/strap_braces
        if member.supplied_by:
            continue  # ships inside a kit billed as hardware (a pocket frame's split studs)
        if member.category == "membrane":
            continue  # the eave strip-in: membrane by area, billed in takeoff/envelope
        if rip_stock(member.profile, materials.get(member.material)) is not None:
            # A plywood rip is ordered by the SHEET (``takeoff/sheet_rips``) and bills in
            # ``sheet_goods``. Leaving it here as well would order the same wood twice, once
            # as sheets and once as 8-ft sticks of a profile no yard stocks.
            continue
        key = (member.stock_profile or member.profile, member.category, member.material or "")
        cut_ft = (member.cut_length_m or member.length_m) * _M_TO_FT
        if member.board is not None:
            boards[(key, member.board)] += cut_ft
        else:
            cuts[key].append(cut_ft)
        splice[key] = splice.get(key, True) and (member.continuously_supported
                                                 or member.category in _JOINED_ON_SUPPORT)
    for (key, _board), cut_ft in boards.items():
        cuts[key].append(cut_ft)
    # A ceiling hatch's two end blocks, cut between its chords (resolve/attic_accesses.py).
    for access in model.attic_accesses:
        if access.block_profile is None:
            continue
        key = (access.block_profile, "attic_access_block", "")
        cuts[key].extend(length * _M_TO_FT for length in access.block_lengths_m)
        splice.setdefault(key, False)

    rows: list[dict[str, object]] = []
    for (profile, category, material), lengths in sorted(cuts.items()):
        cap = _MAX_PLATE_PIECE_FT if category in _JOINED_ON_SUPPORT else _MAX_SPLICE_PIECE_FT
        precut = (category in _PRECUT_CATEGORIES and profile in _PRECUT_PROFILES
                  and material in _PRECUT_MATERIALS)
        buckets = _bucket_cut_lengths(lengths, profile, splice[(profile, category, material)],
                                      cap, precut)
        order_ft_total = _lf(sum(length_ft * count for length_ft, count in buckets.items()))
        bf_per_ft = _board_feet_per_ft(profile)
        rows.append({
            "profile": profile,
            "category": category,
            # Bought in stock lengths and joined on site, because the model derived that
            # every member here is ``continuously_supported``. It is the one case where a
            # group's stick count can EXCEED its piece count — nesting packs many cuts into
            # one stick, splicing spends many sticks on one member. Named for the purchasing
            # consequence, because that is what an estimator reads this row for.
            "spliceable": splice[(profile, category, material)],
            # The species/product the member is cut from, when the model knows it — a KDAT
            # outrigger and an SPF stud are both "2x4" and are not the same purchase. ``None``
            # for ordinary framing.
            "material": material or None,
            "pieces": len(lengths),
            "cut_length_ft": round(sum(lengths), 1),
            "order_length_ft": order_ft_total,
            "stock": [{"length_ft": length_ft, "count": count, "label": stock_label(length_ft)}
                      for length_ft, count in sorted(buckets.items())],
            "board_feet": round(bf_per_ft * order_ft_total, 1) if bf_per_ft else None,
        })
    return rows


def framing_bom_by_size(model: ResolvedModel) -> list[dict[str, object]]:
    """Roll the framing takeoff up to one row per (size, material), across member types.

    ``material`` splits the row only where the model actually knows one — a KDAT 2x4
    outrigger against an SPF 2x4 stud. Everything the model calls plain lumber carries
    ``None`` and lands in the single row it always did. The price join reads it as a
    qualifier (``pricing/prices.QUALIFIED_KEY_FIELD``), so a house that says nothing about
    material still prices ``2x4`` at one rate and nothing changes for it.

    ``stock`` merges the member types' sticks by length, each naming the ``types`` cut from
    it: the yard order and its application note (→ ``takeoff/lumber_order``).
    """
    by_size: dict[tuple[str, str], dict[str, object]] = {}
    sticks: dict[tuple[str, str], dict[float, dict[str, object]]] = defaultdict(dict)
    for row in framing_takeoff(model):
        profile = str(row["profile"])
        material = row["material"]
        key = (profile, str(material or ""))
        size = by_size.get(key)
        if size is None:
            size = by_size[key] = {"profile": profile, "material": material, "pieces": 0,
                                   "cut_length_ft": 0.0, "order_length_ft": 0,
                                   "board_feet": 0.0, "types": []}
        size["pieces"] = int(size["pieces"]) + int(row["pieces"])
        size["cut_length_ft"] = round(
            float(size["cut_length_ft"]) + float(row["cut_length_ft"]), 1)
        size["order_length_ft"] = _lf(float(size["order_length_ft"])
                                      + float(row["order_length_ft"]))
        if row["board_feet"] is not None:
            size["board_feet"] = round(float(size["board_feet"]) + float(row["board_feet"]), 1)
        types = size["types"]
        assert isinstance(types, list)
        types.append(row["category"])
        for bucket in row["stock"]:
            stick = sticks[key].setdefault(bucket["length_ft"],
                                           {**bucket, "count": 0, "types": []})
            stick["count"] = int(stick["count"]) + int(bucket["count"])
            stick["types"].append(row["category"])
    for key, size in by_size.items():
        if not size["board_feet"]:
            size["board_feet"] = None
        size["stock"] = [sticks[key][length] for length in sorted(sticks[key])]
    return [by_size[key] for key in sorted(by_size)]


def solid_net_area_m2(solid) -> float:
    """A ``ResolvedSolid``'s billed plan area: its outline less its voids. A void may lap
    the outline's edge or another void, so the voids are clipped, never just summed."""
    gross = abs(polygon_area(list(solid.outline)))
    if not solid.voids:
        return gross
    from shapely.geometry import Polygon

    from typehaus.resolve.overlay import difference, union_all

    voids = union_all(Polygon(void).buffer(0) for void in solid.voids)
    return difference(Polygon(solid.outline).buffer(0), voids).area


def solid_volume_m3(solid) -> float:
    """A ``ResolvedSolid``'s billed volume, graded against the exact solid by
    ``tests/test_solids3d.py``. A purchased part's mesh and a swept run carry their own
    shape; their ``outline`` and z range are only a silhouette, and a sloped drain's flat
    prism of that silhouette is ten to a hundred times its real volume."""
    if solid.body_mesh is not None:
        return abs(signed_volume(solid.body_mesh.positions, solid.body_mesh.triangles))
    if solid.sweep is not None:
        return sweep_length_m(solid.sweep) * abs(polygon_area(list(solid.sweep.profile)))
    return solid_net_area_m2(solid) * max(0.0, solid.z1_m - solid.z0_m)


def billed_volume_m3(solid, soffits: dict) -> float:
    """What ``structural_solids_takeoff`` bills: a soffit by its lining panels (its solid is
    the box it encloses), everything else by :func:`solid_volume_m3`."""
    soffit = soffits.get(solid.uid)
    if soffit is not None:
        return sum(panel.area_m2 for panel in soffit.finish_panels) * (
            SOFFIT_LINING_THICKNESS.meters)
    return solid_volume_m3(solid)


def volume_billed_solids(model: ResolvedModel):
    """The ``model.solids`` that ``structural_solids_takeoff`` bills by volume."""
    # A rolled steel member bills by the FOOT of its section out of ``[steel_members]``
    # (``takeoff/steel.py``), so it must not also appear here as a fraction of a cubic yard:
    # a bare "beam" row in [concrete] accepts a solid whose structure material is None, and
    # a $/cy ready-mix rate on a steel angle is both a wrong price and a second one.
    billed_as_steel = steel_member_tags(model)
    for solid in model.solids:
        if solid.tag in billed_as_steel:
            continue
        # Fireblocks and window/passage returns bill by installed area in their own takeoffs, a
        # drawn sill by its construction return, grounding in [grounding]/[grounding_conductors].
        # A second volume row could otherwise accept an unrelated bare-category rate.
        if solid.category in {"fireblock", "window_return", "passage_return",
                              "tub_insulation_return", "bug_screen", "sill_plate", "sill_gasket",
                              "grounding_electrode", "grounding_conductor"} \
                or solid.category.startswith("window_well_"):  # [window_wells]
            continue
        # A derived connector marker is a MARKER: the part it stands for is billed by
        # part number in ``takeoff/hardware.py``, off the joint, never off this box. Without
        # this skip the 500-odd markers become a phantom "connector" volume row standing
        # beside the rows that already bought them. This is the critical one.
        if solid.derived:
            continue
        yield solid


def structural_solids_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Bill the resolved solids the framing take-off cannot see — slabs, footings, pads,
    posts/columns, standalone beams, and the modeled accessories.

    ``framing_takeoff`` reconciles 1:1 with ``model.all_members()``, but a member is a stick
    of lumber; the concrete and the standalone structure are ``ResolvedSolid`` records. Both
    are needed for the BOM to account for everything the model emits. Volume is the plan
    outline (less its voids) extruded through the solid's elevation range, so concrete rows
    can be ordered in cubic yards.
    """
    Row = dict[str, object]
    groups: dict[tuple[str, str], Row] = {}
    soffits = {soffit.uid: soffit for soffit in model.soffits}
    for solid in volume_billed_solids(model):
        net_area_m2 = solid_net_area_m2(solid)
        volume_m3 = billed_volume_m3(solid, soffits)
        key = (solid.category, solid.assembly or "")
        row = groups.get(key)
        if row is None:
            # What the assembly's STRUCTURE layer is made of, so a price table can tell a
            # concrete solid from one that merely shares its category. "slab" covers both
            # SL-M-DECK (9" of cast concrete) and SL-SG-DECK (aluminium plank on wood
            # joists); "beam"/"column" cover LVL girders and 12" sonotube piers alike.
            # ``None`` for a solid with no assembly — that is "unknown", not "not concrete".
            row = groups[key] = {"category": solid.category, "assembly": solid.assembly,
                                 **structure_facts(model.plan, solid.assembly),
                                 "count": 0, "plan_area_sqft": 0.0, "volume_cuft": 0.0,
                                 "tags": []}
        if solid.uid in soffits:
            row["finish_area_sqft"] = float(row.get("finish_area_sqft", 0.0)) + sum(
                panel.area_m2 for panel in soffits[solid.uid].finish_panels) * _M2_TO_FT2
        row["count"] = int(row["count"]) + 1
        row["plan_area_sqft"] = float(row["plan_area_sqft"]) + net_area_m2 * _M2_TO_FT2
        row["volume_cuft"] = float(row["volume_cuft"]) + volume_m3 * _M3_TO_FT3
        tags = row["tags"]
        assert isinstance(tags, list)
        tags.append(solid.tag)

    rows: list[dict[str, object]] = []
    for key in sorted(groups):
        row = groups[key]
        if "finish_area_sqft" in row:
            row["finish_area_sqft"] = round(float(row["finish_area_sqft"]), 1)
        volume_cuft = round(float(row["volume_cuft"]), 1)
        rows.append({**row, "plan_area_sqft": round(float(row["plan_area_sqft"]), 1),
                     "volume_cuft": volume_cuft,
                     "volume_cubic_yards": round(volume_cuft / _FT3_PER_CUBIC_YARD, 2),
                     "tags": sorted(row["tags"])})
    return rows


def construction_returns_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Bill the pre-framing ConstructionRule returns (#45), one row per take-off category.

    Each authored :class:`~typehaus.model.assembly.ConstructionRule` return
    (:class:`~typehaus.resolve.model.ResolvedConstructionReturn`) contributes its lineal run
    and count to the ``takeoff_category`` it declares — a PT sill plate, the sauna liner
    return, the foundation foam return, the masonry corner return. Rows reconcile 1:1 with
    ``model.construction_returns`` so the BOM matches the geometry the section/3D/IFC render,
    less a sill a wall frames as its own sole plate: that board bills once, in framing.
    """
    Row = dict[str, object]
    groups: dict[tuple[str, str], Row] = {}
    for ret in model.construction_returns:
        if framed_on_the_pour(model, ret):
            continue
        category = ret.takeoff_category or ret.kind
        key = (category, ret.material_ref)
        row = groups.get(key)
        if row is None:
            row = groups[key] = {"category": category, "material": ret.material_ref,
                                 "kind": ret.kind, "count": 0, "length_m": 0.0}
        row["count"] = int(row["count"]) + 1
        row["length_m"] = float(row["length_m"]) + ret.length_m
    return [
        {"category": row["category"], "material": row["material"], "kind": row["kind"],
         "count": int(row["count"]),
         "length_ft": round(float(row["length_m"]) * _M_TO_FT, 1)}
        for row in (groups[key] for key in sorted(groups))
    ]


# Re-exported: the sheet order moved to its own module; callers still import it here.
from typehaus.takeoff.sheet_goods import sheet_goods_takeoff  # noqa: E402,F401
