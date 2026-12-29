import type { IconName } from "../icons/names";

/**
 * The left-hand panel destinations, as one enum rather than three independent booleans.
 *
 * The booleans were already subtly wrong: setProjectDrawerOpen and setViewsPanelOpen each
 * force-closed the other, but setIssuesDrawerOpen closed neither, so Issues and Views could
 * both be open at once. Once all three are peer destinations in the navigation rail, "one at
 * a time" has to hold structurally instead of as two pairwise special cases — and the rail's
 * aria-selected needs a single source of truth rather than three booleans to re-derive from.
 */
// "changes" is the review loop (the front-end design review §5), under Issues in the rail.
export type PanelId = "project" | "views" | "issues" | "changes" | "options";

export interface PanelSpec {
  id: PanelId;
  label: string;
  icon: IconName;
  hint: string;
  /** The rail's primary tile: tinted, above a divider, pulsing until first opened. */
  primary?: boolean;
}

/**
 * Order is the rail's order, top to bottom. Views sits first among the view-state panels
 * because it is the most-used destination in the app.
 */
export const PANELS: PanelSpec[] = [
  {
    id: "views",
    label: "Views",
    icon: "layers",
    hint: "Level, disciplines, saved view recipes",
    primary: true,
  },
  {
    id: "project",
    label: "Project",
    icon: "folder",
    hint: "House setup, hierarchy, assemblies, roof, details",
  },
  {
    id: "issues",
    label: "Issues",
    icon: "error",
    hint: "Errors, warnings and advisories from the model checks",
  },
  {
    id: "changes",
    label: "Changes",
    icon: "checklist",
    hint: "What changed since the last reviewed model, and what the checks say now",
  },
  {
    // Off the rail: the top bar (More on a phone) opens it, and only when the house has variants.
    id: "options",
    label: "Variants",
    icon: "component",
    hint: "Choose variants of this house",
  },
];
