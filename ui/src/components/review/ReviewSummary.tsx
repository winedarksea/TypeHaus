// The comparison's identity: which baseline, when, and which layers moved under it. A row count
// alone can't say "the engine changed geometry we don't compare", so this says it in words.
import type { ReviewChanges } from "../../engine/reviewTypes";
import { movedLayers } from "../../model/reviewRows";
import { useStore } from "../../state/store";

function when(iso: string): string {
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? iso
    : date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

export function ReviewSummary({ changes }: { changes: ReviewChanges }) {
  const pendingModel = useStore((s) => s.model?.checksPending ?? false);
  const base = changes.baseline;
  const layers = movedLayers(changes);
  const checksPending = changes.checks_pending || pendingModel || changes.findings.status === "checks_pending";
  return (
    <div className="review-summary">
      <div>
        Since <b>{base.label ?? "the last review"}</b>{" "}
        <span className="muted">· {when(base.created_at)} · <span className="reader-mono">{base.baseline_id}</span></span>
      </div>
      <div className="review-layers">
        {layers.length ? <>Changed: {layers.join(", ")}</> : <>Plan source, engine and resolved model all match the baseline.</>}
        {changes.current.engine_stale && (
          <span className="review-warn"> · Server is running older engine code than is on disk; restart it.</span>
        )}
      </div>
      {checksPending && <div className="review-pending" role="status"><b>Checks pending</b> · finding changes are not final</div>}
    </div>
  );
}
