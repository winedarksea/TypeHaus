import { lazy, Suspense, useEffect, useState } from "react";
import { useIsCompact } from "./hooks/useBreakpoint";
import { useStore } from "./state/store";
import { subscribePwa, type PwaState } from "./pwa/register";
import { fsAccessSupported } from "./engine/openHouse";
import { TopBar } from "./components/shell/TopBar";
import { NavigationRail } from "./components/shell/NavigationRail";
import { BottomNav } from "./components/shell/BottomNav";
import { PanelHost } from "./components/shell/PanelHost";
import { StatusRail } from "./components/shell/StatusRail";
import { SiteReturnChip } from "./components/site/SiteReturnChip";
import { ContextBar } from "./components/ContextBar";
import { CommandPalette } from "./components/CommandPalette";
import { Workbench } from "./components/Workbench";
import { LensBar } from "./components/LensBar";
import { Preview3D } from "./components/Preview3D";
import { Canvas2D } from "./components/Canvas2D";
import { Panel3D, preloadPanel3D, preloadPanel3DWhenIdle } from "./components/Panel3DLazy";
import { Loading3D } from "./components/Loading3D";
import { parseViewParams } from "./state/viewUrl";
import { Inspector } from "./components/Inspector";
import { BuildFailurePane } from "./components/BuildFailure";
import { BannerStack } from "./components/BannerStack";
import { ReviewNotice } from "./components/review/ReviewNotice";
import { ExtentsHUD } from "./components/ExtentsHUD";
import { Toasts } from "./components/Toasts";
import { canEditNow, useEditToolGuard } from "./hooks/useCanEdit";
import { canEnterEdit, EDIT_NEEDS_LOCAL } from "./state/editMode";
import { ReaderErrorBoundary } from "./components/ReaderErrorBoundary";

// The readers are full-screen, opened one at a time from a menu, and none of them is on the
// first paint — so each ships as its own chunk rather than as dead weight in the entry bundle
// every visitor downloads before the plan draws. `lazy` needs a default export; the readers are
// named exports, hence the `.then`.
const AssemblyDetailsView = lazy(() => import("./components/AssemblyDetailsView")
  .then((m) => ({ default: m.AssemblyDetailsView })));
const BomView = lazy(() => import("./components/BomView")
  .then((m) => ({ default: m.BomView })));
const CircuitsView = lazy(() => import("./components/CircuitsView")
  .then((m) => ({ default: m.CircuitsView })));
const DataView = lazy(() => import("./components/DataView")
  .then((m) => ({ default: m.DataView })));
const EstimateView = lazy(() => import("./components/EstimateView")
  .then((m) => ({ default: m.EstimateView })));
const HvacView = lazy(() => import("./components/HvacView")
  .then((m) => ({ default: m.HvacView })));
const PlumbingView = lazy(() => import("./components/PlumbingView")
  .then((m) => ({ default: m.PlumbingView })));
const LightingView = lazy(() => import("./components/LightingView")
  .then((m) => ({ default: m.LightingView })));
const EngineeringCalculationsView = lazy(() => import("./components/reports/EngineeringCalculationsView")
  .then((m) => ({ default: m.EngineeringCalculationsView })));
const BuildingScienceView = lazy(() => import("./components/reports/BuildingScienceView")
  .then((m) => ({ default: m.BuildingScienceView })));
const SpaceDimensionsView = lazy(() => import("./components/reports/SpaceDimensionsView")
  .then((m) => ({ default: m.SpaceDimensionsView })));
// The Documents hub is lazy for the same reason and one more: its Drawings tab pulls pdf.js
// and its Notes tab pulls marked, neither of which belongs in the chunk that draws a plan.
const DocumentsView = lazy(() => import("./components/documents/DocumentsView")
  .then((m) => ({ default: m.DocumentsView })));
// The site surface is a SECOND TOP-LEVEL SURFACE, not a reader: when it is up, none of the
// design workbench is mounted. Lazy so a phone opening `#/site/board` never fetches the
// canvas, the inspector or the three.js chunk at all.
const SiteApp = lazy(() => import("./components/site/SiteApp")
  .then((m) => ({ default: m.SiteApp })));

// The armed-tool badge. Select is the resting state and gets none: an idle "SELECT" only
// covered the level control (the front-end design review, visual direction).
function interactionLabel(tool: string, subOperation: boolean): string | null {
  switch (tool) {
    case "wall":
      return subOperation ? "DRAW WALL — chaining" : "DRAW WALL";
    case "opening":
      return "PLACE OPENING";
    case "placeable":
      return "PLACE COMPONENT";
    case "room":
      return "CLAIM ROOM";
    case "stair":
      return "DRAW STAIR";
    case "dimension":
      return "RESIZE WALL";
    case "measure":
      return "MEASURE";
    default:
      return null;
  }
}

export function App() {
  const init = useStore((s) => s.init);
  const viewMode = useStore((s) => s.viewMode);
  const model = useStore((s) => s.model);
  const offline = useStore((s) => s.offline);
  const loading = useStore((s) => s.loading);
  const error = useStore((s) => s.error);
  const buildFailure = useStore((s) => s.buildFailure);
  const engineReady = useStore((s) => s.engineReady);
  const retryEngine = useStore((s) => s.retryEngine);
  const undo = useStore((s) => s.undo);
  const redo = useStore((s) => s.redo);
  const openOfflineHouse = useStore((s) => s.openOfflineHouse);
  const tool = useStore((s) => s.tool);
  const setTool = useStore((s) => s.setTool);
  const subOperation = useStore((s) => s.subOperation);
  const setSubOperation = useStore((s) => s.setSubOperation);
  const selection = useStore((s) => s.selection);
  const select = useStore((s) => s.select);
  const setCommandPaletteOpen = useStore((s) => s.setCommandPaletteOpen);
  const detailView = useStore((s) => s.detailView);
  const setDetailView = useStore((s) => s.setDetailView);
  const activePanel = useStore((s) => s.activePanel);
  const setActivePanel = useStore((s) => s.setActivePanel);

  const isCompact = useIsCompact();
  useEditToolGuard();
  const setViewMode = useStore((s) => s.setViewMode);
  const surface = useStore((s) => s.surface);

  const [pwa, setPwa] = useState<PwaState>({
    online: true,
    installable: false,
    installed: false,
  });
  useEffect(() => subscribePwa(setPwa), []);

  useEffect(() => {
    void init();
  }, [init]);

  // One preload rule for both engines. A 3D-first load (`?mode=3d`) fetches three.js beside
  // the model; otherwise it comes in idle time once the first model has landed, so the first
  // 2D→3D switch waits on neither.
  useEffect(() => {
    const urlMode = parseViewParams(window.location.search).viewMode;
    if ((urlMode ?? useStore.getState().viewMode) !== "2d") void preloadPanel3D();
  }, []);
  const hasModel = !!model;
  useEffect(() => (hasModel ? preloadPanel3DWhenIdle() : undefined), [hasModel]);

  // Split is not viable on a phone: two ~195px panes render the plan illegibly and cost a
  // second GPU surface. Coerce on entry only — one tap restores it, so there is no state to
  // remember and nothing to get wrong on the way back out.
  useEffect(() => {
    if (isCompact && useStore.getState().viewMode === "split") setViewMode("2d");
  }, [isCompact, setViewMode]);

  // Desktop accelerators (touch keeps on-screen equivalents).
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const typing =
        target && (target.tagName === "INPUT" || target.tagName === "SELECT" || target.tagName === "TEXTAREA");
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCommandPaletteOpen(!useStore.getState().commandPaletteOpen);
      } else if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "z") {
        // A field's own undo wins while typing; the model's history is an Edit-mode action.
        if (typing || !canEditNow()) return;
        e.preventDefault();
        if (e.shiftKey) void redo();
        else void undo();
      } else if ((e.key === "e" || e.key === "E") && !typing && !e.repeat && !e.metaKey && !e.ctrlKey
          && !e.altKey && !(target?.isContentEditable)) {
        // Held keys and keys meant for Find's results never flip the mode.
        const s = useStore.getState();
        // Offline passes through so setEditing can say why it will not.
        if (s.surface !== "site" && !s.commandPaletteOpen
            && (s.editing || s.offline || canEnterEdit(s))) {
          s.setEditing(!s.editing);
        }
      } else if (e.key === "Escape" && !typing) {
        // Predictable Esc hierarchy (Phase 2): close reader → close a docked panel →
        // cancel sub-op → exit tool → clear selection. Canvas2D independently clears its
        // in-flight draft; here we advance the outer state.
        //
        // Panels come after readers and before the tool state: a reader is over the panel,
        // and a panel is a bigger thing to be rid of than an armed tool. Issues is
        // deliberately not in the chain — it is a work list you keep open while fixing what
        // it names, which is exactly the case the other two panels are not.
        if (useStore.getState().detailView !== "none") {
          useStore.getState().closeReader(); // honours the reader's return target
        } else if (activePanel === "views" || activePanel === "project" || activePanel === "options") {
          setActivePanel(null);
        } else if (subOperation) {
          setSubOperation(false);
        } else if (tool !== "select") {
          setTool("select");
        } else if (selection.uid) {
          select(null, null);
        }
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [undo, redo, subOperation, tool, selection.uid, setSubOperation, setTool, select,
    setCommandPaletteOpen, setDetailView, activePanel, setActivePanel]);

  // Either/or, deliberately: readers render over a dimmed canvas with Canvas2D and Panel3D
  // still alive behind them, and the site pages must not. Nothing of the design workbench is
  // in the DOM while the owner is standing in a basement looking at the board.
  if (surface === "site") {
    return (
      <div className="app site-surface">
        <Suspense fallback={null}><SiteApp /></Suspense>
        <Toasts />
      </div>
    );
  }

  // Waiting is information; only a real failure is red. Keyed so the alert is announced.
  const engineNotice = (waiting: string) => error
    ? <div key="failed" className="banner" role="alert">
        Engine startup failed: {error} <button className="btn" onClick={() => void retryEngine()}>Retry engine</button>
      </div>
    : <div key="waiting" className="banner banner-info" role="status">{waiting}</div>;
  const engineBanner = model && !engineReady && engineNotice(
    "Starting the engine. You can already look around; checks and reports follow in a moment.");

  return (
    <div className="app">
      <div className="canvas-layer">
        <div className={`stage${viewMode === "split" ? " split" : ""}`}>
          {viewMode !== "3d" && (
            <div className="pane">
              {loading && !model ? (
                <div style={{ padding: 24 }} className="muted">
                  Loading model…
                </div>
              ) : buildFailure && !model ? (
                <BuildFailurePane failure={buildFailure} />
              ) : error && !model ? (
                <div role="alert" style={{ padding: 24, color: "var(--error)" }}>
                  Cannot reach engine: {error}
                  <button className="btn" onClick={() => void retryEngine()}>Retry engine</button>
                  <br />
                  {!offline && <span className="muted">Run `haus serve` in the house directory.</span>}
                  {fsAccessSupported() && (
                    <div style={{ marginTop: 16 }}>
                      <button className="btn" onClick={() => void openOfflineHouse()}>
                        Open house folder
                      </button>
                      <div className="muted" style={{ marginTop: 6, fontSize: 12 }}>
                        Runs the engine in your browser: view, checks, and 3D.
                        {" "}{EDIT_NEEDS_LOCAL}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <Canvas2D />
              )}
              <ExtentsHUD />
            </div>
          )}
          {viewMode !== "2d" && (
            <div className="pane">
              {/* The snapshot builds the scene; the engine's first model carries the same revision,
                  so its arrival does not rebuild it. */}
              {model ? <Panel3D /> : buildFailure
                ? viewMode === "3d" && <BuildFailurePane failure={buildFailure} /> : error ? <div role="alert" className="muted" style={{ padding: 24 }}>
                Engine startup failed: {error} <button className="btn" onClick={() => void retryEngine()}>Retry engine</button>
              </div> : <Loading3D label="Loading model…" />}
            </div>
          )}
        </div>
        <BannerStack>{engineBanner}<ReviewNotice /></BannerStack>
      </div>

      <TopBar pwa={pwa} />

      {isCompact ? <BottomNav /> : <NavigationRail />}
      <ContextBar />
      {interactionLabel(tool, subOperation) && (
        <div className="interaction-state" aria-live="polite">
          {interactionLabel(tool, subOperation)}
        </div>
      )}
      <LensBar />
      <Preview3D />
      <PanelHost />
      <Inspector />

      <StatusRail />
      <SiteReturnChip />

      {/* Nothing to show while a reader's chunk arrives: the canvas behind it is still the
          screen, and a spinner over it would read as the canvas breaking. */}
      <ReaderErrorBoundary key={detailView} onClose={() => setDetailView("none")}>
        <Suspense fallback={null}>
          {!engineReady && detailView !== "none" && detailView !== "documents" &&
            engineNotice("Starting the engine for this report…")}
          {engineReady && detailView === "assembly" && <AssemblyDetailsView />}
          {engineReady && detailView === "bom" && <BomView />}
          {engineReady && detailView === "circuits" && <CircuitsView />}
          {engineReady && detailView === "lighting" && <LightingView />}
          {engineReady && detailView === "hvac" && <HvacView />}
          {engineReady && detailView === "plumbing" && <PlumbingView />}
          {engineReady && detailView === "data" && <DataView />}
          {engineReady && detailView === "estimate" && <EstimateView />}
          {engineReady && detailView === "engineering" && <EngineeringCalculationsView />}
          {engineReady && detailView === "building-science" && <BuildingScienceView />}
          {engineReady && detailView === "space" && <SpaceDimensionsView />}
          {detailView === "documents" && <DocumentsView />}
        </Suspense>
      </ReaderErrorBoundary>
      <Workbench />
      <CommandPalette />
      <Toasts />
    </div>
  );
}
