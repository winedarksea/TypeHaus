// The houses the standalone PWA ships, each its own folder of assets. The first is the default.
// `required` names the plan inputs a bundle is worthless without, beyond the shared ones.
export const BUNDLED_HOUSES = [
  { id: "catlin", label: "Catlin house", required: ["plan/basemap.geojson"] },
  { id: "starter", label: "Starter house", required: [] },
];

export const HOUSES_DIR = "houses";

/** A bundled house's folder, relative to the app root. */
export function houseAssetDir(id) {
  return `${HOUSES_DIR}/${id}`;
}
