import { useMemo } from "react";
import { useStore } from "../../state/store";
import { hasBaseline } from "../../state/review";
import { groupChanges, orderedChanges, rowKey } from "../../model/reviewRows";
import type { ReviewChange } from "../../engine/reviewTypes";
import { countUnreviewed } from "../../model/reviewDecisions";

/** The grouped rows, their reading order, and Previous / Next over it. Shared by the panel and
 *  the floating stepper so both walk the same order. */
export function useReviewRows() {
  const payload = useStore((s) => s.reviewChanges);
  const model = useStore((s) => s.model);
  const focus = useStore((s) => s.reviewFocus);
  const focusReviewChange = useStore((s) => s.focusReviewChange);
  const changes = hasBaseline(payload) ? payload : null;
  const groups = useMemo(() => (changes ? groupChanges(changes.changes, model) : []), [changes, model]);
  const ordered = useMemo(() => orderedChanges(groups), [groups]);
  const index = focus === null ? -1 : ordered.findIndex((c) => rowKey(c) === focus);
  const focused: ReviewChange | null = index >= 0 ? ordered[index] : null;
  const step = (direction: 1 | -1) => {
    if (!ordered.length) return;
    const next = index < 0 ? (direction > 0 ? 0 : ordered.length - 1)
      : Math.min(ordered.length - 1, Math.max(0, index + direction));
    focusReviewChange(ordered[next]);
  };
  return { changes, groups, ordered, index, focused, step };
}

/** The rail badge: rows nobody has decided on yet. 0 without a baseline. */
export function useUnreviewedCount(): number {
  const payload = useStore((s) => s.reviewChanges);
  const decisions = useStore((s) => s.reviewDecisions);
  return hasBaseline(payload) ? countUnreviewed(payload.changes, decisions) : 0;
}
