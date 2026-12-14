// Fit plan bounds into the part of the plan pane nothing floats over. The pane runs under the
// top bar, rail, status rail, inspector and drawers, so the visible drawing is the pane minus
// whatever chrome overlaps it — measured, not assumed, since every breakpoint docks differently.
import type { PlanBounds } from "../../model/elementBounds";
import type { ViewTransform } from "../../state/vocabulary";
import { clampScale } from "./PlanChrome";

export interface Box { left: number; top: number; right: number; bottom: number }

/** Chrome that floats over the plan pane. */
export const PLAN_OBSTRUCTIONS = [
  ".topbar", ".nav-rail", ".bottom-nav", ".statusrail", ".inspector", ".inspector-peek",
  ".issues-drawer", ".project-drawer", ".views-panel", ".changes-panel", ".banner-stack",
].join(", ");

const FIT_PADDING_PX = 48;
/** An obstruction that would leave less than this share of the pane is ignored, not cut. */
const MIN_KEPT_SHARE = 0.3;

const area = (box: Box) => Math.max(0, box.right - box.left) * Math.max(0, box.bottom - box.top);

/** Shrink `pane` off each overlapping box from whichever side keeps the most area. */
export function unobstructedBox(pane: Box, obstructions: readonly Box[]): Box {
  let free = pane;
  for (const ob of obstructions) {
    if (ob.right <= free.left || ob.left >= free.right || ob.bottom <= free.top || ob.top >= free.bottom) continue;
    const cuts: Box[] = [
      { ...free, left: ob.right }, { ...free, right: ob.left },
      { ...free, top: ob.bottom }, { ...free, bottom: ob.top },
    ];
    const best = cuts.reduce((a, b) => (area(b) > area(a) ? b : a));
    if (area(best) >= area(pane) * MIN_KEPT_SHARE) free = best;
  }
  return free;
}

/** The view that centres `bounds` in `box` (svg-relative pixels) at the largest fitting scale. */
export function fitView(bounds: PlanBounds, box: Box, padding = FIT_PADDING_PX): ViewTransform {
  const [minX, minY, maxX, maxY] = bounds;
  const width = Math.max(1, box.right - box.left - padding * 2);
  const height = Math.max(1, box.bottom - box.top - padding * 2);
  const scale = clampScale(Math.min(width / Math.max(maxX - minX, 0.1), height / Math.max(maxY - minY, 0.1)));
  const cx = (box.left + box.right) / 2;
  const cy = (box.top + box.bottom) / 2;
  return { scale, tx: cx - ((minX + maxX) / 2) * scale, ty: cy + ((minY + maxY) / 2) * scale };
}

/** The svg's own free box, in svg-relative pixels. */
export function measureFreeBox(svg: SVGSVGElement): Box {
  const rect = svg.getBoundingClientRect();
  const boxes = [...document.querySelectorAll(PLAN_OBSTRUCTIONS)].map((el) => el.getBoundingClientRect())
    .filter((r) => r.width > 0 && r.height > 0)
    .map((r) => ({ left: r.left - rect.left, top: r.top - rect.top, right: r.right - rect.left, bottom: r.bottom - rect.top }));
  return unobstructedBox({ left: 0, top: 0, right: rect.width, bottom: rect.height }, boxes);
}
