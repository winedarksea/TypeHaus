// Which visibility chip is hiding an element the locator was asked to show. Mirrors the rules
// the drawing applies: a wall, solid or roof draws on its PRIMARY key, a placeable on any of
// its trades (Canvas2D, three/builders/registry.ts). Families no chip hides answer nothing.
import type { Model } from "../model/types";
import {
  ALL_VISIBILITY_KEYS, canvasObjectTrades, roofTrades, solidVisibilityKeys, wallTrades,
  type VisibilityKey, type VisibleTrades,
} from "../model/tradeVisibility";

const KNOWN = new Set<string>(ALL_VISIBILITY_KEYS);

function primaryHidden(keys: readonly string[], visible: VisibleTrades): VisibilityKey | null {
  const first = keys.find((key) => KNOWN.has(key)) as VisibilityKey | undefined;
  return first !== undefined && visible[first] === false ? first : null;
}

function allHidden(keys: readonly string[], visible: VisibleTrades): VisibilityKey | null {
  const known = keys.filter((key) => KNOWN.has(key)) as VisibilityKey[];
  return known.length && known.every((key) => visible[key] === false) ? known[0] : null;
}

export function hidingKey(model: Model, uid: string, visible: VisibleTrades): VisibilityKey | null {
  const wall = model.walls.find((w) => w.uid === uid);
  if (wall) return primaryHidden(wallTrades(wall), visible);
  const item = (model.canvas_objects ?? []).find((o) => o.uid === uid);
  if (item) return allHidden(canvasObjectTrades(item), visible);
  const solid = (model.solids ?? []).find((s) => s.uid === uid);
  if (solid) return primaryHidden(solidVisibilityKeys(solid), visible);
  const roof = (model.roofs ?? []).find((r) => r.uid === uid);
  if (roof) return primaryHidden(roofTrades(roof), visible);
  return null;
}
