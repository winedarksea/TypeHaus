// Which files of a house go into its bundle: { relpath: text } (→ build-house-asset.mjs).

import { readdirSync, statSync, readFileSync } from "node:fs";
import { relative, join, sep } from "node:path";

// Text the plan loader reads at *import* time. `geojson` is load-bearing, not decoration:
// houses/catlin/plan/manifest.py calls load_basemap_geojson(plan/basemap.geojson) while the
// module is being imported, so omitting it makes _import_manifest raise, the model resolve to
// None, and the PWA greet a first-time visitor with "Cannot reach engine". Any extension a plan
// module opens by path must be listed here.
const PLAN_TEXT_EXTENSIONS = /\.(py|toml|md|json|geojson|csv|txt|cfg|ini)$/i;
const SKIP_DIR = new Set(["out", "__pycache__", ".git", "node_modules", ".venv", "dist", ".claude"]);

// Dropped from the PUBLISHED bundle only. Every one of these is money: unit prices, what was
// actually paid, and the work-package status that says which of it is done.
const PUBLIC_EXCLUDE = new Set(["prices.toml", "costs.toml", "tasks.toml"]);
// Same reason, whole folder: the house's dated price sheets, private ones included.
const PUBLIC_EXCLUDE_DIR = "prices";
export const PUBLIC_WITHHELD = [...PUBLIC_EXCLUDE, `${PUBLIC_EXCLUDE_DIR}/`];

function walk(houseDir, dir, files, isPublic) {
  for (const name of readdirSync(dir)) {
    const abs = join(dir, name);
    const st = statSync(abs);
    if (st.isDirectory()) {
      if (SKIP_DIR.has(name)) continue;
      if (isPublic && relative(houseDir, abs) === PUBLIC_EXCLUDE_DIR) continue;
      walk(houseDir, abs, files, isPublic);
    } else if (PLAN_TEXT_EXTENSIONS.test(name)) {
      const rel = relative(houseDir, abs).split(sep).join("/");
      if (isPublic && PUBLIC_EXCLUDE.has(rel)) continue;
      files[rel] = readFileSync(abs, "utf-8");
    }
  }
}

export function houseFiles(houseDir, sharedPrices, isPublic) {
  const files = {};
  walk(houseDir, houseDir, files, isPublic);
  // The shared sheets a house's [book] names as "../../prices", after the house's own files:
  // the worker writes each key relative to the house folder.
  if (!isPublic && statSync(sharedPrices, { throwIfNoEntry: false })) {
    walk(houseDir, sharedPrices, files, isPublic);
  }
  return files;
}
