// Two pills in the banner stack. "Model updated · Review changes" appears once when an edit
// made outside this browser lands against a baseline; it never moves the camera. While a row is
// focused and the panel is closed (a phone sheet closes on a jump), a compact stepper keeps
// Previous / Next and Reviewed within reach.
import { useStore } from "../../state/store";
import { hasBaseline } from "../../state/review";
import { countUnreviewed, statusOf } from "../../model/reviewDecisions";
import { useReviewRows } from "./useReviewRows";

function openChanges() {
  const s = useStore.getState();
  s.dismissReviewNotice();
  if (s.activePanel !== "changes") s.setActivePanel("changes");
}

export function ReviewNotice() {
  const notice = useStore((s) => s.reviewNotice);
  const payload = useStore((s) => s.reviewChanges);
  const panelOpen = useStore((s) => s.activePanel === "changes");
  const decisions = useStore((s) => s.reviewDecisions);
  const dismiss = useStore((s) => s.dismissReviewNotice);
  const focusReviewChange = useStore((s) => s.focusReviewChange);
  const setDecision = useStore((s) => s.setReviewDecision);
  const { ordered, index, focused, step } = useReviewRows();

  if (notice && hasBaseline(payload)) {
    const pending = countUnreviewed(ordered, decisions);
    return (
      <div className="review-notice" role="status">
        <span>Model updated</span>
        <button className="btn" onClick={openChanges}>Review changes{pending ? ` (${pending})` : ""}</button>
        <button className="btn" onClick={dismiss} aria-label="Dismiss">×</button>
      </div>
    );
  }
  if (!focused || panelOpen) return null;
  return (
    <div className="review-notice" role="group" aria-label="Review stepper">
      <button className="btn" onClick={() => step(-1)} disabled={index <= 0} aria-label="Previous change">‹</button>
      <span className="review-notice-text">
        <span className="reader-mono">{focused.tag}</span> {focused.delta}
        <span className="muted"> · {index + 1}/{ordered.length}</span>
      </span>
      <button className="btn" onClick={() => step(1)} disabled={index >= ordered.length - 1} aria-label="Next change">›</button>
      {statusOf(decisions, focused) !== "reviewed" &&
        <button className="btn" onClick={() => setDecision(focused, "reviewed")}>Reviewed</button>}
      <button className="btn" onClick={openChanges}>Changes</button>
      <button className="btn" onClick={() => focusReviewChange(null)} aria-label="Stop stepping">×</button>
    </div>
  );
}
