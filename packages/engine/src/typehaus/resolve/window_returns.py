"""Gypsum reveals fitted to the resolved window product: jambs, head and, with no stool, sill.

A stool is the sill's finish where one is authored or derived; every other window's board
wraps all four sides (decision #176).

A stool that authors a picture frame (``WindowStool.return_material_ref``) gets that one
board instead, whatever the wall's finish: no beads, and its pieces go to the slab yard.

On a buck-lined (outie) opening the board runs on the buck's face all the way to the frame.
The buck stands ``lining`` inside the framed jamb, so the stud-zone jamb and head are furred
out by a 3/8" plywood rip to that plane, and the field board laps the step.

Under a stool, a flat 2x packer on the full-depth buck sill carries it across the stud zone,
and every room-side layer closes the strip from the RO sill up to the stool's underside.
"""

from __future__ import annotations

from dataclasses import replace

from typehaus.findings import Finding, Result, Severity
from typehaus.resolve.coatings import COATING_SKIN_M
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_millwork import window_stool_prism
from typehaus.resolve.geometry_openings import opening_parts
from typehaus.resolve.model import (
    FramedMember,
    ResolvedLayer,
    ResolvedModel,
    ResolvedOpening,
    ResolvedSolid,
    ResolvedWall,
    ResolvedWindowStool,
)
from typehaus.resolve.model_window_returns import (
    ResolvedWindowReturn,
    ReturnPiece,
    WindowReturnLayer,
)

_GEOMETRY_TOLERANCE_M = 1e-9
_FUR_PREFIX = "buck-fur-"
_FUR_MATERIAL = "struct-1-plywood"  # the buck's own stock
_SHIM_GAP_M = 0.25 * 0.0254  # under a stool, this much or less is shims
FinishStack = list[tuple[ResolvedLayer, bool]]


def _finish_stack(model: ResolvedModel, wall: ResolvedWall) -> FinishStack:
    """Only the exposed coatings and consecutive gypsum boards, never buried linings."""
    layers = []
    has_gypsum = False
    slots: set[str] = set()
    for layer in wall.body_layers():
        if layer.slot is not None:  # a split board's other pieces share its slice
            if layer.slot in slots:
                continue
            slots.add(layer.slot)
        material = model.plan.library.material(layer.material_ref)
        gypsum = bool(getattr(material, "gypsum_type", None))
        coating = bool(getattr(material, "coating", False))
        if not gypsum and not (coating and not has_gypsum):
            break
        layers.append((layer, coating))
        has_gypsum |= gypsum
    return layers if has_gypsum else []


def _authored_return(model: ResolvedModel, wall: ResolvedWall,
                     stool: ResolvedWindowStool | None) -> FinishStack:
    """The stool's fabricated picture frame as a one-board stack, keyed off the stool."""
    authored = model.plan.by_tag(stool.tag) if stool is not None else None
    ref = getattr(authored, "return_material_ref", None)
    layers = wall.body_layers()
    if stool is None or ref is None or not layers:
        return []
    thickness = getattr(authored, "return_thickness", None)
    board = replace(layers[0], name="picture-frame", material_ref=ref,
                    thickness_m=thickness.meters if thickness is not None else stool.thickness_m)
    return [(board, False)]


def resolve_window_returns(model: ResolvedModel) -> list[Finding]:
    """Emit fitted solids and immutable quantity records; safe to rerun after an edit."""
    model.window_returns.clear()
    model.solids[:] = [solid for solid in model.solids if solid.category != "window_return"]
    model.walls[:] = [_without_fur(wall) for wall in model.walls]
    from typehaus.resolve.countertop_edges import stool_wrapping_return

    walls = {wall.tag: wall for wall in model.walls}
    stools = {stool.window_ref: stool for stool in model.window_stools}
    furs: dict[str, list[FramedMember]] = {}
    findings = []
    for opening in model.openings:
        if opening.kind != "window":
            continue
        authored = model.plan.by_tag(opening.tag)
        if not getattr(authored, "drywall_returns", True):
            continue
        wall = walls.get(opening.host_wall)
        if wall is None:
            continue
        stool = stools.get(opening.tag)
        frame = _authored_return(model, wall, stool)
        stack = frame or _finish_stack(model, wall)
        if not stack:
            continue
        lining = buck_lining_m(model, wall)
        if stool is not None and stool.corner_radii_m:
            # A glued frame meets the stool square; a gypsum one wears its bead's radius.
            stool = stool_wrapping_return(
                stool, sum(layer.thickness_m for layer, _ in stack) + lining,
                0.0 if frame else _bead_radius_m(model))
        try:
            record, solids, fur = _fit_return(wall, opening, stool, stack, lining,
                                              fabricated=bool(frame))
        except ValueError as error:
            findings.append(Finding(
                severity=Severity.WARN, result=Result.UNKNOWN,
                check_id="resolve.window_returns", element_tags=(opening.tag,),
                message=f"Cannot fit drywall returns at {opening.tag}: {error}",
                fix_hint="Review the opening and interior finish, or set drywall_returns=False.",
            ))
            continue
        model.window_returns.append(record)
        model.solids.extend(solids)
        furs.setdefault(wall.uid, []).extend(fur)
        if stool is not None and stool is not stools.get(opening.tag):
            model.window_stools[model.window_stools.index(stools[opening.tag])] = stool
    # Walls are frozen; swap the furred ones in (as ``opening_flashing`` does).
    model.walls[:] = [replace(wall, members=(*wall.members, *furs[wall.uid]))
                      if wall.uid in furs else wall for wall in model.walls]
    return findings


def buck_lining_m(model: ResolvedModel, wall: ResolvedWall) -> float:
    """How far the buck's membrane face stands inside the framed RO: 0 off a truss wall."""
    from typehaus.resolve.flashing_config import FLASHING
    from typehaus.resolve.opening_flashing import opening_flashing_frame

    frame = opening_flashing_frame(model, wall)
    if frame is None or frame.buck <= _GEOMETRY_TOLERANCE_M:
        return 0.0
    return frame.buck + FLASHING.perimeter_membrane_m


def _without_fur(wall: ResolvedWall) -> ResolvedWall:
    kept = tuple(m for m in wall.members if not m.child_key.startswith(_FUR_PREFIX))
    return wall if len(kept) == len(wall.members) else replace(wall, members=kept)


def _bead_radius_m(model: ResolvedModel) -> float:
    """The house's window-return bullnose radius; 0 for a square bead or no standard."""
    from typehaus.resolve.drywall_led import drywall_standard

    standard, _findings = drywall_standard(model.plan)  # reported by drywall_trims
    radius = standard.window_corner_radius if standard is not None else None
    return radius.meters if radius is not None else 0.0


def _fit_return(wall: ResolvedWall, opening: ResolvedOpening,
                stool: ResolvedWindowStool | None, stack: FinishStack, lining: float = 0.0,
                fabricated: bool = False,
                ) -> tuple[ResolvedWindowReturn, list[ResolvedSolid], list[FramedMember]]:
    if opening.arch_rise_m > _GEOMETRY_TOLERANCE_M:
        raise ValueError("arched window heads are not supported")
    origin, tangent, normal, run = wall_frame(wall)
    center = opening_center(wall, opening)
    if run <= _GEOMETRY_TOLERANCE_M or center is None:
        raise ValueError("wall axis has no length")

    def project(point):
        return (point[0] - origin[0]) * normal[0] + (point[1] - origin[1]) * normal[1]

    layers = wall.depth_layers()
    first = [project(point) for point in layers[0].polygon]
    last = [project(point) for point in layers[-1].polygon]
    if not first or not last:
        raise ValueError("wall finish has no face")
    delta = sum(last) / len(last) - sum(first) / len(first)
    if abs(delta) <= _GEOMETRY_TOLERANCE_M:
        raise ValueError("interior and exterior wall faces are ambiguous")
    sign = 1.0 if delta > 0 else -1.0
    face = min(sign * value for value in first)
    frame = next((part for part in opening_parts(wall, opening, None)
                  if part.key == "frame"), None)
    if frame is None or len(frame.solids) != 4:
        raise ValueError("window product has no rectangular frame")
    left, _right, head, sill = frame.solids
    frame_face = min(sign * project(point) for solid in frame.solids for point in solid.ring)
    shell = [sign * project(point) for layer in layers
             if layer.function in ("structure", "sheathing") for point in layer.polygon]
    shell_face = max(shell) if shell else None
    # Unlined, a frame standing past the sheathing has nothing to carry a board beyond it.
    if lining <= _GEOMETRY_TOLERANCE_M and shell_face is not None:
        frame_face = min(frame_face, shell_face)
    depth = frame_face - face
    if depth <= _GEOMETRY_TOLERANCE_M:
        raise ValueError("window frame leaves no interior reveal depth")
    closed = stool is None  # nothing else finishes the sill, so the board does
    ro_sill = wall.base_ref_z_m + opening.sill_m
    bottom = ro_sill + lining if lining > _GEOMETRY_TOLERANCE_M else sill.z0_m
    underside = None
    if stool is not None:
        prism = window_stool_prism(wall, opening, stool)
        if prism is None:
            raise ValueError("the authored stool has no fitted geometry")
        # A stool notched round the finished return leaves the board to run past it.
        bottom = prism.z0_m if stool.notch_inset_m > 0 else prism.z1_m
        underside = prism.z0_m
    ro_head = ro_sill + opening.height_m
    top = ro_head - lining if lining > _GEOMETRY_TOLERANCE_M else head.z1_m
    total = sum(layer.thickness_m for layer, _ in stack)
    inset = total + lining
    # The return may cover the frame's perimeter face, but must never cover glazing.
    jamb_width = max((p[0] - q[0]) * tangent[0] + (p[1] - q[1]) * tangent[1]
                     for p in left.ring for q in left.ring)
    glass_edge = max((p[0] - center[0]) * tangent[0] + (p[1] - center[1]) * tangent[1]
                     for p in left.ring)
    foot = bottom + total if closed else bottom  # the finished opening's lower edge
    if (total <= 0 or total >= min(jamb_width, head.z1_m - head.z0_m)
            or top - total <= head.z0_m or (closed and foot >= sill.z1_m)
            or -opening.width_m / 2 + inset >= glass_edge
            or top - foot <= total or opening.width_m <= 2 * inset):
        raise ValueError("finish stack does not fit the frame's perimeter face")
    for layer, _ in stack:
        if layer.thickness_m < 0:
            raise ValueError(f"finish layer {layer.name} has negative thickness")
        low, high = layer.band(wall)
        if low > bottom + _GEOMETRY_TOLERANCE_M or high < top - _GEOMETRY_TOLERANCE_M:
            raise ValueError(f"finish layer {layer.name} does not cover the whole reveal")

    def point(along, offset):
        normal_offset = sign * offset
        return (center[0] + tangent[0] * along + normal[0] * normal_offset,
                center[1] + tangent[1] * along + normal[1] * normal_offset)

    def ring(x0, x1, near, far):
        return [point(x0, near), point(x1, near), point(x1, far), point(x0, far)]

    solids, quantities, frame_pieces = [], [], []
    remaining = total
    coating_depth = 0.0
    half = opening.width_m / 2
    runs = 2 if closed else 1  # horizontal boards: the head, and the sill where closed
    board_depth = 0.0
    for index, (layer, coating) in enumerate(stack):
        backing = remaining - layer.thickness_m
        head_bottom = top - remaining
        head_top = top - backing
        # The sill mirrors the head: its board runs under the jambs.
        sill_bottom = bottom + backing
        jamb_foot = bottom + remaining if closed else bottom
        inner_left, inner_right = -half + lining + backing, half - lining - backing
        near = face + coating_depth
        pieces = [
            ("jamb-left", ring(inner_left, inner_left + layer.thickness_m, near, frame_face),
             jamb_foot, head_bottom),
            ("jamb-right", ring(inner_right - layer.thickness_m, inner_right, near, frame_face),
             jamb_foot, head_bottom),
            ("head", ring(inner_left, inner_right, near, frame_face), head_bottom, head_top),
        ]
        if closed:
            pieces.append(("sill", ring(inner_left, inner_right, near, frame_face),
                           sill_bottom, jamb_foot))
        lap_area = 0.0
        if lining > _GEOMETRY_TOLERANCE_M and not coating:
            # The field board runs past the framed RO onto the fur, to meet the return.
            lap = (face + board_depth, face + board_depth + layer.thickness_m)
            pieces.extend((
                ("lap-left", ring(-half, -half + lining, *lap), bottom, top),
                ("lap-right", ring(half - lining, half, *lap), bottom, top),
                ("lap-head", ring(-half, half, *lap), top, top + lining),
            ))
            board_depth += layer.thickness_m
            lap_area = lining * (2 * (top - bottom) + opening.width_m)
            if closed:
                pieces.append(("lap-sill", ring(-half, half, *lap), bottom - lining, bottom))
                lap_area += lining * opening.width_m
        if fabricated and not coating:
            strip = lining > _GEOMETRY_TOLERANCE_M
            jamb = ReturnPiece("jamb", head_bottom - bottom, depth,
                               top - bottom if strip else 0.0, lining if strip else 0.0)
            frame_pieces = [replace(jamb, edge="jamb-left"), replace(jamb, edge="jamb-right"),
                            ReturnPiece("head", inner_right - inner_left, depth,
                                        opening.width_m if strip else 0.0,
                                        lining if strip else 0.0)]
        if coating and backing > 0:
            # Wrap the room-facing cut ends too: a reveal-only film would leave a white
            # gypsum border around an accent wall. Deeper layers start behind these caps.
            far = near + layer.thickness_m
            front_foot = sill_bottom if closed else bottom
            pieces.extend((
                ("jamb-left-front", ring(-half, inner_left, near, far), front_foot, head_top),
                ("jamb-right-front", ring(inner_right, half, near, far), front_foot, head_top),
                ("head-front", ring(-half, half, near, far), head_top, top),
            ))
            if closed:
                pieces.append(("sill-front", ring(-half, half, near, far), bottom, sill_bottom))
        if coating and layer.thickness_m == 0:
            # A coating takes no depth: draw it as a skin stood off each exposed reveal face
            # (``coatings.COATING_SKIN_M``). Its material is the room's coat: room_paint has
            # already resolved the wall's room face to it.
            skin = COATING_SKIN_M
            face_left, face_right = -half + lining + backing, half - lining - backing
            under = top - backing
            over = sill_bottom + skin if closed else bottom
            pieces = [
                ("paint-jamb-left", ring(face_left, face_left + skin, near, frame_face),
                 over, under - skin),
                ("paint-jamb-right", ring(face_right - skin, face_right, near, frame_face),
                 over, under - skin),
                ("paint-head", ring(face_left, face_right, near, frame_face),
                 under - skin, under),
            ]
            if closed:
                pieces.append(("paint-sill", ring(face_left, face_right, near, frame_face),
                               sill_bottom, over))
            # The room face too: the return board's front edge and any lap past it.
            front = (face - skin, face)
            low = bottom - lining if closed else bottom
            pieces.extend((
                ("paint-front-left", ring(-half, face_left, *front), low, top + lining),
                ("paint-front-right", ring(face_right, half, *front), low, top + lining),
                ("paint-front-head", ring(face_left, face_right, *front), under, top + lining),
            ))
            if closed:
                pieces.append(("paint-front-sill", ring(face_left, face_right, *front),
                               low, sill_bottom))
        for edge, outline, z0, z1 in pieces:
            if layer.thickness_m == 0 and not edge.startswith("paint-"):
                continue
            solids.append(ResolvedSolid(
                uid=f"{opening.uid}-RETURN-{index}-{edge}",
                tag=f"{opening.tag}-return-{index}-{edge}", storey=wall.storey,
                category="window_return", outline=outline, z0_m=z0, z1_m=z1,
                material=layer.material_ref, host_ref=opening.tag))
        # Board orders include the head's lap. Paint covers the clear reveal plus the
        # narrow front border; hidden contacts between the coating prisms add no area.
        head_length = inner_right - inner_left - (2 * layer.thickness_m if coating else 0)
        area = ((depth - coating_depth) * (2 * (head_bottom - jamb_foot) + runs * head_length)
                + lap_area)
        if coating:
            area += (remaining + lining) * (
                runs * opening.width_m + 2 * (head_bottom - jamb_foot))
            coating_depth += layer.thickness_m
        quantities.append(WindowReturnLayer(layer.source_layer_name or layer.name,
                                             layer.material_ref,
                                             layer.thickness_m, area, coating))
        remaining = backing
    if underside is not None and underside - ro_sill > _GEOMETRY_TOLERANCE_M:
        _sill_laps(wall, opening, quantities, solids, ring, lambda xy: sign * project(xy),
                   ro_sill, underside)
    clear_height = top - total - foot
    corner = 2 * clear_height + runs * (opening.width_m - 2 * inset)
    exposed_area = depth * corner + inset * (runs * opening.width_m + 2 * clear_height)
    fur = []
    if lining > _GEOMETRY_TOLERANCE_M and shell_face is not None:
        fur = _stud_zone_fur(wall, opening, point, normal, (face + total, shell_face),
                             bottom, ro_head)
        if underside is not None:
            fur.extend(_stool_packer(wall, opening, point, lambda xy: sign * project(xy),
                                     ro_sill, underside))
    return ResolvedWindowReturn(
        uid=f"{opening.uid}-RETURN", tag=f"{opening.tag}-return",
        window_ref=opening.tag, wall_tag=wall.tag, storey=wall.storey,
        layers=tuple(quantities), exposed_area_m2=exposed_area,
        bead_length_m=0.0 if fabricated else corner,
        fabricated=fabricated, pieces=tuple(frame_pieces),
    ), solids, fur



def _stud_zone_fur(wall: ResolvedWall, opening: ResolvedOpening, point, normal,
                   zone: tuple[float, float], bottom: float, ro_head: float,
                   ) -> list[FramedMember]:
    """3/8" plywood rips on the stud-zone jambs and head, flush with the buck's face."""
    from typehaus.resolve.framing.profiles import panel_profile
    from typehaus.resolve.framing.truss_common import BUCK_CATEGORY, BUCK_THICKNESS_IN

    thickness = BUCK_THICKNESS_IN * 0.0254
    near, far = zone
    if far - near <= _GEOMETRY_TOLERANCE_M:
        return []
    profile = panel_profile(round((far - near) / 0.0254, 4), BUCK_THICKNESS_IN)
    mid, half = (near + far) / 2, opening.width_m / 2
    head_z = ro_head - thickness

    def member(key, p0, p1, z0, z1, length, orient=None):
        return FramedMember(wall.uid, f"{_FUR_PREFIX}{key}-{opening.tag}", BUCK_CATEGORY,
                            profile, p0, p1, z0, z1, length, orient=orient,
                            material=_FUR_MATERIAL)

    out = [member("head", point(-half, mid), point(half, mid), head_z, ro_head, 2 * half)]
    if head_z - bottom > _GEOMETRY_TOLERANCE_M:
        for side, station in (("l", -half + thickness / 2), ("r", half - thickness / 2)):
            at = point(station, mid)
            out.append(member(f"jamb-{side}", at, at, bottom, head_z, head_z - bottom,
                              orient=(normal[0], normal[1])))
    return out


def _sill_laps(wall: ResolvedWall, opening: ResolvedOpening, quantities: list,
               solids: list, ring, depth_of, ro_sill: float, underside: float) -> None:
    """Each room-side layer, RO sill up to the stool's underside; it screws to the packer."""
    width = opening.width_m
    seen: set[tuple[str | None, float, float]] = set()
    index = 0
    for layer in wall.body_layers():
        if layer.function == "structure":
            break
        low, high = layer.band(wall)
        z0, z1 = max(ro_sill, low), min(underside, high)
        key = (layer.slot or layer.name, low, high)
        if z1 - z0 <= _GEOMETRY_TOLERANCE_M or key in seen or not layer.polygon:
            continue
        seen.add(key)  # a tee-split board's pieces share one slot and one band
        depths = [depth_of(point) for point in layer.polygon]
        far = max(depths)
        near = min(depths) if layer.thickness_m > 0 else far - COATING_SKIN_M
        solids.append(ResolvedSolid(
            uid=f"{opening.uid}-RETURN-{index}-lap-sill",
            tag=f"{opening.tag}-return-{index}-lap-sill", storey=wall.storey,
            category="window_return", outline=ring(-width / 2, width / 2, near, far),
            z0_m=z0, z1_m=z1, material=layer.material_ref, host_ref=opening.tag))
        index += 1
        name = layer.source_layer_name or layer.name
        coating = layer.thickness_m <= 0
        at = next((i for i, q in enumerate(quantities)
                   if q.name == name and q.material_ref == layer.material_ref), None)
        if at is None:
            quantities.append(WindowReturnLayer(name, layer.material_ref, layer.thickness_m,
                                                width * (z1 - z0), coating))
        else:
            quantities[at] = replace(quantities[at],
                                     area_m2=quantities[at].area_m2 + width * (z1 - z0))


def _stool_packer(wall: ResolvedWall, opening: ResolvedOpening, point, depth_of,
                  ro_sill: float, underside: float) -> list[FramedMember]:
    """A flat 2x on the buck sill across the stud zone, its top flush with the pan's dam.

    Cloned from the rough sill so it bills as framing lumber. A stool more than 1/4" above
    it takes a second piece ripped to the remainder; less is shims. Bed the stool on the
    packer and fasten into it, never through the dam or pan.
    """
    from typehaus.resolve.framing.truss_common import BUCK_THICKNESS_IN

    zone = [depth_of(p) for layer in wall.depth_layers() if layer.function == "structure"
            for p in layer.polygon]
    half = opening.width_m / 2
    centre = opening.center_along_m
    rough = next((m for m in wall.members if m.category == "sill"
                  and abs(m.z1_m - ro_sill) < 1e-4 and m.p0 != m.p1
                  and abs(_station(wall, m) - centre) < half), None)
    if not zone or rough is None:
        return []
    near, far = min(zone), max(zone)
    mid = (near + far) / 2
    z0 = ro_sill + BUCK_THICKNESS_IN * 0.0254
    z1 = min(z0 + (rough.z1_m - rough.z0_m), underside)
    out = []
    for key, lo, hi in (("stool", z0, z1), ("stool-rip", z1, underside)):
        if hi - lo <= (_GEOMETRY_TOLERANCE_M if key == "stool" else _SHIM_GAP_M):
            continue
        out.append(replace(rough, child_key=f"{_FUR_PREFIX}{key}-{opening.tag}",
                           p0=point(-half, mid), p1=point(half, mid), z0_m=lo, z1_m=hi,
                           length_m=2 * half, plan_width_m=far - near, z0_end_m=None,
                           z1_end_m=None, elevation_profile=None, cut_length_m=None))
    return out


def _station(wall: ResolvedWall, member: FramedMember) -> float:
    origin, tangent, _normal, _run = wall_frame(wall)
    x, y = ((a + b) / 2 for a, b in zip(member.p0, member.p1, strict=True))
    return (x - origin[0]) * tangent[0] + (y - origin[1]) * tangent[1]
