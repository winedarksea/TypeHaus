"""Seat shallow metal folds over concealed opening laps within the nominal envelope."""

from typehaus.resolve.flashing_config import FLASHING, FlashingConfig
from typehaus.resolve.metal_skin_profiles import SHEET_24_GA_M
from typehaus.resolve.model import ResolvedLayer, ResolvedModel, ResolvedWall
from typehaus.resolve.opening_flashing import opening_flashing_frame

_COPLANAR_TOL_M = 1e-6


def panel_support_clearance_m(
    model: ResolvedModel, wall: ResolvedWall, layer: ResolvedLayer,
    cfg: FlashingConfig = FLASHING,
) -> float:
    """The deepest seat any wall of this skin needs.

    A wall break is a modelling split, not a panel joint: one sheet runs past it, so
    stepping the seat there would open a slit through the cladding.
    """
    flashed = {solid.host_ref for solid in model.solids
               if solid.category == "opening_flashing_membrane"}
    from typehaus.resolve.cladding_trim.base import base_faces

    faces = base_faces(model)
    return max(_wall_clearance_m(model, w, ly, flashed, cfg, faces)
               for w, ly in _one_skin(model, wall, layer))


def _one_skin(model, wall, layer) -> list[tuple[ResolvedWall, ResolvedLayer]]:
    """``layer`` and every layer of its material in the same plane on the same layout line."""
    from typehaus.resolve.cladding_trim.runs import cladding_face

    skin = [(wall, layer)]
    face = cladding_face(wall, layer)
    line = next((line for line in model.layout_lines
                 if any(member.wall_tag == wall.tag for member in line.members)), None)
    if line is None or face is None:
        return skin
    tags = {member.wall_tag for member in line.members} - {wall.tag}
    for other in model.walls:
        if other.tag not in tags:
            continue
        for candidate in other.layers:
            if candidate.material_ref != layer.material_ref or candidate.is_cavity:
                continue
            peer = cladding_face(other, candidate)
            if (peer is not None
                    and peer.n[0] * face.n[0] + peer.n[1] * face.n[1] > 0
                    and abs(sum((p - q) * c for p, q, c in zip(
                        peer.xy(0), face.xy(0), face.n, strict=True))) < _COPLANAR_TOL_M):
                skin.append((other, candidate))
    return skin


def _wall_clearance_m(model, wall, layer, flashed, cfg, faces) -> float:
    """Reserve the head metal and strip-in at the opening's resolved support plane.

    Direct-applied panels must seat over these laps at their valleys. Rainscreen
    supports already stand outboard of them. Exposed drips and sill outlets do not
    belong to this concealed stack and must not flatten the panel's relief.
    A free-bottom base trim's back leg is reserved too, rainscreen or direct-applied.
    """
    from typehaus.resolve.cladding_trim.base import base_leg_depth_m
    clearance = 0.0
    for opening in model.openings:
        if opening.host_wall != wall.tag or opening.tag not in flashed:
            continue
        frame = opening_flashing_frame(model, wall, opening)
        if frame is None:
            continue
        support = min((x - frame.origin[0]) * frame.outward[0]
                      + (y - frame.origin[1]) * frame.outward[1] for x, y in layer.polygon)
        metal_trim = opening.window_seat and opening.window_seat.metal_trim
        head_plane = frame.mount if metal_trim else frame.water
        # The panel surface must stand clear of the outer membrane surface, including
        # the panel sheet itself, so it does not intersect the head strip-in.
        panel_sheet = SHEET_24_GA_M if metal_trim else 0.0
        clearance = max(clearance, head_plane + cfg.sheet_m + cfg.perimeter_membrane_m
                        + panel_sheet - support)
    return max(clearance, base_leg_depth_m(model, wall, layer, faces))
