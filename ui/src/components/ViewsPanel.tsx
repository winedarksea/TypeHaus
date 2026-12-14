import { useCallback, useEffect, useRef, useState, type CSSProperties } from "react";
import { useStore } from "../state/store";
import { houseIdentity } from "../state/siteCache";
import { loadSavedViews, persistSavedViews } from "../state/savedViews";
import { activeLevelKey, levelsOf } from "../model/levels";
import {
  DEFAULT_EARTH_OPACITY, DEFAULT_EARTH_TONE,
  type EarthTone, type LabelMode, type ViewMode, type ThreeMode, type ViewTransform, type Workspace,
} from "../state/vocabulary";
import { viewParamsFor } from "../state/viewUrl";
import { migrateSavedVisibility, type VisibleTrades } from "../model/tradeVisibility";
import { DisciplinesGrid, RolePresets } from "./views/DisciplinesGrid";
import { PlanOverlayControls } from "./views/PlanOverlayControls";
import { visibilitySummary } from "../model/visibilitySummary";
import { levelName } from "./plan/PlanChrome";
import { Icon } from "../icons/Icon";
import { useIsCompact } from "../hooks/useBreakpoint";
import { useLightDismiss } from "../hooks/useLightDismiss";

// Views (Phase 6): untangles workspace / visibility, and adds saved view
// recipes. Consolidates the loose 3D trade toggles + nordic/schematic switch (relocated out
// of Panel3D) into one shared control usable by both 2D and 3D. The discipline grid and the
// role presets live in views/DisciplinesGrid.tsx.

const WORKSPACES: Workspace[] = ["design", "analyze", "document"];
const WORKSPACE_HINT: Record<Workspace, string> = {
  design: "Authoring tools; detail markers hidden.",
  analyze: "Same canvas, emphasis on checks and dashboards.",
  document: "Adds D-tag detail markers at documented junctions.",
};

const ELECTRICAL_HIGHLIGHT_HINT =
  "Tints devices, device boxes and wall plates bright orange so rough-in is easy to spot.";
const EARTH_TONE_LABEL: Record<EarthTone, string> = { green: "Green", brown: "Brown" };
const EARTH_TONE_HINT: Record<EarthTone, string> = {
  green: "Planted: the same sod green as the sunken-garden field (SL-SG-FIELD).",
  brown: "Bare dirt: what the sheet was always drawn at, for excavation and foundation work.",
};

const LABEL_MODE_HINT: Record<LabelMode, string> = {
  all: "Every room and object names itself.",
  hover: "The largest rooms name themselves, more as you zoom; full labels under the pointer.",
  off: "No name text on the plan.",
};
// "hover" stays the stored value (saved views and links carry it); it reads as Auto because
// it now names rooms without a pointer too.
const LABEL_MODE_NAME: Record<LabelMode, string> = { all: "All", hover: "Auto", off: "Off" };

interface SavedView {
  name: string;
  activeStorey: string | null;
  viewMode: ViewMode;
  threeMode: ThreeMode;
  // Retired (2026-09-16): the Framing discipline covers it. Kept so old recipes parse; ignored.
  representation?: string;
  // Optional: recipes saved before the 3D level filter existed show every level.
  hiddenLevels?: string[];
  // Keyed by trade. A recipe saved under the older 13-name vocabulary, or carrying the
  // retired per-layer groups, is folded onto the current trades by migrateSavedVisibility.
  visibleTrades: Record<string, boolean>;
  // Both optional: recipes saved before the label control existed carry the boolean, and older
  // ones carry neither — see applyView for how they map onto labelMode.
  showSpaceLabels?: boolean;
  labelMode?: LabelMode;
  // Retired (2026-09-12): kept on the type so an old recipe still reads, folded into
  // visibleTrades on apply.
  visibleLayerGroups?: Record<string, boolean>;
  // Optional for the same reason again: a recipe saved before the ground slider existed
  // restores the translucent default it was captured at.
  earthOpacity?: number;
  // Optional again, and for the same reason: a recipe saved before the tone control existed
  // was captured at the brown default, which is what it restores.
  earthTone?: EarthTone;
  // Optional: a recipe saved before the highlight existed restores it off.
  electricalHighlight?: boolean;
  workspace?: Workspace;
  view: ViewTransform;
}
// Per house (→ state/savedViews.ts), read from the store at call time.
function currentHouseId(): string | null {
  const s = useStore.getState();
  return houseIdentity(s.model, s.project)?.id ?? null;
}
function loadViews(): SavedView[] {
  const storeys = useStore.getState().model?.storeys.map((storey) => storey.tag) ?? [];
  return loadSavedViews<SavedView>(currentHouseId(), storeys);
}
function persistViews(views: SavedView[]): void {
  persistSavedViews(currentHouseId(), views);
}

export function ViewsPanel() {
  const open = useStore((s) => s.activePanel === "views");
  const setActivePanel = useStore((s) => s.setActivePanel);
  const model = useStore((s) => s.model);

  const activeStorey = useStore((s) => s.activeStorey);
  const hiddenLevels = useStore((s) => s.hiddenLevels);
  const toggleHiddenLevel = useStore((s) => s.toggleHiddenLevel);
  const threeMode = useStore((s) => s.threeMode);
  const setThreeMode = useStore((s) => s.setThreeMode);
  const visibleTrades = useStore((s) => s.visibleTrades);
  const labelMode = useStore((s) => s.labelMode);
  const setLabelMode = useStore((s) => s.setLabelMode);
  const earthOpacity = useStore((s) => s.earthOpacity);
  const setEarthOpacity = useStore((s) => s.setEarthOpacity);
  const earthTone = useStore((s) => s.earthTone);
  const setEarthTone = useStore((s) => s.setEarthTone);
  const electricalHighlight = useStore((s) => s.electricalHighlight);
  const setElectricalHighlight = useStore((s) => s.setElectricalHighlight);
  const workspace = useStore((s) => s.activeWorkspace);
  const setWorkspace = useStore((s) => s.setActiveWorkspace);
  const viewMode = useStore((s) => s.viewMode);
  const activeService = useStore((s) => s.activeService);
  const showClearances = useStore((s) => s.showClearances);

  const [views, setViews] = useState<SavedView[]>(loadViews);
  const houseId = useStore((s) => houseIdentity(s.model, s.project)?.id ?? null);
  useEffect(() => setViews(loadViews()), [houseId]);
  const [newName, setNewName] = useState("");

  // Light dismiss, desktop only: at compact the panel is wrapped in a Sheet, which already
  // scrims and dismisses. Hooks run before the early return below, as they must.
  const panelRef = useRef<HTMLElement>(null);
  const isCompact = useIsCompact();
  const dismiss = useCallback(() => setActivePanel(null), [setActivePanel]);
  useLightDismiss(panelRef, open && !isCompact, dismiss);

  if (!open || !model) return null;

  const saveCurrent = () => {
    const name = newName.trim() || `View ${views.length + 1}`;
    const s = useStore.getState();
    const recipe: SavedView = {
      name,
      activeStorey: s.activeStorey,
      viewMode: s.viewMode,
      threeMode: s.threeMode,
      hiddenLevels: [...s.hiddenLevels],
      visibleTrades: { ...s.visibleTrades },
      earthOpacity: s.earthOpacity,
      earthTone: s.earthTone,
      electricalHighlight: s.electricalHighlight,
      labelMode: s.labelMode,
      workspace: s.activeWorkspace,
      view: { ...s.view },
    };
    const next = [...views.filter((v) => v.name !== name), recipe];
    setViews(next);
    persistViews(next);
    setNewName("");
  };

  const applyView = (v: SavedView) => {
    const s = useStore.getState();
    s.setActiveStorey(v.activeStorey);
    s.setViewMode(v.viewMode);
    s.setThreeMode(v.threeMode);
    s.setHiddenLevels(v.hiddenLevels ?? []);
    const migrated: VisibleTrades = migrateSavedVisibility(v.visibleTrades, v.visibleLayerGroups);
    s.showOnlyTrades(Object.entries(migrated).flatMap(([trade, on]) => (on ? [trade] : [])) as
      Parameters<typeof s.showOnlyTrades>[0]);
    s.setEarthOpacity(v.earthOpacity ?? DEFAULT_EARTH_OPACITY);
    s.setEarthTone(v.earthTone ?? DEFAULT_EARTH_TONE);
    s.setElectricalHighlight(v.electricalHighlight ?? false);
    // Backward compat: a pre-labelMode recipe only knew "space labels on/off".
    s.setLabelMode(v.labelMode ?? (v.showSpaceLabels === false ? "off" : "all"));
    s.setActiveWorkspace(v.workspace ?? "design");
    s.setView(v.view);
  };

  // The same query the address bar carries, rebuilt here so a link copied from a hash route
  // still opens the design view.
  const copyLink = async () => {
    const s = useStore.getState();
    const query = viewParamsFor(s);
    const url = window.location.origin + window.location.pathname + (query ? `?${query}` : "");
    try {
      await navigator.clipboard.writeText(url);
      s.toast("Link to this view copied.");
    } catch {
      s.toast(url);
    }
  };

  const deleteView = (name: string) => {
    const next = views.filter((v) => v.name !== name);
    setViews(next);
    persistViews(next);
  };

  const summary = [
    levelName(activeLevelKey(model, activeStorey) ?? "") || "All levels",
    visibilitySummary(visibleTrades),
    activeService && `${activeService} only`,
    showClearances && "clearances",
    hiddenLevels.length > 0 && `${hiddenLevels.length} hidden in 3D`,
  ].filter(Boolean).join(" · ");

  // Order (plans/frontend-design-review.md, Visual direction): what you came to pick first —
  // saved views and role presets — then the plan overlays, then the trade rows on demand.
  return (
    <aside className="views-panel" ref={panelRef}>
      <div className="drawer-header">
        <h3 style={{ margin: 0 }}>Views</h3>
        <button className="btn icon-btn" onClick={() => setActivePanel(null)} title="Close views"><Icon name="close" /></button>
      </div>
      <p className="views-summary" role="status">{summary}</p>

      <h3>Saved views</h3>
      <div style={{ display: "flex", gap: 6 }}>
        <input
          value={newName}
          placeholder="Name this view…"
          onChange={(e) => setNewName(e.target.value)}
          style={{ flex: 1, padding: "5px 7px" }}
        />
        <button className="btn" onClick={saveCurrent}>Save</button>
        <button className="btn" onClick={copyLink} title="Copy a link that opens this view">Copy link</button>
      </div>
      {views.length === 0 ? (
        <div className="muted" style={{ marginTop: 6 }}>No saved views yet.</div>
      ) : (
        <div style={{ marginTop: 6 }}>
          {views.map((v) => (
            <div key={v.name} className="saved-view-row">
              <button className="saved-view-apply" onClick={() => applyView(v)}>{v.name}</button>
              <button className="saved-view-del" onClick={() => deleteView(v.name)} title="Delete"><Icon name="close" size={16} /></button>
            </div>
          ))}
        </div>
      )}

      <RolePresets />

      <PlanOverlayControls model={model} />

      <DisciplinesGrid viewMode={viewMode} />

      <h3>Labels</h3>
      <div className="seg-row">
        {(["all", "hover", "off"] as LabelMode[]).map((m) => (
          <button key={m} className={`seg-btn${labelMode === m ? " active" : ""}`}
            onClick={() => setLabelMode(m)} title={LABEL_MODE_HINT[m]}>
            {LABEL_MODE_NAME[m]}
          </button>
        ))}
      </div>
      <div className="muted views-hint">{LABEL_MODE_HINT[labelMode]}</div>

      {/* Relocated from the topbar (Phase 11): the workspace only re-emphasizes panels, which
          is a view-recipe concern, not a top-level mode; the assembly and BOM readers open
          separately. */}
      <h3>Workspace</h3>
      <div className="seg-row">
        {WORKSPACES.map((w) => (
          <button key={w} className={`seg-btn${workspace === w ? " active" : ""}`}
            onClick={() => setWorkspace(w)} title={WORKSPACE_HINT[w]}>
            {w[0].toUpperCase() + w.slice(1)}
          </button>
        ))}
      </div>
      <div className="muted views-hint">{WORKSPACE_HINT[workspace]}</div>

      {/* Any subset, unlike the plan's level selector, which picks the one level drawn. */}
      <h3>Levels in 3D</h3>
      <div className="trade-grid">
        {[...levelsOf(model)].sort((a, b) => a.elevation_m - b.elevation_m).map((l) => {
          const on = !hiddenLevels.includes(l.key);
          return (
            <label key={l.key} className={`trade-chip${on ? " on" : ""}`}>
              <input type="checkbox" checked={on} onChange={() => toggleHiddenLevel(l.key)} />
              {l.key}
            </label>
          );
        })}
      </div>
      <div className="muted views-hint">Hides every element filed on that level's storeys.</div>

      <h3>3D shading</h3>
      <div className="seg-row">
        {(["nordic", "schematic"] as ThreeMode[]).map((m) => (
          <button key={m} className={`seg-btn${threeMode === m ? " active" : ""}`} onClick={() => setThreeMode(m)}>
            {m}
          </button>
        ))}
      </div>

      {/* Ground opacity is a companion to the Site checkbox above, not a replacement for it:
          the checkbox answers "is there ground at all", this answers "how much of the basement
          does it let through". The default is the translucent reference the sheet has always
          been drawn at; 100% is real dirt, which is the only way to read the above-grade model
          without the below-grade storey showing through it. */}
      <h3>Ground</h3>
      <div className={`slider-row${visibleTrades.earth ? "" : " disabled"}`}
        style={{ "--slider-fill": `${Math.round(earthOpacity * 100)}%` } as CSSProperties}>
        <label className="slider-label" htmlFor="earth-opacity">Opacity</label>
        <input
          id="earth-opacity"
          type="range"
          min={0}
          max={100}
          step={1}
          value={Math.round(earthOpacity * 100)}
          disabled={!visibleTrades.earth}
          onChange={(e) => setEarthOpacity(Number(e.target.value) / 100)}
          aria-label="Ground opacity"
        />
        <output className="slider-value" htmlFor="earth-opacity">
          {Math.round(earthOpacity * 100)}%
        </output>
      </div>
      <div className="muted views-hint">
        {visibleTrades.earth
          ? "Site sheet, and backfill when Excavation is on, in 3D. At 100% the earth is solid and hides everything below grade."
          : "Site is hidden — turn it on under Disciplines to use this."}
      </div>

      {/* Colour is the other half of the same question, and two choices rather than a picker:
          the sheet is either the lawn the finished house sits in or the dirt it is dug out of,
          and nothing in between says anything true about the site. */}
      <div className="seg-row" style={{ marginTop: 8 }}>
        {(["brown", "green"] as EarthTone[]).map((t) => (
          <button key={t} className={`seg-btn${earthTone === t ? " active" : ""}`}
            disabled={!visibleTrades.earth}
            onClick={() => setEarthTone(t)} title={EARTH_TONE_HINT[t]}>
            {EARTH_TONE_LABEL[t]}
          </button>
        ))}
      </div>
      <div className="muted views-hint">{EARTH_TONE_HINT[earthTone]}</div>

      <h3>Electrical</h3>
      <div className="seg-row">
        {([false, true]).map((on) => (
          <button key={String(on)} className={`seg-btn${electricalHighlight === on ? " active" : ""}`}
            onClick={() => setElectricalHighlight(on)} title={ELECTRICAL_HIGHLIGHT_HINT}>
            {on ? "Highlight" : "True colour"}
          </button>
        ))}
      </div>
      <div className="muted views-hint">{ELECTRICAL_HIGHLIGHT_HINT}</div>

    </aside>
  );
}
