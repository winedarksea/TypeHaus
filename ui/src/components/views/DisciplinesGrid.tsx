// The Disciplines control: one toggle per trade GROUP (Site, Walls, Finishes…) with the
// trades inside it as chips. A group header is tri-state — on, off, or mixed when only some
// of its chips are — and expands to show them. An element draws iff any trade in its set is
// visible, so hiding the Walls group takes the siding, foam, board and paint together while
// the studs (framing) stay; opening the group lets a reader drop just the siding.
//
// Extracted from ViewsPanel.tsx together with the role presets. The "Assembly layers" grid it
// replaces was a second axis over the same bands — a layer's function IS a trade now.
import { useState } from "react";
import { useStore } from "../../state/store";
import type { Trade } from "../../state/vocabulary";
import { TRADE_SURFACES } from "../../model/visibility";
import {
  ALL_VISIBILITY_KEYS, baseTrade, defaultVisibleTrades, expandRolePreset, groupState, ROLE_PRESETS, TRADE_GROUPS,
  type VisibilityKey, visibilityKeyLabel, visibilityKeysOf, type VisibleTrades,
  visibilityState,
} from "../../model/tradeVisibility";
import { FLASHING_FACETS } from "../../model/visibilityFacets";
import { TriStateCheckbox } from "../ui/TriStateCheckbox";
import { Icon } from "../../icons/Icon";
import { visibilitySummary } from "../../model/visibilitySummary";

export function roleMatches(role: string, visible: VisibleTrades): boolean {
  const wanted = new Set<VisibilityKey>(expandRolePreset(ROLE_PRESETS[role]));
  return ALL_VISIBILITY_KEYS.every((key) => visible[key] === wanted.has(key));
}

/** The chips a group shows: every visibility key that draws somewhere. `general` draws
 *  nowhere, and `framing` shows as its facets — the sticks and the sheathing separately,
 *  which is the only way to look at a stud wall without a plywood skin over it. */
function chipKeys(trades: readonly Trade[]): VisibilityKey[] {
  return trades
    .filter((trade) => TRADE_SURFACES[trade].model || TRADE_SURFACES[trade].plan)
    .flatMap(visibilityKeysOf);
}

// Count each switchable item once. The separate Flashing shortcut spans several groups.
const DISCIPLINE_GROUPS = TRADE_GROUPS.map((group) => ({ ...group, chips: chipKeys(group.trades) }))
  .filter(({ chips }) => chips.length > 0);
const DISCIPLINE_CHIPS = DISCIPLINE_GROUPS.flatMap(({ chips }) => chips);

export function DisciplinesGrid({ viewMode }: { viewMode: "2d" | "split" | "3d" }) {
  const visibleTrades = useStore((s) => s.visibleTrades);
  const setTradeVisible = useStore((s) => s.setTradeVisible);
  const setTradesVisible = useStore((s) => s.setTradesVisible);
  const showOnlyTrades = useStore((s) => s.showOnlyTrades);
  const setViewMode = useStore((s) => s.setViewMode);
  const [expanded, setExpanded] = useState<Set<string>>(() => new Set());
  // Keep the level checkboxes in reach until someone needs individual trades.
  const [rowsOpen, setRowsOpen] = useState(false);
  const flashingState = visibilityState(FLASHING_FACETS, visibleTrades);

  const toggleExpanded = (id: string) => setExpanded((prev) => {
    const next = new Set(prev);
    if (next.has(id)) next.delete(id); else next.add(id);
    return next;
  });

  return (
    <section className="views-disciplines">
      <button type="button" className="drawer-section-toggle views-expander" aria-expanded={rowsOpen}
        onClick={() => setRowsOpen(!rowsOpen)}>
        <Icon name={rowsOpen ? "chevron-down" : "chevron-right"} size={16} className="chev" />
        <span className="drawer-section-title">Disciplines</span>
        <span className="views-expander-summary">
          {DISCIPLINE_CHIPS.filter((key) => visibleTrades[key]).length} of {DISCIPLINE_CHIPS.length} visible
        </span>
      </button>
      {rowsOpen && <>
      <div className={`trade-chip${flashingState === "off" ? "" : " on"}`}>
        <TriStateCheckbox state={flashingState} label="Flashing"
          onChange={(checked) => setTradesVisible(FLASHING_FACETS, checked)} />
        <span>Flashing</span>
        <span className="trade-surface" aria-label="3D only">3D</span>
        <button type="button" className="btn" title="Show only flashing"
          onClick={() => {
            showOnlyTrades(FLASHING_FACETS);
            if (viewMode === "2d") setViewMode("3d");
          }}>Only</button>
      </div>
      {/* Both viewers read this same set. A trade the 2D plan has no geometry for (roof
          surfaces, the site sheet, finish floors) is marked rather than left to look broken
          when its checkbox does nothing on the plan side. */}
      <div className="trade-groups">
        {DISCIPLINE_GROUPS.map((group) => {
          const { chips } = group;
          const state = groupState(group.id, visibleTrades);
          const on = chips.filter((key) => visibleTrades[key]).length;
          const open = expanded.has(group.id);
          const planOnly3D = chips.every((key) => !TRADE_SURFACES[baseTrade(key)].plan);
          return (
            <div key={group.id} className={`trade-group${state === "off" ? "" : " on"}`}>
              <div className="trade-chip trade-group-header"
                title={planOnly3D ? `${group.label} — drawn in 3D only` : group.label}>
                {/* Match groupState and the command palette, including Site's unlisted general trade. */}
                <TriStateCheckbox state={state} label={group.label}
                  onChange={(checked) => setTradesVisible(group.trades.flatMap(visibilityKeysOf), checked)} />
                <span className="trade-group-label" onClick={() => toggleExpanded(group.id)}>
                  {group.label}
                </span>
                {chips.length > 1 && (
                  <span className="trade-group-count muted">{on}/{chips.length}</span>
                )}
                {planOnly3D && <span className="trade-surface" aria-label="3D only">3D</span>}
                {chips.length > 1 && (
                  <button type="button" className="btn icon-btn trade-group-caret"
                    aria-expanded={open} aria-label={open ? `Collapse ${group.label}` : `Expand ${group.label}`}
                    onClick={() => toggleExpanded(group.id)}>
                    <Icon name={open ? "chevron-down" : "chevron-right"} size={16} />
                  </button>
                )}
              </div>
              {open && chips.length > 1 && (
                <div className="trade-grid trade-group-chips">
                  {chips.map((key) => {
                    const chipPlanOnly3D = !TRADE_SURFACES[baseTrade(key)].plan;
                    const label = visibilityKeyLabel(key);
                    return (
                      <label key={key} className={`trade-chip${visibleTrades[key] ? " on" : ""}`}
                        title={chipPlanOnly3D ? `${label} — drawn in 3D only` : label}>
                        <input type="checkbox" checked={visibleTrades[key]}
                          onChange={(e) => {
                            const flashing = FLASHING_FACETS.filter((facet) => baseTrade(facet) === key);
                            if (flashing.length) setTradesVisible([key, ...flashing], e.target.checked);
                            else setTradeVisible(key, e.target.checked);
                          }} />
                        {label}
                        {chipPlanOnly3D && <span className="trade-surface" aria-label="3D only">3D</span>}
                      </label>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </div>
      {viewMode === "2d" && (
        <div className="muted views-hint">Trades marked 3D have no plan geometry to hide.</div>
      )}
      </>}
    </section>
  );
}

/** Role presets isolate the trades one discipline cares about in a single tap; "Default
 *  visibility" restores the initial recipe and "All" turns literally everything on. */
export function RolePresets() {
  const visibleTrades = useStore((s) => s.visibleTrades);
  const showOnlyTrades = useStore((s) => s.showOnlyTrades);
  const showEverything = useStore((s) => s.showEverything);
  const defaults = defaultVisibleTrades();
  const defaultKeys = ALL_VISIBILITY_KEYS.filter((key) => defaults[key]);
  const summary = visibilitySummary(visibleTrades);
  return (
    <>
      <h3>Roles</h3>
      <div className="seg-row" style={{ flexWrap: "wrap" }}>
        <button className={`seg-btn${summary === "Default visibility" ? " active" : ""}`}
          aria-pressed={summary === "Default visibility"}
          onClick={() => showOnlyTrades(defaultKeys)} title="The view the app opens with">
          Default visibility
        </button>
        {Object.keys(ROLE_PRESETS).map((role) => (
          <button
            key={role}
            className={`seg-btn${roleMatches(role, visibleTrades) ? " active" : ""}`}
            aria-pressed={roleMatches(role, visibleTrades)}
            onClick={() => showOnlyTrades(expandRolePreset(ROLE_PRESETS[role]))}
            title={role === "Structure"
              ? "Show the structural skeleton with framing, concrete, masonry and roofing"
              : `Show only ${role} trades`}
          >
            {role}
          </button>
        ))}
        <button className={`seg-btn${summary === "All trades" ? " active" : ""}`}
          aria-pressed={summary === "All trades"} onClick={showEverything} title="Every trade and facet on">
          All
        </button>
      </div>
    </>
  );
}
