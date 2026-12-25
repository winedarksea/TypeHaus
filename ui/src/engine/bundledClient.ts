import type { Model } from "../model/types";
import { houseAssetDir } from "./bundledHouses.mjs";
import { rebaseHouseAssets } from "./houseAssets";
import { loadModelSnapshot } from "./modelSnapshot";
import { loadBundledHouse } from "./openHouse";
import { PyodideEngineClient } from "./PyodideEngineClient";

// Constructing the client starts Pyodide immediately; its house promise resolves in parallel.
export function createBundledClient(
  houseId: string,
  onSnapshot?: (model: Model, client: PyodideEngineClient) => void,
): PyodideEngineClient {
  const sheets = new URL(`${houseAssetDir(houseId)}/sheets/`, document.baseURI).href;
  const client = new PyodideEngineClient(loadBundledHouse(houseId), sheets);
  if (onSnapshot) {
    void loadModelSnapshot(houseId).then((model) => onSnapshot(
      rebaseHouseAssets(model, new URL("../asset/", sheets).href), client)).catch(() => undefined);
  }
  return client;
}
