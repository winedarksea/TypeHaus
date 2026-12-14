// Overview-scale clustering for plan diagnostic markers. At a whole-floor zoom, open ends and
// junction fallbacks along one wall stack into an illegible row of dots over the fixtures; a
// cluster draws them as one counted badge that a tap (or zooming in) splits back apart.
//
// Distances are screen pixels, i.e. world metres × scale, so the grouping depends on zoom
// only and a pan never reshuffles it.
import type { PlanWarningMarker } from "./planWarnings";
import type { Severity, Vec2 } from "./types";
import type { PlanBounds } from "./elementBounds";

/** Markers closer than this on screen share a badge (the single glyph is ~14 px across). */
export const MARKER_CLUSTER_RADIUS_PX = 26;

export interface MarkerCluster {
  key: string;
  /** Where the badge draws: the most severe member, so the badge sits on a real marker. */
  position: Vec2;
  members: PlanWarningMarker[];
  tier: Severity;
}

export interface MarkerGroups {
  /** Markers drawn (and tappable) on their own. */
  singles: PlanWarningMarker[];
  clusters: MarkerCluster[];
}

const TIER_RANK: Record<Severity, number> = { error: 2, warn: 1, info: 0 };
const rank = (tier: Severity) => TIER_RANK[tier];

/**
 * `maxScale` is the deepest zoom the plan allows: a group that would still sit inside one
 * badge there (an open end and a junction on the same node) could never be zoomed apart, so it
 * draws as singles instead, and a tap opens the first of them.
 */
export function clusterPlanMarkers(
  markers: readonly PlanWarningMarker[], scale: number, maxScale: number,
  radiusPx = MARKER_CLUSTER_RADIUS_PX,
): MarkerGroups {
  const radiusM = radiusPx / Math.max(scale, 1e-6);
  // Most severe first, so a cluster is anchored on (and coloured by) its worst member.
  const ordered = [...markers].sort((a, b) => rank(b.tier) - rank(a.tier));
  const groups: PlanWarningMarker[][] = [];
  for (const marker of ordered) {
    const home = groups.find(([anchor]) => Math.hypot(
      anchor.position[0] - marker.position[0], anchor.position[1] - marker.position[1]) <= radiusM);
    if (home) home.push(marker);
    else groups.push([marker]);
  }
  const singles: PlanWarningMarker[] = [];
  const clusters: MarkerCluster[] = [];
  for (const members of groups) {
    const [minX, minY, maxX, maxY] = boundsOf(members);
    const splittable = Math.hypot(maxX - minX, maxY - minY) * maxScale > radiusPx;
    if (members.length === 1 || !splittable) singles.push(...members);
    else clusters.push({
      key: `cluster-${members[0].key}`, position: members[0].position, members, tier: members[0].tier,
    });
  }
  return { singles, clusters };
}

/** The members' bounds, for a tap that zooms the cluster apart. */
export function clusterBounds(cluster: MarkerCluster): PlanBounds {
  return boundsOf(cluster.members);
}

function boundsOf(markers: readonly PlanWarningMarker[]): PlanBounds {
  const xs = markers.map((m) => m.position[0]);
  const ys = markers.map((m) => m.position[1]);
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}

/** "2 junctions · 1 open end" — the cluster's label, so its meaning is not colour alone. */
export function clusterSummary(cluster: MarkerCluster): string {
  const counts = new Map<string, number>();
  for (const member of cluster.members) {
    const noun = MARKER_KIND_NOUN[member.kind];
    counts.set(noun, (counts.get(noun) ?? 0) + 1);
  }
  return [...counts].map(([noun, n]) => `${n} ${noun}${n === 1 ? "" : "s"}`).join(" · ");
}

export const MARKER_KIND_NOUN: Record<PlanWarningMarker["kind"], string> = {
  intended_end: "intended end",
  open_end: "open end",
  junction: "junction",
};
