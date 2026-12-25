"""Sheet goods by the sheet — wall, roof, subfloor and ceiling panels, net of openings.

Split out of ``takeoff/framing.py``. The sheet SIZE is each layer's ``sheet_length``, read
through ``resolve/sheet_stock``. Hung wall sheathing with a sheet layout counts off its
pieces (``takeoff/sheet_packing.py``, decision #146) and carries a ``rips`` column.
"""

from __future__ import annotations

from collections import defaultdict

from typehaus.model.enums import LayerFunction
from typehaus.model.floors import FloorSystem
from typehaus.model.sheet_layout import SheetLayoutStandard
from typehaus.quantities import FT_PER_M, SF_PER_M2
from typehaus.resolve.geometry import length, polygon_area, sub
from typehaus.resolve.geometry_prims import arch_haunches_m2, opening_hole_m2
from typehaus.resolve.geometry_walls import cuts_layer
from typehaus.resolve.model import ResolvedModel
from typehaus.resolve.model_wall_skin import host_layer, skin_of
from typehaus.resolve.roof_planes import layer_area_m2
from typehaus.resolve.sheathing_corner import layer_run_m
from typehaus.resolve.sheet_stock import (
    layer_sheet_length_in,
    order_sheet_length_in,
    sheet_label,
    sheets_for,
    wall_sheathing,
)
from typehaus.takeoff.ceiling_areas import ceiling_pieces
from typehaus.takeoff.ceiling_framing import ceiling_lining_members
from typehaus.takeoff.sheet_packing import pack_pieces
from typehaus.takeoff.sheet_rips import rip_sheet_rows, rip_stock

#: Scopes ``takeoff/envelope.py`` also bills by the SF: hung sheathing (its ``wall`` / ``roof``
#: SHEATHING rows), a sheet-laid cladding panel and a room's own ceiling liner. The estimate
#: prices the SF side and skips these (``pricing/prices.py``).
_ALSO_IN_ENVELOPE = frozenset({"exterior wall", "interior wall", "roof", "ceiling lining",
                               "cladding panel"})


def deck_net_area_m2(floor) -> float:
    """A resolved floor's subfloor area: its sheet outline less its deck voids."""
    points = [point for member in floor.members for point in (member.p0, member.p1)]
    # The FRAMING's own bounding box — joist tip to joist tip, behind the rim.
    framed = (max(point[0] for point in points) - min(point[0] for point in points)) * (
        max(point[1] for point in points) - min(point[1] for point in points)
    )
    # ``deck_voids``, not the authored ``FloorOpening`` outlines: a wall passing
    # through the deck takes plywood out too and nobody authors that cut
    # (``resolve/through_deck.py``).
    openings = sum(abs(polygon_area(list(ring))) for ring in floor.deck_voids)
    # **The SHEET bills off the sheet, not off the framing.** This read the member
    # bounding box for both, which understates every deck by a rim thickness at each
    # end and — once ``FloorSystem.subfloor_outline`` existed — would have let a
    # plank oversail its rim, draw wide, pass R311.3 and still bill the joist field.
    # ``deck_outline`` is the one polygon the geometry, the drawings and the checks
    # already agree on, so it is what the order reads too.
    sheet = abs(polygon_area(list(floor.deck_outline))) if floor.deck_outline else framed
    return sheet - openings


def sheet_goods_takeoff(model: ResolvedModel) -> list[dict[str, object]]:
    """Return net-area and whole-sheet quantities for wall, roof, and subfloor sheathing.

    Every row is explicitly tied to its material, thickness and sheet size; this makes a
    sheet estimate auditable instead of silently grouping unlike panel products. The size is
    the layer's ``sheet_length`` (``resolve/sheet_stock``), 4x8 where it states none.
    """
    # Stair walking surfaces are not sheet goods: they bill by the piece in
    # ``takeoff/stairs.stair_tread_takeoff``.
    areas: dict[tuple[str, str, float, float | None], float] = defaultdict(float)
    for stair in model.stairs:
        for member in stair.members:
            if member.category == "stair_subdeck" and member.plan_outline:
                areas[("stair subdeck", member.material, member.z1_m - member.z0_m, None)] += abs(
                    polygon_area(member.plan_outline))
    # Laid sheathing counts off its pieces (decision #146); only an unlaid layer's area
    # falls back to area / sheet.
    layouts = {(tag, name): lay for lay in model.sheet_layouts
               for tag, name, _lo, _hi in lay.faces}
    skin_layouts = {(tag, name, lay.skin): lay for lay in model.skin_sheet_layouts
                    for tag, name, _lo, _hi in lay.faces}
    laid: dict[tuple[str, str, float, float | None], list] = defaultdict(list)
    unlaid: dict[tuple[str, str, float, float | None], float] = defaultdict(float)
    openings_by_wall: dict[str, list] = defaultdict(list)
    for opening in model.openings:
        openings_by_wall[opening.host_wall].append(opening)

    for wall in model.walls:
        scope = ("exterior wall" if any(layer.function == "cladding" for layer in wall.layers)
                 else "interior wall")
        axis_run = length(sub(wall.axis[1], wall.axis[0]))
        height = ((wall.top_z0_m or wall.z1_m) + (wall.top_z1_m or wall.z1_m)) / 2 - wall.z0_m
        stated = dict(wall_sheathing(model.plan, wall))

        def lay(key, layout, area) -> None:
            areas[key] += max(0.0, area)
            if layout is None:
                unlaid[key] += max(0.0, area)
            elif all(layout is not seen for seen in laid[key]):  # a run crosses walls
                laid[key].append(layout)

        for ext in skin_of(model, wall):  # above the plate, over a truss (#184)
            layer = host_layer(wall, ext)
            if ext.function == "sheathing" and layer is not None:
                lay((scope, layer.material_ref, layer.thickness_m,
                     stated.get(layer.source_layer_name or layer.name)),
                    skin_layouts.get((wall.tag, layer.name, ext.kind)), ext.area_m2)
        for layer in wall.layers:
            if layer.function != "sheathing":
                continue
            # Run off the layer's own polygon, not the node axis: a through corner panel is
            # longer than the axis, a butting one shorter (``resolve/sheathing_corner.py``).
            gross = layer_run_m(layer, axis_run) * height
            # A BLIND recess deducts a sheet only where it reaches the sheathing: a hydrant
            # bore from the yard does, a firebox pocket from the living room does not.
            wall_area = gross - sum(
                opening_hole_m2(op) for op in openings_by_wall[wall.tag]
                if cuts_layer(wall, layer.name, op))
            key = (scope, layer.material_ref, layer.thickness_m,
                   stated.get(layer.source_layer_name or layer.name))
            lay(key, layouts.get((wall.tag, layer.name)), wall_area)

    # A sheet-laid panel siding (decision #146): its sheets off its pieces, never unlaid.
    for panels in model.sheet_layouts:
        if panels.function == "cladding":
            key = ("cladding panel", panels.material_ref, panels.thickness_m,
                   round(panels.sheet_l_m / 0.0254, 6))
            laid[key].append(panels)
            areas[key] += sum(p.area_m2 for p in panels.pieces) - _cut_area_m2(model, panels)

    for roof in model.roofs:
        assembly = model.plan.library.resolve_assembly(roof.assembly)
        if assembly is None:
            continue
        for layer in assembly.layers:
            if layer.function is LayerFunction.SHEATHING:
                areas[("roof", layer.material_ref, layer.thickness.meters,
                       layer_sheet_length_in(layer))] += layer_area_m2(roof, layer.function)

    for storey in model.plan.storeys:
        for system in model.plan.storey_elements(storey.tag):
            if not isinstance(system, FloorSystem) or system.subfloor is None:
                continue
            floor = next((item for item in model.floors if item.tag == system.tag), None)
            if floor is None or not floor.members:
                continue
            areas[("subfloor", system.subfloor.material_ref,
                   system.subfloor.thickness.meters, None)] += deck_net_area_m2(floor)

    # A lined well: the same board run down the joist band on every edge.
    for floor in model.floors:
        for tag, area, _coating in floor.linings:
            for layer in _sheets(model, model.plan.by_tag(tag).lining):
                areas[("opening lining", layer.material_ref, layer.thickness.meters,
                       layer_sheet_length_in(layer))] += area

    # A stair's gypsum underside, at its true raked area (``resolve/stair_undersides.py``).
    for stair in model.stairs:
        for board in stair.undersides:
            areas[("stair soffit", board.material_ref, board.thickness_m, None)] += board.area_m2

    # A free wall end's strip of the face board.
    for end in model.wall_ends:
        areas[("wall end", end.material_ref, end.thickness_m, None)] += end.area_m2

    # A chase fireblock: the deck sheet run across the hole, net of its derived penetrations.
    for block in model.fireblocks:
        for material, thickness, area in block.layers:
            areas[("fireblock", material, thickness, None)] += area

    # Every ceiling — deck, slab, roof and room liner alike — off the one walk that nets each
    # to the faces between the walls (``takeoff/ceiling_areas``). A room's own liner is its
    # own scope: the envelope bills it by the SF, and these sheets are only its order.
    for piece in ceiling_pieces(model):
        scope = "ceiling lining" if piece.lining else "ceiling"
        for layer in _sheets(model, piece.layers):
            areas[(scope, layer.material_ref, layer.thickness.meters,
                   layer_sheet_length_in(layer))] += piece.area_m2

    standard = layout_standard(model.plan)
    rows = []
    for key, area in sorted(areas.items(), key=lambda item: (item[0][:3], item[0][3] or 0.0)):
        scope, material, thickness, sheet = key
        row = {"scope": scope, "material": material,
               "thickness_in": round(thickness / 0.0254, 3),
               "net_area_sqft": round(area * SF_PER_M2, 1),
               "sheet": sheet_label(order_sheet_length_in(sheet)),
               "sheets": sheets_for(area * SF_PER_M2, order_sheet_length_in(sheet)),
               "also_in_envelope_layers": scope in _ALSO_IN_ENVELOPE}
        if laid.get(key):
            packed = pack_layouts(laid[key], standard)
            row["sheets"] = packed.sheets + (sheets_for(
                unlaid[key] * SF_PER_M2, order_sheet_length_in(sheet)) if unlaid[key] else 0)
            row["rips"] = packed.rips
        rows.append(row)
    # The panel-profile MEMBERS — a window buck, a web stiffener, a plywood furring rip. Every
    # row above is a layer bought as a flat sheet and hung; these are bought as the same sheet
    # and cut up, which is a different order and (until this existed) was billed as 8-ft
    # STICKS of a profile no lumber yard has ever stocked. ``framing_takeoff`` drops exactly
    # this set, so nothing is billed twice.
    materials = {material.tag: material for material in model.plan.library.materials}
    rips = [(member, stock, member.length_m * FT_PER_M)
            for member in (*model.all_members(), *ceiling_lining_members(model))
            if member.category != "stair_subdeck"
            and (stock := rip_stock(member.profile, materials.get(member.material))) is not None]
    return sorted(rows + rip_sheet_rows(rips),
                  key=lambda row: (str(row["scope"]), str(row["material"]),
                                   float(str(row["thickness_in"]))))


def _cut_area_m2(model, lay) -> float:
    """The area the openings cutting a layout's pieces take out of its band, each once."""
    tags = {tag for p in lay.pieces for tag in p.opening_cuts}
    area = 0.0
    for op in model.openings:
        if op.tag in tags:
            z0 = model.wall(op.host_wall).base_ref_z_m + op.sill_m
            low, high = max(z0, lay.z0), min(z0 + op.height_m, lay.z1)
            if high > low:
                area += op.width_m * (high - low) - arch_haunches_m2(op, low - z0, high - z0)
    return area


def layout_standard(plan) -> SheetLayoutStandard:

    return plan.standard(SheetLayoutStandard) or SheetLayoutStandard(tag="default")


def pack_layouts(layouts, standard: SheetLayoutStandard):
    """All the layouts of one row packed together: their sheets share offcuts."""
    first = layouts[0]
    return pack_pieces([lay.pieces for lay in layouts], first.sheet_w_m,
                       first.sheet_l_m, standard.kerf.meters, first.vertical,
                       offcut_min=standard.min_rip_width.meters)


def _sheets(model: ResolvedModel, layers) -> list:
    """The layers of a ceiling stack that are hung as sheets.

    A coating is not a sheet: ``envelope_layer_takeoff`` bills a ceiling's coat by area
    off ``model.ceilings`` instead of ordering it here as a stack of 4x8s. Nor is a framed
    layer: its sticks bill in ``framing`` (→ ``takeoff/ceiling_framing.py``).
    """
    return [layer for layer in layers
            if layer.framing is None
            and not getattr(model.plan.library.material(layer.material_ref), "coating", False)]
