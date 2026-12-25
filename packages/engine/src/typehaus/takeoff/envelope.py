"""Every envelope layer by the square foot, not just the sheathing.

``sheet_goods_takeoff`` bills exactly one layer function — SHEATHING — because that is what
comes in 4x8 sheets. Everything else in a wall or roof stack was resolved, drawn, and
thermally modelled, and then never ordered: the insulation, the drywall, the cladding, the
WRB. On this house that is most of the envelope by both area and cost.

This is deliberately a *second* section rather than an extension of ``sheet_goods``: a sheet
count is the right unit for plywood and the wrong one for a roll of housewrap or a lift of
mineral wool, and folding them together would force one unit onto products that are not
bought that way. Sheathing therefore appears in both, once as sheets and once as area. THIS
side carries the price: the rows here carry ``also_in_sheet_goods``, the hung ``exterior wall``
/ ``roof`` sheet rows carry ``also_in_envelope_layers``, and the estimate skips the latter
(``pricing/prices.py``, ``MIRRORED_ROWS``). The sheet counts stay in the BOM as the order quantity.

A roof contributes rows on **two** planes and they are not interchangeable. Scope ``roof``
is the deck: sloped, and run out to the fascia, which is how roofing and underlayment are
bought. Scope ``roof ceiling`` is the plane under it — any layer's ``CavityFill`` — which
stops at the bearing wall and, on a truss, lies flat. Billing the second off the first is a
30% overstatement on catlin's garage alone. The ``default_lining`` board under it is a
ceiling and bills between the walls, in ``sheet_goods`` (``takeoff/ceiling_areas``).
"""

from __future__ import annotations

import math
from collections import defaultdict
from types import SimpleNamespace

from shapely.geometry import Polygon

from typehaus.model.enums import LayerFunction, TrimKind
from typehaus.model.layer_functions import LAYER_FUNCTIONS
from typehaus.quantities import FT_PER_M, SF_PER_M2
from typehaus.resolve.attic_regions import flat_assembly_areas_m2
from typehaus.resolve.coatings import coating_tags
from typehaus.resolve.face_extent import face_run_m
from typehaus.resolve.geometry import length, polygon_area, sub, wall_frame
from typehaus.resolve.geometry_prims import arch_haunches_m2, opening_hole_m2
from typehaus.resolve.geometry_walls import cuts_layer
from typehaus.resolve.layer_seat import mean_bottom
from typehaus.resolve.model import ResolvedLayer, ResolvedModel, ResolvedWall
from typehaus.resolve.model_wall_skin import host_layer, skin_of
from typehaus.resolve.rainscreen_closures import BUG_SCREEN_MATERIAL
from typehaus.resolve.roof_geometry import roof_ceiling_area_m2
from typehaus.resolve.roof_lid import rafter_fill_share
from typehaus.resolve.roof_planes import layer_area_m2
from typehaus.resolve.sheathing_corner import layer_run_m
from typehaus.resolve.solid_categories import in_slab_family
from typehaus.takeoff.ceiling_areas import ceiling_pieces
from typehaus.takeoff.coating_areas import ceiling_coating_areas, covered_paneling_m2

# Layer functions that are a purchased covering with an area. STRUCTURE is deliberately
# absent and is *not* unbilled: a framed structure layer bills as members in `framing`, and
# a monolithic one (a pour, a masonry course) bills by area and cubic yards in
# `takeoff/wall_structure.py` — concrete is bought by the yard, not the square foot. That
# missing pointer is what let a whole basement's worth of concrete reach no order for
# months. AIRGAP and FURRING are not billable *here* either, for opposite reasons: an air
# gap is nothing at all, and furring is lineal-foot strapping, which the framing cut list
# now carries as real ``strapping`` members — laid out by `resolve/framing/furring.py` for
# every FURRING layer with a FramingSpec, monolithic walls included. That last clause is
# the whole point of the pass: until it existed the claim on this line was simply false,
# and W-B-CS's liner strapping over concrete was ordered by nobody.
#: Solid categories whose assembly layers bill here. Horizontal solids, all of them: their
#: STRUCTURE bills by the cubic yard in ``structural_solids`` and everything else by area.
_LAYERED_SOLID_SCOPES = ("footing", "pad")

#: Billed here by area (``model/layer_functions``). FURRING bills as lumber, AIRGAP is air.
_BILLABLE = frozenset(f for f, row in LAYER_FUNCTIONS.items() if row.billable)


def wall_net_areas_m2(model: ResolvedModel) -> dict[str, float]:
    """Tag -> gross wall face (run x mean top height) less its openings, clamped at 0.

    Shared by :func:`envelope_layer_takeoff` and
    :func:`typehaus.takeoff.wall_structure.wall_structure_takeoff` so the covering and the
    thing it covers are measured off exactly the same face — a wall cannot bill 200 sf of
    drywall over 190 sf of concrete.

    Only THROUGH openings are deducted here, because only they are a hole in every layer.
    A blind recess (``RoughOpening.depth``) is deducted per layer instead, by
    :func:`wall_layer_net_area_m2` — the sheathing, foam, girt and cladding behind a firebox
    pocket are whole, and deducting its 5 sf from all of them ordered 4.9 sf less of each.
    """
    openings_by_wall: dict[str, float] = defaultdict(float)
    for opening in model.openings:
        if opening.is_blind:
            continue
        openings_by_wall[opening.host_wall] += opening_hole_m2(opening)

    areas: dict[str, float] = {}
    for wall in model.walls:
        run = length(sub(wall.axis[1], wall.axis[0]))
        mean_top = ((wall.top_z0_m or wall.z1_m) + (wall.top_z1_m or wall.z1_m)) / 2.0
        gross = run * (mean_top - wall.z0_m)
        areas[wall.tag] = max(0.0, gross - openings_by_wall[wall.tag])
    return areas


def wall_layer_net_area_m2(model: ResolvedModel, wall: ResolvedWall,
                           layer: ResolvedLayer, wall_net_m2: float) -> float:
    """The net face one layer of ``wall`` actually covers.

    A full-height layer covers the whole wall face, which is ``wall_net_m2`` and needs no
    second calculation. A layer with a ``Layer.extent`` — a protection panel above grade,
    a splash course at the base — covers ``run x band height`` less only the openings that
    fall *inside its band*. Billing the wall's whole face for it would order the panel for
    every buried foot of foam it never reaches, which is the exact failure this exists to
    stop: catlin's parge coat was claimed full height over 9' of basement wall.

    The opening clip is the same one ``resolve/paneling.py`` runs for a wainscot band —
    intersect the opening's rectangle with the band and subtract — because it is the same
    question asked of a different band.

    A BLIND opening is deducted here and nowhere else, from the layers its depth actually
    reaches (``geometry_walls.cuts_layer``) — the same layers the wall's own solids are cut
    out of, so the drawing and the bill agree about where the pocket stops.
    """
    blind = _blind_deduction_m2(model, wall, layer)
    axis_run: float = length(sub(wall.axis[1], wall.axis[0]))
    mean_top = ((wall.top_z0_m or wall.z1_m) + (wall.top_z1_m or wall.z1_m)) / 2.0
    if layer.run_span_m is not None:
        start, end = layer.run_span_m
        bottom, top = layer.band(wall)
        top = min(top, mean_top)
        bottom = mean_bottom(layer, bottom, top)  # a foot on a falling pour
        run = (end - start if layer.coating or layer.function != LayerFunction.FINISH.value
               else layer_run_m(layer, end - start))
        area = run * max(0.0, top - bottom)
        for opening in model.openings:
            if opening.host_wall != wall.tag or not cuts_layer(wall, layer.name, opening):
                continue
            width = max(0.0, min(end, opening.center_along_m + opening.width_m / 2)
                        - max(start, opening.center_along_m - opening.width_m / 2))
            lower = wall.base_ref_z_m + opening.sill_m
            height = max(0.0, min(top, lower + opening.height_m) - max(bottom, lower))
            area -= width * height
            if width > 0.0:
                area += width / opening.width_m * arch_haunches_m2(
                    opening, bottom - lower, top - lower)
        return max(0.0, area)
    # Every layer runs off its own polygon (a through corner panel is longer than the axis,
    # a branch's board stops at the through wall's face); ``sheet_goods_takeoff`` measures
    # the same sheathing run, so the two sections agree.
    run = face_run_m(layer, axis_run, wall)
    if not getattr(layer, "is_banded", False):
        seat = run * (mean_bottom(layer, wall.z0_m, mean_top) - wall.z0_m)
        return max(0.0, wall_net_m2 + (run - axis_run) * (mean_top - wall.z0_m) - blind - seat)
    band_z0, band_z1 = layer.band(wall)
    band_z1 = min(band_z1, mean_top)
    band_z0 = mean_bottom(layer, band_z0, band_z1)  # a foot on a falling pour
    if band_z1 - band_z0 <= 0.0:
        return 0.0
    area = run * (band_z1 - band_z0)
    for opening in model.openings:
        if opening.host_wall != wall.tag:
            continue
        if not cuts_layer(wall, layer.name, opening):
            continue
        overlap = (min(band_z1, wall.base_ref_z_m + opening.sill_m + opening.height_m)
                   - max(band_z0, wall.base_ref_z_m + opening.sill_m))
        if overlap > 0.0:
            sill = wall.base_ref_z_m + opening.sill_m
            area -= opening.width_m * overlap - arch_haunches_m2(
                opening, band_z0 - sill, band_z1 - sill)
    return max(0.0, area)


def _band_share(wall: ResolvedWall, layer: ResolvedLayer, band) -> float:
    """Fraction of a paneling band's face that lies over this layer's cut region.

    A layer a tee cut into pieces (``run_span_m``) shares one band between them: each takes
    the part of the band's station x height box that overlaps its own, so a band is deducted
    once across the pieces and not at all where the board was cut away. Whole layers: 1.
    """
    if layer.run_span_m is None:
        return 1.0
    origin, tangent, _normal, _ = wall_frame(wall)
    stations = [(x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1]
                for x, y in band.outline]
    b0 = wall.z0_m + band.band_z0_m if band.z0_m is None else band.z0_m
    b1 = wall.z0_m + band.band_z1_m if band.z1_m is None else band.z1_m
    box = (max(stations) - min(stations)) * (b1 - b0)
    z0, z1 = layer.band(wall)
    across = max(0.0, min(max(stations), layer.run_span_m[1])
                 - max(min(stations), layer.run_span_m[0]))
    return across * max(0.0, min(b1, z1) - max(b0, z0)) / box if box > 0.0 else 0.0


def replaced_finish_m2(model: ResolvedModel) -> dict[tuple[str, str], float]:
    """(wall tag, layer name) -> face area a ``replaces_wall_finish`` band takes off it.

    The band replaces the FINISH layers on its own face: the contiguous FINISH run from the
    end of the stack its outline lies against (shiplap alone over a sauna liner's furring;
    paint and gypsum on a bath wall). The far face and the layers behind are still built.
    A glass-mat (ASTM C1178) board is a backer, what a glue-up band is set on, so the run
    stops at it and it is bought. A band with no outline could not be placed on a face and
    nets nothing.
    """
    walls = {wall.tag: wall for wall in model.walls}
    replaced: dict[tuple[str, str], float] = defaultdict(float)
    for band in model.panelings:
        if getattr(band, "finish_replaced_in_geometry", False):
            continue
        wall = walls.get(band.wall_tag)
        if not band.replaces_wall_finish or not band.outline or wall is None:
            continue
        layers = [layer for layer in wall.layers if not layer.is_cavity and layer.polygon]
        if not layers:
            continue
        outline = Polygon(band.outline)
        if (Polygon(layers[-1].polygon).distance(outline)
                < Polygon(layers[0].polygon).distance(outline)):
            layers.reverse()
        for layer in layers:
            material = model.plan.library.material(layer.material_ref)
            if (layer.function != LayerFunction.FINISH.value
                    or getattr(material, "gypsum_facer", None) == "glass-mat"):
                break
            replaced[(wall.tag, layer.name)] += band.area_m2 * _band_share(wall, layer, band)
    return replaced


def _covered_paneling(model: ResolvedModel, wall: ResolvedWall, layer: ResolvedLayer) -> float:
    """``covered_paneling_m2``, each band weighted by its share of a cut coating piece."""
    return sum(covered_paneling_m2(SimpleNamespace(panelings=[band]), wall, layer)
               * _band_share(wall, layer, band) for band in model.panelings
               if band.retains_baseboard and band.wall_tag == wall.tag and band.outline)


def _blind_deduction_m2(model: ResolvedModel, wall: ResolvedWall,
                        layer: ResolvedLayer) -> float:
    """Face area the blind openings that reach ``layer`` take out of it."""
    return sum(opening_hole_m2(opening) for opening in model.openings
               if opening.is_blind and opening.host_wall == wall.tag
               and cuts_layer(wall, layer.name, opening))


def wall_layer_areas(model: ResolvedModel):
    """``(wall, layer, (scope, function, material, thickness_m), net m2)`` per billable layer.

    The walls' share of ``envelope_layer_takeoff`` before it sums them, so a split of that
    total (by storey for the board hanger, by elevation for the siding sub) reads the same
    numbers rather than a second derivation.
    """
    net_areas = wall_net_areas_m2(model)
    replaced = replaced_finish_m2(model)
    for wall in model.walls:
        net = net_areas[wall.tag]
        scope = "foundation wall" if wall.is_foundation else "wall"
        for layer in wall.layers:
            # A finish a paneling band replaces (the sauna's tile splash) is not bought.
            covered = max(0.0, wall_layer_net_area_m2(model, wall, layer, net)
                          - replaced.get((wall.tag, layer.name), 0.0)
                          - (_covered_paneling(model, wall, layer) if layer.coating else 0.0))
            # A cavity layer shares the structure layer's polygon and adds no depth; billing
            # it as its own area would order insulation for a wall band twice.
            if getattr(layer, "is_cavity", False):
                covered -= sum(fill.area_m2 for fill in model.jamb_fills
                               if fill.host_wall == wall.tag and fill.replaced_layer == layer.name)
                yield wall, layer, (scope, "insulation (cavity)", layer.material_ref,
                                    round(layer.thickness_m, 9)), covered
                continue
            try:
                function = LayerFunction(layer.function)
            except ValueError:
                continue
            if function in _BILLABLE:
                # Rounded: a tee-cut piece re-derives its depth from its polygon, and float
                # noise must not split one board into a BOM line per piece.
                yield (wall, layer, (scope, function.value, layer.material_ref,
                                     round(layer.thickness_m, 9)), covered)
        # The same layers carried up over a truss (#184): once each, on the wall's own row.
        for ext in skin_of(model, wall):
            layer = host_layer(wall, ext)
            if layer is not None and LayerFunction(ext.function) in _BILLABLE:
                yield (wall, layer, (scope, ext.function, ext.material_ref,
                                     round(ext.thickness_m, 9)), ext.area_m2)


def envelope_layer_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Net square feet per (scope, layer function, material, thickness).

    Wall areas are net of their openings, the same deduction ``sheet_goods_takeoff`` makes,
    so a wall that is mostly glass does not order a wall's worth of drywall. Scopes are
    ``wall`` / ``foundation wall``, the roof's two planes (``roof`` the sloped deck,
    ``roof ceiling`` the plane under it), and the horizontal solids — ``slab``, ``footing``,
    ``pad`` — net of their openings.
    """
    areas: dict[tuple[str, str, str, float], float] = defaultdict(float)
    coatings = coating_tags(model.plan.library)
    for _wall, _layer, key, area in wall_layer_areas(model):
        areas[key] += area

    for roof in model.roofs:
        assembly = model.plan.library.resolve_assembly(roof.assembly)
        if assembly is None:
            continue
        # Two planes, two areas. ``surface_area_m2`` is the sloped deck out to the fascia,
        # which is what the roofing, the deck and the underlayment are bought by. The
        # cavity insulation stops at the bearing wall and, on a truss, lies flat — that is
        # ``roof_ceiling_area_m2``. None only when the roof resolves no bearing
        # line, which ``resolve_roof`` already rejects as an integrity ERROR, so a roof
        # that reaches this loop has one.
        ceiling_m2 = roof_ceiling_area_m2(model, roof)
        fill_share = rafter_fill_share(model, roof)
        # The eave strip-in over the drip-edge flanges (GCP IWSDET-102 option 2) is a swept
        # member, not a layer: its width is half its section ring's perimeter.
        for member in roof.members:
            if member.category == "membrane" and member.section_ring:
                ring = member.section_ring
                edges = zip(ring, (*ring[1:], ring[0]), strict=True)
                width = sum(math.dist(a, b) for a, b in edges) / 2.0
                thick = next((layer.thickness.meters for layer in assembly.layers
                              if layer.material_ref == member.material), 0.0)
                areas[("roof eave strip-in", LayerFunction.MEMBRANE.value, member.material,
                       thick)] += width * member.length_m
        for roof_layer in assembly.layers:
            if roof_layer.function in _BILLABLE:
                areas[("roof", roof_layer.function.value, roof_layer.material_ref,
                       roof_layer.thickness.meters)] += layer_area_m2(roof, roof_layer.function)
            # Cavity fill hangs off the STRUCTURE layer, which is never ``_BILLABLE`` — so
            # this cannot live inside the branch above, and for months it lived nowhere at
            # all: every rafter batt and every blown attic in the model reached no order.
            # Billed on the ceiling plane, not the deck, and with the wall path's exact
            # ``insulation (cavity)`` function so one material reads the same in both.
            # Every fill in the bay, not just the first: a flash-and-batt roof orders the
            # foam and the batt as two rows over the SAME ceiling plane, each at its own
            # depth, because they are two products from two trades filling one joist bay.
            # Rafters over an insulated flat ceiling get none (``resolve/roof_lid``).
            for fill in roof_layer.cavity_fills:
                if ceiling_m2 is None or fill_share <= 0.0:
                    break
                depth = roof_layer.cavity_thickness(fill)
                areas[("roof ceiling", "insulation (cavity)", fill.material_ref,
                       depth.meters)] += ceiling_m2 * fill_share
        # Its ``default_lining`` is a ceiling: billed between the walls, off
        # ``takeoff/ceiling_areas``, not over every wall top on this gross plane.

    # The fill over a rafter roof's flat (a Cape's attic floor): its joists bill in `framing`
    # and its lining with the ceilings, so only the insulation is new here.
    for ref, flat_m2 in flat_assembly_areas_m2(model).items():
        assembly = model.plan.library.resolve_assembly(ref)
        for flat_layer in assembly.layers if assembly is not None else ():
            if flat_layer.function in _BILLABLE:
                areas[("roof ceiling", flat_layer.function.value, flat_layer.material_ref,
                       flat_layer.thickness.meters)] += flat_m2
            for fill in flat_layer.cavity_fills:
                areas[("roof ceiling", "insulation (cavity)", fill.material_ref,
                       flat_layer.cavity_thickness(fill).meters)] += flat_m2

    # A room's own ceiling liner, by the SF: the sauna's aspen and the plant room's PVC and
    # membrane are bought that way. The same walk orders its sheets (``ceiling lining`` in
    # ``sheet_goods``), so those rows say so.
    mirrored: set[tuple[str, str, str, float]] = set()
    for piece in ceiling_pieces(model):
        if not piece.lining:
            continue
        for lining_layer in piece.layers:
            if lining_layer.function in _BILLABLE and lining_layer.material_ref not in coatings:
                key = ("ceiling", lining_layer.function.value, lining_layer.material_ref,
                       lining_layer.thickness.meters)
                areas[key] += piece.area_m2
                if lining_layer.framing is None:
                    mirrored.add(key)

    # A slab, footing or pad is a ``ResolvedSolid``: ``structural_solids_takeoff`` bills its
    # gross volume as concrete, but every *other* layer of its assembly — below-slab XPS, an
    # EPS stay-in-place deck form, the furring rib, the gypsum thermal barrier, foam under a
    # frost-protected footing — needs its own order line. Billed on the plan outline net of
    # its floor openings, matching the net area ``structural_solids_takeoff`` extrudes, so
    # the covering and the pour cannot disagree about how big the solid is. STRUCTURE stays
    # out for the wall path's reason: concrete is bought by the yard, and
    # ``structural_solids`` already bills it.
    for solid in model.solids:
        if solid.assembly is None or not (solid.category in _LAYERED_SOLID_SCOPES
                                           or in_slab_family(solid.category)):
            continue
        assembly = model.plan.library.resolve_assembly(solid.assembly)
        if assembly is None:
            continue
        scope = solid.category
        net_m2 = max(0.0, abs(polygon_area(list(solid.outline)))
                     - sum(abs(polygon_area(list(void))) for void in solid.voids))
        # A slab with its own ``ceiling_below`` bills that board once, as the sheet-goods
        # ceiling row (``takeoff/sheet_goods.py``). Its FINISH layer here is the same board
        # under the same slab, so it is skipped rather than billed a second time.
        source = model.plan.by_tag(solid.tag)
        ceiled = bool(getattr(source, "ceiling_below", None))
        for slab_layer in assembly.layers:
            if ceiled and slab_layer.function is LayerFunction.FINISH:
                continue
            if slab_layer.function in _BILLABLE:
                areas[(scope, slab_layer.function.value, slab_layer.material_ref,
                       slab_layer.thickness.meters)] += net_m2
            for fill in slab_layer.cavity_fills:
                depth = slab_layer.cavity_thickness(fill)
                areas[(scope, "insulation (cavity)", fill.material_ref,
                       depth.meters)] += net_m2
        for lining_layer in assembly.default_lining:
            if lining_layer.function in _BILLABLE:
                areas[(scope, lining_layer.function.value, lining_layer.material_ref,
                       lining_layer.thickness.meters)] += net_m2

    # Enclosure wall batts are already billed above; only the new horizontal returns
    # add purchased insulation. Net area is the same polygon the viewer and IFC draw.
    for solid in model.solids:
        if solid.category == "tub_insulation_return":
            net_m2 = Polygon(solid.outline, solid.voids).area
            areas[("tub enclosure", "insulation", solid.material,
                   solid.z1_m-solid.z0_m)] += net_m2

    for fill in model.jamb_fills:
        areas[("jamb (derived)", "insulation (cavity)", fill.material_ref,
               fill.depth_m)] += fill.area_m2

    rows: list[dict[str, object]] = [
        {"scope": scope, "function": function, "material": material,
         "thickness_in": round(thickness / 0.0254, 3),
         "net_area_sqft": round(area * SF_PER_M2, 1),
         # Sheathing is the one function `sheet_goods_takeoff` also bills, in sheets. Flagged
         # so a caller summing both sections knows where the overlap is — but only for the
         # scopes that section actually walks. It walks walls, roofs and floor systems; it
         # has never walked a slab, so a slab's base course is billed here and nowhere else,
         # and flagging it as an overlap would point a reader at a row that does not exist.
         "also_in_sheet_goods": (function == LayerFunction.SHEATHING.value
                                 and not in_slab_family(scope)
                                 or (scope, function, material, thickness) in mirrored)}
        for (scope, function, material, thickness), area in sorted(areas.items())
    ]
    rows += [{"scope": scope, "function": LayerFunction.FINISH.value, "material": material,
              "thickness_in": 0.0, "net_area_sqft": round(area * SF_PER_M2, 1),
              "also_in_sheet_goods": False}
             for (scope, material), area in sorted(ceiling_coating_areas(model).items())
             if area > 0.0]
    from typehaus.takeoff.door_hardening import door_field_paint_rows
    from typehaus.takeoff.passage_wraps import passage_return_finish_rows
    from typehaus.takeoff.trim_paint import door_leaf_paint_rows
    from typehaus.takeoff.window_returns import window_return_finish_rows

    return (rows + window_return_finish_rows(model) + passage_return_finish_rows(model)
            + door_field_paint_rows(model) + door_leaf_paint_rows(model))


def bug_screen_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Lineal feet of rainscreen insect closure by kind.

    One row per product: the base screen (the perforated U), the panel-end strip (base,
    heads, the band's upper panel) and the band outlet strip. Measured off the resolved
    pieces themselves, so the order is the geometry by construction. ``count`` is pieces cut
    from stock, ``tags`` the walls and openings they serve.
    """
    rows: dict[str, dict[str, object]] = {}
    for solid in model.solids:
        screen = solid.category == TrimKind.BUG_SCREEN.value and solid.product
        if not screen or solid.trim_length_m is None:
            continue
        row = rows.setdefault(solid.product, {
            "kind": solid.product, "category": TrimKind.BUG_SCREEN.value,
            "material": solid.material or BUG_SCREEN_MATERIAL, "count": 0, "length_m": 0.0,
            "tags": set()})
        row["count"] = int(row["count"]) + 1
        row["length_m"] = float(row["length_m"]) + solid.trim_length_m
        row["tags"].add(solid.host_ref or solid.tag)
    return [{"kind": row["kind"], "category": row["category"], "material": row["material"],
             "count": int(row["count"]),
             "length_ft": round(float(row["length_m"]) * FT_PER_M, 1),
             "unit": "LF", "quantity": round(float(row["length_m"]) * FT_PER_M, 1),
             "tags": sorted(row["tags"])}
            for row in (rows[key] for key in sorted(rows))]
