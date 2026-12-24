// The UI's shared vocabulary: the enumerations and small records every surface names when it
// talks about state — which tool is armed, which view is up, what a click resolved to, what a
// toast is. Split out of state/store.ts, which holds the store *machinery*; these are the
// nouns, and half the components import only these.
//
// They live one level below the store on purpose: model/visibility.ts and the 3D panel both
// need `Trade` and `SelectionKind`, and neither should have to reach through a module that
// constructs an EngineClient to get them.
import vocabulary from "../generated/vocabulary.json";

export type Tool = "select" | "wall" | "opening" | "placeable" | "room" | "stair" | "dimension" | "measure";
// Room tool: two taps draw a walled rectangle, or one tap claims an enclosed loop.
export type RoomMode = "rect" | "claim";
// Task-rail groups (Phase 2): high-level buckets whose flyout palettes expand to the
// concrete Tools above. `null` = no flyout open.
export type ToolGroup = "select" | "build" | "openings" | "components" | "measure";
export type ViewMode = "2d" | "split" | "3d";
export type ThreeMode = "nordic" | "schematic";
// How much name text the 2D plan carries. One control for both room labels and object names,
// because a plan dense enough to want fewer room labels wants fewer object labels too.
// "hover" shows a label only under the pointer (a selected element always shows its own).
export type LabelMode = "all" | "hover" | "off";
export type Workspace = "design" | "analyze" | "document"; // tool/drawer emphasis
// Building-science lenses (Phase 9): a lens semantically re-frames the model to answer one
// question. Air · water · thermal shipped first; vapour joined them once materials carried a
// sourced permeance (Material.vapor_permeance_at), which is what lets that lens report the
// actual perms per layer rather than only "this layer is tagged vapour".
export type Lens = "none" | "air" | "water" | "thermal" | "vapor";

// The trade vocabulary (→ emit/trades.py, generated into generated/vocabulary.json). A trade
// is a plausible separate bid; the viewer shows them in GROUPS (model/tradeVisibility.ts) and
// an element carries a SET of trades — a wall body is every trade its layers belong to — and
// draws iff any of them is visible. The literal union is what makes a typo a compile error;
// ALL_TRADES is the engine's list in construction order, and model/visibility.test.ts pins
// the two equal.
export type Trade =
  | "general" | "earth" | "drainage" | "landscaping"
  | "concrete" | "masonry"
  | "framing" | "stairs"
  | "roofing" | "gutters"
  | "siding" | "spray_foam" | "insulation" | "drywall" | "paint"
  | "openings"
  | "tile" | "flooring" | "resilient" | "carpentry" | "millwork" | "countertops"
  | "plumbing" | "electrical" | "low_voltage" | "mechanical"
  | "furniture";
export const ALL_TRADES: Trade[] = vocabulary.trades as Trade[];

// How solid the site sheet is drawn, 0..1 — the Views panel's Ground opacity slider. It sits
// here, not with the builder that consumes it (three/builders/site.ts re-exports it as
// EARTH_PLANE_OPACITY), so the store can hold the default without importing three: the 3D
// panel is code-split, and reaching into a builder for one number would drag the whole
// renderer back into the main bundle.
//
// The default reads as ground first — solid enough to sit on, still translucent enough to
// pick out the basement behind it. 1 buries the basement behind real dirt; the Site discipline
// checkbox still turns the sheet off outright, which is a different question.
export const DEFAULT_EARTH_OPACITY = 0.7;

// What colour that sheet is drawn in. Two choices, not a picker: the ground is either the
// planted field the sunken-garden court actually is (kbg-sod's own #5f7a4a, so the court
// reads continuous with the lot around it) or the bare-dirt brown the sheet has always been
// drawn at. Brown stays the default: it is the neutral one, it does not claim the whole lot
// is lawn, and green read loud enough under the translucent default to compete with the
// building — green is there for the moment the site, not the house, is the subject.
//
// The hexes live here beside the opacity for the same bundle reason — the store defaults to
// one without importing three.
export type EarthTone = "green" | "brown";
export const EARTH_TONE_HEX: Record<EarthTone, number> = {
  green: 0x5f7a4a, // library/materials.py kbg-sod, the SL-SG-FIELD turf
  brown: 0x806040,
};
export const DEFAULT_EARTH_TONE: EarthTone = "brown";

// The electrical-highlight tint: wiring devices, device boxes and wall plates, which are
// otherwise drawn in true product white. Amber reads against every cladding and finish.
export const ELECTRICAL_HIGHLIGHT_HEX = 0xff8a00;

// The work surfaces: the assembly / transition reader, the whole-model bill of parts, the
// panel schedule, and the luminaire schedule. Only one is up at a time — they are full-width
// readers, not inspectors, so stacking them would just hide the model. "circuits" and
// "lighting" are deliberately two
// readers over one `electrical` payload: an electrician sizing a breaker and a designer
// choosing a colour temperature are not looking for the same page.
// "data" is a fourth reader over the same `electrical` payload, beside "circuits" and
// "lighting", for the same reason those two are separate: an electrician sizing a breaker, a
// designer choosing a colour temperature and a low-voltage tech pulling CAT6 are not looking
// for the same page — and comms may not even share a raceway with the other two.
// "estimate" is a fifth reader over the takeoff payload, beside "bom": the BOM says what
// is in the house, the estimate ranks what it costs. Read-only — the house's price
// files are hand-authored and stay that way.
// "documents" is the odd one out and deliberately so: it is not a report over the model but
// the hub the reports now hang under, beside the permit drawings and the house's own notes.
// It is a DetailView rather than a panel because it is the same read-and-return, full-screen
// surface the readers are, and a contractor checking a sheet is not editing the plan.
export type DetailView = "none" | "assembly" | "bom" | "circuits" | "lighting" | "hvac" | "plumbing" | "data" | "estimate" | "engineering" | "building-science" | "space" | "documents";

// The Documents hub's three tabs. Drawings first: it is what a contractor opens the hub for.
export type DocumentsTab = "drawings" | "notes" | "reports";

// Every kind of model record the UI can hold selected. The first five are authored elements a
// patch can edit or delete; the rest are *derived* geometry the resolver computes (a post
// or beam solid, a footing's gravel bed, a roof, a framed floor, a tapered wedge, one
// framing member) —
// selectable and inspectable in 3D, but only editable through the element they came from. The
// same vocabulary is written into glTF node extras (emit/gltf/emitter.py::_SELECTION_KINDS) and
// emitted by the 3D pick handler (components/Panel3D.tsx), so all three surfaces agree on what
// a click resolves to. "member" is UI-only for now: the glb emitter merges framing into shared
// nodes, so only the model.json render path can resolve a click to a single stick.
export type SelectionKind =
  | "wall" | "opening" | "room" | "stair" | "canvas_object"
  | "solid" | "footing_bedding" | "floor" | "roof" | "brace" | "wedge" | "member" | "paneling"
  | "alarm";
export const ALL_SELECTION_KINDS: SelectionKind[] = [
  "wall", "opening", "room", "stair", "canvas_object", "solid", "footing_bedding", "floor", "roof",
  "brace", "wedge", "member", "paneling", "alarm",
];
export const DERIVED_SELECTION_KINDS: SelectionKind[] = [
  "solid", "footing_bedding", "floor", "roof", "brace", "wedge", "member",
];

export interface Selection {
  kind: SelectionKind | null;
  uid: string | null;
  /** One board of the selected opening (a casing leg, a jamb, a hinge); null = the whole. */
  piece?: string | null;
}

export interface ViewTransform {
  scale: number; // pixels per meter
  tx: number; // pixel pan
  ty: number;
}

export interface Conflict {
  message: string;
  changed?: string[];
}

export interface Toast {
  id: number;
  message: string;
  kind: "info" | "error";
}
