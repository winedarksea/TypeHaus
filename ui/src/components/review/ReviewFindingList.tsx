// New / resolved / changed findings against the baseline. Rows are the baseline file's open
// findings (check id + tags), not live Findings, so a tag is resolved to a uid here and a tag
// the current model no longer has reads as plain text.
import { useMemo } from "react";
import { useStore } from "../../state/store";
import type { ReviewChanges, ReviewFinding } from "../../engine/reviewTypes";
import { uidByTag } from "../../model/tagIndex";

function FindingRow({ finding, uids }: { finding: ReviewFinding; uids: Map<string, string> }) {
  const locateUids = useStore((s) => s.locateUids);
  const placed = finding.element_tags.filter((tag) => uids.has(tag));
  return (
    <div className="review-finding">
      <span className={`sev-dot sev-${finding.severity}`} aria-hidden />
      <div className="review-finding-main">
        <span className="reader-mono">{finding.check_id}</span>
        <span className="review-finding-result">
          {finding.result.toUpperCase()}{finding.was_result ? ` (was ${finding.was_result.toUpperCase()})` : ""}
        </span>
        <span className="issue-text">{finding.message}</span>
        {finding.element_tags.length > 0 && (
          <span className="issue-targets">
            {finding.element_tags.map((tag) => uids.has(tag) ? (
              <button key={tag} className="reader-tag" onClick={() => locateUids([uids.get(tag)!], tag)}>{tag}</button>
            ) : <span key={tag} className="reader-mono muted">{tag}</span>)}
            {placed.length > 1 && (
              <button className="reader-tag" onClick={() => locateUids(placed.map((t) => uids.get(t)!), finding.check_id)}>
                Frame all
              </button>
            )}
          </span>
        )}
      </div>
    </div>
  );
}

export function ReviewFindingList({ changes }: { changes: ReviewChanges }) {
  const model = useStore((s) => s.model);
  const uids = useMemo(() => (model ? uidByTag(model) : new Map<string, string>()), [model]);
  const { status, new: added, resolved, changed, unchanged_count } = changes.findings;

  if (status !== "ok") {
    return (
      <div className="review-pending" role="status">
        <b>{status === "checks_pending" ? "Checks pending." : "Finding changes unavailable."}</b>{" "}
        {status === "checks_pending" ? "New and resolved findings appear once the check run finishes."
          : status === "baseline_incomplete"
            ? "The baseline was marked before its checks finished, so finding changes can't be compared. Mark reviewed again to fix that."
            : "Finding changes are not available for this comparison."}
      </div>
    );
  }
  const section = (title: string, rows: ReviewFinding[]) => rows.length > 0 && (
    <div className="review-section">
      <div className="issues-group-head"><span>{title} · {rows.length}</span></div>
      {rows.map((f, i) => <FindingRow key={`${f.check_id}-${f.element_tags.join(",")}-${i}`} finding={f} uids={uids} />)}
    </div>
  );
  return (
    <>
      {section("New findings", added)}
      {section("Result changed", changed)}
      {section("Resolved findings", resolved)}
      {!added.length && !resolved.length && !changed.length && (
        <div className="muted review-empty">No finding differs from the baseline ({unchanged_count ?? 0} unchanged).</div>
      )}
    </>
  );
}
