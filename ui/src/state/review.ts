// The review loop's client state (plans/frontend-design-review.md §5): the baseline comparison
// from GET /review/changes, the reviewer's per-row decisions, the focused row, and the one-shot
// "Model updated · Review changes" notice for an edit made outside this browser.
import type { StateCreator } from "zustand";
import type { StoreState } from "./store";
import type { ReviewChange, ReviewChanges, ReviewChangesPayload } from "../engine/reviewTypes";
import { EngineError } from "../engine/EngineClient";
import {
  decisionsStorageKey, evidenceHash, loadDecisions, pruneOtherBaselines, retainDecisions, saveDecisions,
  type ReviewDecisions, type ReviewStatus,
} from "../model/reviewDecisions";
import { changeBounds, rowKey } from "../model/reviewRows";
import { locateUid } from "./locate";
import { breakpointForWidth } from "../theme/breakpoints";

// One fetch per burst: a save fires file-changed, build and checks within a second or two.
const REVIEW_REFRESH_DEBOUNCE_MS = 600;
// ...but a steady stream of events must not starve it.
const REVIEW_REFRESH_MAX_WAIT_MS = 3000;
// A point device has no extent; frame at least this much plan around it.
const MIN_FOCUS_SPAN_M = 1.5;

export interface ReviewSlice {
  /** null until fetched; `{baseline: null}` means no baseline, never "no changes". */
  reviewChanges: ReviewChangesPayload | null;
  reviewLoading: boolean;
  reviewError: string | null;
  /** The last error was a 409 for an unreadable baseline file (not a model that fails to load). */
  reviewBaselineUnreadable: boolean;
  /** The offline engine has no baseline file to compare against. */
  reviewUnavailable: boolean;
  /** POST /review/baseline in flight (it waits for running checks). */
  reviewMarking: boolean;
  reviewDecisions: ReviewDecisions;
  /** rowKey of the focused change: the overlay draws it and Previous / Next start from it. */
  reviewFocus: string | null;
  reviewNotice: boolean;
  refreshReview: () => Promise<void>;
  /** Debounced refresh; `external` marks it as following an edit made outside this browser. */
  scheduleReviewRefresh: (external?: boolean) => void;
  markReviewed: (label: string | null) => Promise<boolean>;
  stopReviewTracking: () => Promise<void>;
  setReviewDecision: (change: ReviewChange, status: ReviewStatus, note?: string) => void;
  focusReviewChange: (change: ReviewChange | null) => void;
  dismissReviewNotice: () => void;
}

export const hasBaseline = (payload: ReviewChangesPayload | null): payload is ReviewChanges =>
  !!payload && payload.baseline !== null;

// Module state, reset with the house (resetReview): a debounce timer, one fetch in flight plus
// a dirty flag (an event during it re-runs once), and the fetch number after which an outside
// edit happened — only a fetch that STARTED after it may announce it.
let refreshTimer: ReturnType<typeof setTimeout> | null = null;
let burstStartedAt: number | null = null;
let inflight: Promise<void> | null = null;
let dirty = false;
let fetchCount = 0;
let externalAfter: number | null = null;
let epoch = 0;

/** Forget everything about the previous house; returns the slice's initial state. */
export function resetReview(): Partial<ReviewSlice> {
  if (refreshTimer) clearTimeout(refreshTimer);
  refreshTimer = null;
  burstStartedAt = null;
  inflight = null;
  dirty = false;
  externalAfter = null;
  epoch += 1;
  return { reviewChanges: null, reviewLoading: false, reviewError: null, reviewBaselineUnreadable: false,
    reviewUnavailable: false, reviewMarking: false, reviewDecisions: {}, reviewFocus: null, reviewNotice: false };
}

const signature = (payload: ReviewChangesPayload | null) => hasBaseline(payload)
  ? `${payload.baseline.baseline_id}|${payload.current.source_hash}|${payload.current.output_hash}` : null;

function storageKeyOf(payload: ReviewChanges): string {
  return decisionsStorageKey(payload.baseline.house, payload.baseline.baseline_id);
}

// review_api.py answers an unreadable baseline file with 409 and a model that does not load
// with 503; only the first is fixed by deleting the baseline.
const isUnreadableBaseline = (err: unknown): boolean =>
  err instanceof EngineError && err.status === 409;

function padded([minX, minY, maxX, maxY]: [number, number, number, number]): [number, number, number, number] {
  const padX = Math.max(0, MIN_FOCUS_SPAN_M - (maxX - minX)) / 2;
  const padY = Math.max(0, MIN_FOCUS_SPAN_M - (maxY - minY)) / 2;
  return [minX - padX, minY - padY, maxX + padX, maxY + padY];
}

export const createReviewSlice: StateCreator<StoreState, [], [], ReviewSlice> = (set, get, api) => {
  // Events missed while the socket was down (a CLI `haus review mark` sends none anyway).
  api.subscribe((state, prev) => {
    // Not the first connect: init fetches then, and reviewChanges is still null.
    if (state.connected && !prev.connected && state.client === prev.client && state.reviewChanges !== null) {
      state.scheduleReviewRefresh();
    }
  });

  const fetchOnce = async () => {
    const { client, offline } = get();
    if (offline) {
      set({ reviewUnavailable: true, reviewChanges: null, reviewLoading: false });
      return;
    }
    const started = epoch;
    const number = ++fetchCount;
    set({ reviewLoading: true, reviewUnavailable: false });
    try {
      const payload = await client.getReviewChanges();
      if (started !== epoch || get().client !== client) return;
      const previous = get().reviewChanges;
      let reviewDecisions: ReviewDecisions = {};
      if (hasBaseline(payload)) {
        const key = storageKeyOf(payload);
        if (!hasBaseline(previous) || previous.baseline.baseline_id !== payload.baseline.baseline_id) {
          pruneOtherBaselines(payload.baseline.house, payload.baseline.baseline_id);
        }
        reviewDecisions = retainDecisions(loadDecisions(key), payload.changes);
        saveDecisions(key, reviewDecisions);
      }
      // Announce an outside edit once, and only if it actually moved the comparison.
      const sawExternal = externalAfter !== null && number > externalAfter;
      if (sawExternal) externalAfter = null;
      const announce = sawExternal && hasBaseline(payload) && signature(payload) !== signature(previous);
      set({ reviewChanges: payload, reviewDecisions, reviewLoading: false, reviewError: null,
        reviewBaselineUnreadable: false, ...(announce && get().activePanel !== "changes" ? { reviewNotice: true } : {}) });
    } catch (err) {
      if (started === epoch) {
        set({ reviewLoading: false, reviewError: (err as Error).message,
          reviewBaselineUnreadable: isUnreadableBaseline(err) });
      }
    }
  };

  return {
    reviewChanges: null,
    reviewLoading: false,
    reviewError: null,
    reviewBaselineUnreadable: false,
    reviewUnavailable: false,
    reviewMarking: false,
    reviewDecisions: {},
    reviewFocus: null,
    reviewNotice: false,

    refreshReview: () => {
      if (inflight) {
        dirty = true;
        return inflight;
      }
      const started = epoch;
      const run = (async () => {
        do {
          dirty = false;
          await fetchOnce();
        } while (dirty && started === epoch);
      })().finally(() => {
        if (inflight === run) inflight = null;
      });
      inflight = run;
      return run;
    },

    scheduleReviewRefresh: (external = false) => {
      if (get().offline) return;
      if (external && externalAfter === null) externalAfter = fetchCount;
      const now = Date.now();
      burstStartedAt ??= now;
      if (refreshTimer) clearTimeout(refreshTimer);
      const wait = Math.min(REVIEW_REFRESH_DEBOUNCE_MS, Math.max(0, burstStartedAt + REVIEW_REFRESH_MAX_WAIT_MS - now));
      refreshTimer = setTimeout(() => {
        refreshTimer = null;
        burstStartedAt = null;
        void get().refreshReview();
      }, wait);
    },

    markReviewed: async (label) => {
      if (get().reviewMarking) return false;
      const started = epoch;
      set({ reviewMarking: true });
      try {
        await get().client.markReviewed({ label: label ?? undefined });
        if (started !== epoch) return false; // the house changed under the POST
        set({ reviewMarking: false, reviewFocus: null, reviewNotice: false });
        await get().refreshReview();
        return true;
      } catch (err) {
        if (started !== epoch) return false;
        set({ reviewMarking: false });
        get().toast(`Could not save the baseline: ${(err as Error).message}`, "error");
        return false;
      }
    },

    stopReviewTracking: async () => {
      // An unreadable baseline has no id here: with none left, every stored baseline is dead.
      const prior = get().reviewChanges;
      const house = hasBaseline(prior) ? prior.baseline.house : get().project?.name || null;
      const started = epoch;
      try {
        await get().client.clearReviewBaseline();
        set({ reviewFocus: null, reviewNotice: false });
        // After the refresh, so a fetch in flight across the DELETE cannot re-save them.
        await get().refreshReview();
        if (house && started === epoch) pruneOtherBaselines(house, null);
      } catch (err) {
        get().toast(`Could not remove the baseline: ${(err as Error).message}`, "error");
      }
    },

    setReviewDecision: (change, status, note) => {
      const payload = get().reviewChanges;
      if (!hasBaseline(payload)) return;
      const key = evidenceHash(change);
      const next = { ...get().reviewDecisions };
      if (status === "unreviewed") delete next[key];
      else next[key] = note ? { status, note } : { status };
      saveDecisions(storageKeyOf(payload), next);
      set({ reviewDecisions: next });
    },

    // Frames old and new together; a deleted row has only its old bounds to show.
    focusReviewChange: (change) => {
      if (!change) {
        set({ reviewFocus: null });
        return;
      }
      const state = get();
      const model = state.model;
      const live = change.kind !== "deleted" && model !== null && locateUid(model, change.uid) !== null;
      set({ reviewFocus: rowKey(change) });
      if (live) state.locateUids([change.uid], change.tag);
      // Like the locator: on a phone the sheet covers the drawing, and the stepper pill takes over.
      else set({ selection: { kind: null, uid: null }, activeStorey: change.storey ?? state.activeStorey,
        ...(breakpointForWidth(window.innerWidth) === "compact" ? { activePanel: null } : {}) });
      const bounds = changeBounds(change);
      if (bounds && get().viewMode !== "3d") set({ planFocus: { bounds: padded(bounds), seq: Date.now() } });
    },

    dismissReviewNotice: () => set({ reviewNotice: false }),
  };
};
