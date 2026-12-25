import type { Model } from "../model/types";

// `haus serve` answers a type's `/asset/<path>`. The offline app has no server: its build
// copies each bundled house's images beside that house (scripts/build-house-asset.mjs), so the
// path is re-based there. A house opened from a folder ships none and draws flat colour.
export function rebaseHouseAssets(model: Model, assetBase: string | null): Model {
  for (const type of model.catalog?.canvas_object_types ?? []) {
    if (!type.artwork?.startsWith("/asset/")) continue;
    type.artwork = assetBase && new URL(type.artwork.slice("/asset/".length), assetBase).href;
  }
  return model;
}
