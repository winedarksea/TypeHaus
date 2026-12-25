"""Build the derived-geometry IR from a resolved model — the pipeline's final stage.

This is where geometry stops being re-derived per emitter. Each stage below turns one family
of resolved records into :class:`ElementGeometry`, applying the shape math *once*; the IFC,
glTF, model.json and 2D-section consumers then read the result.

Members, solids and solar panels; then walls, then openings, roofs, floor decks and the site
earth — each proven against the emitters it replaces by a shadow-parity test, except where the
plan blesses a diff (→ the vision-alignment plan, D3–D5). Both Python emitters read this:
``emit/gltf`` end to end, and ``emit/ifc`` for the roof shell, the site earth sheet and the
floor deck (it keeps its own swept solids for members and its opening/void idiom for walls,
which are proper IFC, and which the IR's member solid was ported *from*).

Four diffs from the legacy emitters are accepted: the glTF member box gains its true section;
IFC's roof layers gain the perpendicular offset and eave-drift compensation the viewer already
had; a floor gains a real deck (no emitter drew one); and the earth becomes geometry — the
glTF ``earth`` trade was empty, and IFC's pad stood 5cm *above* grade rather than under it.

The viewer's three.js builders are deliberately *not* on this path: that render path stays
(→ ``WHOLE_HOUSE_GLB_PRIMARY``), so the vocabularies it shares with the emitters are pinned by
parity tests instead.
"""

from __future__ import annotations

from typehaus.emit.finishes import (
    layer_material_key,
    layer_visibility_group,
    member_material_key,
    normalize,
)
from typehaus.emit.trade_rules import (
    assembly_trades,
    layer_trades,
    resolved_solid_trades,
    stated_trades,
)
from typehaus.resolve.assembly_material import solid_material_ref
from typehaus.resolve.cladding_trim.corner_closures import clear_of_closures, corner_closures
from typehaus.resolve.geometry_ir import (
    ElementGeometry,
    GBox,
    GeometryModel,
    GPart,
    GPrism,
    PartCatalogRef,
)
from typehaus.resolve.geometry_members import member_part_key, member_solid, member_uid
from typehaus.resolve.geometry_millwork import (
    base_run_prisms,
    base_run_trade,
    door_casing_prisms,
    window_stool_prism,
)
from typehaus.resolve.geometry_openings import opening_parts
from typehaus.resolve.geometry_roofs import roof_parts
from typehaus.resolve.geometry_walls import layer_solids
from typehaus.resolve.model import (
    FramedMember,
    ResolvedFloor,
    ResolvedModel,
    ResolvedRoof,
    ResolvedSolid,
    ResolvedWall,
)
from typehaus.resolve.model_wall_skin import skin_of, wall_skin_uid
from typehaus.resolve.placeable_bodies import bodied, body_prism
from typehaus.resolve.site_earth import earth_plane_void_rings, site_grade_elevation_m
from typehaus.resolve.site_surface import earth_sheet_mesh
from typehaus.resolve.solid_categories import is_pour_category
from typehaus.resolve.sweep import sweep_legs

# The site sheet is a presentation surface, not an excavation model: thick enough to read as
# ground from any angle, thin enough that no consumer mistakes it for fill.
EARTH_SHEET_THICKNESS_M = 0.05


def _member_parts(members: tuple[FramedMember, ...] | list[FramedMember]) -> tuple[GPart, ...]:
    parts: list[GPart] = []
    for member in members:
        if member.plan_outline is not None:
            # Polygonal stair treads (winders): a GBox can't express a trapezoid, so the
            # member's own footprint rides straight through as a prism instead of being
            # silently dropped.
            solid = GPrism(ring=member.plan_outline, z0_m=member.z0_m, z1_m=member.z1_m)
        else:
            solid = member_solid(member)
        if solid is None:  # too degenerate to draw at all
            continue
        parts.append(GPart(
            key=member_part_key(member),
            solids=(solid,),
            material_key=member_material_key(member),
            # Framing is a trade toggle, not a band of an assembly stack — except for
            # the derived trim, which belongs with the layer it finishes.
            layer_group=(layer_visibility_group(member.category)
                         if member.material else "structure"),
            member_uid=member_uid(member),
            catalog=PartCatalogRef(material_ref=member.material, role=member.category,
                                   name=member.child_key, profile=member.profile),
        ))
    return tuple(parts)


def _wall_geometry(wall: ResolvedWall, openings, plan, closures=None) -> ElementGeometry:
    """A wall's body: one part per depth-bearing layer, jamb-split around its openings.

    Every layer with a body of its own gets a part — which is ``body_layers()``, not
    ``depth_layers()``: the latter counts a ``Layer.slot``'s regions once for *depth*
    accounting, and building from it left a brick plinth standing with its own field and
    bands missing above it. Cavity fill shares the structure layer's polygon, so a second
    solid there would only z-fight it, and neither list carries it.

    ``closures`` maps a layer name to its corner C-Closures: the panel stops inside the C's
    web, as its drawn skin does (``board_batten``).
    """
    parts: list[GPart] = []
    for layer in wall.body_layers():
        if not layer.polygon or layer.coating:
            continue  # a coating has no solid; the glTF draws it as a skin
        polygon = clear_of_closures(wall, layer, (closures or {}).get(layer.name))
        solids = layer_solids(wall, polygon, openings,
                              band=layer.band(wall) if layer.is_banded else None,
                              layer_name=layer.name)
        if not solids:
            continue
        function = (layer.function.value if hasattr(layer.function, "value")
                    else str(layer.function))
        parts.append(GPart(
            key=f"layer:{layer.name}",
            solids=solids,
            material_key=normalize(function),
            layer_group=layer_visibility_group(function),
            catalog=PartCatalogRef(material_ref=layer.material_ref, role=function,
                                   name=layer.source_layer_name or layer.name,
                                   thickness_m=layer.thickness_m),
        ))
    return ElementGeometry(uid=wall.uid, kind="wall", trades=wall_trades(wall, plan),
                           parts=tuple(parts))


def wall_trades(wall: ResolvedWall, plan) -> tuple[str, ...]:
    """Every trade a wall's body layers belong to, in sequence order."""
    scope = "foundation wall" if wall.is_foundation else "wall"
    return layer_trades(wall.body_layers(), scope,
                        stated_trades(plan.library)) or ("framing",)


def _solid_geometry(solid: ResolvedSolid, plan) -> ElementGeometry:
    """Any solid — pour, beam, post, pipe run, trim: its plan outline extruded between its
    two elevations.

    ``voids`` ride the prism rather than being pre-subtracted, so the IFC emitter can express
    them as real openings while the glTF emitter tessellates them away — same input, each
    format's own idiom.

    A solid carrying a :class:`~typehaus.resolve.model.SolidSweep` is a *run* instead — a
    handrail, a drain, a raceway — and becomes one mitred ``GBox`` per leg. That is the whole
    reason the sweep exists: a prism cannot rake, and a raking rail needs continuous slope,
    not a stack of level bands. Every downstream reader of the IR (glTF, IFC, the section
    slice kernel) already speaks ``GBox``, so they get real swept geometry with no further
    change.
    """
    if solid.body_mesh is not None:
        return ElementGeometry(
            uid=solid.uid, kind=solid.category,
            trades=resolved_solid_trades(plan, solid),
            parts=(GPart(key="body", solids=(solid.body_mesh,),
                         material_key=normalize(solid.category), layer_group="structure",
                         # A cut pour is hatched by its material; other meshes stay unnamed.
                         catalog=(PartCatalogRef(material_ref=solid_material_ref(plan, solid),
                                                 role=solid.category, name=solid.tag)
                                  if is_pour_category(solid.category) else None)),))
    if solid.lifts:  # a falling or dished pour: one mesh on its surface
        from typehaus.resolve.slab_fall import solid_mesh

        return ElementGeometry(
            uid=solid.uid, kind=solid.category,
            trades=resolved_solid_trades(plan, solid),
            parts=(GPart(key="body", solids=(solid_mesh(solid),),
                         material_key=normalize(solid.category), layer_group="structure",
                         catalog=PartCatalogRef(material_ref=solid_material_ref(plan, solid),
                                                role=solid.category, name=solid.tag)),))
    if solid.sweep is not None:
        boxes = tuple(GBox(corners_bottom=start, corners_top=end)
                      for start, end in sweep_legs(solid.sweep))
        if boxes:
            return ElementGeometry(
                uid=solid.uid, kind=solid.category,
                trades=resolved_solid_trades(plan, solid),
                parts=(GPart(key="body", solids=boxes,
                             material_key=normalize(solid.category),
                             layer_group="structure",
                             catalog=PartCatalogRef(
                                 material_ref=solid_material_ref(plan, solid),
                                 role=solid.category, name=solid.tag)),),
            )
    prism = GPrism(ring=solid.outline, z0_m=solid.z0_m, z1_m=solid.z1_m,
                   voids=tuple(solid.voids))
    return ElementGeometry(
        uid=solid.uid, kind=solid.category,
        trades=resolved_solid_trades(plan, solid),
        parts=(GPart(key="body", solids=(prism,),
                     material_key=(layer_material_key(solid.material, "insulation")
                                   if solid.category in {"tub_batt", "tub_insulation_return"}
                                   else normalize(solid.category)),
                     layer_group=("insulation" if solid.category in
                                  {"tub_batt", "tub_insulation_return"} else "structure"),
                     catalog=PartCatalogRef(material_ref=solid_material_ref(plan, solid),
                                            role=solid.category, name=solid.tag)),),
    )


def _opening_geometry(wall: ResolvedWall, opening, door_types) -> ElementGeometry:
    """The door or window product standing in a wall's void — frame, mullion, leaf, glass."""
    door_type = door_types.get(opening.type_ref) if opening.is_door else None
    parts = opening_parts(
        wall, opening,
        operation=door_type.operation if door_type is not None else None,
        is_glazed=door_type is not None and door_type.glazed,
        is_trimless=door_type is not None and door_type.trimless,
        bookcase_door=door_type.bookcase_door if door_type is not None else None,
        leaf_set=door_type.leaf_set if door_type is not None else "pull",
        hardware=door_type.hardware if door_type else (),
        field_finish=door_type.field_finish if door_type else None,
    )
    return ElementGeometry(uid=opening.uid, kind="opening", trades=("openings",), parts=parts)


def _roof_geometry(roof: ResolvedRoof, model: ResolvedModel) -> ElementGeometry:
    assembly = model.plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    return ElementGeometry(uid=roof.uid, kind="roof",
                           trades=assembly_trades(model.plan, roof.assembly, "roof"),
                           parts=roof_parts(roof, assembly))


def _floor_deck_geometry(floor: ResolvedFloor) -> ElementGeometry | None:
    """The subfloor sheet over a floor's joists.

    One of the plan's four blessed diffs: glTF drew no deck at all (joists hanging in space)
    and IFC drew none either, so a floor exported as a field of beams with nothing on them.
    """
    if len(floor.deck_outline) < 3 or floor.deck_z1_m <= floor.deck_z0_m:
        return None
    solids = (_tilted_deck_solids(floor) if floor.deck_plane is not None else (GPrism(
        ring=tuple(tuple(p) for p in floor.deck_outline),
        z0_m=floor.deck_z0_m, z1_m=floor.deck_z1_m,
        voids=tuple(tuple(tuple(p) for p in ring) for ring in floor.deck_voids)),))
    return ElementGeometry(
        uid=floor.uid, kind="floor", trades=("framing",),
        parts=(GPart(key="deck", solids=solids,
                     material_key=layer_material_key(floor.deck_material_ref, "sheathing"),
                     layer_group="sheathing",
                     catalog=PartCatalogRef(material_ref=floor.deck_material_ref,
                                            role="sheathing", name="deck",
                                            thickness_m=floor.deck_z1_m - floor.deck_z0_m)),),
    )


def _tilted_deck_solids(floor: ResolvedFloor) -> tuple[GBox, ...]:
    """A deck on tilted bearings as its plane: one box for a convex sheet with no voids,
    else one per triangle of the cut sheet — a ``GPrism`` has a flat bottom and cannot tilt."""
    import shapely
    from shapely.geometry import Polygon

    sheet = Polygon(floor.deck_outline, holes=[list(v) for v in floor.deck_voids])
    if not floor.deck_voids and abs(sheet.convex_hull.area - sheet.area) <= 1e-9:
        rings = [list(floor.deck_outline)]
    elif hasattr(shapely, "constrained_delaunay_triangles"):
        rings = [list(t.exterior.coords)[:-1]
                 for t in shapely.constrained_delaunay_triangles(sheet).geoms]
    else:  # Pyodide's Shapely 2.0: unconstrained Delaunay, kept where it lies in the sheet
        from shapely.ops import triangulate
        rings = [list(t.exterior.coords)[:-1] for t in triangulate(sheet)
                 if sheet.contains(t.representative_point())]

    def box(ring) -> GBox:
        return GBox(corners_bottom=tuple((x, y, floor.deck_bottom_at(x, y)) for x, y in ring),
                    corners_top=tuple((x, y, floor.deck_top_at(x, y)) for x, y in ring))
    return tuple(box(ring) for ring in rings)


def _earth_geometry(model: ResolvedModel) -> ElementGeometry | None:
    """The site earth sheet: the parcel at grade, cut by everything excavated out of it.

    Blessed diff: glTF's ``earth`` trade was empty, so the exported model floated with no
    ground under it while the viewer drew a sheet. The pad hangs *below* grade — its top face
    is the grade plane — because that is where soil is. Where grade stations fall away from
    the buildings the sheet is an open mesh draped on them (``site_surface.py``).
    """
    parcel = [point.xy_m for point in model.plan.project.site.parcel]
    if len(parcel) < 3:
        return None
    grade_z = site_grade_elevation_m(model)
    voids = tuple(tuple(tuple(p) for p in ring) for ring in earth_plane_void_rings(model))
    sheet = earth_sheet_mesh(model) or GPrism(
        ring=tuple(tuple(p) for p in parcel),
        z0_m=grade_z - EARTH_SHEET_THICKNESS_M, z1_m=grade_z, voids=voids)
    return ElementGeometry(
        uid="site-earth", kind="earth", trades=("earth",),
        parts=(GPart(key="sheet", solids=(sheet,), material_key="earth", layer_group="other"),),
    )


def _solar_geometry(panel) -> ElementGeometry:
    """The precedent this IR generalized: a PV module already *was* eight corners."""
    return ElementGeometry(
        uid=panel.uid, kind="solar_panel", trades=("electrical",),
        parts=(GPart(key="module",
                     solids=(GBox(corners_bottom=panel.corners_bottom,
                                  corners_top=panel.corners_top),),
                     material_key="solar", layer_group="cladding"),),
    )


def _equipment_geometry(obj) -> ElementGeometry | None:
    """A placeable's body box (→ placeable_bodies). The glTF skips it: canvas_objects.py
    already draws the viewer's own massing, and one node per placeable is the contract."""
    prism = body_prism(obj)
    if prism is None:
        return None
    return ElementGeometry(
        uid=obj.uid, kind="equipment", trades=("mechanical",),
        parts=(GPart(key="body", solids=(prism,), material_key=normalize("equipment"),
                     layer_group="other",
                     catalog=PartCatalogRef(role="equipment", name=obj.tag)),),
    )


def build_geometry(model: ResolvedModel) -> GeometryModel:
    """Derive the whole building's geometry once."""
    elements: list[ElementGeometry] = []

    # Framing rides its owner, so a wall's studs stay addressable as that wall's parts —
    # which is what lets the exporter merge them into one node per owner and still resolve a
    # pick back to the individual stick.
    for owner in (model.walls, model.floors, model.roofs, model.soffits,
                  getattr(model, "stairs", ()),
                          # A brace (and a wedge — same record) hosts itself, so its sticks
                          # reach the IR the same way a wall's studs do. Without this the
                          # section pipeline cannot cut them and a detail whose whole subject
                          # is a tapered shim draws nothing where the shim is.
                  getattr(model, "braces", ())):
        for host in owner:
            parts = _member_parts(getattr(host, "members", ()))
            if parts:
                elements.append(ElementGeometry(
                    uid=f"{host.uid}::framing", kind="framing", trades=("framing",),
                    parts=parts,
                ))

    for stair in model.stairs:
        if stair.finish_parts:
            elements.append(ElementGeometry(
                uid=f"{stair.uid}::finish", kind="stair", trades=("stairs",),
                parts=tuple(GPart(
                    key=part.key,
                    solids=(GPrism(tuple(part.outline), part.z0_m, part.z1_m),),
                    material_key="finish", layer_group="finish",
                    catalog=PartCatalogRef(material_ref=part.material_ref,
                                           role=part.role, name=part.key),
                ) for part in stair.finish_parts),
            ))

    openings_by_wall: dict[str, list] = {}
    for opening in model.openings:
        openings_by_wall.setdefault(opening.host_wall, []).append(opening)
    walls_by_tag = {wall.tag: wall for wall in model.walls}
    closures: dict[str, dict[str, list]] = {}
    for closure in corner_closures(model):
        closures.setdefault(closure.wall_uid, {}).setdefault(closure.layer_name, []).append(closure)
    for wall in model.walls:
        elements.append(_wall_geometry(wall, openings_by_wall.get(wall.tag, ()), model.plan,
                                       closures.get(wall.uid)))
        if skins := skin_of(model, wall):
            elements.append(ElementGeometry(
                uid=wall_skin_uid(wall), kind="wall_skin",
                trades=layer_trades(skins, stated=stated_trades(model.plan.library)),
                parts=_member_parts([skin.member for skin in skins])))

    door_types = {dt.tag: dt for dt in model.plan.library.door_types}
    for opening in model.openings:
        host = walls_by_tag.get(opening.host_wall)
        if host is not None:
            elements.append(_opening_geometry(host, opening, door_types))

    openings_by_tag = {opening.tag: opening for opening in model.openings}
    for stool in model.window_stools:
        opening = openings_by_tag.get(stool.window_ref)
        host = walls_by_tag.get(stool.wall_tag)
        if opening is None or host is None:
            continue
        prism = window_stool_prism(host, opening, stool)
        if prism is None:
            continue
        elements.append(ElementGeometry(
            uid=stool.uid, kind="window_stool", trades=("millwork",),
            parts=(GPart(
                key="body", solids=(prism,), material_key="lumber",
                catalog=PartCatalogRef(material_ref=stool.material_ref,
                                       role="window_stool", name=stool.tag,
                                       profile=stool.profile)),),
        ))

    for run in model.base_runs:
        prisms = base_run_prisms(run)
        if prisms:
            elements.append(_trim_geometry(run.uid, "baseboard", run.tag, run.material_ref,
                                           run.profile, prisms, (base_run_trade(run),)))
    for casing in model.door_casings:
        prisms = door_casing_prisms(casing)
        if prisms:
            elements.append(_trim_geometry(casing.uid, "door_casing", casing.tag,
                                           casing.material_ref, casing.profile, prisms,
                                           ("millwork",)))

    for roof in model.roofs:
        elements.append(_roof_geometry(roof, model))

    for floor in model.floors:
        deck = _floor_deck_geometry(floor)
        if deck is not None:
            elements.append(deck)

    soffits = {soffit.uid: soffit for soffit in model.soffits}
    for solid in model.solids:
        soffit = soffits.get(solid.uid)
        if soffit is None:
            elements.append(_solid_geometry(solid, model.plan))
        else:
            elements.append(ElementGeometry(
                uid=solid.uid, kind="soffit", trades=("drywall",),
                parts=tuple(GPart(key=panel.key, solids=(panel.prism,),
                                  material_key="soffit", layer_group="finish")
                            for panel in soffit.finish_panels)))
    for panel in getattr(model, "solar_panels", ()):
        elements.append(_solar_geometry(panel))

    for obj in bodied(model):
        body = _equipment_geometry(obj)
        if body is not None:
            elements.append(body)

    earth = _earth_geometry(model)
    if earth is not None:
        elements.append(earth)

    return GeometryModel(elements=tuple(elements))


def _trim_geometry(uid: str, kind: str, tag: str, material_ref: str, profile: str,
                   prisms: list, trades: tuple[str, ...]) -> ElementGeometry:
    """A base run or a door casing, drawn in its own material on its own trade."""
    return ElementGeometry(
        uid=uid, kind=kind, trades=trades,
        parts=(GPart(key="body", solids=tuple(prisms), material_key="lumber",
                     catalog=PartCatalogRef(material_ref=material_ref, role=kind, name=tag,
                                            profile=profile)),),
    )
