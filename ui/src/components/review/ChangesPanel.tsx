// The Changes panel: what differs from the last reviewed model (the front-end design review
// §5). Rows are measured differences grouped by storey, room and class; findings are listed
// separately because the checks report the house as it is now, not why it changed.
import { useEffect, useMemo } from "react";
import { useStore } from "../../state/store";
import { Icon } from "../../icons/Icon";
import { tagRecords } from "../../model/tagIndex";
import { statusOf } from "../../model/reviewDecisions";
import { labelWithoutTag, rowKey } from "../../model/reviewRows";
import { ChangeRow } from "./ChangeRow";
import { ReviewFindingList } from "./ReviewFindingList";
import { AsDrawnNote } from "../VariantNotes";
import { ReviewSummary } from "./ReviewSummary";
import { copyReviewBrief } from "./copyReviewBrief";
import { useReviewRows } from "./useReviewRows";

const START_LABEL = "Started tracking in the browser";
const MARK_LABEL = "Marked reviewed in the browser";

function NoBaseline() {
  const marking = useStore((s) => s.reviewMarking);
  const markReviewed = useStore((s) => s.markReviewed);
  return (
    <div className="review-empty">
      <p>No review baseline yet, so there is nothing to compare against. This is not the same as “no changes”.</p>
      <p className="muted">
        Start tracking to snapshot the model as it is now; later edits from a coding session, a hand
        edit or an engine change are then listed here until you mark them reviewed. A coding session
        can also set it before its work with <span className="reader-mono">haus review mark</span>.
      </p>
      <button className="btn" disabled={marking} onClick={() => void markReviewed(START_LABEL)}>
        {marking ? "Saving baseline… (waits for running checks)" : "Start tracking here"}
      </button>
    </div>
  );
}

export function ChangesPanel() {
  const open = useStore((s) => s.activePanel === "changes");
  const setActivePanel = useStore((s) => s.setActivePanel);
  const model = useStore((s) => s.model);
  const unavailable = useStore((s) => s.reviewUnavailable);
  const loading = useStore((s) => s.reviewLoading);
  const error = useStore((s) => s.reviewError);
  const unreadable = useStore((s) => s.reviewBaselineUnreadable);
  const payload = useStore((s) => s.reviewChanges);
  const decisions = useStore((s) => s.reviewDecisions);
  const marking = useStore((s) => s.reviewMarking);
  const { changes, groups, ordered, index, focused, step } = useReviewRows();
  const labels = useMemo(() => (model ? tagRecords(model) : null), [model]);

  useEffect(() => {
    if (!open) return;
    const s = useStore.getState();
    s.dismissReviewNotice();
    // Every open: a CLI `haus review mark` moves the baseline without an event. The cached
    // result stays up while it loads; single-flight re-runs a fetch already in progress.
    void s.refreshReview();
  }, [open]);

  if (!open) return null;

  const sentBack = ordered.filter((c) => statusOf(decisions, c) === "sent-back").length;
  const markReviewed = () => {
    const warning = sentBack ? `\n\n${sentBack} row(s) are sent back; their notes are dropped with this baseline. Copy the review brief first.` : "";
    if (window.confirm(`Replace the baseline with the model as it is now? Every listed change will be treated as reviewed.${warning}`)) {
      void useStore.getState().markReviewed(MARK_LABEL);
    }
  };
  const stopTracking = () => {
    if (window.confirm("Stop tracking changes? The baseline and every review decision are removed.")) {
      void useStore.getState().stopReviewTracking();
    }
  };

  let body;
  if (unavailable) {
    body = <div className="muted review-empty">Change review needs <span className="reader-mono">haus serve</span>: the in-browser engine keeps no baseline.</div>;
  } else if (error && !payload) {
    body = (
      <div className="review-empty">
        <p className="review-warn">Could not compare: {error}</p>
        <button className="btn" onClick={() => void useStore.getState().refreshReview()}>Retry</button>
        {/* An unreadable baseline file: removing it is the way out (DELETE tolerates any file). */}
        {unreadable && <button className="btn" disabled={marking} onClick={stopTracking}>Stop tracking</button>}
      </div>
    );
  } else if (!payload) {
    body = <div className="muted review-empty">{loading ? "Comparing with the baseline…" : "Not compared yet."}</div>;
  } else if (!changes) {
    body = <NoBaseline />;
  } else {
    const newFindings = changes.findings.new;
    body = (
      <>
        <ReviewSummary changes={changes} />
        {error && <div className="review-warn">Last refresh failed: {error}</div>}
        <div className="review-stepper">
          <button className="btn" onClick={() => step(-1)} disabled={!ordered.length || index === 0}>‹ Previous</button>
          <span className="muted">{ordered.length ? `${index >= 0 ? index + 1 : "–"} of ${ordered.length}` : "0 rows"}</span>
          <button className="btn" onClick={() => step(1)} disabled={!ordered.length || index === ordered.length - 1}>Next ›</button>
        </div>
        <div className="review-section">
          <div className="issues-group-head"><span>Measured differences · {ordered.length}</span></div>
          {!ordered.length && (
            <div className="muted review-empty">
              {changes.engine_changed || changes.output_changed
                ? "No compared element differs, but the resolved model does. Floors, roofs, stairs, framing members, wall finishes and derived pieces are not compared yet: check them in the plan or 3D."
                : "No compared element differs from the baseline."}
            </div>
          )}
          {groups.map((g) => (
            <div key={g.storey ?? "-"} className="review-storey">
              <div className="review-storey-head">{g.label}</div>
              {g.rooms.map((r) => (
                <div key={r.room ?? "-"} className="review-room">
                  <div className="review-room-head">
                    {r.room ? <>{labelWithoutTag(labels?.get(r.room)?.label, r.room) ?? "Room"} <span className="reader-mono muted">{r.room}</span></> : "Outside any room"}
                  </div>
                  {r.rows.map((c) => (
                    <ChangeRow key={rowKey(c)} change={c} focused={focused !== null && rowKey(focused) === rowKey(c)}
                      label={c.kind === "deleted" ? null : labelWithoutTag(labels?.get(c.tag)?.label, c.tag)} newFindings={newFindings} />
                  ))}
                </div>
              ))}
            </div>
          ))}
        </div>
        <ReviewFindingList changes={changes} />
        <div className="review-footer">
          <button className="btn" onClick={() => void copyReviewBrief(groups, focused)}>Copy review brief</button>
          <button className="btn review-primary" disabled={marking} onClick={markReviewed}>
            {marking ? "Saving baseline…" : "Mark reviewed"}
          </button>
          <button className="btn" disabled={marking} onClick={stopTracking}>Stop tracking</button>
        </div>
      </>
    );
  }

  return (
    <div className="changes-panel" role="region" aria-label="Changes">
      <div className="drawer-header">
        <h3>Changes{changes ? ` · ${ordered.length}` : ""}</h3>
        <button className="btn" onClick={() => setActivePanel(null)} title="Close changes"><Icon name="close" /></button>
      </div>
      <AsDrawnNote />
      {body}
    </div>
  );
}
