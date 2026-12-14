import { useStore } from "../../state/store";
import { hasBaseline } from "../../state/review";
import { viewParamsFor } from "../../state/viewUrl";
import { buildReviewBrief } from "../../model/reviewBrief";
import type { ReviewChange } from "../../engine/reviewTypes";
import type { ReviewStoreyGroup } from "../../model/reviewRows";

/** The address-bar link for the focused row's storey, built the way ViewsPanel's Copy link is. */
function linkTo(change: ReviewChange): string {
  const s = useStore.getState();
  const query = viewParamsFor({ ...s, activeStorey: change.storey ?? s.activeStorey });
  return window.location.origin + window.location.pathname + (query ? `?${query}` : "");
}

export async function copyReviewBrief(groups: readonly ReviewStoreyGroup[], focused: ReviewChange | null) {
  const s = useStore.getState();
  if (!hasBaseline(s.reviewChanges)) return;
  const text = buildReviewBrief(s.reviewChanges, groups, s.reviewDecisions,
    focused ? { tag: focused.tag, link: linkTo(focused) } : null);
  try {
    await navigator.clipboard.writeText(text);
    s.toast("Review brief copied");
  } catch (err) {
    s.toast(`Could not copy the review brief: ${(err as Error).message}`, "error");
  }
}
