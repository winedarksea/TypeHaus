import { Fragment } from "react";
import type { Model } from "../model/types";
import { formatFtIn, interiorExtents, structuralExtents } from "../model/geometry";
import { levelsOf } from "../model/levels";

// Building-wide extents and the storey/level reconciliation, for the Project drawer. The canvas
// card shows the one level on screen; this is the whole model, plus the line that explains why
// fourteen storeys are offered as four levels (→ model/levels.ts).
export function BuildingExtents({ model }: { model: Model }) {
  const struct = structuralExtents(model);
  const interior = interiorExtents(model);
  const levels = levelsOf(model).length;
  const storeys = model.storeys.length;
  const structures = new Set(model.storeys.map((s) => s.building ?? "")).size;
  const rows: [string, string][] = [
    ...(struct ? [["Structural", `${formatFtIn(struct.width_m)} × ${formatFtIn(struct.depth_m)}`] as [string, string]] : []),
    ...(interior ? [["Open space", `${formatFtIn(interior.width_m)} × ${formatFtIn(interior.depth_m)}`] as [string, string]] : []),
    ["Levels", String(levels)],
    ["Storeys", String(storeys)],
  ];
  return (
    <div>
      <div className="kv">
        {rows.map(([k, v]) => (
          <Fragment key={k}>
            <span className="k">{k}</span>
            <span className="num">{v}</span>
          </Fragment>
        ))}
      </div>
      {storeys > levels && (
        <p className="muted views-hint">
          {storeys} storeys across {structures} structure{structures === 1 ? "" : "s"} stand on {levels} levels:
          a garage, porch or entry floor at the same height as the house is drawn with it, so
          the level selector offers {levels}.
        </p>
      )}
    </div>
  );
}
