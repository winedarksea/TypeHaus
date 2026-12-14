// Plan diagnostic markers (→ model/planWarnings.ts), drawn so their meaning survives without
// colour: a ring is a deliberate free end (nothing to fix), a diamond is an unresolved joint
// (an unjoined end or a junction fallback), and a square pip says check findings name it.
// Nearby markers fold into one counted badge at overview zoom; a tap on the badge zooms it
// apart (→ model/planMarkerClusters.ts). Singles are tapped through toolDispatch, which
// resolves them under pointer capture. A badge stops its pointerdown, so the canvas neither
// captures nor selects, and expands on click: a press dragged off it does nothing.
import { memo } from "react";
import type { PlanWarningMarker } from "../../model/planWarnings";
import {
  clusterSummary, MARKER_KIND_NOUN, type MarkerCluster, type MarkerGroups,
} from "../../model/planMarkerClusters";
import type { Vec2 } from "../../model/types";
import { NORDIC_ACCENT } from "../../nordic/palette";
import { PLAN_TEXT_HALO, PlanLabel } from "./PlanLabelLayer";

/** px/m at which every single marker also prints its short label (≈ 1/4" = 1' on screen). */
const MARKER_LABEL_SCALE = 90;

const tierColor = (tier: string) => tier === "error" ? "var(--error)"
  : tier === "warn" ? "var(--warn)" : NORDIC_ACCENT;

const openFindings = (marker: PlanWarningMarker) =>
  marker.findings.filter((f) => f.tier === "error" || f.tier === "warn").length;

export function markerLabel(marker: PlanWarningMarker): string {
  const noun = MARKER_KIND_NOUN[marker.kind];
  const findings = openFindings(marker);
  const head = noun[0].toUpperCase() + noun.slice(1);
  return findings ? `${head} · ${findings} finding${findings === 1 ? "" : "s"}` : head;
}

function MarkerGlyph({ marker, x, y, active }: { marker: PlanWarningMarker; x: number; y: number; active: boolean }) {
  const grow = active ? 1.25 : 1;
  const color = tierColor(marker.tier);
  const findings = openFindings(marker);
  return (
    <>
      {marker.kind === "intended_end" ? (
        <circle cx={x} cy={y} r={5.5 * grow} fill="var(--canvas-white)" stroke={color} strokeWidth={2} />
      ) : (
        <path d={`M ${x} ${y - 7.5 * grow} L ${x + 7.5 * grow} ${y} L ${x} ${y + 7.5 * grow} L ${x - 7.5 * grow} ${y} Z`}
          fill={color} stroke="var(--canvas-white)" strokeWidth={1.5} />
      )}
      {findings > 0 && (
        <rect x={x + 4} y={y - 11} width={7} height={7} fill="var(--error)"
          stroke="var(--canvas-white)" strokeWidth={1.25} />
      )}
    </>
  );
}

function ClusterBadge({ cluster, project, onExpand }: {
  cluster: MarkerCluster;
  project: (p: Vec2) => Vec2;
  onExpand: (cluster: MarkerCluster) => void;
}) {
  const [x, y] = project(cluster.position);
  const summary = clusterSummary(cluster);
  return (
    <g style={{ cursor: "zoom-in" }} role="button" tabIndex={0} aria-label={`${summary} — zoom in to separate`}
      onPointerDown={(event) => { event.stopPropagation(); event.preventDefault(); }}
      onClick={(event) => { event.stopPropagation(); onExpand(cluster); }}
      onKeyDown={(event) => {
        if (event.key !== "Enter" && event.key !== " ") return;
        event.preventDefault();
        onExpand(cluster);
      }}>
      <circle cx={x} cy={y} r={13} fill="var(--canvas-white)" stroke={tierColor(cluster.tier)} strokeWidth={2.5} />
      <text x={x} y={y + 4} fontSize={11} fontWeight={800} textAnchor="middle"
        fill="var(--canvas-ink)" pointerEvents="none">{cluster.members.length}</text>
      <title>{`${summary} — tap to zoom in`}</title>
    </g>
  );
}

export const WarningMarkerLayer = memo(function WarningMarkerLayer({
  groups, activeKey, scale, project, onOpen, onExpand,
}: {
  groups: MarkerGroups;
  activeKey: string | null;
  scale: number;
  project: (p: Vec2) => Vec2;
  onOpen: (marker: PlanWarningMarker, event: React.MouseEvent) => void;
  onExpand: (cluster: MarkerCluster) => void;
}) {
  const labelled = scale >= MARKER_LABEL_SCALE;
  return (
    <>
      {groups.singles.map((marker) => {
        const [x, y] = project(marker.position);
        const active = activeKey === marker.key;
        return (
          <g key={marker.key} style={{ cursor: "pointer" }} onClick={(event) => onOpen(marker, event)}>
            <circle cx={x} cy={y} r={12} fill="transparent" />
            <MarkerGlyph marker={marker} x={x} y={y} active={active} />
            {(labelled || active) && (
              <PlanLabel><text x={x + 11} y={y + 4} fontSize={10} fontWeight={600}
                fill="var(--canvas-ink)" style={PLAN_TEXT_HALO}>{markerLabel(marker)}</text></PlanLabel>
            )}
            <title>{marker.title} · {marker.id} — click for details</title>
          </g>
        );
      })}
      {groups.clusters.map((cluster) => (
        <ClusterBadge key={cluster.key} cluster={cluster} project={project} onExpand={onExpand} />
      ))}
    </>
  );
});
