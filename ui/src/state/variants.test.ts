// Switching houses: the latest click wins, a failure costs nothing, and the base house's events
// neither loop nor leak into a variant on screen.
import { EngineError, type EngineClient } from "../engine/EngineClient";
import type { Model } from "../model/types";
import { canEnterEdit } from "./editMode";
import { handleEvent, useStore } from "./store";
import { hasOptions } from "./variants";
import { mergeSearch, picksFromSearch, viewParamsFor } from "./viewUrl";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const CATALOG = {
  areas: [{ name: "court", label: "Court", as_drawn: "" }, { name: "bath", label: "Bath", as_drawn: "" }],
  declared: [["brick", "court"], ["grass", "court"], ["nickel", "bath"]].map(([name, area]) => ({
    name, area, label: name, description: "", assembly_swaps: {}, layer_thickness: [], parameter_overrides: {} })),
};

const house = (base: string, picks: string[], walls: string[]) => ({
  revision: picks.length ? `${base}:${picks.join()}` : base,
  ...(picks.length ? { baseRevision: base } : {}),
  project: { name: "H", uuid: "u" }, storeys: [{ tag: "main" }], findings: [], openings: [], rooms: [],
  walls: walls.map((uid) => ({ uid, tag: uid, storey: "main" })), checksPending: true,
  variants: { ...CATALOG, picks, notes: [] },
}) as unknown as Model;

export async function runVariantStoreTests(): Promise<void> {
  const before = useStore.getState();
  let base = "r1";
  const fetched: string[] = [];
  const held = new Map<string, () => void>(); // picks whose answer waits for the test
  const failing = new Set<string>();
  const make = (picks: string[]): EngineClient => ({
    getModel: async (signal?: AbortSignal) => {
      const key = picks.join();
      fetched.push(key);
      const at = base;
      if (held.has(key)) await new Promise<void>((go) => held.set(key, go));
      if (signal?.aborted) throw new DOMException("aborted", "AbortError");
      if (failing.has(key)) throw new EngineError("no such wall", 422);
      return house(at, picks, picks.includes("brick") ? ["W1", "W-BRICK"] : ["W1"]);
    },
    withPicks: (next: string[]) => (next.length ? make(next) : drawn),
  }) as unknown as EngineClient;
  const drawn = make([]);
  useStore.setState({ client: drawn, model: null, engineReady: false, buildFailure: null, error: null });
  const s = () => useStore.getState();
  const set = (partial: object) => useStore.setState(partial);

  await s().reload();
  assert(hasOptions(s()) && canEnterEdit(s()), "as drawn: options offered, editing available");

  // The latest click wins, and both areas' clicks count.
  held.set("brick", () => undefined);
  const first = s().pickVariant("court", "brick");
  await Promise.resolve();
  assert(s().variantPicks.length === 0 && s().variantPending?.join() === "brick", "the old house stays while it builds");
  await s().pickVariant("bath", "nickel");
  assert(s().variantPicks.join() === "brick,nickel", "the second click keeps the first one's area");
  held.get("brick")?.();
  held.delete("brick");
  await first;
  assert(s().model?.variants?.picks.join() === "brick,nickel" && s().variantPending === null
    && s().variantError === null, "the superseded answer changes nothing");
  assert(!canEnterEdit(s()), "no editing while options show");

  // A failure keeps the view.
  failing.add("grass,nickel");
  await s().pickVariant("court", "grass");
  assert(s().variantPicks.join() === "brick,nickel" && s().model?.revision === "r1:brick,nickel",
    "a failed switch keeps the last good house");
  assert(s().variantError?.message === "no such wall" && s().buildFailure === null && s().error === null,
    "and says so without the base house's banners");

  // Base events: one reload for a new revision, none for its echo or for another tab's checks.
  fetched.length = 0;
  base = "r2";
  handleEvent(useStore.getState, set, { type: "file-changed", revision: "r2", ok: true });
  handleEvent(useStore.getState, set, { type: "saved", revision: "r2" });
  await s().reloadIfStale("r2");
  handleEvent(useStore.getState, set, { type: "checks", revision: "r2", ok: true, findings: [] });
  await Promise.resolve();
  assert(fetched.join("|") === "brick,nickel", `one reload, of the same picks: ${fetched.join("|")}`);
  assert(s().model?.baseRevision === "r2" && s().model?.checksPending === true,
    "base checks are not the variant's");
  const finding = [{ severity: "error", message: "x" }];
  handleEvent(useStore.getState, set, {
    type: "checks", variants: "nickel", revision: "r2:nickel", ok: false, findings: finding } as never);
  assert(s().model?.checksPending === true && fetched.length === 1, "another view's checks are ignored");
  handleEvent(useStore.getState, set, {
    type: "checks", variants: "brick,nickel", revision: "r2:brick,nickel", ok: false, findings: finding } as never);
  assert(s().model?.findings?.length === 1 && s().model?.checksPending === false, "its own are patched in");

  // The base house moves on while a switch is in flight.
  held.set("nickel", () => undefined);
  const switching = s().pickVariant("court", null);
  await Promise.resolve();
  base = "r3";
  handleEvent(useStore.getState, set, { type: "file-changed", revision: "r3", ok: true });
  const release = held.get("nickel");
  held.delete("nickel");
  release?.();
  await switching;
  assert(s().variantPicks.join() === "nickel" && s().model?.baseRevision === "r3", "the new house catches up");

  // Back to as drawn: a selection the house lacks is dropped, and editing returns.
  await s().showVariants(["brick"]);
  set({ selection: { kind: "wall", uid: "W-BRICK" } });
  await s().showVariants([]);
  assert(s().selection.uid === null && s().client === drawn && canEnterEdit(s()), "as drawn again, editable");

  // The server comes back on a house without these picks: the base house, not an error that stays.
  const toasts: string[] = [];
  set({ toast: (message: string) => { toasts.push(message); } });
  const other = { ...house("r4", [], ["W9"]), variants: { areas: [], declared: [], picks: [], notes: [] } } as unknown as Model;
  const otherDrawn = { getModel: async () => other, withPicks: () => gone } as unknown as EngineClient;
  const gone = { getModel: async () => { throw new EngineError("no variant named 'nickel'", 400); },
    withPicks: () => otherDrawn } as unknown as EngineClient;
  set({ client: gone, variantPicks: ["nickel"] });
  await s().reloadIfStale("r4");
  assert(s().variantPicks.length === 0 && s().client === otherDrawn && s().model?.revision === "r4", "back to the base house");
  assert(s().variantError === null && toasts.length === 1, "said once, not left on screen");

  const params = viewParamsFor({ ...s(), variantPicks: ["brick", "nickel"] });
  assert(params.includes("variants=brick,nickel"), params);
  assert(picksFromSearch(mergeSearch("?variants=grass&x=1", params)).join() === "brick,nickel", "the URL round-trips");

  useStore.setState(before, true);
  console.log("Variant store tests passed.");
}
