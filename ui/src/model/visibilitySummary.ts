// One line saying what the visibility recipe is, shared by the Views panel and the status
// rail. "All trades" is said only when literally every key is on: the default hides some
// facets (sheathing), so a default view has partial groups and must not claim "All".
import {
  ALL_VISIBILITY_KEYS, defaultVisibleTrades, groupState, ROLE_PRESETS, expandRolePreset,
  TRADE_GROUPS, type VisibilityKey, type VisibleTrades,
} from "./tradeVisibility";
import { FLASHING_FACETS } from "./visibilityFacets";

const sameAs = (visible: VisibleTrades, wanted: Set<VisibilityKey>) =>
  ALL_VISIBILITY_KEYS.every((key) => (visible[key] !== false) === wanted.has(key));

export function visibilitySummary(visible: VisibleTrades): string {
  const defaults = defaultVisibleTrades();
  if (sameAs(visible, new Set(ALL_VISIBILITY_KEYS.filter((key) => defaults[key])))) return "Default visibility";
  if (sameAs(visible, new Set(ALL_VISIBILITY_KEYS))) return "All trades";
  if (sameAs(visible, new Set(FLASHING_FACETS))) return "Flashing only";
  for (const [role, preset] of Object.entries(ROLE_PRESETS)) {
    if (sameAs(visible, new Set(expandRolePreset(preset)))) return `${role} preset`;
  }
  const states = TRADE_GROUPS.map((group) => groupState(group.id, visible));
  const on = states.filter((state) => state === "on").length;
  const partial = states.filter((state) => state === "mixed").length;
  return `${on} of ${states.length} groups${partial ? ` · ${partial} partial` : ""}`;
}
