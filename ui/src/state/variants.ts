// The options picker's state: which variants are on screen, the switch in flight, and prices.
//
// A switch fetches the whole other house first and then swaps picks, model and client in one
// store update, so no panel ever mixes two houses. Until it lands (or if it fails) the house on
// screen stays. Only the engine served over HTTP builds variants; elsewhere there is no picker.
import type { StateCreator } from "zustand";
import type { EngineClient, EngineEvent } from "../engine/EngineClient";
import { buildFailureOf } from "../model/buildFailure";
import { normalizeFindings, withNormalizedFindings } from "../model/findings";
import { defaultStorey } from "../model/levels";
import type { Model, Variant, VariantPrices } from "../model/types";
import { locateUid } from "./locate";
import type { StoreState } from "./store";

export interface VariantsSlice {
  /** The variants on screen; empty is the house as drawn. */
  variantPicks: string[];
  /** The picks being built, while the current house stays up. */
  variantPending: string[] | null;
  /** The last switch or refresh that failed, and the picks it was for. */
  variantError: { picks: string[]; message: string } | null;
  variantPrices: VariantPrices | null;
  /** Choose one option for its area (null: as drawn), keeping the other areas' picks. */
  pickVariant: (area: string, name: string | null) => Promise<void>;
  /** Show exactly these picks. The latest call wins; an earlier one is aborted. */
  showVariants: (picks: string[]) => Promise<void>;
  dismissVariantError: () => void;
  loadVariantPrices: () => Promise<void>;
  priceVariants: () => Promise<void>;
}

/** What opening another house resets. */
export const noVariants = () => ({
  variantPicks: [] as string[], variantPending: null, variantError: null, variantPrices: null,
});

/** The base house's revision, which is what the server's events and writes speak of. */
export function drawnRevision(model: Pick<Model, "revision" | "baseRevision"> | null | undefined): string | undefined {
  return model?.baseRevision ?? model?.revision;
}

/** The client that reads the house as drawn: one object for a server, whatever is picked. */
export const drawnClient = (client: EngineClient): EngineClient => client.withPicks?.([]) ?? client;

/** True when this house has something to pick and an engine that can build it. */
export function hasOptions(state: Pick<StoreState, "client" | "model" | "variantPicks" | "offline">): boolean {
  if (state.offline || !state.client.withPicks) return false;
  return state.variantPicks.length > 0 || !!state.model?.variants?.error
    || (state.model?.variants?.declared ?? []).some((v) => v.area !== null);
}

/** A declared variant's label, or its name when the catalog does not know it. */
export function variantLabel(model: Model | null, name: string): string {
  return declared(model).find((v) => v.name === name)?.label ?? name;
}

const declared = (model: Model | null): Variant[] => model?.variants?.declared ?? [];

/** `picks` with `area`'s choice replaced, in the catalog's area order. */
export function picksWith(model: Model | null, picks: string[], area: string, name: string | null): string[] {
  const areaOf = new Map(declared(model).map((v) => [v.name, v.area]));
  const next = picks.filter((p) => areaOf.get(p) !== area);
  if (name) next.push(name);
  const order = (model?.variants?.areas ?? []).map((a) => a.name);
  return next.sort((a, b) => order.indexOf(areaOf.get(a) ?? "") - order.indexOf(areaOf.get(b) ?? ""));
}

const samePicks = (a: string[], b: string[]) => a.join() === b.join();

let running: AbortController | null = null;
// A base event that arrived for the house still on screen while a switch was running: the house
// that lands may already be behind it.
let missedRevision: string | null = null;
export const noteMissedRevision = (revision: string | undefined) => {
  if (running && revision !== undefined) missedRevision = revision;
};

// A variant's checks can land while its model is still downloading.
let earlyChecks: Extract<EngineEvent, { type: "checks" }> | null = null;

/** Findings for a variant on screen are patched in; for any other they are nobody's news, but
 *  kept in case that variant is the one still on its way. */
export function foldVariantChecks(
  get: () => StoreState, set: (partial: Partial<StoreState>) => void,
  e: Extract<EngineEvent, { type: "checks" }>,
): void {
  const model = get().model;
  if (model?.revision === e.revision) set({ model: withChecks(model, e) });
  else earlyChecks = e;
}

export const withChecks = (model: Model, e: Extract<EngineEvent, { type: "checks" }>): Model => ({
  ...model, findings: normalizeFindings(e.findings, model), ok: e.ok, notRun: e.notRun, checksPending: false,
});

/** A fetched model ready for the store, with any checks that beat it home. */
export function arrived(model: Model): Model {
  const ready = withNormalizedFindings(model);
  const checks = earlyChecks;
  return checks && checks.revision === model.revision && model.checksPending
    ? withChecks(ready, checks) : ready;
}

/** Picks the served house does not declare: an old link, or a server restarted on another house. */
export function dropUnknownPicks(get: () => StoreState, set: (partial: Partial<StoreState>) => void): void {
  const { model, variantError, variantPicks } = get();
  if (!variantError || variantPicks.length || !model?.variants || model.variants.error) return;
  const names = new Set(declared(model).map((v) => v.name));
  const unknown = variantError.picks.filter((p) => !names.has(p));
  if (!unknown.length) return;
  set({ variantError: null });
  get().toast(`Showing the base house: it has no variant ${unknown.join(", ")}`);
}

export const createVariantsSlice: StateCreator<StoreState, [], [], VariantsSlice> = (set, get) => ({
  ...noVariants(),

  // Built on the pending picks, so two quick clicks in different areas both count.
  pickVariant: (area, name) => {
    const { model, variantPending, variantPicks } = get();
    return get().showVariants(picksWith(model, variantPending ?? variantPicks, area, name));
  },

  showVariants: async (picks) => {
    running?.abort();
    running = null;
    if (samePicks(picks, get().variantPicks) && get().model) {
      set({ variantPending: null, variantError: null });
      const missed = missedRevision;
      missedRevision = null;
      if (missed) await get().reloadIfStale(missed);
      return;
    }
    const from = get().client;
    const client = from.withPicks?.(picks);
    if (!client) return;
    const mine = new AbortController();
    running = mine;
    missedRevision = null;
    set({ variantPending: picks, variantError: null });
    try {
      const model = await client.getModel(mine.signal);
      if (running !== mine) return;
      const failure = buildFailureOf(model);
      if (failure) {
        throw new Error(`The base house does not build: ${failure.errors[0]?.message ?? "see the terminal"}`);
      }
      running = null;
      if (get().client !== from) return; // another house was opened meanwhile
      show(client, picks, arrived(model));
      const missed = missedRevision;
      missedRevision = null;
      if (missed && missed !== drawnRevision(model)) await get().reloadIfStale(missed);
    } catch (err) {
      if (running !== mine && mine.signal.aborted) return;
      running = null;
      if (get().client !== from) return;
      set({ variantPending: null, variantError: { picks, message: (err as Error).message } });
      const missed = missedRevision;
      missedRevision = null;
      if (missed && get().model) await get().reloadIfStale(missed);
    }

    function show(next: EngineClient, shown: string[], model: Model): void {
      const { selection, activeStorey, setEditing, toast } = get();
      if (shown.length && get().editing) setEditing(false);
      const lost = selection.uid !== null && locateUid(model, selection.uid) === null;
      const has = (m: Model | null) => !!m?.storeys.some((s) => s.tag === activeStorey);
      const storeyGone = activeStorey === null || (has(get().model) && !has(model));
      set({
        client: next, model, variantPicks: shown, variantPending: null, variantError: null,
        buildFailure: null, engineReady: true, loading: false, error: null, conflict: null,
        pendingTransforms: {}, hoverUid: null,
        activeStorey: storeyGone ? defaultStorey(model) : activeStorey,
        ...(lost ? { selection: { kind: null, uid: null } } : {}),
      });
      if (lost) toast("What was selected is not in this version of the house");
    }
  },

  dismissVariantError: () => set({ variantError: null }),

  loadVariantPrices: async () => {
    const read = get().client.getVariantPrices?.();
    if (!read) return;
    try {
      const variantPrices = await read;
      set({ variantPrices });
    } catch (err) {
      get().toast((err as Error).message, "error");
    }
  },

  priceVariants: async () => {
    const { client, variantPrices } = get();
    set({ variantPrices: { results: null, ...variantPrices, running: true, error: null } });
    try {
      await client.priceVariants?.(); // the `variant-costs` event says when it is done
    } catch (err) {
      set({ variantPrices });
      get().toast((err as Error).message, "error");
    }
  },
});
