"""``advisory.closet_door_access``: what stands in front of a closet's sliding or folding door.

These doors sweep little or no floor, so ``integrity.door_swing_conflict`` never looks at
them; a bench across the opening still blocks the closet. Only the approach side counts:
shelves inside the closet are its purpose. No code governs it.
"""

from __future__ import annotations

from shapely.geometry import Polygon

from typehaus.checks._authoring import advisory, not_applicable
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding, Result
from typehaus.model.enums import DoorOperation, Occupancy
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.door_sizing import CASED_DOOR_DEFAULTS
from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.geometry_door_products import finish_faces
from typehaus.resolve.overlay import union_all
from typehaus.resolve.room_floor import room_finished_floor_elevation
from typehaus.resolve.room_lookup import opening_rooms

_CID = "advisory.closet_door_access"
#: Floor kept clear in front of the opening. A PREFERENCE (room to stand and reach), not code.
PREFERRED_APPROACH_DEPTH_M = 18 * _IN
#: A body whose foot is this near the floor stands on it (legs, a plinth).
_FLOOR_STANDING_M = 6 * _IN
_TOUCH_M = 0.001
_OPERATIONS = {DoorOperation.SLIDE, DoorOperation.POCKET, DoorOperation.BIFOLD}
_STORAGE = {o.value for o in (Occupancy.CLOSET, Occupancy.LAUNDRY, Occupancy.STORAGE)}
_BODY_KINDS = {"Furniture", "Appliance", "Equipment"}


@check(Tier.ADVISORY, _CID)
def closet_door_access(ctx: CheckContext) -> list[Finding]:
    """Floor-standing bodies within reach of the opening, on the side you walk up to."""
    model = ctx.model
    types = {t.tag: t for t in ctx.plan.library.door_types}
    out: list[Finding] = []
    for opening in sorted(model.openings, key=lambda o: o.tag):
        spec = types.get(opening.type_ref) if opening.is_door else None
        wall = model.wall(opening.host_wall)
        if spec is None or spec.operation not in _OPERATIONS or wall is None:
            continue
        rooms = opening_rooms(model, opening)
        storage = [room is not None and room.occupancy in _STORAGE for room in rooms]
        if not any(storage):
            continue
        # One closet inside another (a closet off a laundry): the larger room is the approach.
        side = (storage.index(False) if not all(storage)
                else max((0, 1), key=lambda i: Polygon(rooms[i].clear_face).area))
        room, sign = rooms[side], (1.0, -1.0)[side]
        faces = finish_faces(wall) or (-wall.thickness_m / 2, wall.thickness_m / 2)
        face = faces[1] if sign > 0 else faces[0]
        (cx, cy), (_o, (ux, uy), (nx, ny), _l) = opening_center(wall, opening), wall_frame(wall)
        jamb = (opening.sizing.jamb_allowance_m if opening.sizing is not None
                else CASED_DOOR_DEFAULTS.jamb_allowance_m)
        half = opening.width_m / 2.0 - jamb
        zone = Polygon([(cx + ux * u + nx * v, cy + uy * u + ny * v) for u, v in (
            (-half, face), (half, face), (half, face + sign * PREFERRED_APPROACH_DEPTH_M),
            (-half, face + sign * PREFERRED_APPROACH_DEPTH_M))])
        base = wall.base_ref_z_m + opening.sill_m
        floor = room_finished_floor_elevation(model, room) if room is not None else base
        spans, bodies = [], []
        for item in model.canvas_objects:
            if (item.kind not in _BODY_KINDS or item.storey != wall.storey
                    or item.body_z0_m is None or item.body_z1_m is None
                    or not -_FLOOR_STANDING_M < item.body_z0_m - floor < _FLOOR_STANDING_M
                    or len(item.footprint) < 3):
                continue
            covered = Polygon(item.footprint).intersection(zone)
            if covered.is_empty or covered.area < _TOUCH_M ** 2:
                continue
            along = [(x - cx) * ux + (y - cy) * uy for x, y in covered.convex_hull.exterior.coords]
            if max(along) - min(along) < _TOUCH_M:
                continue
            spans.append(Polygon([(min(along), 0), (max(along), 0),
                                  (max(along), 1), (min(along), 1)]))
            bodies.append((item.tag, item.body_z1_m - floor))
        width = 2.0 * half
        if not spans:
            out.append(advisory(
                _CID, f"{opening.tag}: nothing stands within "
                f'{PREFERRED_APPROACH_DEPTH_M / _IN:.0f}" of its {width / _IN:.0f}" opening',
                (opening.tag,), Result.PASS))
            continue
        blocked = union_all(spans).area
        named = ", ".join(f'{tag} ({height / _IN:.0f}" tall)' for tag, height in sorted(bodies))
        out.append(advisory(
            _CID, f"ADVISORY — {opening.tag}: {named} covers {blocked / _IN:.1f}\" of the "
            f'{width / _IN:.0f}" opening within {PREFERRED_APPROACH_DEPTH_M / _IN:.0f}" of the '
            f'wall, leaving {(width - blocked) / _IN:.1f}" clear (a preference, not code)',
            (opening.tag, *(tag for tag, _h in sorted(bodies))), Result.UNKNOWN,
            fix="move the piece clear of the opening, or accept the narrower reach"))
    return out or [not_applicable(
        _CID, "no sliding, pocket or bifold door opens a closet, laundry or storage room")]
