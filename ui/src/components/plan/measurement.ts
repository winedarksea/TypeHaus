import { orthoLock, snapWorld, type Node } from "../../model/geometry";
import type { Vec2 } from "../../model/types";

/** What a tape end landed on — the card and the endpoint glyph both say it. */
export type MeasurementSnap = "node" | "grid" | "free";

export interface MeasurementPoint {
  point: Vec2;
  snap: MeasurementSnap;
  ortho: boolean;
}

export interface MeasurementOptions {
  snappingEnabled: boolean;
  nodes: Map<string, Node>;
  toleranceM: number;
  gridM: number | null;
  start: Vec2 | null;
  shiftPressed: boolean;
}

// Both preview and taps resolve here so a click fixes exactly the point shown by the tape.
export function resolveMeasurement(world: Vec2, options: MeasurementOptions): MeasurementPoint {
  let point = world;
  let snap: MeasurementSnap = "free";
  if (options.snappingEnabled) {
    const hit = snapWorld(world, options.nodes, options.toleranceM, options.gridM);
    point = hit.point;
    snap = hit.nodeId ? "node" : options.gridM ? "grid" : "free";
  }
  const ortho = !!options.start && options.shiftPressed;
  return { point: ortho ? orthoLock(options.start!, point) : point, snap, ortho };
}

export function resolveMeasurementPoint(world: Vec2, options: MeasurementOptions): Vec2 {
  return resolveMeasurement(world, options).point;
}
