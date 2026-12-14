import { useStore } from "../../state/store";
import { Icon } from "../../icons/Icon";
import { PANELS, type PanelId } from "../../state/panels";
import { visibleFindings } from "../../state/locate";
import { findingCounts } from "../../model/findings";
import { useCanEdit } from "../../hooks/useCanEdit";
import { PanelRailItem } from "./PanelRailItem";
import { ToolRailSection } from "./ToolRailSection";
import { toggleMeasureTool } from "./measureAction";
import { DOCUMENT_DESTINATIONS, MEASURE_TOOL, SITE_DESTINATION } from "./navigationConfig";
import { useUnreviewedCount } from "../review/useReviewRows";

const panel = (id: PanelId) => PANELS.find((p) => p.id === id)!;

/**
 * The permanent left navigation rail, review-first: reading destinations on top (Views,
 * Issues, Documents, Site, Measure), the Edit-mode tools below them in their own scrolling
 * zone, Project at the foot. The reading zone never scrolls, so at 1024×768 every reading
 * action stays on screen however many tools Edit adds.
 *
 * Destinations and tools share one rail rather than occupying two competing left gutters:
 * panels open to the right of a rail whose width is a token, so nothing has to react to a
 * drawer being open.
 */
export function NavigationRail() {
  const model = useStore((s) => s.model);
  const engineReady = useStore((s) => s.engineReady);
  const detailView = useStore((s) => s.detailView);
  const openDocuments = useStore((s) => s.openDocuments);
  const documentsTab = useStore((s) => s.documentsTab);
  const tool = useStore((s) => s.tool);
  const canEdit = useCanEdit();
  const documentsOpen = detailView === "documents";

  const offline = useStore((s) => s.offline);
  const unreviewed = useUnreviewedCount();
  // By tier, as the status rail counts: an advisory is not a warning.
  const { error: errorCount, warn: warnCount } = findingCounts(model ? visibleFindings(model.findings) : []);
  const measuring = tool === "measure";

  return (
    <nav className="nav-rail" aria-label="Panels and tools">
      {/* No level readout here: the plan's level selector is the one place it is stated. */}
      <PanelRailItem panel={panel("views")} badge={0} badgeIsError={false} />
      <div className="rail-divider" role="separator" />

      {/* Issues carries a count badge: an issue list nobody opens is the same as no checks. */}
      <PanelRailItem panel={panel("issues")} badge={errorCount || warnCount}
        badgeIsError={errorCount > 0} />
      {/* What changed since the last reviewed model (review loop); needs the server's baseline. */}
      {!offline && <PanelRailItem panel={panel("changes")} badge={unreviewed} badgeIsError={false} />}

      {/* One entry per Documents tab, so a report is one click rather than two — see
          navigationConfig.DOCUMENT_DESTINATIONS. Re-clicking the open one acts as Back (closeReader). */}
      {DOCUMENT_DESTINATIONS.map((doc) => {
        const active = documentsOpen && documentsTab === doc.tab;
        return (
          <button
            key={doc.tab}
            className={`rail-item${active ? " active" : ""}`}
            aria-pressed={active}
            title={doc.hint}
            onClick={() => (active ? useStore.getState().closeReader() : openDocuments(doc.tab))}
          >
            <span className="rail-indicator">
              <Icon name={doc.icon} size={22} />
            </span>
            <span className="rail-label">{doc.label}</span>
          </button>
        );
      })}

      <button
        className="rail-item"
        title={SITE_DESTINATION.hint}
        disabled={!engineReady}
        onClick={() => useStore.getState().setSurface("site")}
      >
        <span className="rail-indicator">
          <Icon name={SITE_DESTINATION.icon} size={22} />
        </span>
        <span className="rail-label">{SITE_DESTINATION.label}</span>
      </button>

      <button
        className={`rail-item${measuring ? " active" : ""}`}
        aria-pressed={measuring}
        title={MEASURE_TOOL.hint}
        disabled={!model}
        onClick={toggleMeasureTool}
      >
        <span className="rail-indicator"><Icon name={MEASURE_TOOL.icon} size={22} /></span>
        <span className="rail-label">{MEASURE_TOOL.label}</span>
      </button>

      {canEdit ? (
        <>
          <div className="rail-divider" role="separator" />
          <ToolRailSection />
        </>
      ) : <div className="rail-spacer" />}

      <div className="rail-divider" role="separator" />
      <PanelRailItem panel={panel("project")} badge={0} badgeIsError={false} />
    </nav>
  );
}
