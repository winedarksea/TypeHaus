// Plan chrome rules from the design review: marker clustering, room-name collision avoidance,
// and the visibility summary that must not say "All trades" over partial groups.
import { clusterPlanMarkers } from "./planMarkerClusters";
import type { PlanWarningMarker } from "./planWarnings";
import { placeLabels } from "./roomLabelPlacement";
import { visibilitySummary } from "./visibilitySummary";
import { allVisibleTrades, defaultVisibleTrades } from "./tradeVisibility";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const marker = (key: string, x: number, tier: PlanWarningMarker["tier"]): PlanWarningMarker => ({
  key, id: key, code: "plan.open_wall_end", tier, kind: "open_end", title: key, message: "",
  position: [x, 0], elementTags: [], findings: [],
});

export function runPlanChromeTests() {
  // 0.1 m apart: one badge at 50 px/m (5 px), two markers at 1000 px/m (100 px).
  const markers = [marker("a", 0, "info"), marker("b", 0.1, "error")];
  const overview = clusterPlanMarkers(markers, 50, 2000);
  assert(overview.clusters.length === 1 && overview.singles.length === 0, "Nearby markers cluster at overview zoom");
  assert(overview.clusters[0].tier === "error", "A cluster takes its worst member's tier");
  assert(clusterPlanMarkers(markers, 1000, 2000).singles.length === 2, "Zooming in splits a cluster");
  const sameNode = [marker("c", 0, "warn"), marker("d", 0.001, "error")];
  assert(clusterPlanMarkers(sameNode, 50, 2000).clusters.length === 0,
    "Markers no zoom can separate are never clustered");

  const box = (left: number) => ({ left, top: 0, right: left + 40, bottom: 16 });
  const placed = placeLabels([
    { key: "small", priority: 10, box: box(20) },
    { key: "large", priority: 100, box: box(0) },
    { key: "apart", priority: 5, box: box(200) },
  ]);
  assert(placed.has("large") && placed.has("apart") && !placed.has("small"),
    "The larger room keeps its label; an overlapping smaller one is skipped");

  assert(visibilitySummary(defaultVisibleTrades()) === "Default visibility",
    "The initial recipe is named as the default, not as all trades");
  assert(visibilitySummary(allVisibleTrades()) === "All trades", "All trades means every key on");
}
