import { useStore } from "../../state/store";
import { visibleFindings } from "../../state/locate";
import { findingCounts } from "../../model/findings";
import { Icon } from "../../icons/Icon";

/**
 * The phone's always-visible issue status: the bottom bar's five slots are destinations, so
 * Issues rides in the header as a count that opens the panel. Same counts as the status rail.
 */
export function IssuesStatusButton() {
  const model = useStore((s) => s.model);
  const open = useStore((s) => s.activePanel === "issues");
  const setActivePanel = useStore((s) => s.setActivePanel);
  const { error: errors, warn: warnings } = findingCounts(model ? visibleFindings(model.findings) : []);
  const tone = errors ? " error" : warnings ? " warn" : "";
  const summary = errors || warnings
    ? `${errors} error${errors === 1 ? "" : "s"}, ${warnings} warning${warnings === 1 ? "" : "s"}`
    : "No errors or warnings";
  return (
    <button className={`btn issues-status${tone}${open ? " active" : ""}`} aria-pressed={open}
      title={`Issues — ${summary}`} aria-label={`Issues: ${summary}`}
      onClick={() => setActivePanel("issues")}>
      <Icon name="error" size={18} />
      <span className="issues-status-count">{errors || warnings}</span>
    </button>
  );
}
