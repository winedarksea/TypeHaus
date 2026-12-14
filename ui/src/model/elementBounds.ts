// Plan-space bounds of one element, for the locator's fit. Per family, the extent a reader
// actually means: a wall's whole axis and thickness, an opening's own span on its host (not
// the host's midpoint), a room's finish face, a placeable's footprint about its point.
import type { Model, Vec2 } from "./types";
import { pointAlong } from "./geometry";
import { locateMember } from "./memberIdentity";

export type PlanBounds = [minX: number, minY: number, maxX: number, maxY: number];

/** Never fit tighter than this: a receptacle should arrive with its room around it. */
const MIN_SPAN_M = 2.4;
/** A point record with no footprint (an alarm head, an untyped placeable). */
const POINT_HALF_M = 0.15;

function boundsOf(points: readonly Vec2[]): PlanBounds | null {
  if (!points.length) return null;
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const [x, y] of points) {
    minX = Math.min(minX, x); minY = Math.min(minY, y);
    maxX = Math.max(maxX, x); maxY = Math.max(maxY, y);
  }
  return Number.isFinite(minX) ? [minX, minY, maxX, maxY] : null;
}

function around(point: Vec2, half: number): Vec2[] {
  return [[point[0] - half, point[1] - half], [point[0] + half, point[1] + half]];
}

function planPoints(model: Model, uid: string): Vec2[] {
  const wall = model.walls.find((w) => w.uid === uid);
  if (wall) return [...wall.axis, ...wall.layers.flatMap((layer) => layer.polygon)];

  const opening = model.openings.find((o) => o.uid === uid);
  if (opening) {
    const host = model.walls.find((w) => w.tag === opening.host);
    if (!host) return [];
    const half = opening.width_m / 2;
    const depth = host.layers.reduce((sum, layer) => sum + layer.thickness_m, 0) / 2 || POINT_HALF_M;
    const [a, b] = host.axis;
    const length = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const normal: Vec2 = [-(b[1] - a[1]) / length * depth, (b[0] - a[0]) / length * depth];
    return [opening.center_along_m - half, opening.center_along_m + half].flatMap((along) => {
      const p = pointAlong(host, along);
      return [[p[0] + normal[0], p[1] + normal[1]], [p[0] - normal[0], p[1] - normal[1]]] as Vec2[];
    });
  }

  const room = model.rooms.find((r) => r.uid === uid);
  if (room) return room.clear_face;
  const stair = (model.stairs ?? []).find((s) => s.uid === uid);
  if (stair) return stair.outline;

  const item = (model.canvas_objects ?? []).find((o) => o.uid === uid);
  if (item?.position_m) {
    const type = model.catalog?.canvas_object_types?.find((t) => t.tag === item.type);
    // Unrotated, so take the larger side: conservative, and the fit pads anyway.
    const half = type?.footprint_m ? Math.max(...type.footprint_m) / 2 : POINT_HALF_M;
    return around(item.position_m, half);
  }
  // A hosted record with no resolved point (an older payload): its host wall is where it is.
  if (item) {
    const hostTag = item.attachment?.wall ?? item.host;
    return hostTag ? planPoints(model, model.walls.find((w) => w.tag === hostTag)?.uid ?? "") : [];
  }

  const alarm = (model.alarms ?? []).find((a) => a.uid === uid);
  if (alarm) {
    if (alarm.solid?.ring.length) return alarm.solid.ring;
    return alarm.x != null && alarm.y != null ? around([alarm.x, alarm.y], POINT_HALF_M) : [];
  }

  const solid = (model.solids ?? []).find((s) => s.uid === uid);
  if (solid) return solid.outline;
  const bedding = (model.footing_beddings ?? []).find((b) => b.uid === uid);
  if (bedding) return bedding.outline;
  const roof = (model.roofs ?? []).find((r) => r.uid === uid);
  if (roof) return roof.footprint;
  const floor = (model.floors ?? []).find((f) => f.uid === uid);
  if (floor) return floor.deck_outline?.length ? floor.deck_outline : floor.members.flatMap((m) => [m.p0, m.p1]);

  const member = locateMember(model, uid);
  return member ? [member.member.p0, member.member.p1] : [];
}

/** Union of the elements' bounds, grown to MIN_SPAN_M about its centre; null if none resolve. */
export function planBoundsOf(model: Model, uids: readonly string[]): PlanBounds | null {
  const bounds = boundsOf(uids.flatMap((uid) => planPoints(model, uid)));
  if (!bounds) return null;
  const [minX, minY, maxX, maxY] = bounds;
  const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
  const halfX = Math.max(maxX - minX, MIN_SPAN_M) / 2, halfY = Math.max(maxY - minY, MIN_SPAN_M) / 2;
  return [cx - halfX, cy - halfY, cx + halfX, cy + halfY];
}
