import type { IconName } from "../../icons/names";
import type { DetailView, DocumentsTab, Tool, ToolGroup } from "../../state/vocabulary";

/**
 * The chrome's contents as data rather than as repeated JSX, so adding a destination or a
 * tool means adding a row here instead of copy-pasting a block.
 */

export interface ReportSpec {
  id: Exclude<DetailView, "none">;
  label: string;
  icon: IconName;
  hint: string;
}

/**
 * The full-screen readers. These are destinations, not toolbar actions, which is the
 * argument for collapsing them behind one trigger rather than a row of buttons.
 */
export const REPORTS: ReportSpec[] = [
  { id: "engineering", label: "Engineering calculations", icon: "report",
    hint: "Live criteria, register, family calculations, and member appendices" },
  { id: "building-science", label: "Building science", icon: "report",
    hint: "Energy loads, facade glazing, condensation, and missing inputs" },
  { id: "space", label: "Space & dimensions", icon: "report",
    hint: "Areas, storage, building heights, and exterior footprints" },
  { id: "assembly", label: "Assembly details", icon: "wall",
    hint: "Transitions, resolved conditions, layer stacks" },
  { id: "bom", label: "Bill of materials", icon: "report",
    hint: "Every part in the model" },
  { id: "estimate", label: "Estimate", icon: "report",
    hint: "Priced rows, bid ladder, $/sf" },
  { id: "circuits", label: "Circuits", icon: "report",
    hint: "Panel schedule, service load, conduit, PV" },
  { id: "hvac", label: "HVAC", icon: "report",
    hint: "Heat-pump systems, zone loads, ducts, registers, ERV" },
  { id: "plumbing", label: "Plumbing", icon: "report",
    hint: "Isometric riser, fixture units, pipe takeoff, cast-in sleeves" },
  { id: "lighting", label: "Lighting", icon: "report",
    hint: "Luminaire schedule, controls, LED runs, connected load" },
  // Reachable only from the command palette until the Documents hub: the top bar's Reports
  // menu rendered this list too, so a reader missing from it was a reader with no home.
  { id: "data", label: "Data", icon: "report",
    hint: "Low-voltage devices, comms raceways, PoE budget" },
];

/**
 * The Documents destination, one entry per tab of the hub.
 *
 * It replaced the top bar's Reports menu rather than sitting beside it: the readers above
 * are one of three things a contractor reads (the drawings and the house's notes are the
 * other two). One trigger was one too few, though — "Documents" names the container, not
 * the thing you came for, so reaching a report cost a click into the hub and a second onto
 * its tab strip. The strip stays (a note's "on sheet A-401" chip still has to cross to the
 * drawings), and the rail now enters it at the right tab.
 */
export interface DocumentsDestinationSpec {
  tab: DocumentsTab;
  label: string;
  icon: IconName;
  hint: string;
}

export const DOCUMENT_DESTINATIONS: DocumentsDestinationSpec[] = [
  { tab: "drawings", label: "Drawings", icon: "drawing",
    hint: "The permit set — sheets, details, schedules" },
  { tab: "notes", label: "Notes", icon: "note",
    hint: "Design and product notes for this house" },
  { tab: "reports", label: "Reports", icon: "report",
    hint: "Engineering, building science, space, assemblies, quantities, and trade schedules" },
];

/** The hub as one destination — the phone bar has room for a container, not three tabs. */
export const DOCUMENTS_DESTINATION = {
  id: "documents" as const,
  label: "Documents",
  icon: "description" as IconName,
  hint: "Permit drawings, design and product notes, and the model reports",
};

/**
 * The site surface, as one destination.
 *
 * One entry, not two: Board and Inspections are pages *inside* the site surface and have
 * their own nav there. Putting both in this rail would give the design chrome two rows that
 * only make sense somewhere else.
 */
export const SITE_DESTINATION = {
  id: "site" as const,
  label: "Site",
  icon: "site" as IconName,
  hint: "The build board and the inspection list — what happens on site",
};

/** The two pages inside the site surface, for its own navigation bar/rail. */
export const SITE_PAGES = [
  { id: "board" as const, label: "Board", icon: "checklist" as IconName,
    hint: "Visits, what is ready, and what is in the way" },
  { id: "inspections" as const, label: "Inspections", icon: "inspection" as IconName,
    hint: "Every inspection and what stands before it" },
];

export interface ToolSpec {
  id: Tool;
  icon: IconName;
  label: string;
  hint: string;
}

export interface ToolGroupSpec {
  id: ToolGroup;
  icon: IconName;
  label: string;
  tools: ToolSpec[];
}

/**
 * The authoring tools, shown only in Edit mode (state/editMode.ts). Resize wall lives here
 * rather than beside the tape: it drives a wall's length, which is a write.
 */
export const EDIT_TOOL_GROUPS: ToolGroupSpec[] = [
  { id: "select", icon: "cursor", label: "Select", tools: [
    { id: "select", icon: "cursor", label: "Select", hint: "Select, drag and resize elements" },
  ] },
  { id: "build", icon: "wall", label: "Build", tools: [
    { id: "wall", icon: "wall", label: "Wall", hint: "Draw wall (tap → tap; Shift = ortho)" },
    { id: "room", icon: "room", label: "Room", hint: "Claim a room" },
    { id: "stair", icon: "stairs", label: "Stair", hint: "Add a stair (tap on a floor)" },
    { id: "dimension", icon: "dimension", label: "Resize wall", hint: "Tap a wall, then type its new length" },
  ] },
  { id: "openings", icon: "opening", label: "Openings", tools: [
    { id: "opening", icon: "opening", label: "Window / Door", hint: "Place a window or door on a wall" },
  ] },
  { id: "components", icon: "component", label: "Components", tools: [
    { id: "placeable", icon: "component", label: "Place", hint: "Place furniture, fixtures, and devices" },
  ] },
];

/** The read-only tape: a top-level destination, usable offline and outside Edit. */
export const MEASURE_TOOL: ToolSpec = {
  id: "measure", icon: "measure", label: "Measure",
  hint: "Tap two points to measure the model (Shift = ortho)",
};

/** Which group owns the active tool — drives the rail's active highlight. */
export const GROUP_OF_TOOL: Record<Tool, ToolGroup> = {
  select: "select",
  wall: "build",
  room: "build",
  stair: "build",
  dimension: "build",
  opening: "openings",
  placeable: "components",
  measure: "measure",
};

export const VIEW_MODES = [
  { id: "2d", label: "2D", icon: "view-2d" as IconName, hint: "Plan only" },
  { id: "split", label: "Split", icon: "view-split" as IconName, hint: "Plan and model side by side" },
  { id: "3d", label: "3D", icon: "view-3d" as IconName, hint: "Model only" },
] as const;
