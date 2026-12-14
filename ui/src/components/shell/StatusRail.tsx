import { useStore } from "../../state/store";
import { visibleFindings } from "../../state/locate";
import { findingCounts } from "../../model/findings";
import { activeLevelKey } from "../../model/levels";
import { visibilitySummary } from "../../model/visibilitySummary";
import { levelName } from "../plan/PlanChrome";
import { LENSES } from "../LensBar";
import { Menu } from "../ui/Menu";

/**
 * The bottom status rail: a quiet, tabular readout of the view you are looking at.
 *
 * Its content (level, disciplines, hidden 3D levels) is *status*, not control, so it belongs
 * here rather than the top-centre of the drawing, where a floor plan's subject usually sits.
 */
export function StatusRail() {
  const model = useStore((s) => s.model);
  const activeStorey = useStore((s) => s.activeStorey);
  const hiddenLevels = useStore((s) => s.hiddenLevels);
  const visibleTrades = useStore((s) => s.visibleTrades);
  const activeLens = useStore((s) => s.activeLens);
  const setActiveLens = useStore((s) => s.setActiveLens);
  const activePanel = useStore((s) => s.activePanel);
  const setActivePanel = useStore((s) => s.setActivePanel);

  const counts = findingCounts(model ? visibleFindings(model.findings) : []);

  const activeLensSpec = LENSES.find((l) => l.id === activeLens) ?? LENSES[0];

  return (
    <div className="statusrail">
      {/* The whole recipe summary is one control that opens Views — same destination the
          rail offers, reachable from wherever the eye already is. */}
      <button
        className={`status-view-readout${activePanel === "views" ? " active" : ""}`}
        onClick={() => setActivePanel("views")}
        title="Open Views — level, disciplines, 3D levels"
      >
        {/* The one quiet level readout, named as the plan's selector names it. */}
        <span>{model ? levelName(activeLevelKey(model, activeStorey) ?? "") || "—" : "—"}</span>
        <span className="sep">·</span>
        <span>{visibilitySummary(visibleTrades)}</span>
        {hiddenLevels.length > 0 && (<>
          <span className="sep">·</span>
          <span>{`${hiddenLevels.length} level${hiddenLevels.length === 1 ? "" : "s"} hidden in 3D`}</span>
        </>)}
      </button>

      <span className="sep">·</span>
      <SaveChip />
      <span className="sep">·</span>

      <Menu
        label={`Lens: ${activeLensSpec.label}`}
        title="Building-science lens"
        align="start"
        showLabel
        triggerClassName={`status-lens-trigger${activeLens !== "none" ? " active" : ""}`}
        items={LENSES.map((lens) => ({
          id: lens.id,
          label: lens.label,
          hint: lens.legend,
          selected: activeLens === lens.id,
          onSelect: () => setActiveLens(lens.id),
        }))}
      />

      <span className="spacer" />

      <button
        className="health-pill"
        onClick={() => setActivePanel("issues")}
        title="Design health — errors · warnings · advisories (open Issues)"
      >
        {/* Partial counts during a check run read as a verdict, so they are not shown as one. */}
        {!model ? <span>No model</span> : model.checksPending ? (
          <span role="status">Checking · {counts.total} finding{counts.total === 1 ? "" : "s"} so far</span>
        ) : (<>
          <span className="hp-err">{counts.error} err</span>
          <span className="hp-warn">{counts.warn} warn</span>
          <span>{counts.advisory} adv</span>
        </>)}
      </button>
      <span className="sep">·</span>
      <span>{model?.units ?? "ft-in"}</span>
    </div>
  );
}

// Saving… while an edit is queued or its source writeback has not drained; Saved once the
// engine says it is on disk; Save failed on a lost edit (the toast or banner says why).
function SaveChip() {
  const saveState = useStore((s) => s.saveState);
  const label = { idle: "No edits", saving: "Saving…", saved: "Saved", failed: "Save failed" }[saveState];
  return (
    <span className={`status-save ${saveState}`} role="status" aria-live="polite" data-save-state={saveState}>
      {label}
    </span>
  );
}
