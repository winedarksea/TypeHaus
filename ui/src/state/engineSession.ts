// The engine session: opening a house (init, the offline engine, the PWA's bundled house),
// fetching the model (reload, reloadIfStale) and folding the WebSocket's pushed events back
// into the store (handleEvent). Split out of store.ts; the state these write lives there.
import type { StateCreator } from "zustand";
import { EngineError, type EngineClient, type EngineEvent } from "../engine/EngineClient";
import { PyodideEngineClient } from "../engine/PyodideEngineClient";
import { pickHouseDirectory, type OpenedHouse } from "../engine/openHouse";
import { createBundledClient } from "../engine/bundledClient";
import { buildFailureOf } from "../model/buildFailure";
import { withNormalizedFindings } from "../model/findings";
import { defaultStorey } from "../model/levels";
import type { StoreState } from "./store";
import { markSavedIfDrained } from "./mutations";
import { resetReview } from "./review";
import { emptySessionEdits, hasSessionEdits } from "./sessionEdits";
import {
  arrived, drawnClient, drawnRevision, dropUnknownPicks, foldVariantChecks, noteMissedRevision, noVariants, withChecks,
} from "./variants";
import { picksFromSearch } from "./viewUrl";
import { houseFromSearch, houseHref, PWA_STANDALONE } from "./houseUrl";

export interface EngineSessionActions {
  init: () => Promise<void>;
  retryEngine: () => Promise<void>;
  reload: () => Promise<void>;
  // Revision-deduped reload: skips the fetch when the model already matches `revision`,
  // and coalesces the mutation-action reload with the WS-echo reload into one GET /model.
  reloadIfStale: (revision?: string) => Promise<void>;
  openOfflineHouse: () => Promise<void>;
  /** Standalone PWA: reopen the page on another bundled house (→ houseUrl.ts). */
  switchHouse: (id: string) => void;
}

let unsubscribeEvents: (() => void) | null = null;

// The folder the user picked, kept so a retry reopens it. Null while a bundled house is open.
let pickedHouse: OpenedHouse | null = null;

/** In-browser edits live only in this tab: leaving the house drops them, so ask first. */
function confirmDropEdits(get: () => StoreState): boolean {
  return !get().offline || !hasSessionEdits(get().sessionEdits) || window.confirm(
    "Your edits to this house are only in this tab and will be lost. Open the other house?");
}

/** Stop the in-browser engine a new house is about to replace. */
function closeOfflineClient(get: () => StoreState): void {
  unsubscribeEvents?.();
  unsubscribeEvents = null;
  const { client } = get();
  if (client instanceof PyodideEngineClient) client.dispose();
}

// One in-flight GET /model at a time, tagged with the revision it targets. A second caller
// asking for the same (or an already-loaded) revision rides the existing promise instead of
// firing a duplicate fetch — this is what collapses the old action+WS double reload (1a).
let inflightReload: { client: EngineClient; revision: string | null; promise: Promise<void> } | null = null;

export const createEngineSessionSlice: StateCreator<StoreState, [], [], EngineSessionActions> = (
  set, get,
) => ({
  init: async () => {
    // Standalone PWA first boot: replace the default HttpEngineClient with the offline pyodide
    // engine seeded with the bundled house the URL names, so new visitors get a working editor with no
    // server and no folder pick.
    if (PWA_STANDALONE && !get().offline) {
      // Both fetches begin before the worker starts loading Pyodide. A late snapshot cannot
      // replace an engine model; this also lets a failed snapshot fall through silently.
      const house = houseFromSearch(window.location.search);
      const previewClient = createBundledClient(house.id, (model, client) => {
        if (!get().engineReady && get().client === client) {
          set((state) => ({ model: withNormalizedFindings(model), loading: false, activeStorey: state.activeStorey ??
            defaultStorey(model) }));
        }
      });
      set({
        client: previewClient,
        offline: true,
        offlineHouse: house.label,
        bundledHouse: house.id,
        loading: true,
        engineReady: false,
      });
    }
    const { client } = get();
    set({ sessionEdits: emptySessionEdits(), pendingTransforms: {}, saveState: "idle", savedRevision: null,
      viewHistory: [], ...resetReview() });
    unsubscribeEvents?.();
    let wasUp = false;
    unsubscribeEvents = client.events(
      (e) => handleEvent(get, set, e),
      (up) => {
        set({ connected: up });
        // Not the first connect, unless the fetches below already failed.
        if (up && !get().offline && (wasUp || get().error !== null)) void get().resync();
        wasUp ||= up;
      },
    );
    set({ project: null });
    void client.getProject().then((project) => {
      if (drawnClient(get().client) === drawnClient(client)) set({ project });
    }).catch(() => undefined);
    if (!client.withPicks) set(noVariants());
    // A link that names options opens on them; if they do not build, on the base house.
    const linked = client.withPicks && !get().model ? picksFromSearch(window.location.search) : [];
    if (linked.length) await get().showVariants(linked);
    if (!linked.length || !get().model) await get().reload();
    dropUnknownPicks(get, set);
    void get().refreshReview();
  },

  retryEngine: async () => {
    if (!PWA_STANDALONE) return get().reload();
    closeOfflineClient(get);
    const client = pickedHouse
      ? new PyodideEngineClient(pickedHouse.files, null)
      : createBundledClient(houseFromSearch(window.location.search).id);
    set({ client, engineReady: false, error: null, loading: true });
    await get().init();
  },

  // Switch to the offline in-browser engine: pick a house folder via the File System
  // Access API and run the pyodide EngineClient. No server required.
  openOfflineHouse: async () => {
    try {
      const opened = await pickHouseDirectory();
      if (!opened) return; // user cancelled
      // After the picker: it needs the click's activation, which a dialog would outlast.
      if (!confirmDropEdits(get)) return;
      closeOfflineClient(get);
      pickedHouse = opened;
      const client = new PyodideEngineClient(opened.files, null);
      window.history.replaceState(
        window.history.state, "", houseHref(window.location.href, null));
      set({
        client,
        offline: true,
        offlineHouse: opened.name,
        bundledHouse: null,
        connected: false,
        loading: true,
        engineReady: false,
        error: null,
        model: null,
        ...noVariants(),
        buildFailure: null,
        // Everything that names something inside the house just closed.
        activeStorey: null,
        selection: { kind: null, uid: null },
        hoverUid: null,
        hiddenLevels: [],
        rebarSets: null,
        documentsSelection: { sheet: null, note: null },
        sheetLevelHint: null,
        conflict: null,
      });
      await get().init();
    } catch (err) {
      get().toast((err as Error).message, "error");
    }
  },

  switchHouse: (id) => {
    if (confirmDropEdits(get)) window.location.assign(houseHref(window.location.href, id));
  },

  reload: async () => {
    const { client } = get();
    set({ loading: true, error: null });
    try {
      const model = await client.getModel();
      if (get().client !== client) return;
      const prev = get();
      const buildFailure = buildFailureOf(model);
      if (buildFailure) {
        // Whatever model is on screen stays: the last good one beats an empty canvas.
        set({ buildFailure, loading: false, conflict: null, pendingTransforms: {} });
        return;
      }
      set({
        model: arrived(model),
        variantError: get().variantPicks.length ? null : prev.variantError,
        buildFailure: null,
        loading: false,
        engineReady: true,
        conflict: null,
        activeStorey: prev.activeStorey ?? defaultStorey(model),
      });
    } catch (err) {
      if (get().client !== client) return;
      const { message } = err as Error;
      const picks = get().variantPicks;
      // The server knows no such picks (edited out, or it now serves another house): to the base.
      if (picks.length && err instanceof EngineError && err.status === 400) {
        set({ client: drawnClient(client), variantPicks: [], variantPending: null,
          variantError: { picks, message } });
        await get().reload();
        dropUnknownPicks(get, set);
        return;
      }
      // The variant stopped building (the base house may be fine): the last good view stays.
      if (picks.length && err instanceof EngineError && err.status < 500) {
        set({ loading: false, variantError: { picks, message } });
      } else set({ loading: false, error: message });
    }
  },

  reloadIfStale: (revision) => {
    // Already showing this exact revision and nothing in flight → nothing to do.
    // The server speaks of the base house's revision, which a variant's model also carries.
    noteMissedRevision(revision);
    const { client } = get();
    const current = get().buildFailure?.revision ?? drawnRevision(get().model);
    if (revision !== undefined && current === revision && inflightReload?.client !== client) {
      return Promise.resolve();
    }
    // A fetch targeting this revision (or an untargeted one) is already running → join it.
    if (
      inflightReload?.client === client &&
      (revision === undefined || inflightReload.revision === revision ||
        inflightReload.revision === null)
    ) {
      return inflightReload.promise;
    }
    const promise = get()
      .reload()
      .finally(() => {
        if (inflightReload?.promise === promise) inflightReload = null;
      });
    inflightReload = { client, revision: revision ?? null, promise };
    return promise;
  },
});

// Exported for the event-handling suite: the writeback-failed path has no other seam.
export function handleEvent(
  get: () => StoreState,
  set: (partial: Partial<StoreState>) => void,
  e: EngineEvent,
): void {
  switch (e.type) {
    case "file-changed": {
      // External VSCode/Claude edit. If the user has no pending local edit, hot-reload
      // silently; the conflict banner is reserved for the 409 precondition path (#30).
      void get().reloadIfStale(e.revision);
      // Only an outside edit is announced; a floor add or underlay save from a tab is not.
      get().scheduleReviewRefresh((e.origin ?? "external") === "external");
      // tasks.toml and inspections.toml are hand-editable and watched, so an owner editing
      // them in the terminal has to move the board in the browser on the same event.
      if (get().surface === "site") void get().loadSite();
      break;
    }
    case "writeback-failed": {
      // The engine already reverted to source truth; reload so the canvas matches, and say
      // why the edit disappeared instead of hot-reloading it away silently. Overlays go too:
      // they show edits that are no longer true.
      set({ writebackFailure: e.detail, saveState: "failed", pendingTransforms: {} });
      void get().reloadIfStale(e.revision).then(() => markSavedIfDrained(get, set));
      break;
    }
    case "saved": {
      set({ savedRevision: e.revision });
      markSavedIfDrained(get, set);
      // The server bumps the revision when a writeback gives new elements their source; the
      // chip can only settle once that reload lands.
      void get().reloadIfStale(e.revision).then(() => markSavedIfDrained(get, set));
      break;
    }
    case "variant-costs":
      void get().loadVariantPrices();
      break;
    case "checks": {
      if (e.variants) {
        foldVariantChecks(get, set, e);
        break;
      }
      // Same revision → patch the findings in place (no reload, no 3D rebuild); otherwise
      // the model is behind and a fetch brings findings with it.
      const model = get().model;
      if (model && model.revision === e.revision) {
        set({ model: withChecks(model, e) });
      } else {
        void get().reloadIfStale(e.revision);
      }
      get().scheduleReviewRefresh(); // finding deltas wait on the check tier
      break;
    }
    case "review-baseline":
      get().scheduleReviewRefresh();
      break;
    case "patched":
    case "build":
    case "undo":
    case "redo":
      // Our own mutation already kicked a reloadIfStale keyed on this same revision, so this
      // echo joins that in-flight fetch (no double GET); for other tabs it fetches fresh (1a).
      void get().reloadIfStale(e.revision);
      // A rebuild re-derives every visit and every finding behind a blocker.
      if (get().surface === "site") void get().loadSite();
      if (e.type === "build") get().scheduleReviewRefresh();
      break;
  }
  set({});
}
