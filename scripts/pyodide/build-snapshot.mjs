// Resolve one house's public browser bundle (`build-snapshot.mjs <id>`) under the same Pyodide runtime and GEOS as the worker.
import { writeSnapshotAssets } from "./snapshot-assets.mjs";
import { BUNDLED_HOUSES, houseAssetDir } from "../../ui/src/engine/bundledHouses.mjs";
import { loadPyodide } from "pyodide";
import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repo = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const asset = (name) => resolve(repo, "ui/public", name);
const id = process.argv[2];
if (!BUNDLED_HOUSES.some((house) => house.id === id)) {
  throw new Error(`usage: build-snapshot.mjs <${BUNDLED_HOUSES.map((house) => house.id).join("|")}>`);
}
const houseDir = asset(houseAssetDir(id));
const files = JSON.parse(readFileSync(resolve(houseDir, "house.json"), "utf8"));
const pyodide = await loadPyodide();
await pyodide.loadPackage(["pydantic", "shapely"]);
pyodide.unpackArchive(new Uint8Array(readFileSync(asset("typehaus-engine.tar.gz"))), "gztar", { extractDir: "/engine" });
pyodide.runPython("import sys; sys.path.insert(0, '/engine')");
await pyodide.runPythonAsync(readFileSync(resolve(repo, "ui/src/engine/pyodide/bootstrap.py"), "utf8"));
const engine = pyodide.globals.get("ENGINE");
const fileProxy = pyodide.toPy(files);
try {
  const state = engine.load_house("/house", fileProxy);
  const result = state.toJs({ dict_converter: Object.fromEntries });
  state.destroy();
  const payloadProxy = engine.model_json();
  const payload = payloadProxy.toJs({ dict_converter: Object.fromEntries });
  payloadProxy.destroy();
  if (!result.ok || !payload.storeys?.length || !payload.walls?.length) {
    throw new Error(`bundled ${id} house did not resolve: ${JSON.stringify(result.findings?.slice(0, 5))}`);
  }
  writeSnapshotAssets(houseDir, payload);
} finally {
  fileProxy.destroy();
  engine.destroy();
}
