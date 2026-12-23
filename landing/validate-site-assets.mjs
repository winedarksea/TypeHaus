import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { validateSnapshotManifest } from "../ui/src/engine/snapshotFormat.mjs";
import { BUNDLED_HOUSES, houseAssetDir } from "../ui/src/engine/bundledHouses.mjs";

export const MAX_ASSET_BYTES = 25 * 1024 * 1024;

export function validateSiteAssets(siteDirectory) {
  let largest = { file: "", byteLength: 0 };
  function inspect(directory) {
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      const path = join(directory, entry.name);
      if (entry.isDirectory()) { inspect(path); continue; }
      const byteLength = statSync(path).size;
      const file = relative(siteDirectory, path);
      if (byteLength > MAX_ASSET_BYTES) {
        throw new Error(`[site] ${file}: ${byteLength} bytes exceeds Cloudflare Pages' 25 MiB per-file limit`);
      }
      if (byteLength > largest.byteLength) largest = { file, byteLength };
    }
  }
  inspect(siteDirectory);
  for (const { id } of BUNDLED_HOUSES) validateHouse(join(siteDirectory, "app", houseAssetDir(id)), id);
  console.log(`[site] largest asset: ${largest.file} (${largest.byteLength} bytes)`);
  return largest;
}

function validateHouse(directory, id) {
  const json = (name) => JSON.parse(readFileSync(join(directory, name), "utf8"));
  const manifest = validateSnapshotManifest(json("model.json"));
  for (const chunk of manifest.chunks) {
    const bytes = readFileSync(join(directory, chunk.file));
    if (bytes.length !== chunk.byteLength ||
        createHash("sha256").update(bytes).digest("hex") !== chunk.sha256) {
      throw new Error(`[site] ${id}: invalid snapshot chunk: ${chunk.file}`);
    }
  }
  // The sheet index carries no hash of its PDF, so check that there is an index and a PDF.
  if (!json("sheets/permit_set.json").sheets?.length ||
      readFileSync(join(directory, "sheets/permit_set.pdf")).subarray(0, 5).toString("latin1") !== "%PDF-") {
    throw new Error(`[site] ${id}: invalid permit set`);
  }
}
