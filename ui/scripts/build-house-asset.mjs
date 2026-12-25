// Bundles each registered house's editable source into a JSON asset the standalone PWA loads, so
// a first-time visitor to type-haus.com/app lands in a real house with no folder-pick and no
// server (U9). The pyodide worker writes these { relpath: text } entries into its virtual FS
// exactly like a folder opened via the File System Access API. The houses, and which one is the
// default, are ui/src/engine/bundledHouses.mjs; each gets its own folder under public/houses/.
//
// Only text the engine's plan loader consumes is shipped: plan/*.py, briefs, preferences, project
// catalogs, and any data file a plan module opens at import time. Build output and caches are
// skipped. The folder-pick path (ui/src/engine/openHouse.ts) keeps its own copy of this filter —
// the two lists must agree or a folder that works bundled will fail when picked, and vice versa.
//
// PUBLIC_EXCLUDE is a publish-time SUPERSET of that shared filter, applied only under
// HAUS_PUBLIC=1 (landing/build-site.mjs). It is deliberately not mirrored into openHouse.ts:
// a folder the user picked is the user's own house, and hiding their prices from them would be
// absurd. This exists because the published bundle is a real house whose numbers are the
// owner\u2019s business — the UI\u2019s gate (ui/src/state/public.ts) hides the pages, this keeps the
// data out of the download.

import { BUNDLED_HOUSES, HOUSES_DIR, houseAssetDir } from "../src/engine/bundledHouses.mjs";
import { PUBLIC_WITHHELD, houseFiles } from "./house-files.mjs";
import { copyFileSync, statSync, mkdirSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, resolve, join } from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, "..", "..");
const publicDir = resolve(here, "..", "public");

const IS_PUBLIC = process.env.HAUS_PUBLIC === "1";

// A plan whose manifest cannot be imported produces no model at all, so the bundle is worthless.
// Fail the build loudly here rather than shipping an asset that only breaks in the browser.
const REQUIRED_RELPATHS = ["plan/manifest.py", "preferences.toml"];

function bundle({ id, required }) {
  const houseDir = resolve(repoRoot, "houses", id);
  if (!statSync(join(houseDir, "plan"), { throwIfNoEntry: false })) {
    console.error(`[pwa] ${id} house not found at ${houseDir}/plan`);
    process.exit(1);
  }
  const files = houseFiles(houseDir, join(repoRoot, "prices"), IS_PUBLIC);

  const missing = [...REQUIRED_RELPATHS, ...required].filter((rel) => !(rel in files));
  if (missing.length > 0) {
    console.error(`[pwa] bundled ${id} house is missing required plan inputs: ${missing.join(", ")}`);
    console.error(`[pwa] add the extension to PLAN_TEXT_EXTENSIONS in ui/scripts/house-files.mjs`);
    process.exit(1);
  }

  const outDir = join(publicDir, houseAssetDir(id));
  const outFile = join(outDir, "house.json");
  mkdirSync(outDir, { recursive: true });
  writeFileSync(outFile, JSON.stringify(files));

  // The images `haus serve` answers at /asset/ (ui/src/engine/houseAssets.ts re-bases them here).
  const images = join("assets", "placeables");
  if (statSync(join(houseDir, images), { throwIfNoEntry: false })) {
    const outImages = join(outDir, "asset", images);
    mkdirSync(outImages, { recursive: true });
    for (const name of readdirSync(join(houseDir, images))) {
      if (/\.(png|jpe?g|webp)$/i.test(name)) {
        copyFileSync(join(houseDir, images, name), join(outImages, name));
      }
    }
  }
  console.log(`[pwa] wrote ${outFile} (${Object.keys(files).length} files)`
    + (IS_PUBLIC ? ` — public build, ${PUBLIC_WITHHELD.join(", ")} withheld` : ""));

  // Resolved from this just-written filtered asset, not the source house, and in its own
  // process: the loader leaves the house's `plan` package in sys.modules.
  if (IS_PUBLIC) {
    execFileSync("node", [resolve(repoRoot, "scripts/pyodide/build-snapshot.mjs"), id],
      { stdio: "inherit" });
  }
}

// All generated: a dropped house or a stale snapshot must not ride along into the build.
rmSync(join(publicDir, HOUSES_DIR), { recursive: true, force: true });
BUNDLED_HOUSES.forEach(bundle);
