// The review loop on the plan: the baseline footprint dashed, the current one solid, and the
// measured delta as a label. A deleted element has only its dashed old outline. The focused row
// draws strong; with the Changes panel open, every other row on this storey draws faint.
import { useMemo } from "react";
import { useStore } from "../../state/store";
import { hasBaseline } from "../../state/review";
import { rowKey } from "../../model/reviewRows";
import type { ReviewChange, ReviewFootprint } from "../../engine/reviewTypes";
import type { Vec2 } from "../../model/types";
import { PLAN_TEXT_HALO, PlanLabel } from "./PlanLabelLayer";

type Project = (p: Vec2) => Vec2;

function Footprint({ footprint, project, dashed, className }: {
  footprint: ReviewFootprint; project: Project; dashed: boolean; className: string;
}) {
  const dash = dashed ? "6 4" : undefined;
  const points = (pts: [number, number][]) => pts.map((p) => project(p).join(",")).join(" ");
  if (footprint.ring?.length) {
    return <polygon className={className} points={points(footprint.ring)} strokeDasharray={dash} />;
  }
  if (footprint.line?.length) {
    return <polyline className={className} points={points(footprint.line)} strokeDasharray={dash} fill="none" />;
  }
  const [minX, minY, maxX, maxY] = footprint.bbox;
  const [x0, y0] = project([minX, maxY]);
  const [x1, y1] = project([maxX, minY]);
  return <rect className={className} x={x0} y={y0} width={Math.max(1, x1 - x0)} height={Math.max(1, y1 - y0)}
    strokeDasharray={dash} />;
}

function ChangeShape({ change, project, focused }: { change: ReviewChange; project: Project; focused: boolean }) {
  const tone = focused ? "focused" : "faint";
  const anchor = (change.new ?? change.old)!.bbox;
  const [lx, ly] = project([(anchor[0] + anchor[2]) / 2, anchor[3]]);
  return (
    <g className={`change-shape ${tone}`}>
      {change.old && <Footprint footprint={change.old} project={project} dashed className="change-old" />}
      {change.new && <Footprint footprint={change.new} project={project} dashed={false} className="change-new" />}
      {focused && (
        <PlanLabel>
          <text x={lx} y={ly - 8} textAnchor="middle" className="change-label" fontSize={12} style={PLAN_TEXT_HALO}>
            {`${change.tag}: ${change.delta || change.kind}`}
          </text>
        </PlanLabel>
      )}
    </g>
  );
}

// Past this many rows on one storey the faint context is noise (and SVG cost): focused only.
const MAX_CONTEXT_ROWS = 150;

export function ChangeOverlay({ project, activeStorey }: { project: Project; activeStorey: string | null }) {
  const payload = useStore((s) => s.reviewChanges);
  const focus = useStore((s) => s.reviewFocus);
  const panelOpen = useStore((s) => s.activePanel === "changes");
  // The comparison is of the house as drawn; it would not line up on an option.
  const optionShown = useStore((s) => s.variantPicks.length > 0);
  // Re-filtered only when the comparison, storey or focus moves, not on every pan frame.
  const shown = useMemo(() => {
    if (!hasBaseline(payload) || (!focus && !panelOpen)) return [];
    const onStorey = payload.changes.filter((c) => (c.old || c.new) && c.storey === activeStorey);
    const rows = panelOpen && onStorey.length <= MAX_CONTEXT_ROWS
      ? [...onStorey] : onStorey.filter((c) => rowKey(c) === focus);
    // Focused last, so it paints over its neighbours.
    return rows.sort((a, b) => Number(rowKey(a) === focus) - Number(rowKey(b) === focus));
  }, [payload, activeStorey, focus, panelOpen]);
  if (!shown.length || optionShown) return null;
  return (
    <g className="change-overlay" pointerEvents="none" aria-label="Changes since the baseline">
      {shown.map((c) => <ChangeShape key={rowKey(c)} change={c} project={project} focused={rowKey(c) === focus} />)}
    </g>
  );
}
