// One measured difference: what it is, what changed (the engine's measured delta, never a
// cause), the reviewer's decision, and any new finding that names it — offered as a possible
// dependency, not as a consequence.
import { useEffect, useRef, useState } from "react";
import { useStore } from "../../state/store";
import type { ReviewChange, ReviewFinding } from "../../engine/reviewTypes";
import { evidenceHash, statusOf } from "../../model/reviewDecisions";
import { classWord, findingsNaming, KIND_LABEL } from "../../model/reviewRows";

const STATUS_TEXT = { unreviewed: "Not reviewed", reviewed: "Reviewed", "sent-back": "Sent back" } as const;

export function ChangeRow({ change, label, focused, newFindings }: {
  change: ReviewChange;
  /** The current model's name for it (type or occupancy); null falls back to the class word. */
  label: string | null;
  focused: boolean;
  newFindings: readonly ReviewFinding[];
}) {
  const decisions = useStore((s) => s.reviewDecisions);
  const setDecision = useStore((s) => s.setReviewDecision);
  const focus = useStore((s) => s.focusReviewChange);
  const status = statusOf(decisions, change);
  const note = decisions[evidenceHash(change)]?.note ?? "";
  const [draft, setDraft] = useState<string | null>(null);
  const ref = useRef<HTMLDivElement>(null);
  const related = findingsNaming(change, newFindings);
  const name = label ?? classWord(change.ifc_class);

  // Previous / Next move the focus from outside the row: keep it on screen.
  useEffect(() => {
    if (focused) ref.current?.scrollIntoView({ block: "nearest" });
  }, [focused]);

  return (
    <div ref={ref} className={`change-row status-${status}${focused ? " focused" : ""}`}>
      <button className="change-jump" onClick={() => focus(change)} aria-current={focused || undefined}
        title={change.kind === "deleted" ? "Show where it was" : `Show ${change.tag}`}>
        <span className={`change-kind kind-${change.kind}`}>{KIND_LABEL[change.kind]}</span>
        <span className="change-name">
          {name} <span className="reader-mono">{change.tag}</span>
          {change.was_tag && <span className="muted"> (was {change.was_tag})</span>}
        </span>
        <span className="change-delta">{change.delta || "No measured delta"}</span>
        {change.confidence < 1 && (
          <span className="muted change-confidence">
            Matched by geometry, {Math.round(change.confidence * 100)}% confidence
          </span>
        )}
      </button>
      {related.length > 0 && (
        <div className="change-related muted">
          Possibly related: {related.length === 1 ? "a new finding names" : `${related.length} new findings name`} this
          element ({related.map((f) => f.check_id).join(", ")})
        </div>
      )}
      <div className="change-actions">
        <span className={`change-status status-${status}`}>{STATUS_TEXT[status]}</span>
        {status !== "reviewed" && (
          <button className="btn" onClick={() => setDecision(change, "reviewed")}>Reviewed</button>
        )}
        {status !== "sent-back" && draft === null && (
          <button className="btn" onClick={() => setDraft(note)}>Send back</button>
        )}
        {status !== "unreviewed" && draft === null && (
          <button className="btn" onClick={() => setDecision(change, "unreviewed")}>Undo</button>
        )}
      </div>
      {status === "sent-back" && note && draft === null && (
        <button className="change-note" onClick={() => setDraft(note)} title="Edit the note">{note}</button>
      )}
      {draft !== null && (
        <form className="change-note-form" onSubmit={(e) => {
          e.preventDefault();
          setDecision(change, "sent-back", draft.trim() || undefined);
          setDraft(null);
        }}>
          <textarea value={draft} autoFocus rows={2} aria-label={`Note for ${change.tag}`}
            placeholder="What should change?" onChange={(e) => setDraft(e.target.value)} />
          <div className="change-actions">
            <button className="btn" type="submit">Send back</button>
            <button className="btn" type="button" onClick={() => setDraft(null)}>Cancel</button>
          </div>
        </form>
      )}
    </div>
  );
}
