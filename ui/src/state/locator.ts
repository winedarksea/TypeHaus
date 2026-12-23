// The locator: take the user to one or more elements and bring them back. A jump fits the
// elements' own bounds in the unobstructed part of the active pane (the plan consumes
// `planFocus` in plan/usePanZoom.ts; the 3D panel consumes `frame3DRequest`), switches storey,
// reveals a chip or 3D level that hides them, and pushes the prior view so Back restores it.
import type { StateCreator } from "zustand";
import type { StoreState } from "./store";
import type { Selection, ViewTransform } from "./vocabulary";
import type { PanelId } from "./panels";
import { locateUid } from "./locate";
import { hidingKey } from "./locatorVisibility";
import { planBoundsOf, type PlanBounds } from "../model/elementBounds";
import { level3dKey, levels3dOf, levelsOf, ROOF_LEVEL_KEY } from "../model/levels";
import { visibilityKeyLabel, type VisibilityKey } from "../model/tradeVisibility";
import { breakpointForWidth } from "../theme/breakpoints";

/** What one jump changed, and what it changed it from — Back undoes exactly that, so a chip
 *  or view mode the user toggled after the jump is left alone. */
export interface ViewSnapshot {
  activeStorey: string | null;
  view: ViewTransform;
  selection: Selection;
  closedPanel: PanelId | null; // the sheet a phone jump closed
  revealed: VisibilityKey[]; // chips the jump turned on
  unhiddenLevel: string | null; // the 3D level the jump showed
}

const MAX_HISTORY = 12;

export interface LocatorSlice {
  /** A fit (bounds) or a restored transform (view) the plan has yet to apply; it clears it.
   *  While one is pending the plan skips its once-per-storey fit, which would undo it. */
  planFocus: { seq: number; bounds?: PlanBounds; view?: ViewTransform } | null;
  clearPlanFocus: () => void;
  /** A 3D frame request; the panel reports a miss through `toast`. */
  frame3DRequest: { uids: string[]; seq: number } | null;
  viewHistory: ViewSnapshot[];
  /** The issues list's scroll offset, kept here so Back lands where the reader left it. */
  issuesScrollTop: number;
  setIssuesScrollTop: (top: number) => void;
  /** Select, frame and remember. Returns false (after a toast) when nothing could be placed. */
  locateUids: (uids: readonly string[], what?: string) => boolean;
  zoomToUid: (uid: string) => void;
  goBack: () => void;
  clearViewHistory: () => void;
}

let focusSeq = 0;

export const createLocatorSlice: StateCreator<StoreState, [], [], LocatorSlice> = (set, get) => ({
  planFocus: null,
  clearPlanFocus: () => set({ planFocus: null }),
  frame3DRequest: null,
  viewHistory: [],
  issuesScrollTop: 0,
  setIssuesScrollTop: (issuesScrollTop) => set({ issuesScrollTop }),

  locateUids: (uids, what) => {
    const state = get();
    const model = state.model;
    if (!model) return false;
    const located = uids.map((uid) => ({ uid, hit: locateUid(model, uid) }))
      .filter((entry): entry is { uid: string; hit: NonNullable<typeof entry.hit> } => entry.hit !== null);
    if (!located.length) {
      state.toast(`${what ?? uids.join(", ")} has no geometry to show on the drawing`, "error");
      return false;
    }
    const placed = located.map((entry) => entry.uid);
    const filed = located.find((entry) => entry.hit.storey);
    const storey = filed?.hit.storey ?? state.activeStorey;

    // Reveal what a chip or a hidden 3D level would otherwise keep off screen, and say so.
    const revealed = [...new Set(placed.map((uid) => hidingKey(model, uid, state.visibleTrades))
      .filter((key): key is NonNullable<typeof key> => key !== null))];
    const shownOn = filed && storey ? level3dKey(model, filed.uid, storey) : storey;
    const level = shownOn ? levels3dOf(model).find((l) => l.storeys.includes(shownOn))?.key : undefined;
    const unhideLevel = state.viewMode !== "2d" && level && state.hiddenLevels.includes(level);

    const bounds = planBoundsOf(model, placed);
    // 2D only and nothing to fit: a jump would move nothing, so say so and leave no Back.
    if (!bounds && state.viewMode === "2d") {
      state.toast(`${what ?? located[0].hit.tag} has no plan position to show`, "error");
      return false;
    }
    // On a phone the issues sheet covers the drawing; Back reopens it where it was.
    const compact = typeof window !== "undefined" && breakpointForWidth(window.innerWidth) === "compact";
    const closedPanel = compact ? state.activePanel : null;
    const snapshot: ViewSnapshot = {
      activeStorey: state.activeStorey, view: state.view, selection: state.selection,
      closedPanel, revealed, unhiddenLevel: unhideLevel ? level ?? null : null,
    };
    const history = [...state.viewHistory, snapshot].slice(-MAX_HISTORY);
    const head = located[0];
    set({
      viewHistory: history,
      activeStorey: storey,
      selection: { kind: head.hit.kind, uid: head.uid },
      hoverUid: head.uid,
      ...(closedPanel ? { activePanel: null } : {}),
      ...(revealed.length ? {
        visibleTrades: { ...state.visibleTrades, ...Object.fromEntries(revealed.map((key) => [key, true])) },
      } : {}),
      ...(unhideLevel ? { hiddenLevels: state.hiddenLevels.filter((key) => key !== level) } : {}),
      planFocus: state.viewMode !== "3d" && bounds ? { bounds, seq: ++focusSeq } : null,
      frame3DRequest: state.viewMode !== "2d" ? { uids: placed, seq: ++focusSeq } : null,
    });
    if (revealed.length) {
      state.toast(`Showing ${revealed.map(visibilityKeyLabel).join(", ")} — Back hides ${revealed.length === 1 ? "it" : "them"} again`);
    }
    if (unhideLevel) state.toast(`Showing ${level === ROOF_LEVEL_KEY ? "the roof" : `level ${level}`} in 3D`);
    if (located.length < uids.length) {
      state.toast(`${uids.length - located.length} of ${uids.length} elements have no geometry to show`);
    }
    return true;
  },

  zoomToUid: (uid) => { get().locateUids([uid]); },

  goBack: () => {
    const state = get();
    const previous = state.viewHistory[state.viewHistory.length - 1];
    if (!previous) return;
    const model = state.model;
    // A reload since the jump may have removed the element or the storey: keep what still exists.
    const selectionLives = !previous.selection.uid || (model && locateUid(model, previous.selection.uid));
    const storeyLives = !previous.activeStorey || model?.storeys.some((s) => s.tag === previous.activeStorey)
      || (model && levelsOf(model).some((l) => l.key === previous.activeStorey));
    set({
      viewHistory: state.viewHistory.slice(0, -1), hoverUid: null, frame3DRequest: null,
      selection: selectionLives ? previous.selection : { kind: null, uid: null },
      ...(storeyLives ? { activeStorey: previous.activeStorey } : {}),
      ...(previous.closedPanel && !state.activePanel ? { activePanel: previous.closedPanel } : {}),
      ...(previous.revealed.length ? { visibleTrades: { ...state.visibleTrades,
        ...Object.fromEntries(previous.revealed.map((key) => [key, false])) } } : {}),
      ...(previous.unhiddenLevel && !state.hiddenLevels.includes(previous.unhiddenLevel)
        ? { hiddenLevels: [...state.hiddenLevels, previous.unhiddenLevel] } : {}),
      planFocus: state.viewMode !== "3d" ? { view: previous.view, seq: ++focusSeq } : null,
    });
  },

  clearViewHistory: () => set({ viewHistory: [] }),
});
