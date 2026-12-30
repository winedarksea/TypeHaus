"""Door/window products fitted inside their existing modeled opening voids.

Cased interior swing/pocket doors consume the resolved ``cased_product`` specification
and delegate shapes to ``geometry_cased_doors``. Concealed and bookcase products keep
separate builders; windows and other operations retain the schematic frame recipe here.
Applied interior casing belongs to millwork, independently of these jamb/leaf finishes.
The live viewer extrudes these parts as served (``server/model_json_opening_parts``).
"""

from __future__ import annotations

import math
from dataclasses import replace

from typehaus.model.enums import DoorOperation
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_access_doors import access_door_parts
from typehaus.resolve.geometry_bookcase_door import bookcase_door_parts
from typehaus.resolve.geometry_bypass_doors import bypass_door_parts, sliding_door_dimensions
from typehaus.resolve.geometry_cased_doors import cased_door_parts
from typehaus.resolve.geometry_door_products import (
    _GLAZED_LEAF_FRAME_WIDTH_M,
    concealed_frame_parts,
    concealed_leaf,
    finish_faces,
    handing,
    hardware_part,
    lever_solids,
)
from typehaus.resolve.geometry_ir import GPart, GPrism, PartCatalogRef
from typehaus.resolve.geometry_lite_row import lite_row_leaf_parts
from typehaus.resolve.geometry_walls import is_raked, wall_top_at
from typehaus.resolve.model import ResolvedWall

# --- door/window product dimensions -------------------------------------------------------
_OPENING_FRAME_FACE_WIDTH_M = 0.075          # visible face width of a jamb / head / sill piece
_OPENING_FRAME_SPAN_DIVISOR = 4.0            # ...but never more than a quarter of the opening
_OPENING_FRAME_DEPTH_M = 0.08                # frame thickness across the wall (wall-normal)
_DOOR_LEAF_THICKNESS_M = 0.045               # door panel / swing leaf slab thickness
_WINDOW_GLAZING_THICKNESS_M = 0.015          # glass pane thickness
_OPENING_MIN_PANEL_DIMENSION_M = 0.01        # a degenerate opening still ships a visible sliver
_DOUBLE_SWING_MULLION_CLEAR_WIDTH_DIVISOR = 6.0  # center mullion <= 1/6 of the clear width
_DOUBLE_SWING_LEAF_COUNT = 2
_SLIDING_PANEL_COUNT = 2
_SLIDING_TRACK_HEIGHT_M = 0.02

_FRAME_KEY = "opening_frame"
_GLASS_KEY = "glass"
# A sectional overhead door's panel. The leaf of every other door takes _DOOR_LEAF_KEY
# (interior white paint) or the clad wall's charcoal frame tone; a garage door is neither.
# It is a painted steel product with its own factory colour. At 16' wide it is one of the
# largest surfaces on the elevation; the trim coil's near-black made it read matte black.
# The colour is authored in emit/gltf/palette.py and reaches the viewer through the
# generated vocabulary manifest, so a recolour stays a palette-only edit.
_OVERHEAD_KEY = "overhead_door"
# An interior door's solid leaf: white paint. Exterior (clad-wall) leaves keep the charcoal
# frame tone, and a glazed leaf stays glass.
_DOOR_LEAF_KEY = "door_leaf"

# --- exterior window casing ---------------------------------------------------------------
# A picture-frame of flat boards around the RO on the exterior cladding plane, for windows
# hosted in clad walls only. The colour is a design choice (charcoal today) authored in
# emit/gltf/palette.py and mirrored in ui/src/three — not derived from any material. The
# frame/mullion/stile boxes of any opening in a clad wall take the same charcoal, so the
# whole exterior unit reads as one dark product against the siding.
_WINDOW_TRIM_KEY = "window_trim"
# Its size is the house's ``WindowCasing``, on ``ResolvedOpening.casing_width_m``.


def _exterior_face(wall: ResolvedWall) -> tuple[float, float] | None:
    """The exterior cladding plane as ``(signed normal offset, outward sign)``, or None.

    Trim belongs on walls whose outermost depth layer is cladding — every clad exterior
    wall and nothing else: a concrete basement wall or an interior partition has no
    cladding plane to sit a casing on. Offsets are along the wall's right-hand normal
    measured from the axis line, the same frame ``opening_parts`` lays its boxes out in.
    """
    # A paint coat over the cladding takes no depth and is not the plane a casing sits on.
    layers = [layer for layer in wall.depth_layers() if not layer.coating]
    if len(layers) < 2 or layers[-1].function.strip().lower() != "cladding":
        return None
    (x0, y0), _tangent, (nx, ny), axis_length = wall_frame(wall)
    if axis_length <= 1e-9:
        return None

    def proj(ring) -> list[float]:
        return [(px - x0) * nx + (py - y0) * ny for px, py in ring]

    outer, inner = proj(layers[-1].polygon), proj(layers[0].polygon)
    if not outer or not inner:
        return None
    outward = sum(outer) / len(outer) - sum(inner) / len(inner)
    if abs(outward) < 1e-9:
        return None
    sign = 1.0 if outward > 0 else -1.0
    plane = max(outer) if sign > 0 else min(outer)
    return plane, sign


def _opening_parts(wall: ResolvedWall, opening, operation: DoorOperation | None,
                  is_glazed: bool = False, is_trimless: bool = False,
                  bookcase_door=None, leaf_set: str = "pull") -> tuple[GPart, ...]:
    """Every solid the product inside ``opening`` contributes, grouped into named parts.

    A rough opening is a bare void with no product and yields nothing. A ``trimless`` swing
    door is a concealed frame (→ ``geometry_door_products``): no casing, the leaf set at the
    face ``leaf_set`` names. Every swing leaf carries a lever set, appended last.
    """
    if opening.kind == "rough_opening":
        return ()
    _origin, (ux, uy), (nx, ny), axis_length = wall_frame(wall)
    if axis_length <= 1e-9:
        return ()
    posx, posy = opening_center(wall, opening)
    # ``base_ref_z_m``, not ``z0_m``: a sill is measured up from the room floor, and a
    # wall extended down over the rim keeps its floor where the framing is.
    z0, sill = wall.base_ref_z_m, opening.sill_m
    width = opening.width_m
    # A gable/ToRoof wall's top slopes, so the product is clipped by the rake over *both*
    # jambs (the lower one wins), not by the flat bounding z1 — otherwise a door under a rake
    # pokes its head through the roof plane. Unraked walls reduce to the plain wall height.
    top_at = (lambda x, y: wall_top_at(wall, x, y)) if is_raked(wall) else None
    jamb_tops = [wall.z1_m if top_at is None else top_at(posx + ux * along, posy + uy * along)
                 for along in (-width / 2.0, width / 2.0)]
    available_height = max(0.0, min(opening.height_m,
                                    *(top - z0 - sill for top in jamb_tops)))
    if available_height <= 1e-9:
        return ()
    # The casing frames the RO; a flashed window's unit sits inside it, on its pan.
    ro_width, ro_sill, ro_height = width, sill, available_height
    seat = getattr(opening, "window_seat", None)
    if seat is not None:
        width -= 2.0 * seat.jamb_inset_m
        sill += seat.sill_rise_m
        available_height -= seat.sill_rise_m + seat.head_drop_m
        if width <= 1e-9 or available_height <= 1e-9:
            return ()
    face_width = getattr(opening, "frame_face_width_m", None) or _OPENING_FRAME_FACE_WIDTH_M
    frame_width = min(face_width,
                      width / _OPENING_FRAME_SPAN_DIVISOR,
                      available_height / _OPENING_FRAME_SPAN_DIVISOR)
    # A sized door's jamb fills the RO out to its leaf (resolve/door_sizing), so the leaves
    # below are the leaf, not the void less a schematic frame. An overhead door is its RO.
    sizing = getattr(opening, "sizing", None) if opening.kind == "door" else None
    if (sizing is not None and seat is None
            and operation not in (DoorOperation.OVERHEAD, DoorOperation.POCKET)
            and sizing.leaf_w_m < width):
        frame_width = (width - sizing.leaf_w_m) / 2.0
    head_width = sill_width = frame_width
    if opening.kind == "window":
        head_width = min(getattr(opening, "frame_head_face_width_m", None) or frame_width,
                         available_height / _OPENING_FRAME_SPAN_DIVISOR)
        sill_width = min(getattr(opening, "frame_sill_face_width_m", None) or frame_width,
                         available_height / _OPENING_FRAME_SPAN_DIVISOR)
    # The sash's vertical span follows the separate head and sill, including its centre.
    sash_width = 0.0
    if opening.kind == "window" and getattr(opening, "sash_face_width_m", 0.0) > 0.0:
        sash_width = min(opening.sash_face_width_m,
                         (width - 2.0 * frame_width) / _OPENING_FRAME_SPAN_DIVISOR,
                         (available_height - head_width - sill_width)
                         / _OPENING_FRAME_SPAN_DIVISOR)
    depth = _OPENING_FRAME_DEPTH_M
    # An opening in a clad wall is an exterior product: its frame, mullion and stile boxes
    # take the charcoal exterior tone rather than interior wood, doors and windows alike.
    # The frame also extends from its interior face out to the casing's proud face — an
    # axis-centred frame stops ~3 1/2" behind the cladding and leaves the wall layers' cut
    # edges (white foam) showing in the reveal between casing and frame. Extending it makes
    # the whole reveal charcoal, the way sided walls trim out around a window in practice.
    exterior = _exterior_face(wall)
    mounted = seat is not None and seat.outer_m is not None
    frame_key = _WINDOW_TRIM_KEY if exterior is not None or mounted else _FRAME_KEY
    solid_leaf_key = _WINDOW_TRIM_KEY if exterior is not None else _DOOR_LEAF_KEY
    frame_depth, frame_offset = depth, 0.0
    if exterior is not None or mounted:
        # A unit mounted behind a separate veneer has no cladding plane, only its seat.
        sign = exterior[1] if exterior is not None else math.copysign(
            1.0, seat.outer_m - seat.inner_m)
        outer_edge = (seat.outer_m if mounted
                      else exterior[0] + sign * opening.casing_proud_m)
        inner_edge = -sign * (depth / 2.0)
        if seat is not None and seat.frame_depth_m:
            # The product's own depth off its outer face (the stool and returns meet it).
            inner_edge = outer_edge - sign * seat.frame_depth_m
        if seat is not None:
            # Outboard of the back dam: the unit never stands in the pan's upturn.
            inner_edge = sign * max(sign * inner_edge, sign * seat.inner_m)
        frame_depth = abs(outer_edge - inner_edge)
        frame_offset = (outer_edge + inner_edge) / 2.0

    placement = opening.doorway.exterior_placement if opening.doorway else None
    product_offset = placement.leaf_normal_m if placement else 0.0
    if placement:
        frame_depth = abs(placement.frame_outer_m - placement.frame_inner_m)
        frame_offset = (placement.frame_outer_m + placement.frame_inner_m) / 2 - product_offset

    def box(box_w: float, box_h: float, box_t: float, along: float,
            elevation: float, normal_offset: float = 0.0) -> GPrism:
        normal_offset += product_offset
        cx = posx + ux * along + nx * normal_offset
        cy = posy + uy * along + ny * normal_offset
        hw, ht = box_w / 2.0, box_t / 2.0
        ring = (
            (cx + ux * hw + nx * ht, cy + uy * hw + ny * ht),
            (cx + ux * hw - nx * ht, cy + uy * hw - ny * ht),
            (cx - ux * hw - nx * ht, cy - uy * hw - ny * ht),
            (cx - ux * hw + nx * ht, cy - uy * hw + ny * ht),
        )
        return GPrism(ring=ring, z0_m=elevation - box_h / 2.0, z1_m=elevation + box_h / 2.0)

    leaf_t = getattr(opening, "leaf_thickness_m", None) or _DOOR_LEAF_THICKNESS_M
    parts: list[GPart] = []
    mid_elev = z0 + sill + available_height / 2.0
    hinge_sign, swing_sign = handing(opening)
    faces = finish_faces(wall)
    frame = getattr(opening, "access_frame", None)
    if frame is not None and faces is not None:
        return access_door_parts(box, frame, faces, swing_sign, hinge_sign, mid_elev)
    if getattr(opening, "cased_product", None) is not None:
        return cased_door_parts(box, opening.cased_product, hinge_sign, swing_sign)
    if (is_trimless and opening.kind == "door" and faces is not None
            and operation in (None, DoorOperation.SWING)):
        leaf = sizing.leaf_w_m if sizing is not None else None
        parts.extend(concealed_frame_parts(box, faces, swing_sign, width, z0 + sill,
                                           available_height, leaf_set, is_glazed, leaf,
                                           leaf_t))
        leaf_w, _h, _z, flush, back = concealed_leaf(faces, swing_sign, width, z0 + sill,
                                                     available_height, leaf_set, leaf, leaf_t)
        hardware = hardware_part(lever_solids(box, -hinge_sign * leaf_w / 2.0, hinge_sign,
                                              (flush, back), z0 + sill,
                                              available_height))
        return tuple(parts) + ((hardware,) if hardware is not None else ())
    if opening.kind == "door" and bookcase_door is not None:
        side = 0 if bookcase_door.mounting_face == "negative_normal" else 1
        mount = 0.0 if faces is None else faces[side]
        # The unit stands on its shelf-face room's finished floor (Murphy's RO is off it).
        floor = z0 + sill
        floors = getattr(opening.doorway, "adjacent_floors", None)
        if floors and floors[side] is not None and floors[side].surface_m is not None:
            floor = max(floor, floors[side].surface_m)
        return bookcase_door_parts(box, bookcase_door, width,
                                   available_height - (floor - z0 - sill), floor, mount)
    bypass = getattr(opening, "bypass_door", None) if opening.kind == "door" else None
    if bypass is not None and operation is DoorOperation.SLIDE:
        return bypass_door_parts(box, (posx, posy, ux, uy, nx, ny), bypass,
                                 sliding_door_dimensions(opening, wall), swing_sign,
                                 min(bypass.head_z_m, z0 + sill + available_height),
                                 frame_key, solid_leaf_key)
    if not is_trimless:
        parts.append(GPart(key="frame", material_key=frame_key, solids=(
            box(frame_width, available_height, frame_depth,
                -width / 2.0 + frame_width / 2.0, mid_elev, frame_offset),
            box(frame_width, available_height, frame_depth,
                width / 2.0 - frame_width / 2.0, mid_elev, frame_offset),
            box(width, head_width, frame_depth, 0.0,
                z0 + sill + available_height - head_width / 2.0, frame_offset),
            # The sill piece stays last: ``window_stool_prism`` seats the stool on it.
            *((box(width, sill_width, frame_depth, 0.0,
                   z0 + sill + sill_width / 2.0, frame_offset),)
              if opening.kind == "window" else ()),
        )))
    if sash_width > 0.0:
        sash_w, sash_h = width - 2.0 * frame_width, available_height - head_width - sill_width
        sash_mid_elev = z0 + sill + sill_width + sash_h / 2.0
        parts.append(GPart(key="sash", material_key=frame_key, solids=(
            box(sash_width, sash_h, frame_depth, -sash_w / 2.0 + sash_width / 2.0,
                sash_mid_elev, frame_offset),
            box(sash_width, sash_h, frame_depth, sash_w / 2.0 - sash_width / 2.0,
                sash_mid_elev, frame_offset),
            box(sash_w, sash_width, frame_depth, 0.0,
                z0 + sill + sill_width + sash_h - sash_width / 2.0, frame_offset),
            box(sash_w, sash_width, frame_depth, 0.0,
                z0 + sill + sill_width + sash_width / 2.0, frame_offset),
        )))
    inset = frame_width + sash_width  # frame face to glass edge
    panel_height = max(_OPENING_MIN_PANEL_DIMENSION_M,
                       available_height - head_width - sill_width - 2.0 * sash_width)
    lever_list: list[GPrism] = []
    panel_elev = z0 + sill + sill_width + sash_width + panel_height / 2.0
    clear_width = width - 2.0 * inset  # between the two jamb (or sash) faces
    if opening.kind == "door" and operation is DoorOperation.DOUBLE_SWING:
        # Two leaves meeting at a centre mullion, matching the 2D French-door symbol.
        mullion_width = min(frame_width,
                            clear_width / _DOUBLE_SWING_MULLION_CLEAR_WIDTH_DIVISOR)
        leaf_width = max(_OPENING_MIN_PANEL_DIMENSION_M,
                         (clear_width - mullion_width) / _DOUBLE_SWING_LEAF_COUNT)
        leaf_offset = mullion_width / 2.0 + leaf_width / 2.0
        leaf_thickness = _WINDOW_GLAZING_THICKNESS_M if is_glazed else leaf_t
        parts.append(GPart(key="mullion", material_key=frame_key,
                           solids=(box(mullion_width, available_height, depth, 0.0, mid_elev),)))
        parts.append(GPart(
            key="leaf", material_key=_GLASS_KEY if is_glazed else solid_leaf_key,
            solids=(box(leaf_width, panel_height, leaf_thickness, -leaf_offset, panel_elev),
                    box(leaf_width, panel_height, leaf_thickness, leaf_offset, panel_elev)),
        ))
        lever_list = (lever_solids(box, -mullion_width / 2.0, -1.0,
                                   (-leaf_thickness / 2.0, leaf_thickness / 2.0), z0 + sill,
                                   panel_height)
                      + lever_solids(box, mullion_width / 2.0, 1.0,
                                     (-leaf_thickness / 2.0, leaf_thickness / 2.0), z0 + sill,
                                     panel_height))
    elif opening.kind == "door" and operation is DoorOperation.SLIDE:
        # A glazed slider (a bypass set returned above) stays coplanar: two panels meet at
        # a narrow stile and a low track, which distinguishes it from a French pair without
        # pretending the inactive panel is currently parked over the wall.
        stile_width = min(frame_width / 2.0, clear_width / 12.0)
        panel_width = max(_OPENING_MIN_PANEL_DIMENSION_M,
                          (clear_width - stile_width) / _SLIDING_PANEL_COUNT)
        panel_offset = stile_width / 2.0 + panel_width / 2.0
        parts.append(GPart(key="sliding_stile", material_key=frame_key,
                           solids=(box(stile_width, panel_height, depth, 0.0, panel_elev),)))

        panel_thickness = (_WINDOW_GLAZING_THICKNESS_M if is_glazed
                           else leaf_t)
        parts.append(GPart(
            key="sliding_panel", material_key=_GLASS_KEY if is_glazed else solid_leaf_key,
            solids=(
                box(panel_width, panel_height, panel_thickness, -panel_offset, panel_elev),
                box(panel_width, panel_height, panel_thickness, panel_offset, panel_elev),
            ),
        ))
    elif opening.kind == "door" and operation is DoorOperation.BIFOLD:
        # Closed and coplanar: four leaves (two pairs) or two (one). The
        # narrow reveals preserve each fold joint without posing the leaves open in 3D.
        panels = opening.bifold_panels
        fold_gap = min(frame_width / 8.0, clear_width / 40.0)
        leaf_width = max(
            _OPENING_MIN_PANEL_DIMENSION_M,
            (clear_width - fold_gap * (panels - 1)) / panels,
        )
        first_leaf_center = -clear_width / 2.0 + leaf_width / 2.0
        parts.append(GPart(key="bifold_leaf", material_key=solid_leaf_key, solids=tuple(
            box(leaf_width, panel_height, leaf_t,
                first_leaf_center + index * (leaf_width + fold_gap), panel_elev)
            for index in range(panels)
        )))
    elif opening.kind == "door" and operation is DoorOperation.POCKET:
        # Closed and coplanar, on the same principle as the slider above: the leaf is drawn
        # filling its opening rather than parked inside the wall. That is not a shortcut —
        # the wall over a pocket is drywalled on both faces and genuinely reads solid, so
        # voiding it here would draw a hole that does not exist. The cavity is real and it
        # is modelled, but it belongs to the framed LOD (the ``pocketsplit-*`` members and
        # the jamb pack relocated to the closed end), not to the product view.
        #
        # What separates it from a plain swing leaf is the track it hangs from. A pocket
        # has no floor track — nothing runs along the sill — so unlike the slider the rail
        # sits at the head.
        track_height = min(_SLIDING_TRACK_HEIGHT_M, panel_height)
        leaf_height = max(_OPENING_MIN_PANEL_DIMENSION_M, panel_height - track_height)
        parts.append(GPart(key="pocket_track", material_key=frame_key, solids=(
            box(clear_width, track_height, depth, 0.0,
                z0 + sill + frame_width + panel_height - track_height / 2.0),)))
        parts.append(GPart(key="leaf", material_key=solid_leaf_key, solids=(
            box(max(_OPENING_MIN_PANEL_DIMENSION_M, clear_width), leaf_height,
                leaf_t, 0.0,
                z0 + sill + frame_width + leaf_height / 2.0),)))
    elif opening.kind == "door" and not is_glazed:
        # A sectional overhead door is a factory-finished panel, not a wood leaf and not the
        # exterior trim coil its frame is drawn in — see _OVERHEAD_KEY.
        leaf_key = (_OVERHEAD_KEY if operation is DoorOperation.OVERHEAD else solid_leaf_key)
        leaf_width = max(_OPENING_MIN_PANEL_DIMENSION_M, clear_width)
        row = getattr(opening, "lite_row", None)
        if row is None:
            parts.append(GPart(key="leaf", material_key=leaf_key, solids=(
                box(leaf_width, panel_height, leaf_t, 0.0, panel_elev),)))
        else:
            parts.extend(lite_row_leaf_parts(
                box, row, width, z0 + sill, leaf_width, panel_elev - panel_height / 2.0,
                panel_elev + panel_height / 2.0, leaf_t, leaf_key))
        if operation in (None, DoorOperation.SWING):
            lever_list = lever_solids(box, -hinge_sign * clear_width / 2.0, hinge_sign,
                                      (-leaf_t / 2.0, leaf_t / 2.0), z0 + sill,
                                      panel_height)
    else:
        # A seated unit's glass rides in its frame, wherever the frame landed in depth.
        glass_offset = frame_offset if seat is not None else 0.0
        lites = getattr(opening, "lites", 1) if opening.kind == "window" else 1
        if lites > 1:
            # A mulled unit: equal lites between fixed mullions on the frame's depth.
            mullion_w = min(getattr(opening, "mullion_face_width_m", None)
                            or 2.0 * frame_width, clear_width / (2.0 * lites))
            lite_w = (clear_width - (lites - 1) * mullion_w) / lites
            centres = [-clear_width / 2.0 + lite_w / 2.0 + i * (lite_w + mullion_w)
                       for i in range(lites)]
            parts.append(GPart(key="mullion", material_key=frame_key, solids=tuple(
                box(mullion_w, panel_height, frame_depth, c + (lite_w + mullion_w) / 2.0,
                    panel_elev, frame_offset) for c in centres[:-1])))
        else:
            lite_w, centres = max(_OPENING_MIN_PANEL_DIMENSION_M, clear_width), [0.0]
        parts.append(GPart(key="glass", material_key=_GLASS_KEY, solids=tuple(
            box(lite_w, panel_height, _WINDOW_GLAZING_THICKNESS_M, c, panel_elev,
                glass_offset) for c in centres)))
        if opening.kind == "door" and operation in (None, DoorOperation.SWING):
            lever_list = lever_solids(box, -hinge_sign * clear_width / 2.0, hinge_sign,
                                      (-_WINDOW_GLAZING_THICKNESS_M / 2.0,
                                       _WINDOW_GLAZING_THICKNESS_M / 2.0), z0 + sill,
                                      panel_height)
    if (opening.kind == "window" and exterior is not None
            and opening.casing_width_m > 0.0
            and not getattr(opening, "kit_trimmed", False)
            and (seat is None or seat.mount in (None, "casing"))):
        # Picture-frame casing on the cladding plane: two jambs beside the RO, a head
        # band over it, an apron under the sill, each a flat board sitting proud of the
        # exterior face. Appended last so every pre-existing part keeps its box order.
        plane, sign = exterior
        trim_w, proud = opening.casing_width_m, opening.casing_proud_m
        trim_offset = plane + sign * proud / 2.0
        head_z = z0 + ro_sill + ro_height
        bands = (
            (trim_w, ro_height, -ro_width / 2.0 - trim_w / 2.0, z0 + ro_sill),
            (trim_w, ro_height, ro_width / 2.0 + trim_w / 2.0, z0 + ro_sill),
            (ro_width + 2.0 * trim_w, trim_w, 0.0, head_z),
            (ro_width + 2.0 * trim_w, trim_w, 0.0, z0 + ro_sill - trim_w),
        )
        trim_solids = []
        for band_w, band_h, along, base_z in bands:
            z_top = base_z + band_h
            if top_at is not None:
                # The head band (and a jamb's outer edge) reaches past the RO the rake
                # clip already honoured, so each board is clipped against the raked top
                # over its *own* span — same rule, wider footprint.
                z_top = min([z_top] + [
                    top_at(posx + ux * (along + end * band_w / 2.0),
                           posy + uy * (along + end * band_w / 2.0))
                    for end in (-1.0, 1.0)])
            if z_top - base_z <= 1e-9:
                continue
            trim_solids.append(box(band_w, z_top - base_z, proud,
                                   along, base_z + (z_top - base_z) / 2.0, trim_offset))
        if trim_solids:
            parts.append(GPart(key="exterior_trim", material_key=_WINDOW_TRIM_KEY,
                               solids=tuple(trim_solids)))
    hardware = hardware_part(lever_list)
    if hardware is not None:
        parts.append(hardware)
    return tuple(parts)


def opening_parts(wall: ResolvedWall, opening, operation: DoorOperation | None,
                  is_glazed: bool = False, is_trimless: bool = False,
                  bookcase_door=None, leaf_set: str = "pull", hardware=(),
                  field_finish=None) -> tuple[GPart, ...]:
    """Product shapes with independent frame/leaf surface refs; casing stays separate."""
    parts = _opening_parts(wall, opening, operation, is_glazed=is_glazed,
                           is_trimless=is_trimless, bookcase_door=bookcase_door,
                           leaf_set=leaf_set)
    if opening.kind != "door":
        return parts
    from typehaus.resolve.exterior_door import installation_parts
    from typehaus.resolve.geometry_doorway import doorway_parts

    parts = parts + doorway_parts(wall, opening) + installation_parts(wall, opening)
    assembly = opening.doorway
    # A bypass set hangs its leaves at its own floor clearance.
    if (assembly and assembly.leaf_bottom_z_m is not None
            and getattr(opening, "bypass_door", None) is None):
        original_leaf_bottom = min((s.z0_m for p in parts if p.key == "leaf"
                                    for s in p.solids if isinstance(s, GPrism)),
                                   default=assembly.leaf_bottom_z_m)
        adjusted = []
        for part in parts:
            if part.key in {"leaf", "sliding_panel", "bifold_leaf", "glass"}:
                bottom = min(s.z0_m for s in part.solids if isinstance(s, GPrism))
                delta = assembly.leaf_bottom_z_m - bottom
                solids = []
                for solid in part.solids:
                    if isinstance(solid, GPrism) and abs(solid.z0_m - bottom) < 1e-9:
                        top = solid.z1_m
                        if len(part.solids) > 2 and (
                                solid.z1_m - bottom <= _GLAZED_LEAF_FRAME_WIDTH_M + 1e-9):
                            top += delta  # move a bottom rail, retaining its section
                        if top > assembly.leaf_bottom_z_m:
                            solid = replace(solid, z0_m=assembly.leaf_bottom_z_m, z1_m=top)
                    solids.append(solid)
                part = replace(part, solids=tuple(solids))
            if part.key == "glazing":
                delta = assembly.leaf_bottom_z_m - original_leaf_bottom
                part = replace(part, solids=tuple(replace(s, z0_m=s.z0_m + delta)
                               for s in part.solids))
            if part.key in {"frame", "mullion", "jamb_liner", "stop", "shadow_gap"}:
                bottom = (assembly.leaf_bottom_z_m if is_trimless
                          and part.key in {"stop", "shadow_gap"} else assembly.jamb_bottom_z_m)
                if (part.key == "mullion" and assembly.exterior_placement
                        and assembly.exterior_placement.sill_design_status == "SCHEMATIC"):
                    bottom = assembly.leaf_bottom_z_m
                solids = tuple(replace(s, z0_m=bottom) if isinstance(s, GPrism)
                               and s.z0_m < bottom < s.z1_m else s for s in part.solids)
                part = replace(part, solids=solids)
            adjusted.append(part)
        parts = tuple(adjusted)
    frame_keys = {"frame", "sash", "jamb_liner", "stop", "mullion", "sliding_stile"}
    leaf_keys = {"leaf", "sliding_panel", "bifold_leaf"}
    result = []
    for part in parts:
        field = ("effective_frame_material_ref" if part.key in frame_keys else
                 "effective_leaf_material_ref" if part.key in leaf_keys else None)
        ref = getattr(opening, field, None) if field else None
        result.append(replace(part, catalog=PartCatalogRef(material_ref=ref, role=part.key))
                      if ref else part)
    from typehaus.resolve.geometry_door_hardware import authored_door_parts

    return authored_door_parts(wall, opening, tuple(result), hardware, field_finish, operation)
