// The single zustand store. Holds the last-loaded model.json, view transform, selection,
// tool state, and the EngineClient wiring. Components read slices from here; all mutations
// go out through the client and come back as a fresh model on the next push (→ 21 editing
// loop: render → edit → patch → rebuild → WebSocket push → re-render).
//
// Three neighbours carry pieces of this: state/vocabulary.ts holds the enumerations and
// small records (Tool, Trade, SelectionKind, Selection, Toast…), state/locate.ts the pure
// uid → element lookup and the finding filters, and state/mutations.ts every action that
// writes through the EngineClient. The first two are importable without pulling in an
// EngineClient, which is why they are not re-exported from here. state/engineSession.ts
// opens the house, fetches the model and folds pushed engine events in.

import { create } from "zustand";
import type { EngineClient, ProjectInfo } from "../engine/EngineClient";
import { HttpEngineClient } from "../engine/HttpEngineClient";
import type { Model, RebarSet, Severity } from "../model/types";
import type { BuildFailure } from "../model/buildFailure";
import {
  allVisibleTrades, defaultVisibleTrades, onlyTrades, type VisibilityKey, type VisibleTrades,
} from "../model/tradeVisibility";
import type { PanelId } from "./panels";
import { createMutationActions, type MutationActions } from "./mutations";
import { createEngineRestartSlice, type EngineRestartSlice } from "./engineRestart";
import { createEngineSessionSlice, type EngineSessionActions } from "./engineSession";
import { createSiteSlice, type SiteSlice } from "./site";
import { createSiteNavSlice, type SiteNavSlice } from "./siteNav";
import { createPendingSlice, type PendingSlice } from "./pending";
import { createPlacementSlice, type PlacementSlice } from "./placement";
import { createReaderViewSlice, type ReaderViewSlice } from "./readerView";
import { canEdit, createEditModeSlice, EDIT_TOOLS, type EditModeSlice } from "./editMode";
import { createLocatorSlice, type LocatorSlice } from "./locator";
import { createPlanOverlaysSlice, type PlanOverlaysSlice } from "./planOverlays";
import { createVariantsSlice, type VariantsSlice } from "./variants";
import { createReviewSlice, type ReviewSlice } from "./review";
import { markViewsDiscovered, viewsDiscovered } from "./viewsDiscovered";
import { emptySessionEdits, type SessionEdits } from "./sessionEdits";
import {
  DEFAULT_EARTH_OPACITY, DEFAULT_EARTH_TONE,
  type Conflict, type DetailView, type DocumentsTab, type EarthTone, type LabelMode, type Lens,
  type Selection,
  type RoomMode, type ThreeMode, type Toast, type Tool,
  type ViewMode, type ViewTransform, type Workspace,
} from "./vocabulary";

export interface StoreState
  extends MutationActions, SiteSlice, PendingSlice, PlacementSlice, ReaderViewSlice, EditModeSlice,
  LocatorSlice, SiteNavSlice, ReviewSlice, PlanOverlaysSlice, EngineSessionActions, EngineRestartSlice,
  VariantsSlice {
  client: EngineClient;
  offline: boolean; // true once running against the in-browser pyodide engine
  offlineHouse: string | null;
  // The bundled house that is open (→ engine/bundledHouses.mjs); null when served or a picked folder.
  bundledHouse: string | null;
  connected: boolean;
  loading: boolean;
  engineReady: boolean;
  model: Model | null;
  // The house's source does not build. `model`, when set, is then the last one that did.
  buildFailure: BuildFailure | null;
  error: string | null; // the engine could not be reached or answered with an error

  tool: Tool;
  subOperation: boolean; // true mid-draw (e.g. wall chain in progress) — drives Esc hierarchy
  drawAssembly: string | null; // ContextBar-selected wall assembly for new walls
  chainDraw: boolean; // keep the wall tool armed after each segment
  roomMode: RoomMode;
  roomOccupancy: string; // Occupancy enum value for rooms drawn by rectangle
  // One left-hand panel at a time. Replaced three independent booleans whose mutual
  // exclusion was only half-wired (Issues closed neither of the other two).
  activePanel: PanelId | null;
  viewsDiscovered: boolean; // Views opened once, ever: stops the rail pulse
  // Severity the issues drawer is narrowed to, or null for "everything". Set when a surface
  // opens the drawer *about* something specific (the load-error banner opens it on "error"),
  // so the user lands on the findings they were just told about instead of the whole list.
  issuesSeverityFilter: Severity | null;
  commandPaletteOpen: boolean; // ⌘K fuzzy command surface (Phase 4)
  recentCommands: string[]; // command ids, most-recent first (Phase 4)
  activeWorkspace: Workspace; // DESIGN / ANALYZE / DOCUMENT (Phase 6)
  workbench: "assembly" | "stair" | null; // focus-mode workbench for complex edits (Phase 7)
  activeLens: Lens; // building-science lens (Phase 9)
  preview3DOpen: boolean; // floating synchronized 3D preview over the 2D plan (Phase 10)
  viewMode: ViewMode;
  threeMode: ThreeMode;
  selection: Selection;
  hoverUid: string | null;
  activeStorey: string | null;
  view: ViewTransform;
  labelMode: LabelMode; // how much name text the 2D plan draws (rooms + objects; default hover)
  // One visibility model, read by both Canvas2D and Panel3D (→ model/visibility.ts): trades
  // answer "which discipline", layer groups answer "which band of the assembly".
  visibleTrades: VisibleTrades;
  // Level keys (→ model/levels.ts) whose storeys the 3D view hides. Empty = every level.
  hiddenLevels: string[];
  // The lazily fetched bars (→ engine/rebarCache.ts), for the Inspector to resolve a picked
  // bar. Null until the Rebar chip first turns on.
  rebarSets: RebarSet[] | null;
  setRebarSets: (sets: RebarSet[] | null) => void;
  // How solid the 3D site sheet is drawn, 0..1. Independent of `visibleTrades.earth`, which
  // is still what turns the ground off entirely: this only says how much of the basement the
  // ground you *are* showing lets through, from the translucent default up to real dirt.
  earthOpacity: number;
  // And what colour it is drawn in — bare-dirt brown by default, sod green when the site
  // rather than the building is the subject. Orthogonal to the opacity above.
  earthTone: EarthTone;
  // Tints devices, boxes and plates the highlight colour (→ three/electricalHighlight).
  electricalHighlight: boolean;
  detailView: DetailView; // assembly-details / BOM reader over the canvas
  // The Documents hub's own state. `readerOrigin` is why it is three fields and not one:
  // a reader opened FROM the hub has to go back to the hub, and a reader opened from the
  // canvas has to go back to the canvas — same reader, two Backs.
  documentsTab: DocumentsTab;
  documentsSelection: { sheet: string | null; note: string | null };
  readerOrigin: "canvas" | "documents";
  conflict: Conflict | null;
  // Set when the engine reports a queued source writeback failed: the edit the user saw
  // applied has been reverted to source truth, so this must be shown, not swallowed.
  writebackFailure: string | null;
  toasts: Toast[];
  // What this session changed (→ state/sessionEdits.ts); reset when a house is (re)opened.
  sessionEdits: SessionEdits;
  // GET /project: the house path and the engine's capabilities; null until fetched or on an
  // older server, and then controls that need a capability stay hidden.
  project: ProjectInfo | null;

  // actions
  setTool: (t: Tool) => void;
  setSubOperation: (v: boolean) => void;
  setDrawAssembly: (tag: string | null) => void;
  setChainDraw: (v: boolean) => void;
  setRoomMode: (mode: RoomMode) => void;
  setRoomOccupancy: (occupancy: string) => void;
  // Passing the id that is already active closes it, so a rail item toggles.
  setActivePanel: (panel: PanelId | null) => void;
  // Open (never toggle closed) the issues drawer, narrowed to `severity`.
  openIssues: (severity: Severity | null) => void;
  setCommandPaletteOpen: (v: boolean) => void;
  pushRecentCommand: (id: string) => void;
  setActiveWorkspace: (w: Workspace) => void;
  setWorkbench: (w: "assembly" | "stair" | null) => void;
  setActiveLens: (l: Lens) => void;
  setPreview3DOpen: (v: boolean) => void;
  setViewMode: (v: ViewMode) => void;
  setThreeMode: (m: ThreeMode) => void;
  setLabelMode: (v: LabelMode) => void;
  setTradeVisible: (key: VisibilityKey, visible: boolean) => void;
  // Several at once (a group header), and the isolation gesture: exactly these, nothing else.
  setTradesVisible: (keys: readonly VisibilityKey[], visible: boolean) => void;
  showOnlyTrades: (keys: readonly VisibilityKey[]) => void;
  toggleHiddenLevel: (key: string) => void;
  setHiddenLevels: (keys: readonly string[]) => void;
  showAllLevels: () => void;
  setEarthOpacity: (opacity: number) => void;
  setEarthTone: (tone: EarthTone) => void;
  setElectricalHighlight: (on: boolean) => void;
  showEverything: () => void; // one-tap escape from an over-filtered view
  setDetailView: (v: DetailView) => void;
  // Open the Documents hub, optionally straight onto a tab and a selection (a note's "on
  // sheet A-401" chip lands on that sheet).
  openDocuments: (tab?: DocumentsTab, selection?: { sheet?: string; note?: string }) => void;
  setDocumentsTab: (tab: DocumentsTab) => void;
  // Where a reader should return to when it closes. Set by the hub's Reports cards.
  setReaderOrigin: (origin: "canvas" | "documents") => void;
  // The one Back every reader uses: the hub when that is where it was opened from, the
  // canvas otherwise. Living here rather than in ReaderShell keeps the two readers that
  // close through their own paths (BOM, Estimate) from having to re-derive it.
  closeReader: () => void;
  select: (kind: Selection["kind"], uid: string | null, piece?: string | null) => void;
  selectByTag: (kind: Selection["kind"], tag: string) => void;
  setHover: (uid: string | null) => void;
  setActiveStorey: (tag: string | null) => void;
  setView: (v: Partial<ViewTransform>) => void;
  dismissConflict: () => void;
  dismissWritebackFailure: () => void;
  toast: (message: string, kind?: Toast["kind"]) => void;
  dismissToast: (id: number) => void;
  clearToasts: () => void;

}

let toastSeq = 1;

export const useStore = create<StoreState>((set, get, store) => ({
  // The site surface (→ state/site.ts). A separate slice, not a separate store: it needs
  // the same EngineClient and the same zoomToUid, and click-to-locate crosses between them.
  ...createSiteSlice(set, get, store),
  ...createSiteNavSlice(set, get, store),
  ...createPendingSlice(set, get, store),
  ...createPlacementSlice(set, get, store),
  ...createReaderViewSlice(set, get, store),
  ...createEditModeSlice(set, get, store),
  ...createLocatorSlice(set, get, store),
  ...createPlanOverlaysSlice(set, get, store),
  ...createReviewSlice(set, get, store),
  // init / reload / the WebSocket event fold (→ state/engineSession.ts).
  ...createEngineSessionSlice(set, get, store),
  ...createEngineRestartSlice(set, get, store),
  ...createVariantsSlice(set, get, store),

  client: new HttpEngineClient(),
  offline: false,
  offlineHouse: null,
  bundledHouse: null,
  connected: false,
  loading: true,
  engineReady: false,
  model: null,
  buildFailure: null,
  error: null,

  tool: "select",
  subOperation: false,
  drawAssembly: null,
  chainDraw: true,
  roomMode: "rect",
  roomOccupancy: "living",
  activePanel: null,
  viewsDiscovered: viewsDiscovered(),
  issuesSeverityFilter: null,
  commandPaletteOpen: false,
  recentCommands: [],
  activeWorkspace: "design",
  workbench: null,
  activeLens: "none",
  preview3DOpen: false,
  viewMode: "2d",
  threeMode: "nordic",
  selection: { kind: null, uid: null },
  hoverUid: null,
  activeStorey: null,
  view: { scale: 120, tx: 80, ty: 80 },
  labelMode: "hover",
  visibleTrades: defaultVisibleTrades(),
  hiddenLevels: [],
  rebarSets: null,
  setRebarSets: (rebarSets) => set({ rebarSets }),
  earthOpacity: DEFAULT_EARTH_OPACITY,
  earthTone: DEFAULT_EARTH_TONE,
  electricalHighlight: false,
  detailView: "none",
  documentsTab: "drawings",
  documentsSelection: { sheet: null, note: null },
  readerOrigin: "canvas",
  conflict: null,
  writebackFailure: null,
  toasts: [],
  sessionEdits: emptySessionEdits(),
  project: null,

  // Arming Place with no type chosen opens the catalog: there is nothing to tap with yet.
  // An authoring tool outside Edit mode is refused here, behind every menu that offers it.
  setTool: (tool) => EDIT_TOOLS.has(tool) && !canEdit(get()) ? undefined : set((s) => ({
    tool, subOperation: false,
    placementCatalogOpen: tool === "placeable" && s.placementType === null,
  })),
  setSubOperation: (subOperation) => set({ subOperation }),
  setDrawAssembly: (drawAssembly) => set({ drawAssembly }),
  setChainDraw: (chainDraw) => set({ chainDraw }),
  setRoomMode: (roomMode) => set({ roomMode }),
  setRoomOccupancy: (roomOccupancy) => set({ roomOccupancy }),
  // Left side hosts one large panel at a time (reviewer rule).
  setActivePanel: (panel) => {
    const discover = panel === "views" && !get().viewsDiscovered;
    if (discover) markViewsDiscovered();
    set((s) => ({ activePanel: s.activePanel === panel ? null : panel,
      // A hand-driven open starts unfiltered; only openIssues narrows it.
      issuesSeverityFilter: panel === "issues" ? null : s.issuesSeverityFilter,
      ...(discover ? { viewsDiscovered: true } : {}) }));
  },
  openIssues: (issuesSeverityFilter) => set({ activePanel: "issues", issuesSeverityFilter }),
  setCommandPaletteOpen: (commandPaletteOpen) => set({ commandPaletteOpen }),
  pushRecentCommand: (id) =>
    set((s) => ({ recentCommands: [id, ...s.recentCommands.filter((c) => c !== id)].slice(0, 6) })),
  setActiveWorkspace: (activeWorkspace) => set({ activeWorkspace }),
  setWorkbench: (workbench) => set({ workbench }),
  setActiveLens: (activeLens) => set({ activeLens }),
  setPreview3DOpen: (preview3DOpen) => {
    if (preview3DOpen && !get().engineReady) return;
    set({ preview3DOpen });
  },
  setViewMode: (viewMode) => set({ viewMode }),
  setThreeMode: (threeMode) => set({ threeMode }),
  setLabelMode: (labelMode) => set({ labelMode }),
  setTradeVisible: (key, visible) =>
    set((s) => ({ visibleTrades: { ...s.visibleTrades, [key]: visible } })),
  setTradesVisible: (keys, visible) =>
    set((s) => ({ visibleTrades: {
      ...s.visibleTrades, ...Object.fromEntries(keys.map((key) => [key, visible])),
    } })),
  showOnlyTrades: (keys) => set({ visibleTrades: onlyTrades(keys) }),
  toggleHiddenLevel: (key) => set((s) => ({ hiddenLevels: s.hiddenLevels.includes(key)
    ? s.hiddenLevels.filter((k) => k !== key) : [...s.hiddenLevels, key] })),
  setHiddenLevels: (keys) => set({ hiddenLevels: [...new Set(keys)] }),
  showAllLevels: () => set({ hiddenLevels: [] }),
  setEarthOpacity: (opacity) => set({ earthOpacity: Math.min(1, Math.max(0, opacity)) }),
  setEarthTone: (earthTone) => set({ earthTone }),
  setElectricalHighlight: (electricalHighlight) => set({ electricalHighlight }),
  showEverything: () => set({ visibleTrades: allVisibleTrades() }),
  // Leaving for the canvas always clears the origin: whatever opened the reader, the user
  // is now back at the plan, and a stale "came from Documents" would send the *next* Back
  // to a hub nobody opened. The opener's return target (readerView.ts) lapses the same way,
  // and when another reader replaces the hub other than from inside it.
  setDetailView: (detailView) => set((s) => (
    detailView === "none"
      ? { detailView, readerOrigin: "canvas" as const, readerReturn: null, sheetLevelHint: null }
      : detailView !== "documents" && s.readerOrigin !== "documents"
        ? { detailView, readerReturn: null } : { detailView })),
  // The hub is now the top of the reader stack, so a stale "documents" origin would make
  // its first Back a no-op. readerReturn stays: openSheetFrom sets it just before this.
  openDocuments: (tab, selection) => set((s) => ({
    detailView: "documents",
    readerOrigin: "canvas" as const,
    documentsTab: tab ?? s.documentsTab,
    documentsSelection: selection
      ? { sheet: selection.sheet ?? null, note: selection.note ?? null }
      : s.documentsSelection,
  })),
  setDocumentsTab: (documentsTab) => set({ documentsTab }),
  setReaderOrigin: (readerOrigin) => set({ readerOrigin }),
  closeReader: () => {
    const { readerOrigin, readerReturn } = get();
    if (readerOrigin === "documents") {
      set({ detailView: "documents", readerOrigin: "canvas" });
      return;
    }
    set({ detailView: "none", readerOrigin: "canvas", readerReturn: null, sheetLevelHint: null });
    readerReturn?.restore();
  },

  select: (kind, uid, piece = null) => set({ selection: { kind, uid, piece } }),
  // Select an element by its authored tag (uids are minted server-side, so a freshly drawn
  // wall / placed opening is only addressable by tag until the next reload lands).
  selectByTag: (kind, tag) => {
    const model = get().model;
    if (!model) return;
    // Tags only address the authored elements a tool can mint; derived geometry (solids,
    // beddings, floors, roofs) is reached by uid from a 3D pick, never by tag.
    const pool =
      kind === "wall" ? model.walls : kind === "opening" ? model.openings
        : kind === "room" ? model.rooms : kind === "canvas_object" ? model.canvas_objects ?? []
          : kind === "stair" ? model.stairs ?? [] : null;
    const hit = pool?.find((e) => e.tag === tag);
    if (hit) set({ selection: { kind, uid: hit.uid } });
  },
  setHover: (hoverUid) => set({ hoverUid }),
  setActiveStorey: (activeStorey) => set({ activeStorey }),
  setView: (v) => set((s) => ({ view: { ...s.view, ...v } })),
  dismissConflict: () => set({ conflict: null }),
  dismissWritebackFailure: () => set({ writebackFailure: null }),
  toast: (message, kind = "info") =>
    set((s) => ({ toasts: [...s.toasts, { id: toastSeq++, message, kind }] })),
  dismissToast: (id) => set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
  clearToasts: () => set({ toasts: [] }),
  ...createMutationActions(set, get),
}));

export { handleEvent } from "./engineSession";
