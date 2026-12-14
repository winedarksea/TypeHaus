import { useMemo } from "react";
import { useStore } from "../state/store";
import { formatFtIn, interiorExtents, structuralExtents } from "../model/geometry";
import { activeLevelKey, storeysAtDatum } from "../model/levels";
import { levelName } from "./plan/PlanChrome";
import type { Model } from "../model/types";

/** The model cut down to one level's walls and rooms, so the extents read the plan on screen. */
export function levelSlice(model: Model, activeStorey: string | null): Model {
  const here = storeysAtDatum(model, activeStorey);
  if (!here) return model;
  return {
    ...model,
    walls: model.walls.filter((w) => here.has(w.storey)),
    rooms: model.rooms.filter((r) => here.has(r.storey)),
  };
}

// Extents HUD (WP2.4, → 21b feature 1): the shown LEVEL's structural envelope vs. its open
// interior, named the way the level selector names it. Building-wide extents and the raw storey
// count live in the Project drawer (→ BuildingExtents.tsx), which says why storeys != levels.
export function ExtentsHUD() {
  const model = useStore((s) => s.model);
  const activeStorey = useStore((s) => s.activeStorey);
  const level = useMemo(() => (model ? levelSlice(model, activeStorey) : null), [model, activeStorey]);
  if (!model || !level) return null;
  const struct = structuralExtents(level);
  const interior = interiorExtents(level);
  if (!struct) return null;
  const key = activeLevelKey(model, activeStorey);

  return (
    <div className="hud extents-hud" aria-label="Level extents">
      <div className="extents-hud-title">{key ? `${levelName(key)} level` : "Whole model"}</div>
      <div className="extents-hud-row">
        <span className="k">Structural</span>
        <span className="extents-hud-value">{formatFtIn(struct.width_m)} × {formatFtIn(struct.depth_m)}</span>
      </div>
      {interior && (
        <div className="extents-hud-row">
          <span className="k">Open space</span>
          <span className="extents-hud-value">{formatFtIn(interior.width_m)} × {formatFtIn(interior.depth_m)}</span>
        </div>
      )}
    </div>
  );
}
