import type { DoorwayAssembly } from "./doorway";
import type { SelectionKind } from "../state/vocabulary";
// TypeScript mirror of the server's model.json contract. All geometry is canonical SI
// meters; the UI is a pure view over this document and never re-measures geometry. Keep this
// file in lockstep with `model_to_dict` — enforced by
// `test_every_payload_key_has_a_ui_type` (packages/engine/tests/test_model_json.py), which
// walks `model_to_dict`'s emitted keys for the catlin house and asserts each appears here.

export type Vec2 = [number, number];
// A 3D project-frame point (x, y, z) in metres — a swept run's path.
export type Vec3 = [number, number, number];

/** Mirror of the engine's `DoorOperation` enum (model/enums.py). */
export type DoorOperation =
  | "swing"
  | "double_swing"
  | "slide"
  | "pocket"
  | "bifold"
  | "overhead";

/** Mirror of the engine's `WindowOperation` enum (model/enums.py). */
export type WindowOperation =
  | "fixed"
  | "casement"
  | "double_hung"
  | "slider"
  | "awning"
  | "tilt_turn";

export interface Provenance {
  file: string;
  line: number;
  // false → runtime-captured (params-generated) authorship: a read-only "defined here"
  // pointer, never a writeback destination.
  editable: boolean;
}

/** Engine-generated finish geometry in project metres, with crisp per-face normals. */
// A mesh on the wire (→ server/model_json_mesh.py): flat integer positions of `quantum`
// metres, flat triangle indices, and unit normals scaled by 1e4 where the engine has them,
// each stream delta-coded per axis. Decode with three/mesh.ts; `triangles.length / 3` is
// still the triangle count.
export interface PackedMesh {
  quantum: number;
  positions: number[];
  triangles: number[];
  normals?: number[];
}

export type SurfaceMesh = PackedMesh;

export interface Layer {
  surface_mesh?: SurfaceMesh | null;
  name: string;
  function: string;
  material: string;
  thickness_m: number;
  // The construction trade this band belongs to (→ vocabulary/trade_rules.py layer_trade). The
  // viewer uses it by default; `view_trade` may set a separate assembly lens.
  trades?: string[];
  // Viewer-only lens authored for a layer reviewed as part of another assembly. Construction
  // classification remains in `trades`.
  view_trade?: string | null;
  polygon: Vec2[];
  control: string[];
  // Insulation filling a STRUCTURE layer's framing bays: shares that layer's polygon and
  // adds no wall depth, so consumers must not treat it as a band of its own.
  is_cavity?: boolean;
  cavity_host?: string | null;
  // Absolute vertical band, when the assembly bands this layer (`Layer.extent`) or splits
  // its row into regions at a height (`Layer.slot`). Null/absent is full height, which is
  // almost every layer. A consumer that ignores these draws a protection panel over nine
  // feet of buried foam, and stacks a brick wythe's three colours in the same place.
  z0_m?: number | null;
  z1_m?: number | null;
  // A finish on a falling pour: its foot is the higher of its band floor and this plane
  // (absolute z; engine resolve/layer_seat.py). Absent on every other layer.
  bottom_plane?: { origin: Vec2; lift_at_origin_m: number; gradient: Vec2 } | null;
  // Which way a board finish's boards run, derived by the engine from the furring behind the
  // layer (resolve/topology.py `_board_run`) — boards land perpendicular to what they are
  // fastened to. Null/absent on every layer that is not a board finish, and on one with no
  // furring behind it to derive from.
  board_run?: "horizontal" | "vertical" | null;
  // True when the layer carries a FramingSpec — the band is really sticks at a spacing, and
  // the members that prove it are in the wall's own `members`. The 3D viewer is the one place
  // a band and its members draw together, so it skips the furring and stud bands it draws as
  // members (three/builders/walls.ts): a solid plane hid the sticks and sealed the vent gap.
  framed?: boolean;
  // A zero-depth coating (paint, wash): thickness_m is 0 and `polygon` is its display skin,
  // stood resolve/coatings.py COATING_SKIN_M off the host face by the engine.
  coating?: boolean;
}

// Orientation convention (defined once, engine side: resolve/framing/profiles.py):
// width_m is always the "thickness" face — 1.5" for a stud along the wall axis, the
// narrow face of a joist/rafter along its span. depth_m is always the "wide" face —
// 3.5"+ through a wall, or the vertical depth of a joist/rafter/beam. Holds regardless
// of the member's plan orientation, including "i_joist" (there width_m is flange width).
// "floor_truss" is an open-web member: it reuses the same flange_*/web_thickness_m
// fields for its chords deliberately, so every "two lines inboard of the edges"
// consumer (2D section, this inspector) works unchanged.
// "roof_truss" is a WHOLE shop-fabricated truss as one member, the same call the engine
// makes for a floor truss. Its p0/p1 are its two bearings and z0_m/z1_m its plate top and
// ridge, so the member is the truss's ENVELOPE; the chords and webs inside it are a
// drawing convention (three/roofTruss.ts) — except the three facts `truss` carries, which
// are the designer's and so are model. flange_thickness_m is the
// chord depth, and depth_m is that same chord — never the heel-to-peak height, which is
// z1_m - z0_m and varies along the span.
export type MemberShape = "rect" | "i_joist" | "floor_truss" | "roof_truss";

// The truss inside a `roof_truss` member's envelope: what the envelope alone cannot say.
// `heel_m` is the raised heel, plate top to top-chord underside at the bearing (the deck
// plane was lifted by exactly this). `tail_lo_m`/`tail_hi_m` are the eave overhangs past
// the p0 and p1 bearings — part of the truss the plant ships, outside the member because
// the member's ends are its bearings, which is what the uplift take-off ties down.
// `gable` is a drop truss: plated verticals at stud spacing, not a web pattern.
export interface MemberTruss {
  heel_m: number;
  tail_lo_m: number;
  tail_hi_m: number;
  gable: boolean;
}

// An open-web floor truss's derived web layout (engine: resolve/open_web.py OpenWebShape),
// served so the viewer draws what the checks grade. Each stick is
// `[kind, run0, z0, run1, z1]`, runs in metres from p0 and heights above z0_m: `trim_end` and
// `vertical` are boxes [run0,run1] x [z0,z1]; `diagonal` is a centreline between chord faces.
export type MemberWebStick = [kind: "trim_end" | "vertical" | "diagonal", run0: number,
  z0: number, run1: number, z1: number];
export interface MemberWeb {
  stock_m: number;
  trim_lo_m: number;
  trim_hi_m: number;
  chase_run_m: number | null;
  sticks: MemberWebStick[];
}

export interface MemberSeat {
  plate_top_z_m: number;
  heel: Vec2;
  seat_run_m: number;
  bearing_run_m?: number | null;
}

export interface Member {
  surface_mesh?: SurfaceMesh | null;
  // Semantic, resolver-minted, unique within the parent wall/roof/floor/stair ("stud-007",
  // "plate-bottom"). Joined to the parent uid it is the member's stable identity — see
  // model/memberIdentity.ts, which is what per-member 3D picking selects with.
  key: string;
  // The element that OWNS the member, which is not always the container it arrives under: a
  // wall->roof closure band is resolved by the roof (it needs the roof planes to know how high
  // to climb) but is the wall's own skin carried past the top plate, and carries that wall's
  // uid. Group and select by this, never by the container — filing a gable end's closure with
  // the roof put a whole raking wall face behind the roof toggle.
  parent_uid: string | null;
  category: string; // stud | plate | header | joist | rim | ridge_beam | ...
  profile: string; // never parsed client-side — shape/width_m/depth_m are pre-resolved below
  p0: Vec2;
  p1: Vec2;
  z0_m: number;
  z1_m: number;
  // The resolver's own run length. Not derivable from p0/p1 client-side: a vertical stud has
  // no plan run at all, and a raked rafter's plan run is shorter than the stick it cuts.
  length_m: number;
  // A raked member has different lower/upper elevations at its second endpoint.
  z0_end_m: number | null;
  z1_end_m: number | null;
  plan_outline?: Vec2[] | null;
  // Leading riser face for straight treads and winders; nosing_line is the physical
  // foremost edge, including the integral nose, and sets the oak grain direction.
  riser_line?: [Vec2, Vec2] | null;
  nosing_line?: [Vec2, Vec2] | null;
  stock_profile?: string | null;
  start_connection?: string | null;
  // A low-end birdsmouth: a plumb `heel` cut on the plate's outer face, then a flat seat at
  // `plate_top_z_m` running `seat_run_m` inward to where the underside meets the plate. Its
  // depth is not carried because it is not independent — it is the run times the slope.
  seat?: MemberSeat | null;
  // A formed section (the pitched drip edge): a ring in the run's (left-normal, up) frame,
  // metres, from the axis at z0_m. Swept along p0->p1 with the run's rise; the box fields
  // still bound it.
  section_ring?: Vec2[] | null;
  // Formed metal the profiled skin laps over; sent only when true.
  under_skin?: boolean;
  // Cut side silhouette: (run from p0, absolute elevation), swept across plan_width_m.
  elevation_profile?: Vec2[] | null;
  cut_length_m?: number | null;
  // The truss inside a fabricated roof truss's envelope; null on every other member.
  truss?: MemberTruss | null;
  // The web layout of an open-web floor truss; null where the deck quotes no published openings.
  web?: MemberWeb | null;
  shape: MemberShape;
  width_m: number;
  depth_m: number;
  flange_width_m: number | null; // i_joist / floor_truss / roof_truss only
  flange_thickness_m: number | null; // i_joist / floor_truss / roof_truss only
  web_thickness_m: number | null; // i_joist / floor_truss / roof_truss only
  plies: number;
  // Sticks of one physical part (a drip edge's legs) select as one; scoped to the parent.
  group?: string | null;
  // Plan-frame axis a vertical member (p0 == p1) is oriented along, e.g. a stud's wall
  // direction — null for horizontal/sloped members, which carry their own axis in p0->p1.
  orient: Vec2 | null;
  // The plan width the resolver states outright, for a member whose vertical extent cannot
  // classify it flat-vs-on-edge — a drainage wedge tapers, so its 1" crown matches neither
  // face. Null keeps every ordinary stick on the crossWidth rule.
  plan_width_m?: number | null;
  // Free-form connection annotation (e.g. "ridge:adjustable-slope-hanger") for the 2D
  // detail pipeline; not structured, not geometry.
  connection: string | null;
  // Catalog material ref for members that are envelope *skin* rather than lumber — the
  // wall->roof closure bands, derived eave/rake trim, the roof-edge cladding. Coloured (and
  // finished, for standing seam) like the wall and roof layer stacks instead of by category.
  // Null for ordinary framing.
  material: string | null;
  // The stock as the cut list words it ("1 1/4\" x 11 7/8\" LSL rim board 1.3E").
  stock?: string | null;
  // Explicit visibility trade, when the resolver had to override the category-derived default —
  // a fascia is envelope trim by category but the carpenter frames it. Null leaves the consumer
  // on its own default (three/members.ts's ROOF_SKIN_CATEGORIES split).
  trade: string | null;
}

// Reinforcing steel (decision #75). model.json carries one SUMMARY row per reinforced host;
// the bars themselves are lazy (`GET /model/rebar`, the worker's `rebar`) because ~1,200 of
// them would outgrow the model.json poll budget, and the Rebar chip starts off.
export interface RebarSummary {
  uid: string; // the HOST element's uid (wall, footing, pad, slab, column)
  tag: string;
  storey: string;
  host_kind: string;
  scope: string; // the BOM member family
  trades: string[];
  provenance: Provenance | null;
  bar_count: number;
  weight_lb: number;
}

// One cut piece of bar. Member-compatible (key/parent_uid/category/profile/p0/p1/z0_m/z1_m
// read like a framed member's), plus its centreline and what the Inspector shows.
export interface RebarBar {
  key: string; // unique house-wide, e.g. "W-SG-S/horizontal/009-1"
  parent_uid: string; // the host uid
  category: "rebar";
  profile: string; // "#5"
  shape: "bar";
  width_m: number;
  depth_m: number; // both the bar diameter
  p0: Vec2;
  p1: Vec2;
  z0_m: number;
  z1_m: number;
  length_m: number; // geometric path length, not the cut length
  // Metres, project frame, absolute z. Two points: a straight bar; more: a hooked bar or an
  // L-dowel; `closed`: a hoop or tie whose last point is NOT repeated.
  path: [number, number, number][];
  closed: boolean;
  rebar: {
    role: string;
    bar: number;
    coating: string;
    spacing_in: number | null;
    piece: number; // 1-based of `pieces` along one run
    pieces: number;
    placed_m: number;
    lap_m: number;
    hook_m: number;
    cut_m: number;
    hook_kinds: string[];
    weight_lb: number;
    note: string | null;
  };
}

export interface RebarSet extends Omit<RebarSummary, "bar_count" | "weight_lb"> {
  members: RebarBar[];
}

export interface RebarPayload {
  rebar: RebarSet[];
}

/** One wrapped eave's cap line in plan (→ roof_image_ii_eave.HeadCap). */
export interface WallHeadCap {
  p0: Vec2;
  normal: Vec2;
  z_line_m: number;
  fall: number;
  reach_in_m: number;
  reach_out_m: number;
  // The deck's bottom outer corner (offset along normal, z): under the deck the cap also
  // holds below its underside, or deck_clear_m under its square-cut end. null = no deck.
  deck_u_m?: number | null;
  deck_z_m?: number | null;
  deck_clear_m?: number;
}

export interface Wall {
  uid: string;
  tag: string;
  storey: string;
  assembly: string;
  // Every trade the body layers belong to, sequence-ordered (→ resolve/geometry_build).
  trades?: string[];
  provenance: Provenance | null;
  axis: [Vec2, Vec2];
  z0_m: number;
  z1_m: number;
  // A `ToRoof` wall's raked top elevations at its two axis endpoints (null for ordinary
  // rectangular walls, where z1_m alone is the top) — the same fields the 2D section
  // cutter uses to interpolate a sloped top (→ emit/draw/section.py::_wall_top_at_cut).
  top_z0_m: number | null;
  top_z1_m: number | null;
  // Eave lines the body top stays under past the axis end (→ geometry_walls.body_top_at).
  head_caps?: WallHeadCap[];
  // Where this wall's framing actually starts, when the skin was dropped below it to lap
  // the foundation (→ resolve/platform.py::extend_walls_to_foundation). null = the wall
  // body and its framing share a base, so z0_m is the datum. Every sill is measured from
  // `baseRefZ(wall)`, never from z0_m — mirrors ResolvedWall.base_ref_z_m.
  plate_base_z_m: number | null;
  // An overframed dormer's wall, on the roof deck over the ceiling: no floor plan draws it.
  on_roof_deck?: boolean;
  // The mirror at the top: where the double top plate stops when the wall body grew up
  // through the joist band (→ resolve/platform.py::extend_walls_to_platform). The band
  // between this and z1_m is rim board and joists, not wall. null = the wall body and its
  // framing share a top, so z1_m is the datum.
  plate_top_z_m: number | null;
  // The facade datum this wall subdivides against — [origin, origin + unit direction] of its
  // layout line (→ resolve/layout_lines.py). The standing-seam pan module is 16" and has to
  // run corner to corner; measuring it from `w.axis` restarts it at every tee the facade
  // happens to be chunked at, so the seam finish is framed from here instead. null = a wall
  // on no line, where its own axis is the only datum there is.
  layout_axis: [[number, number], [number, number]] | null;
  is_foundation: boolean;
  // The authored constructor's class name — "Wall", "FoundationWall", … A writeback op is
  // matched against the constructor name LITERALLY, so every op addressing a wall must send
  // this back rather than a hardcoded "Wall" (a FoundationWall so addressed routes to no
  // file and comes back 422). Optional only for hand-built test fixtures; the engine always
  // emits it (→ server/model_json_fabric._wall_kind). Read it as `w.kind ?? "Wall"`.
  kind?: string;
  layers: Layer[];
  members: Member[];
  // The wall's own layers carried past its plate over a roof truss (a gable triangle, a heel
  // strip) → resolve/model_wall_skin.py. Optional only for hand-built test fixtures.
  skin?: Member[];
}

export interface CasedDoorSpec {
  frame_material_ref: string | null;
  leaf_material_ref: string | null;
  operation: "swing" | "pocket";
  width_m: number;
  base_z_m: number;
  head_z_m: number;
  finished_floor_z_m: [number, number];
  finish_faces_m: [number, number];
  jamb_allowance_m: number;
  jamb_thickness_m: number;
  casing_reveal_m: number;
  leaf_gap_m: number;
  leaf_thickness_m: number;
  leaf_bottom_z_m: number;
  leaf_top_z_m: number;
  leaf_normal_m: number;
  stop_projection_m: number;
  stop_depth_m: number;
  undercut_m: number;
  pocket_slot_gap_m: number;
  track_height_m: number;
  track_depth_m: number;
  pocket_sign: number;
  // The sized leaf (resolve/door_sizing); null = the old void-less-jamb derivation.
  leaf_width_m?: number | null;
}

// Mirrors resolve/door_sizing.DoorSizing (server/model_json_opening_parts.sizing_json).
// The viewer reads it and never re-derives it.
export interface DoorSizing {
  nominal_w_m: number;
  nominal_h_m: number;
  leaf_w_m: number;
  leaf_h_m: number;
  unit_w_m: number | null;
  unit_h_m: number | null;
  rough_w_m: number;
  rough_h_m: number;
  passage_w_m: number;
  clear_w_m: number | null;
  clear_h_m: number | null;
  required_w_m: number;
  required_h_m: number;
  required_basis: string;
  jamb_allowance_m: number;
  leaf_gap_m: number;
  floor_finish_m: number;
  held: boolean;
  fits: boolean;
  basis: Record<string, string>;
  pocket_run_m: number;
  // The pocket frame kit sized for this door: [manufacturer, name, part number or null].
  pocket_kit?: [string, string, string | null] | null;
}

// Moving leaves for a simulator (resolve/opening_motion.py): world plan frame, z up, metres,
// closed pose, 0 = closed; hinge values in degrees, right-hand rule about axis. A child's
// pivot and axis are stated in the world closed pose and move with its parent; ratio =
// child value / driver value. A leaf's modes are alternatives, changed only from closed.
export interface MotionBox {
  center: [number, number, number];
  half: [number, number, number];
  yaw_degrees: number;
}

export interface MotionJoint {
  name: "swing" | "fold" | "slide" | "turn" | "tilt";
  kind: "hinge" | "slide";
  pivot: [number, number, number];
  axis: [number, number, number];
  range: [number, number]; // degrees (hinge) or metres (slide)
  follows: string | null;
  ratio: number | null;
  nominal: boolean;
}

export interface OpeningMotion {
  leaves: { name: string; box: MotionBox; modes: MotionJoint[]; parent: string | null; passive: boolean }[];
  pocket_cavity: MotionBox | null;
  not_modelled: string | null;
  note: string | null;
}

// One resolved product part of an opening (server/model_json_opening_parts.py): plan rings
// extruded z0..z1. The viewer draws these as served and derives no geometry of its own.
export interface OpeningPart {
  key: string;
  material_key: string;
  material_ref?: string | null;
  // The catalog role (hardware: passage, hinge, ...) and its product_ref, when authored.
  role?: string | null;
  name?: string | null;
  solids: { ring: [number, number][]; z0_m: number; z1_m: number }[];
  meshes?: PackedMesh[];
}

export interface DoorPlanDimensions {
  hinge_half_m: number;
  leaf_width_m: number;
  leaf_thickness_m: number;
  jamb_thickness_m: number;
  frame_normal_low_m: number;
  frame_normal_high_m: number;
  leaf_normal_m: number;
}

/** A sliding pair in plan (resolve/geometry_bypass_doors.py); the 3D leaves use the same. */
export interface SlidingDoorDimensions {
  finished_width_m: number;
  leaf_width_m: number;
  leaf_thickness_m: number;
  lane_pitch_m: number;
  overlap_m: number;
  jamb_thickness_m: number;
  centre_normal_m: number;
  frame_normal_low_m: number;
  frame_normal_high_m: number;
}

/** A side of a wall or an opening in the plan (project-north) frame. */
export type PlanSide = "north" | "south" | "east" | "west";

/** The sides in use (resolve/opening_hand.py). Null where the operation has no such side;
 * `*_opposite` is the word that flips it, `*_stated` false for a default in use. */
export interface OpeningHand {
  hinge: PlanSide | null;
  hinge_opposite: PlanSide | null;
  hinge_stated: boolean;
  swing: PlanSide | null;
  swing_opposite: PlanSide | null;
  swing_stated: boolean;
  /** A French pair's bolted jamb as stated, and the word an edit writes next. */
  passive_leaf?: PlanSide | null;
  passive_leaf_next?: PlanSide | null;
}

export interface Opening {
  door_plan_dimensions?: DoorPlanDimensions | null;
  sliding_door_dimensions?: SlidingDoorDimensions | null;
  opening_parts?: OpeningPart[] | null;
  motion?: OpeningMotion | null;
  cased_product?: CasedDoorSpec | null;
  sizing?: DoorSizing | null;
  doorway?: DoorwayAssembly | null;
  frame_material_ref?: string | null;
  leaf_material_ref?: string | null;
  effective_frame_material_ref?: string | null;
  effective_leaf_material_ref?: string | null;
  uid: string;
  tag: string;
  // The engine serializes the authored host-wall tag (for example, "W-101"), not its
  // minted UID. Keep this aligned with model_json.py so 2D host resolution is reliable.
  host: string;
  // Semantic kind is authoritative. `is_door` remains for compatibility with existing
  // editor consumers while RoughOpening support reaches every presentation surface.
  kind: "door" | "window" | "rough_opening";
  is_door: boolean;
  /** A door, or a leafless floor-level through hole people walk through. */
  is_passage?: boolean;
  provenance: Provenance | null;
  type_ref: string | null;
  width_m: number;
  height_m: number;
  sill_m: number;
  /** Where non-structure layers' cut starts under a seated exterior door; null = sill_m. */
  skin_sill_m?: number | null;
  center_along_m: number;
  // A nonzero rise turns the rectangular head into a semicircular arch soffit.
  arch_rise_m: number;
  // A BLIND opening (RoughOpening.depth) names the host layers it cuts; the rest stay whole
  // behind the recess. null/absent = a through hole that cuts every layer.
  cut_layers?: string[] | null;
  swing_clearance?: Vec2[];
  maximum_opening_degrees?: number;
  framing_bumper?: Vec2[];
  /** Resolved signs along the host axis, which place the plan symbol. */
  flip_hinge: boolean;
  flip_swing: boolean;
  hand?: OpeningHand;
}

export interface WindowStool {
  uid: string;
  tag: string;
  window_ref: string;
  opening_uid: string;
  storey: string;
  material_ref: string;
  profile: string;
  outline: Vec2[];
  z0_m: number;
  z1_m: number;
}

/**
 * One straight piece of derived base (→ resolve/interior_trim_base.py). It selects as its
 * room. `kind` is a board (`trim`), a tile base (`tile`), a flash cove (`integral_cove`) or a
 * set-on rubber cove base (`resilient_base`).
 */
export interface BaseRun {
  uid: string;
  tag: string;
  storey: string;
  room: string;
  room_uid: string;
  material_ref: string;
  kind: "trim" | "tile" | "integral_cove" | "resilient_base";
  profile: string;
  outline: Vec2[];
  z0_m: number;
  z1_m: number;
}

/** A door face's picture-frame casing: legs and head (→ resolve/interior_trim_casing.py). */
export interface DoorCasing {
  uid: string;
  tag: string;
  storey: string;
  opening_ref: string;
  opening_uid: string;
  room: string;
  material_ref: string;
  profile: string;
  pieces: { name?: string; outline: Vec2[]; z0_m: number; z1_m: number }[];
}

/**
 * A fabricated slab over a run of base cabinets, drawn in its own material
 * (→ resolve/geometry_countertops.py). A sink host is cut out of it, so a part may carry holes.
 */
export interface Countertop {
  uid: string;
  tag: string;
  storey: string;
  material_ref: string;
  profile: string;
  hosts: string[];
  /** The first host's uid: a slab selects its host, as a stool selects its window. */
  host_uid: string | null;
  parts: { outline: Vec2[]; holes: Vec2[][] }[];
  z0_m: number;
  z1_m: number;
}

export interface PlanNode {
  tag: string;
  storey: string;
  x_m: number;
  y_m: number;
  open_end: boolean;
  anchored?: boolean; // pinned: move_nodes holds it (absent on older json)
  provenance: Provenance | null;
}

export interface Junction {
  node: string;
  storey: string;
  point: Vec2;
  kind: "open_end" | "collinear" | "l" | "t" | "x" | "complex";
  incidents: {
    wall: string;
    endpoint: "start" | "end";
    direction: Vec2;
    assembly: string;
  }[];
  through_walls: string[];
  branch_walls: string[];
  framing_owner: string | null;
  supported: boolean;
  diagnostic: string | null;
}

export interface Room {
  uid: string;
  tag: string;
  storey: string;
  occupancy: string;
  provenance: Provenance | null;
  conditioned: boolean;
  area_m2: number;
  // The room owns its paint (engine resolve/room_paint.py): the coating its faces take, or
  // `unpainted` for none. Display only.
  paint?: string | null;
  unpainted?: boolean;
  /**
   * `area_m2` less the part a roof rakes below 5'-0" of clear head — the "how big is this
   * room" figure, where `area_m2` is "how much floor is built". Equal to `area_m2` under a
   * flat ceiling, and null when the engine could not derive it. Never use it as a takeoff
   * or energy quantity: the floor under a rake is still sheathed, finished and heated.
   */
  head_limited_area_m2?: number | null;
  /** The finish face: the wall-axis cell minus every wall layer on the storey. */
  clear_face: Vec2[];
  /** The raw wall-axis cell — which room owns a point. */
  axis_face?: Vec2[];
  /** The plane a foot lands on, metres (engine resolve/room_floor.py). */
  finished_floor_m: number;
  floor_finish: string | null;
  /**
   * In-room floor-finish overrides. Each cuts its own area out of the field finish rather
   * than covering it: an authored zone (a hearth pad) draws in its own material, and a
   * derived one — the part of the room sitting on a slab whose cap IS the finished floor —
   * names that slab in `source_ref`. A coating zone draws nothing at all, because the slab
   * under the hole is already the surface.
   */
  finish_zones?: FinishZone[];
  /**
   * The floor the field finish covers: `clear_face` less the zones and the deck voids (stair
   * wells, chases) at the room's level (resolve/room_finish.py). Every hole is interior to its
   * part. Absent on an older model.json.
   */
  field_finish?: FinishPart[];
  /** Fixture installation footprints; concrete coatings may continue below them. */
  floor_finish_exclusions?: FinishPart[];
  /** Area of `field_finish` — what the takeoff bills. */
  field_area_m2?: number;
}

/** One polygon of a finished floor: an outline and the holes strictly inside it. */
export interface FinishPart {
  outline: Vec2[];
  holes: Vec2[][];
  /** The walking plane of this part, metres; absent on an exclusion, which draws nothing. */
  top_m?: number;
}

export interface FinishZone {
  outline: Vec2[];
  material_ref: string;
  area_m2: number;
  /** Tag of the slab this zone was derived from; null when authored on the room. */
  source_ref: string | null;
  /** The zone net of the deck voids at its level. */
  parts?: FinishPart[];
}

export interface Alarm {
  uid: string;
  tag: string;
  storey: string;
  kind: "smoke" | "co" | "combo" | "heat" | "leak" | "freeze" | "temperature";
  room: string;
  // The circuit that powers this detector, if any — the panel schedule names the alarms on
  // a circuit, so this is the reverse edge a reader needs to show it from the alarm's side.
  circuit: string | null;
  /** Head position: plan point (the shared `alarm_xy`) and the `mount` face's z; null = underivable. */
  x: number | null;
  y: number | null;
  z: number | null;
  /** The face `z` is on: a leak sensor lies on the floor, every other head hangs from the ceiling. */
  mount: "floor" | "ceiling" | null;
  /** The head's ElectricalDeviceType tag; null = the generic disc. */
  type?: string | null;
  /** The resolved body (resolve/alarm_heads.py), the same prism the GLB and IFC carry. */
  solid?: { ring: Vec2[]; z0_m: number; z1_m: number } | null;
  provenance: Provenance | null;
}

export interface FloorHeat {
  uid: string;
  tag: string;
  storey: string;
  system: string;
  zone: Vec2[];
  spacing_m: number;
  wire_length_m: number;
}

export interface VariantLayerThicknessOverride {
  assembly: string;
  layer: string;
  thickness_in: number;
}

export interface Variant {
  name: string;
  area: string | null; // null: only the command line builds it
  label: string;
  description: string;
  assembly_swaps: Record<string, string>;
  layer_thickness: VariantLayerThicknessOverride[];
  parameter_overrides: Record<string, boolean | number | string>;
}

/** One part of the house with a choice of variants (variants.toml `[[area]]`). */
export interface VariantArea {
  name: string;
  label: string;
  as_drawn: string;
}

export interface VariantsBlock {
  areas: VariantArea[];
  declared: Variant[];
  picks: string[]; // what this model was built with
  notes: string[]; // one line per setting two picks both change
  error?: string; // why variants.toml could not be read
}

/** The change in bid total from the house as drawn, and what only the variant leaves unpriced. */
export interface VersusBase {
  bid_total: { low: number; high: number };
  unpriced: string[];
}

/** `GET /variants/costs`: each option priced alone by the last `haus variants costs`. */
export interface VariantPrices {
  running: boolean;
  error: string | null;
  results: {
    stale: boolean;
    priced: boolean; // false: the house has no price book
    variants: Record<string, VersusBase | { error: string } | null>;
  } | null;
}

export interface Fixture {
  uid: string;
  tag: string;
  storey: string;
  type: string;
  room: string;
  wall_ref: string | null;
  position: Vec2;
  footprint_m: [number, number];
  clearance_m: [number, number, number, number] | null;
  needs: string[];
}

export interface Furniture {
  uid: string;
  tag: string;
  storey: string;
  type: string;
  position: Vec2;
  footprint_m: [number, number];
  height_m: number;
  storage: boolean;
  clearance_m: [number, number, number, number] | null;
  mesh: string | null;
}

// All non-topological placeables share this transport shape. Detailed legacy fixture and
// furniture fields remain above during the transition, while the canvas uses this list
// for appliances, mechanical, and electrical domains too.
export interface CanvasObject {
  /** Resolved world-space geometry, shared with GLB and IFC. */
  body_mesh?: PackedMesh | null;
  model_frame?: { origin: [number, number, number]; up: [number, number, number] };
  uid: string;
  tag: string;
  storey: string;
  kind: string;
  type: string | null;
  domain: string;
  trades?: string[];
  room: string | null;
  position_m: Vec2 | null;
  z_m?: number;
  rotation: number | null;
  host: string | null;
  attachment: { wall: string; face: string } | null;
  // The *authored* mount, beside the resolved `z_m` it produced. The inspector edits this one:
  // "46 in above this floor" is what someone wrote, and it survives a storey datum change in a
  // way a resolved absolute height does not. Absent on an object authored with no mount.
  mount?: { kind: "floor" | "wall" | "ceiling"; elevation_m: number | null; drop_m: number | null; recessed_into_host_surface?: boolean } | null;
  // A hung luminaire's cable, top of body (z0) to the surface it hangs from (z1), and the
  // canopy there (→ resolve/suspension.py). Null when the canopy sits on its ceiling.
  // `points`: a seat on several ropes, [x, y, z1_m] per hang point, x/y in the item's frame.
  suspension?: { z0_m: number; z1_m: number; cable_m: number; canopy_m: number; canopy_thickness_m: number; from: string | null; points?: [number, number, number][] } | null;
  // Set on an object the engine recovered as an occupant of another object's clearance zone
  // (a chair at its table) — the group's uid. Members do not conflict with each other's
  // recommended clearance, and dragging the group's owner should carry them along.
  placement_group?: string | null;
  // The circuit that feeds this object, for the placeables that consume power; null for a
  // sofa, absent on older model.json. Pairs with model.electrical.panel_schedule[].devices —
  // the same edge read from the device end.
  circuit?: string | null;
  footprint?: Vec2[];
  required_clearances?: Vec2[][];
  recommended_clearances?: Vec2[][];
  /** A shower door's leaf sweep, as an opening's `swing_clearance` (resolve/shower_enclosures.py). */
  door_swing?: Vec2[];
  framing_bumper?: Vec2[];
  ports?: { tag: string; service: string }[];
  plan_svg?: string | null;
  model_glb?: string | null;
  model_primitive?: string | null;
  // Where this object was authored. `editable: false` (or a null record) means no editable
  // plan file hosts it, so dragging it could never be written back — the 2D canvas blocks
  // the drag rather than letting it apply and snap back.
  provenance?: Provenance | null;
  /** The countertop drawn over this host; its symbol's `counter` parts are then skipped. */
  countertop_ref?: string | null;
}

export interface CanvasObjectType {
  tag: string;
  name: string;
  domain: string;
  kind: string;
  placement: "opening_hosted" | "free_placed" | "wall_attached";
  // The chosen product (`Catalog.products`), or null where this is still a specification
  // rather than a picked item. Resolve it with `productFor` (components/ProductRows.tsx).
  product_ref?: string | null;
  footprint_m: [number, number] | null;
  footprint_shape_m?: Vec2[] | null;
  height_m: number | null;
  /** A register's face finish, for its resolved `body_mesh`; null draws it white. */
  body_color?: string | null;
  clearances?: { footprint_m: Vec2[]; purpose: string; policy: "required" | "recommended"; source: string | null; code_profile?: string | null }[];
  // `recessed_into_host_surface` = the body is let into its host surface rather than standing
  // on it (a floor register dropping into its boot), so its solid runs *below* the mount
  // plane and it projects nothing into the room. Clear-floor obstruction reads this.
  mount?: { kind: "floor" | "wall" | "ceiling"; elevation_m: number | null; drop_m: number | null; recessed_into_host_surface?: boolean } | null;
  ports: { tag: string; service: string }[];
  plan_svg?: string | null;
  model_glb?: string | null;
  model_primitive?: string | null;
  /** The house image on a hanging's `tapestry` part; absent draws its flat colour. */
  artwork?: string | null;
  // Generated plan glyph + boxy massing for types with no imported asset. Both are in the
  // type's local frame (origin at the footprint centre, +y toward the object's back, z=0 at
  // its base); the engine owns the geometry, the UI only places and draws it.
  plan_strokes?: PlanStroke[];
  model_parts?: ModelPart[];
}

export interface PlanStroke {
  points: Vec2[];
  closed: boolean;
  fill: string | null;
  weight: number;
  /** A door inside a fixture's glyph, inked as a room door. */
  role?: "door" | "door-glass" | "door-swing";
}

export interface ModelPart {
  center: [number, number, number];
  size: [number, number, number];
  color: string;
  /** Palette alpha for glass and other translucent symbol parts. */
  opacity?: number;
  /** Surface properties supplied by the engine for polished mirror glass. */
  metalness?: number;
  roughness?: number;
  /** Oriented primitives and continuous surfaces supplied by the engine. */
  shape?: "cylinder-depth" | "mesh";
  /** Index into `catalog.meshes`: indexed triangles in the local plan frame. */
  mesh_index?: number;
  radial_segments?: number;
  /** Catalog material for a generated part, including wood and solid-surface finishes. */
  material_ref?: string;
  /** Optional grain direction in the part's local plan frame. */
  grain_axis?: [number, number, number];
  /** `counter` marks a symbol's own counter, which a drawn countertop slab replaces. */
  role?: string;
  /**
   * The plan ring this part sweeps, for the solids a box cannot state — a neo-angle shower
   * pan is a pentagon. Absent on the box parts, which is nearly all of them; `center`/`size`
   * are the ring's bounding box either way, so a consumer may ignore this and still draw
   * something the right size in the right place.
   */
  points?: Vec2[];
}

export interface SpaceSummaryRow {
  storey?: string;
  conditioned_sf: number;
  unconditioned_sf: number;
  /** Modeled room area with the part a roof rakes below 5'-0" of clear head removed. */
  usable_sf: number;
  /** What that rake took off — `usable_sf + low_head_sf` is the modeled floor area. */
  low_head_sf: number;
  storage_sf: number;
  storage_ratio: number;
}

export interface SpaceSummary {
  storeys: (SpaceSummaryRow & { storey: string })[];
  overall: SpaceSummaryRow;
}

export interface BuildingHeightRow {
  roof_tag: string;
  midpoint_above_grade_m: number;
  peak_above_grade_m: number;
}

export interface BuildingFootprintRow {
  storey: string;
  width_m: number;
  depth_m: number;
}

export interface BuildingHeightSummary {
  average_ground_grade_m: number;
  roofs: BuildingHeightRow[];
  footprint: BuildingFootprintRow[];
}

export interface Underlay {
  path: string;
  storey: string;
  origin_x_m: number;
  origin_y_m: number;
  width_m: number;
  height_m: number;
  rotation_deg: number;
  opacity: number;
  url: string;
}

// The electrical take-off, carried verbatim from takeoff/electrical.py (→ model_json.py
// "electrical"). Field names match the Python dicts exactly and the arithmetic is already
// done: the circuits reader renders these, it never recomputes them, because the same six
// derivations print the E-601 panel-schedule sheet that goes out for permit.
export interface PanelScheduleRow {
  circuit: string;
  description: string;
  breaker_amps: number;
  poles: number;
  volts: number;
  nema: string;
  gfci: boolean;
  backup: boolean;
  backup_tier: string; // "" | "always_on" | "surplus"
  panel: string;
  source: boolean; // a power-source interconnection, excluded from the service load
  connected_va: number;
  load_stated?: boolean; // false: nobody states what this circuit feeds draws
  devices: string[];
}

export interface ServiceLoad {
  method: string;
  floor_area_ft2: number;
  general_lighting_va: number;
  fixed_appliance_va: number;
  hvac_va: number;
  ev_va: number;
  demand_va: number;
  demand_amps: number;
  service_amps: number;
  panel_rating_amps: number;
  within_service: boolean;
  unstated_circuits?: string[]; // left out of every sum above
}

export interface ConduitRow {
  trade_size_in: number;
  runs: number;
  length_ft: number;
  tags: string[];
}

export interface DeviceCountRow {
  kind: string;
  type: string;
  name: string;
  nema: string;
  count: number;
}

export interface SolarTakeoff {
  panels: number;
  total_watts: number;
  rsd_receivers: number;
  by_product: { product: string; panels: number; watts: number; tags: string[] }[];
  // Per series string. Either Voc sum is null when a module in the string does not declare
  // that voltage — a partial sum of a series string is a wrong number, not a smaller one.
  by_string: {
    string: string; panels: number; watts: number;
    voc_v: number | null; voc_cold_v: number | null;
    rsd_modules: number; tags: string[];
  }[];
}

export interface BackupComponentRow {
  component: string;
  count: number;
  basis: string;
}

// The backup runtime estimate, carried verbatim from takeoff/backup_calc.py. Every
// nullable field below is null for "not computable from what is authored" and must render
// as such — a zero here would read as a measured fact about how long the house runs.
export interface BackupTierSummary {
  circuits: {
    circuit: string; description: string; connected_va: number;
    duty_cycle: number | null; average_w: number | null;
  }[];
  connected_va: number;
  average_w: number;
  daily_kwh: number;
  unknown_duty_cycle: string[];
  complete: boolean;
}

export interface BackupCycle {
  array_kw: number; strong_day_kwh_per_kw: number; solar_day_kwh: number;
  two_day_load_kwh_always_on: number; net_kwh_always_on: number;
  sustains_always_on: boolean;
  // What the strong day leaves after 24 h of always-on load, and the surplus tier's hours of it.
  surplus_kwh: number; surplus_hours: number | null; basis: string;
}

export interface BackupRuntime {
  modeled: boolean;
  estimate?: boolean;
  complete?: boolean;
  batteries?: { equipment: string; type: string; storage_kwh: number | null }[];
  batteries_without_capacity?: string[];
  inverters?: {
    equipment: string; type: string;
    kw_continuous: number | null; kw_surge: number | null; pv_input_kw: number | null;
  }[];
  pv_input_kw?: number | null;
  tiers?: { always_on: BackupTierSummary; surplus: BackupTierSummary };
  peak?: {
    simultaneous_va: number; always_on_va: number;
    inverter_kw_continuous: number | null; inverter_kw_surge: number | null;
    surge_va: number; surge_circuit: string | null; motor_start_multiple: number;
    within_continuous: boolean | null; always_on_within_continuous: boolean | null;
    within_surge: boolean | null;
  };
  autonomy?: {
    usable_kwh: number; nameplate_kwh: number; depth_of_discharge: number;
    battery_w_always_on: number; battery_w_surplus: number;
    inverter_idle_w: number | null; inverter_efficiency: number | null;
    hours_always_on_only: number | null; basis: string;
  };
  // Summer and December strong days, the same shape (takeoff/backup_calc.py::_cycle).
  cycle_48h?: BackupCycle;
  cycle_48h_winter?: BackupCycle;
  darkness_bridge?: {
    longest_night_h: number; bridge_hours: number; required_kwh: number;
    usable_kwh: number; bridges: boolean; basis: string;
  };
  verdict?: string;
}

// The lighting take-off, mirroring takeoff/lighting.py field for field. Every optional here
// is optional in the Python too: a fixture whose type states no lumens reports null rather
// than a plausible number, and the reader has to render that as "—" instead of "0".
export interface LuminaireScheduleRow {
  mark: string;
  type: string;
  description: string;
  form: string;
  lamp: string | null;
  watts: number | null;
  watts_per_ft: number | null;
  lumens: number | null;
  cct_k: number | null;
  cri: number | null;
  volts: number;
  mount: string;
  dimming: string;
  rating: string; // "dry" | "damp" | "wet"
  count: number;
  length_ft: number | null; // linear types are billed by the foot, not counted
  rooms: string[];
  source: string | null;
  // The chosen product (by the type's product_ref); null where the type names none.
  product: string | null;
  brand: string | null;
  model: string | null;
}

export interface LightingControlRow {
  tag: string;
  kind: string; // "fixture" | "run"
  mark: string;
  room: string | null;
  circuit: string | null;
  psu: string | null;
  switches: string[];
  controls: string[]; // "toggle" | "dimmer" | "timer" | "smart" | "(missing)"
  ways: number;
  integral_switch: boolean;
  cross_circuit: string[];
}

export interface LightRunRow {
  tag: string;
  type: string;
  mark: string;
  storey: string;
  room: string | null;
  length_ft: number;
  watts: number;
  volts: number;
  psu: string | null;
  circuit: string | null;
}

export interface LightRunSupplyRow {
  psu: string;
  type: string | null;
  runs: string[];
  length_ft: number;
  connected_watts: number;
  required_watts: number;
  rated_watts: number | null;
  adequate: boolean | null; // null when the supply type states no rating
}

export interface LightRunTakeoff {
  runs: LightRunRow[];
  by_type: { type: string; mark: string; runs: number; length_ft: number; watts: number }[];
  supplies: LightRunSupplyRow[];
  total_length_ft: number;
}

export interface LightingLoad {
  per_circuit: { circuit: string; fixtures: number; connected_va: number }[];
  total_connected_va: number;
  conditioned_area_ft2: number;
  allowance_va_per_ft2: number;
  allowance_va: number;
  basis: string;
}

export interface Lighting {
  schedule: LuminaireScheduleRow[];
  controls: LightingControlRow[];
  runs: LightRunTakeoff;
  connected_va: LightingLoad;
}

// The low-voltage take-off, carried verbatim from takeoff/data.py (→ model_json.py
// "electrical.data"). `poe_watts` is null, never zero, for a product that states no PoE
// draw — the budget counts those separately rather than hiding them in a total.
export interface DataDeviceRow {
  tag: string;
  type_ref: string;
  type_name: string;
  room: string;
  mount: string;
  mount_elevation_ft: number | null;
  poe_watts: number | null;
  circuit: string;
}

export interface DataRacewayRow {
  trade_size_in: number;
  service: string; // "data" | "spare"
  runs: number;
  length_ft: number;
  tags: string[];
}

export interface PoeBudget {
  devices?: number;
  powered_devices?: number;
  unknown_devices?: number;
  connected_watts?: number;
  basis?: string;
}

export interface DataTakeoff {
  devices: DataDeviceRow[];
  raceways: DataRacewayRow[];
  poe_budget: PoeBudget;
}

export interface Electrical {
  panel_schedule: PanelScheduleRow[];
  // null for a house that authors no circuits — the summary would be an estimate over nothing.
  service_load: ServiceLoad | null;
  conduit: ConduitRow[];
  devices: DeviceCountRow[];
  solar: SolarTakeoff;
  backup_components: BackupComponentRow[];
  backup_runtime?: BackupRuntime; // absent on a model.json built before the ESS refactor
  lighting?: Lighting | null; // absent on a model.json built before the lighting plan
  data?: DataTakeoff | null; // absent on a model.json built before structured cabling
}

// The HVAC take-off, carried verbatim from takeoff/hvac.py (→ model_json.py "hvac"). Field
// names match the Python dicts exactly; the zone arithmetic is the same call
// checks/mep/hvac.py::heating_capacity makes, so this reader and the finding can never
// disagree. Every capacity is optional because a datasheet number that is not authored must
// read as unknown, never as zero.
export interface HvacEquipmentRow {
  tag: string;
  uid: string;
  storey: string;
  kind: string;
  name: string | null;
  type_ref: string | null;
  room: string | null;
  zone_rooms: string[];
  outdoor_ref: string | null;
  circuit: string | null;
  // The published heating table, ascending in outdoor_db_f. It replaces the two scalars
  // that were here (heating_capacity_btuh, heating_capacity_at_design_btuh): *at design*
  // is a question about the SITE, which an equipment type never knew, so the capacity is
  // now READ from this table at Site.design_temp_heating by the take-off.
  heating_ratings: HeatPumpRatingRow[];
  // Resistance heat: a scalar and not a table, because an element's output is flat with
  // outdoor temperature. `aux_lockout_above_f` is the control setting that decides whether
  // it contributes at design at all.
  resistance_heating_btuh: number | null;
  aux_lockout_above_f: number | null;
  cooling_capacity_btuh: number | null;
  min_operating_temp_f: number | null;
  ventilation_cfm: number | null;
  sensible_recovery_effectiveness: number | null;
}

export interface HeatPumpRatingRow {
  outdoor_db_f: number;
  // A modulating unit states all three; a single-stage one states min === max. At least one
  // is always present. Published tables are ragged — a row may state a maximum and no
  // minimum — so every column is nullable.
  minimum_btuh: number | null;
  rated_btuh: number | null;
  maximum_btuh: number | null;
  cop_at_minimum: number | null;
  cop_at_rated: number | null;
  cop_at_maximum: number | null;
  return_db_f: number | null;
  /** "ahri" | "manufacturer" | "neep" — provenance, not a quality ranking. */
  basis: string;
  /** Required. A capacity with no provenance is the defect this table closed. */
  citation: string;
}

export interface HvacZoneRow {
  name: string;
  equipment_tag: string;
  type_tag: string | null;
  rooms: string[];
  indoor_tags: string[];
  heating_load_btu_per_hour: number;
  /** READ from the unit's heating_ratings at Site.design_temp_heating — see capacity_basis
   *  for whether that was an exact row or an interpolation, and from which source. */
  heating_capacity_at_design_btuh: number | null;
  capacity_basis: string | null;
  design_temp_f: number | null;
  /** The zone's heating load decomposed, so it can be re-evaluated at any outdoor
   *  temperature: ground_coupled_btuh + air_coupled_ua × (setpoint − odb). */
  air_coupled_ua: number;
  ground_coupled_btuh: number;
  // Resistance heat inside the zone's rooms (mats, electric fireplace) and the tags it came
  // from. Already folded into heating_margin_btuh — shown separately so a margin that only
  // clears with supplemental heat reads as exactly that.
  supplemental_btuh: number;
  supplemental_tags: string[];
  heating_margin_btuh: number | null;
  /** What `mep.heating_capacity` finds for this zone, the worst where it finds several. */
  heating_verdict: { result: "pass" | "fail" | "unknown"; label: string; message: string };
  /** SENSIBLE — that is what a unit's cooling_capacity_btuh is rated against. */
  cooling_load_btu_per_hour: number;
  latent_btu_per_hour: number;
  cooling_capacity_btuh: number | null;
  cooling_margin_btuh: number | null;
  min_operating_temp_f: number | null;
  unknown_inputs: string[];
  /** Terms the block load knowingly does NOT carry, as opposed to inputs it is missing. */
  cooling_caveats: string[];
}

export interface HvacDuctRow {
  tag: string;
  uid: string;
  storey: string;
  system: string;
  routing: string;
  /** Developed length — plan run plus every rise. A riser used to bill as the zero length
   *  a plan polyline projects to, because `DuctRun` had nowhere to put an elevation. */
  length_ft: number;
  width_in: number;
  depth_in: number;
  /** Round section, when the run has one. `width_in`/`depth_in` are then both the diameter,
   *  so anything measuring the duct against a cavity keeps working; this is what tells a
   *  reader (and an order) that it is 6" semi-rigid and not a 6x6 rectangle. */
  diameter_in: number | null;
  design_cfm: number | null;
  floor_ref: string | null;
  /** The modeled `Soffit` the run is concealed in — the SOFFIT-routing counterpart of
   *  `floor_ref`, graded by `mep.duct_soffit_occupancy`. */
  soffit_ref: string | null;
  material: string | null;
  insulation: string | null;
}

export interface HvacRegisterRow {
  tag: string;
  uid: string;
  storey: string;
  kind: string;
  room: string | null;
  duct_ref: string | null;
  type_ref: string | null;
  type_name: string | null;
  ventilation_terminal: boolean;
}

export interface HvacVentilation {
  units: HvacEquipmentRow[];
  total_ventilation_cfm: number | null;
  terminal_count: number;
  supply_terminals: number;
  stale_terminals: number;
}

export interface Hvac {
  equipment: HvacEquipmentRow[];
  zones: HvacZoneRow[];
  unclaimed_conditioned_rooms: string[];
  ducts: HvacDuctRow[];
  registers: HvacRegisterRow[];
  ventilation: HvacVentilation;
}

// The plumbing take-off, carried verbatim from takeoff/plumbing.py (→ model_json.py
// "plumbing"). The fixture-unit arithmetic is the same takeoff/plumbing_calc.py the
// mep.pipe_sizing check grades with, so this reader and the finding can never disagree.
// Riser vertices are raw routed geometry — the reader projects, never re-derives.
export interface PlumbingRiserRun {
  tag: string;
  uid: string;
  storey: string;
  system: string;
  diameter_in: number;
  material: string | null;
  length_ft: number;
  serves: string[];
  wall_refs: string[];
  vertices: [number, number, number | null][]; // metres; z null = no authored invert
}

export interface PlumbingFixtureRow {
  tag: string;
  symbol: string;
  room: string | null;
  dfu: number | null;
  wsfu_total: number | null;
  wsfu_hot: number | null;
  wsfu_cold: number | null;
}

export interface PlumbingRunLoadRow {
  tag: string;
  uid: string;
  system: string;
  diameter_in: number;
  serves: string[];
  load: number | null;
  unit: string; // "DFU" | "WSFU"
  required_in: number | null;
  status: string | null; // "pass" | "fail" | "unknown" | null
  unresolved: string[];
}

export interface PlumbingPipeGroup {
  system: string;
  material: string;
  /** Applied coating, e.g. "lacquered" over copper — part of the grouping key, since the
   *  lacquer is a separate product and separate labour from the pipe it goes on. */
  finish: string;
  diameter_in: number;
  runs: number;
  length_ft: number;
  tags: string[];
}

export interface PlumbingFittingRow {
  system: string;
  diameter_in: number;
  fitting: string;
  count: number;
}

export interface PlumbingCastInRow {
  tag: string;
  uid: string;
  storey: string;
  host: string;
  host_category: string;
  axis: string;
  purpose: string;
  x_ft: number;
  y_ft: number;
  center_z_ft: number | null;
  pipe_in: number;
  sleeve_in: number;
  serves: string | null;
  offset_in: number | null;
}

export interface PlumbingHydrantRow {
  tag: string;
  uid: string;
  storey: string;
  type_ref: string | null;
  room: string | null;
  supply_runs: string[];
  source: string | null;
}

/** One in-line supply device: a shutoff, backflow preventer, arrestor, RO stub or the
 *  gasket/bracket/foam kit sealing an envelope penetration. */
export interface PlumbingAccessoryRow {
  tag: string;
  kind: string;
  storey: string;
  system: string | null;
  pipe_ref: string | null;
  room: string | null;
  model: string;
  accessible: boolean;
  serves: string[];
  install_parts: string[];
}

export interface PlumbingCleanoutRow {
  tag: string;
  pipe_ref: string;
  storey: string;
  direction: string;
  access: string;
  wall_ref: string | null;
  accessible: boolean;
  diameter_in: number;
  cap_position: number[];
  cap_z_m: number;
}

export interface Plumbing {
  riser: PlumbingRiserRun[];
  fixture_units: {
    fixtures: PlumbingFixtureRow[];
    runs: PlumbingRunLoadRow[];
    total_dfu: number | null;
    total_wsfu: number | null;
  };
  takeoff: {
    pipe: PlumbingPipeGroup[];
    fittings: PlumbingFittingRow[];
    cast_in: PlumbingCastInRow[];
    hydrants: PlumbingHydrantRow[];
    accessories: PlumbingAccessoryRow[];
    cleanouts: PlumbingCleanoutRow[];
  };
}

export interface Condition {
  kind: string;
  key: string;
  elements: string[];
  transition: string | null; // tag of the Transition that binds it (first match), or none
}

// A library Transition: post-resolve *documentation* of how one condition pattern is detailed
// (control-layer continuity from face to face, plus per-layer joins). Never construction
// geometry — the assembly-details reader is its first UI consumer (→ model_json.py
// "transitions").
export interface TransitionContinuity {
  control: string;
  from_face: string;
  to_face: string;
}

export interface TransitionJoin {
  layer: string;
  side: string;
  termination_m: number;
  treatment: string;
}

export interface Transition {
  tag: string;
  pattern: string; // condition pattern this transition details, e.g. "wall_roof:*"
  overlay: string | null; // detail-overlay recipe id
  notes: string | null; // repo-relative notes path
  continuity: TransitionContinuity[];
  joins: TransitionJoin[];
}

export interface StackEdge {
  lower: string;
  upper: string;
  overlap_m: number;
  width_change: boolean;
}

/** One wall's place on a derived layout line (→ resolve/layout_lines.py). */
export interface LayoutLineMember {
  wall: string;
  storey: string;
  /** Signed station, along the line, of this wall's own station 0. */
  u_offset_m: number;
  /** +1 when the wall runs with the line, -1 when authored reversed. */
  direction_sign: number;
  z0_m: number;
  z1_m: number;
}

/**
 * A chain of collinear, stacked walls sharing one origin in both axes — the chain
 * `stack_edges` only ever had the pairs of. Derived, never authored and never exported as
 * an element; it is what explains why two walls share a stud module or a course line.
 */
export interface LayoutLine {
  tag: string;
  origin: [number, number];
  direction: [number, number];
  base_z_m: number;
  top_z_m: number;
  members: LayoutLineMember[];
}

export interface FacadeWWR {
  facade: "N" | "E" | "S" | "W";
  gross_wall_area_ft2: number;
  glazing_area_ft2: number;
  ratio: number;
}

/** The condensation CHECK's verdict for one assembly. ``status`` and ``points`` are the
 * monthly gate's worst month (or, when the gate defers to R806.5, the cold-snap walk);
 * ``screen`` is the 99% design-hour walk, which is informative and never the verdict. */
export interface CondensationProfile {
  assembly: string;
  surface?: string;
  status: "safe" | "risk" | "unknown" | "deferred";
  crossing_layer: string | null;
  crossing_fraction: number | null;
  crossing_description?: string | null;
  unknown_materials: string[];
  interior_retarder_layer?: string | null;
  interior_retarder_class?: string | null;
  gate_month?: string | null;
  gate_boundary?: string | null;
  deferred_to?: string | null;
  deferral?: string | null;
  screen?: {
    status: "safe" | "risk" | "unknown";
    crossing_layer: string | null;
    crossing_fraction: number | null;
    crossing_description: string | null;
    boundary: string;
  };
  points: { position: number; temperature_c: number; vapor_pressure_pa: number; saturation_pressure_pa: number }[];
}

export interface EnergyReport {
  heating_load_btu_per_hour: number;
  components?: {
    kind: string;
    area_ft2: number;
    ua_btu_per_hour_f: number;
    solar_gain_btu_per_hour: number;
    heating_delta_f: number | null;
  }[];
  // SENSIBLE, and it stays sensible: that is the quantity a unit's cooling_capacity_btuh
  // is rated against. `cooling_tons` is the TOTAL (sensible + latent) over 12,000.
  cooling_load_btu_per_hour: number;
  latent_btu_per_hour: number;
  sensible_heat_ratio: number | null;
  cooling_tons: number;
  // Fenestration gain at the house's own peak solar hour, plus the ACCA AED excursion.
  // Both already inside `cooling_load_btu_per_hour`.
  solar_btu_per_hour: number;
  solar_peak_hour: number | null;
  solar_excursion_btu_per_hour: number;
  internal_sensible_btu_per_hour: number;
  infiltration_btu_per_hour: number;
  ventilation_btu_per_hour: number;
  // Terms the method knowingly does NOT carry — distinct from `unknown_inputs`, which are
  // inputs it is missing. A reader who cannot tell them apart cannot tell a gap they could
  // close from one they cannot.
  cooling_caveats: string[];
  unknown_inputs: string[];
  wall_comparison: {
    baseline_assembly: string;
    upgrade_assembly: string;
    area_ft2: number;
    heating_savings_btu_per_hour: number;
  } | null;
}

export interface BuildingScience {
  wwr: FacadeWWR[];
  condensation: CondensationProfile[];
  energy: EnergyReport;
}

export interface Storey {
  tag: string;
  elevation_m: number;
  ceiling_m: number;
  // Which structure this level belongs to (→ Building.tag). A storey is a DATUM; the
  // container is the building. Absent on older model.json, where there was one structure.
  building?: string;
}

// One datum and every storey standing on it (→ PlanModel.levels). What the level picker
// offers and what one floor plan draws: a cut at 0'-0" crosses the house's main floor, the
// garage deck, the porch and the north entry, and a reader asking for the main floor wants
// all of them. Absent on older model.json — see model/levels.ts for the fallback.
export interface Level {
  key: string;
  elevation_m: number;
  storeys: string[];
}

// One structure on the site (→ IfcBuilding). Several may hold a level at the same
// elevation — the garage deck and the house's main floor both sit at 0'-0".
export interface Building {
  tag: string;
  name: string;
  kind: "dwelling" | "accessory" | "sitework";
}

// --- Authoring catalog (→ server model_json._catalog). The palette the placement and
// assembly tools draw from: product types to place, the occupancy vocabulary, and every
// assembly with its resolved layer stack. `editable` assemblies live in the house's plan/
// source (a layer edit can write back); the rest are library presets — duplicate to tweak.
export interface WindowTypeSpec {
  tag: string;
  width_m: number;
  height_m: number;
  // Closed vocabulary mirroring the engine's `WindowOperation` enum; it selects the plan
  // symbol and separates a fixed picture unit from an operable sash of the same size.
  operation: WindowOperation;
  // The chosen product (`Catalog.products`), or null where this is still a specification
  // rather than a picked item. Resolve it with `productFor` (components/ProductRows.tsx).
  product_ref?: string | null;
}

export interface DoorTypeSpec {
  hardware?: { role: string; product_ref: string; quantity: number;
    height_m: number | null; installation: string }[];
  jamb_framing?: { kings: number; jacks: number; blocking: boolean;
    bay_fill_ref: string | null } | null;
  field_finish?: [string, string] | null;
  tag: string;
  width_m: number;
  height_m: number;
  // Closed vocabulary mirroring the engine's `DoorOperation` enum; it selects the plan
  // symbol, the framing pattern and the IFC operation type.
  operation: DoorOperation;
  exterior: boolean;
  glazed: boolean;
  // No applied casing — drywall return jamb; the viewer draws no frame boxes for it.
  trimless: boolean;
  // Where a trimless leaf sits in the jamb: flush with its swing face, or behind a push-side rebate.
  leaf_set?: "pull" | "push";
  frame_material_ref?: string | null;
  leaf_material_ref?: string | null;
  // The chosen product (`Catalog.products`), or null where this is still a specification
  // rather than a picked item. Resolve it with `productFor` (components/ProductRows.tsx).
  product_ref?: string | null;
  // The RO placement turns into an opening width (a pocket's passage); the type's published
  // RO, when it has one, and whether a fixed centre post splits a pair.
  rough_w_m?: number;
  rough_opening?: { width_m: number; height_m: number } | null;
  center_post?: boolean;
  bookcase_door?: {
    body_width_m: number;
    body_height_m: number;
    body_depth_m: number;
    casing_overall_width_m: number;
    mounting_face: "negative_normal" | "positive_normal";
    material_ref?: string | null;
  } | null;
  // What the leaf is bought as and how it hangs (server/model_json_catalog._door_facts).
  core?: "solid" | "hollow" | null;
  function?: string | null;
  leaf_thickness_m?: number | null;
  bottom_seal?: boolean;
  self_closing?: boolean;
  tempered?: boolean;
  fire_rating_minutes?: number | null;
  pocket_frame?: string | null;
  // The hung undercut; null for a track or exterior door.
  undercut_m?: number | null;
  bypass_door?: {
    product_ref: string | null;
    overlap_m: number;
    lane_pitch_m: number;
    head_over_leaf_m: number;
    floor_clearance_m: number;
    source: string;
  } | null;
}

export interface MaterialSpec {
  tag: string;
  name: string;
  r_per_inch: number | null;
  // Water-vapour *permeability* — US perm-inch, so it scales with layer depth. For bulk
  // materials (foam, mineral wool, lumber, concrete).
  permeability_perm_in: number | null;
  // Water-vapour *permeance* of the finished product — US perms, thickness-independent, from
  // its ASTM E96 rating (housewrap, metal cladding, foil facers, composite sheathing). Takes
  // precedence over `permeability_perm_in`; `0` is a real vapour barrier, distinct from `null`
  // ("not authored" → report UNKNOWN, never substitute). Resolve the two through
  // `vaporPermeanceAt` (model/vapor.ts), which mirrors Material.vapor_permeance_at.
  vapor_permeance_perms?: number | null;
  density: number | null;
  // Freeform provenance for the numbers above — a URL, a standard, or "generic assumption".
  source?: string | null;
  // Authored appearance, read as nordic/palette.ts says: `paint_color` (a coil, where `color`
  // is only its drawing tone), `color`, then the family its tag implies. `finish`: 3D recipe.
  color?: string | null;
  paint_color?: string | null;
  finish?: string | null;
  species?: string | null;
  wood_surface?: "natural-clear" | "unfinished" | "painted" | null;
  /** How a solid-wood stock is milled ("shiplap", "T&G", …). */
  milling_profile?: string | null;
  surface?: TileSurface | MasonrySurface | null;
  /** Purchasing grade/core for appearance plywood, separate from sawn stock. */
  panel_face_grade?: string | null;
  panel_core?: string | null;
  panel_veneer_species?: string | null;
  panel_nominal_thickness_in?: number | null;
  // A coating — sealer, stain, paint — rather than a covering: it bills by coverage area but
  // adds no thickness, so `buildRoomFloor` draws no finish plane for it. Without this a
  // sealed slab renders as two floors: the slab and a finish plane on the same face.
  coating?: boolean | null;
  finish_thickness_in?: number | null;
  // The chosen product (`Catalog.products`), or null where this is still a specification
  // rather than a picked item. Resolve it with `productFor` (components/ProductRows.tsx).
  product_ref?: string | null;
}

/** A material's 3D surface parameters (engine model/surface.py); inches, `#rrggbb`. */
export interface TileSurface {
  kind: "tile";
  pattern: "grid" | "running-bond";
  size_in: [number, number];
  joint_in: number;
  color: string;
  grout: string;
  roughness: number;
  clearcoat?: number | null;
  variation?: "terracotta" | "subtle" | "none";
  vein_weight?: number;
  joint_roughness?: number | null;
  joint_depth_in?: number | null;
  repeat?: [number, number];
  inlay?: "gatsby" | null;
  photo?: string | null;
}

export interface MasonrySurface {
  kind: "masonry";
  unit_in: [number, number]; // [length, course], joints included
  units_per_repeat: number;
  courses_per_repeat: number;
  joint_fraction: number;
  half_lap: number;
  mortar: string;
  base?: string | null;
  jitter: [number, number, number];
  coating?: boolean;
}

export interface CatalogLayer {
  name: string;
  material: string;
  function: string;
  thickness_m: number;
}

export interface AssemblySpec {
  tag: string;
  editable: boolean;
  provenance: Provenance | null;
  stc: number | null;
  variant_of: string | null;
  layers: CatalogLayer[];
}

// A chosen product: brand and model number as data, not as prose in a `name` string
// (→ engine model/product.py). Identity ONLY — there is deliberately no price field here
// and never will be; dollars reach the UI through the BOM, not through the palette.
export interface ProductSpec {
  tag: string;
  brand: string;
  // The manufacturer's own designation. Empty where a brand is chosen and a model is not.
  model: string;
  // Marketing name, where it differs usefully from the model number.
  name: string;
  // A distributor/retailer number, where that is what an order is placed against.
  sku: string;
  url: string | null;
  source: string | null;
}

export interface Catalog {
  window_types: WindowTypeSpec[];
  door_types: DoorTypeSpec[];
  occupancies: string[];
  materials: MaterialSpec[];
  // What every `product_ref` above resolves against. Optional so a payload from an older
  // engine still parses — an absent catalog simply renders no product rows.
  products?: ProductSpec[];
  // Manufacturer trim profiles the solids' `product` keys name (identity only).
  trim_profiles?: { key: string; name: string; maker: string; custom: boolean; part_numbers: string[] }[];
  railings?: { tag: string; type_ref: string | null }[];
  railing_types?: { tag: string; name: string; product_ref: string | null }[];
  plant_types?: PlantTypeSpec[]; // the planted ones only
  assemblies: AssemblySpec[];
  canvas_object_types?: CanvasObjectType[];
  // Product part meshes, shared across types (→ ModelPart.mesh_index).
  meshes?: PackedMesh[];
}

// Per-layer plan setback (m, positive inward) from the roof footprint edge — the golden
// eave detail's clip faces, computed by the engine (resolve/roof_layer_setbacks.py).
export interface RoofLayerSetback {
  layer: string;
  west: number;
  east: number;
  south: number;
  north: number;
}

export interface Roof {
  uid: string;
  tag: string;
  storey: string;
  form: string;
  footprint: Vec2[];
  // eave_z_m is the rafter-top (deck) plane; bearing_z_m is the plate top below it.
  eave_z_m: number;
  ridge_z_m: number;
  ridge_direction: "x" | "y";
  assembly: string;
  surface_area_m2: number;
  members: Member[];
  provenance: Provenance | null;
  // The roof shell's trade set — its assembly layers' (roofing first).
  trades?: string[];
  // One trade per CATALOG assembly layer, in that order, graded at roof scope. The viewer
  // draws the stack from the catalog record, whose layers carry neither scope nor material
  // verdict, and `cladding` with nobody to say "roof" grades as siding.
  layer_trades?: string[];
  bearing_z_m?: number | null;
  layer_edge_setbacks?: RoofLayerSetback[];
  layer_surface_meshes?: { layer: string; surface_mesh: SurfaceMesh }[];
  // Only on a roof a dormer cuts (server/model_json_roof_planes.py): each layer as the
  // engine's closed band (world-metre triangles), its planes and junctions.
  cut_bands?: { layer: string; faces: [number, number, number][][] }[];
  planes?: { key: string; outline: [number, number][]; holes: [number, number][][];
    equation: [number, number, number] }[];
  junctions?: { kind: "valley" | "sidewall" | "headwall"; p0: [number, number, number];
    p1: [number, number, number]; dormer: string | null; wall: string | null }[];
}

// One wall's share of a WallPaneling band — a wainscot, a tile splash (→ resolve/model.py
// ResolvedPaneling). A band is an applied surface on the ROOM side of its wall, so it is
// drawn where the wall's own face is, not where the room's clear face is (those differ on a
// wall with an unusual liner; see resolve/paneling.py `_room_side_offset`).
//
// `area_m2` is net of the openings punching the band; `outline` is the gross rectangle and is
// NOT. `pieces` is what gets drawn: the band with its doors and windows cut out.
export interface Paneling {
  uid: string;
  tag: string;
  storey: string;
  room: string | null;
  wall_tag: string;
  material_ref: string;
  layout_line: string | null;
  trades?: string[];
  replaces_wall_finish: boolean;
  area_m2: number;
  run_m: number;
  // Empty where the band's side could not be derived (a line-scoped band): quantities only,
  // nothing to draw.
  outline: Vec2[];
  z0_m: number | null;
  z1_m: number | null;
  thickness_m: number;
  // Absent on older model.json; the builder falls back to the gross outline.
  pieces?: { outline: Vec2[]; z0_m: number; z1_m: number }[];
  retains_baseboard?: boolean;
  trim_pieces?: {
    kind: string; material_ref: string; outline: Vec2[];
    z0_m: number; z1_m: number; length_m: number; width_m: number; thickness_m: number;
  }[];
  provenance?: Provenance | null;
}

// Slabs, pads, and footings — a resolved horizontal or below-grade solid with a plan
// outline (→ resolve/model.py ResolvedSolid).
// A procedural plant prototype (→ server/model_json_plants.py). Unit space for a catalog
// type (spread 1, height 1), metres for an espalier; positions are integers of `quantum`,
// flat [x, y, z, ...] in the plan frame, z up; `indices` are flat triangles.
/** What a plant's `type_ref` names. `cultivar` and `common_name` are "" when unstated. */
export interface PlantTypeSpec {
  tag: string;
  botanical_name: string;
  cultivar: string;
  common_name: string;
}

export interface PlantModelPart {
  role: "foliage" | "bloom" | "stem" | "fruit";
  two_sided: boolean;
  positions: number[];
  indices: number[];
}

export interface PlantModel {
  ref: string;
  type_ref: string;
  form: string;
  height: number;
  quantum: number;
  colors: Record<string, string>; // hex by role, resolved by the engine
  parts: PlantModelPart[];
}

// One plant: its prototype turned about plan z and scaled (spread, spread, height). `uid` is
// the uid of its `plant` solid, which is what a click on it selects.
export interface PlantInstance {
  uid: string;
  tag: string;
  storey: string;
  type_ref: string;
  model: string;
  x: number;
  y: number;
  z: number;
  rotation: number;
  scale: [number, number, number];
  source: string;
  accent: boolean;
}

export interface Solid {
  uid: string;
  tag: string;
  storey: string;
  category: string; // slab | footing | pad
  outline: Vec2[];
  voids: Vec2[][];
  z0_m: number;
  z1_m: number;
  assembly: string | null;
  // The trade set, category re-filed by material (a cast column is concrete, a plank deck
  // framing). Absent on an older payload → solidTrades() falls back to the category map.
  trades?: string[];
  // The material the authored element named directly, for the solids that have one instead of
  // an assembly (the trim-run family). Mirrors ResolvedSolid.material.
  material?: string | null;
  // Manufacturer part number, for a solid that IS a purchased part rather than a shape cut
  // from stock — the connector family (→ resolve/model.py ResolvedSolid.product). Null on
  // everything else.
  product?: string | null;
  host_ref?: string | null;
  // Solids of one physical part (a gutter's boards, a guard's posts) pick and inspect as one.
  group?: string | null;
  // Formed metal the profiled skin laps over (a base trim); drawn a step behind the skin.
  under_skin?: boolean;
  // Folded purchased-part geometry in project coordinates, with open fastener holes.
  body_mesh?: PackedMesh | null;
  // A RUN — a handrail, a drain, a raceway — carried as one section swept along a 3D
  // polyline (→ resolve/model.py SolidSweep, resolve/sweep.py). Null on every prism, which
  // is every solid that is not one of those; `three/tubeGeometry.ts` mitres it, and
  // outline/z0_m/z1_m still carry the whole run's plan silhouette and Z extents so anything
  // that has not been taught about sweeps degrades honestly rather than breaking.
  sweep?: { path: Vec3[]; profile: Vec2[]; vertical_up?: Vec3 | null } | null;
  provenance: Provenance | null;
  // A dropped ceiling keeps its service envelope above, but renders only these boards.
  finish_panels?: { outline: Vec2[]; voids: Vec2[][]; z0_m: number; z1_m: number }[] | null;
}

// A ConstructionRule return (→ resolve/model.py ResolvedConstructionReturn): the membrane /
// foam / liner / masonry lap that closes a resolved junction. Documentation + take-off, not
// render geometry — a correctly-placed return duplicates the mitred layer polygon its host
// wall already draws, so nothing in 3D draws these; the Inspector reads them.
export interface ConstructionReturn {
  uid: string;
  tag: string; // the ConstructionRule tag, e.g. "CR-CONC-TO-FRAMED-SILL"
  storey: string;
  kind: string; // bearing_plate | blocking | ...
  takeoff_category: string | null;
  material_ref: string;
  element_tags: string[]; // participating wall/junction tags
  outline: Vec2[];
  z0_m: number;
  z1_m: number;
  thickness_m: number;
  length_m: number;
  lap_m: number;
  thermal_continuity: boolean;
  air_vapor_continuity: boolean;
  sealant: string | null;
  flashing: string | null;
  returning_layer: string | null;
  condition_key: string | null;
  provenance: Provenance | null;
}

// Compacted washed-stone bed dug beneath a strip footing (→ resolve/model.py
// ResolvedFootingBedding). Drawn in 3D as a gravel prism between z0_m and z1_m.
// Rooftop PV module: the resolver's tilted box as two matching corner rings (metres).
export interface SolarPanel {
  uid: string;
  tag: string;
  storey: string;
  roof_ref: string;
  corners_bottom: number[][];
  corners_top: number[][];
  watts: number;
  product: string;
  provenance: Provenance | null;
}

// A linear luminaire run — the plan polyline a cove/shadow-gap LED channel follows and the
// height it is mounted at (→ resolve/model.py ResolvedLightRun, server/model_json.py).
export interface LightRun {
  uid: string;
  tag: string;
  storey: string;
  path: Vec2[];
  z_m: number;
  z_path_m?: number[]; // per path vertex; a raked run under a gable
  length_m: number;
  type: string;
  room: string | null;
  circuit: string | null;
  psu_ref: string | null;
  controlled_by: string[];
  provenance: Provenance | null;
  soffit_ref?: string | null;
  emission_side?: "left" | "right";
  // "shadow_gap" when set in a gypsum ceiling or soffit's edge reveal (z_m is then the board face).
  profile?: "surface" | "shadow_gap";
  // The swept cross-section (→ resolve/geometry.py light_run_parts): each quad corner is
  // [across toward the emission side, drop below the run's height], metres.
  section?: LightRunSectionPart[];
  // What to sweep it along (→ resolve/led_sections.py): one piece per rigid module (else the
  // path), and the `endcap` part along a stub past each open end.
  pieces?: LightRunPiece[];
  caps?: LightRunPiece[];
  channel?: string | null;
  modules_m?: number[];
  controller_ref?: string | null;
  feed?: "start" | "end" | null;
  // The derived 24 V lead to the feed (→ resolve/led_leads.py).
  lead?: { from: string; awg: number | null; length_m: number; current_a: number;
    drop_pct: number | null } | null;
}

export interface LightRunPiece {
  path: [number, number][];
  z: number[];
}

export interface LightRunSectionPart {
  key: "back" | "base" | "lip" | "tape" | "body" | "lens" | "flange" | "endcap";
  quad: [number, number][];
}

export interface FootingBedding {
  uid: string;
  tag: string;
  storey: string;
  host: string;
  outline: Vec2[];
  z0_m: number;
  z1_m: number;
  /** Bottom of the flood course under the drained section; == z0_m without one. */
  stone_z0_m?: number;
  aggregate: string;
  geotextile: boolean;
  drain_tile: boolean;
  trades?: string[];
  provenance: Provenance | null;
}

/** A bed's wall drain column (engine: resolve/model_earthwork.py). Its solids are in `solids`. */
export interface WallColumn {
  bed_tag: string;
  wall_tag: string;
  aggregate: string;
  width_m: number;
  z0_m: number;
  top_m: number;
  volume_m3: number;
  geotextile_m2: number;
  plan_area_m2: number;
  beyond_footing_m: number;
  footing_top_m: number;
}

/** The over-dig's volumes; its backfill prisms are `backfill_*` solids. */
export interface Excavation {
  uid: string;
  tag: string;
  hosts: string[];
  floor_m: number;
  top_m: number;
  cut_bank_m3: number;
  fill_m3: number;
  cap_m3: number;
  column_m3: number;
  swell: number;
  shrink: number;
  cap_material: string;
  lift_m: number;
  native_m3: number;
  bank_for_fill_m3: number;
  haul_off_loose_m3: number;
  zones: { material: string; volume_m3: number; lift_m: number }[];
}

export interface Floor {
  uid: string;
  tag: string;
  storey: string;
  direction: "x" | "y";
  deck_outline?: Vec2[];
  deck_voids?: Vec2[][];
  deck_z0_m?: number;
  deck_plane?: { origin: Vec2; lift_at_origin_m: number; gradient: Vec2 } | null;
  // `trades` is the bid trade: a deck plank bids as framing but views as flooring (buildFloor).
  subfloor: { material: string; thickness_m: number; trades?: string[] } | null;
  openings: Vec2[][];
  provenance: Provenance | null;
  members: Member[];
}

// A diagonal brace hosts its own member the way a floor or roof hosts its sticks: it belongs
// to no deck or wall, so it carries the storey and the uid that picking and highlighting key on.
// A tapered `Wedge` is the second tenant of the same record — `kind` is what tells them apart,
// so the Inspector does not call a drainage shim a knee brace. A steel `StrapBrace` is "strap".
export interface Brace {
  uid: string;
  tag: string;
  storey: string;
  kind?: "brace" | "wedge" | "strap";
  provenance: Provenance | null;
  members: Member[];
}

// A soffit's LADDER FRAMING — the rails, ladder studs, rungs and end blocking the resolver
// generates from its FramingSpec. Identical in shape to Brace, and hosted the same way, but
// the soffit differs in one respect worth knowing about: the finished box is ALSO emitted, as
// a solid on this same uid, so the framing node is that solid's sibling rather than a node of
// its own kind — exactly how a wall's studs sit beside its layers. A soffit that authored no
// FramingSpec frames nothing and does not appear here at all.
export interface SoffitFraming {
  uid: string;
  tag: string;
  storey: string;
  provenance: Provenance | null;
  members: Member[];
}

// A stair's scalar inputs are authored, while its risers, treads, and framing members are
// resolver output. Keeping both in this contract lets the designer preview its next valid
// solve without treating client-side arithmetic as the source of truth.
export interface Stair {
  uid: string;
  tag: string;
  storey: string;
  to_storey: string;
  floor_opening: string;
  outline: Vec2[];
  width_m: number;
  run_direction: "x" | "y";
  run_reversed: boolean;
  layout: "straight" | "u_split_landing" | "u_level_landing" | "right_angle_winder" | "spiral";
  turn_direction: "left" | "right" | null;
  winder_count: number;
  // Authored turn-landing depth (either U layout); null reproduces the historical
  // "reserve one stair width" behaviour. The resolver floors it at the stair width
  // (IRC R311.7.6).
  landing_depth_m: number | null;
  authored_tread_depth_m: number | null;
  authored_nosing_depth_m: number | null;
  start: Vec2 | null;
  riser_count: number;
  riser_height_m: number;
  tread_depth_m: number;
  going_depth_m: number;
  nosing_depth_m: number;
  finish_material?: string | null;
  finish_thickness_m?: number;
  finish_parts?: StairFinishPart[];
  members: Member[];
  provenance: Provenance | null;
}

export interface StairFinishPart {
  key: string;
  role: "walking" | "nosing" | "riser" | "landing-nosing";
  material_ref: string;
  outline: Vec2[];
  z0_m: number;
  z1_m: number;
}

export type Severity = "error" | "warn" | "info";

// Mirrors typehaus.findings.Result. "not_applicable" is a verdict, not a gap: the
// condition the rule governs does not exist in this building.
export type CheckResult = "pass" | "fail" | "unknown" | "not_applicable" | "advisory";

// What the engine sends (typehaus/findings.py `Finding.model_dump`): GET /model, GET /checks
// and the WS "checks" push all carry this shape. Read it only through model/findings.ts.
export interface WireFinding {
  severity: "error" | "warn";
  check_id: string;
  message: string;
  element_tags?: string[];
  code_ref?: string | null;
  source_loc?: { file: string; line: number; column?: number } | null;
  fix_hint?: string | null;
  result?: CheckResult;
  authority?: "prescriptive" | "engineered";
  engineering_item?: string | null;
}

/** One element a finding names, resolved through the tag index. `uid` null = no record. */
export interface FindingTarget {
  tag: string;
  uid: string | null;
  kind: SelectionKind | null; // null: a record the locator cannot select (PV module, light run)
  storey: string | null;
  label: string; // the type or occupancy name ("Smoke alarm"), else the family and tag
}

// A finding as the store holds it, normalized once where payloads enter (model/findings.ts).
export interface Finding extends WireFinding {
  element_tags: string[];
  targets: FindingTarget[];
  advisory: boolean; // result === "advisory": the third count, whatever the severity
  tier: Severity; // the drawer's group: error, warn, or "info" for an advisory
  key: string; // stable across revisions, for locally persisted dispositions
}

export interface Model {
  revision: string;
  // Whether the server process is still running the engine code that is on disk.
  // `haus serve` does not reload engine modules, so an edit under packages/engine/ is
  // otherwise completely silent (server/engine_stamp.py). Absent on older model.json.
  engine?: { imported_mtime: number; source_mtime: number; stale: boolean };
  // Hash of the on-disk plan source as of the last full rebuild. Stable across server
  // restarts (unlike `revision`, a fresh uuid per process) — this is what `npm run shots`
  // compares against a committed baseline to tell "the house changed" from "the server
  // restarted". Absent on older model.json.
  contentHash?: string;
  units: string;
  findings: Finding[];
  project: {
    name: string;
    uuid: string;
    active_code_profile?: string | null;
  };
  site?: {
    lat: number;
    lon: number;
    true_north_deg: number;
    grade_m?: number | null;
    parcel?: Vec2[];
    // Plan rings the site earth sheet is cut by — one disjoint outer boundary per excavated
    // structure, resolved from every slab finishing at or below grade
    // (resolve/site_earth.py). Absent on older model.json, which leaves the sheet uncut.
    earth_voids?: Vec2[][];
    // The sheet draped on the grade stations, voids already cut (resolve/site_surface.py).
    // Null/absent: a flat site, drawn as a plane at grade_m.
    earth_mesh?: PackedMesh | null;
    // kind "structure" is the top of something built (a sunken-court floor, a wall cap) —
    // a real elevation, but not the soil plane; absent on older model.json.
    spot_elevations?: { position: Vec2; elevation_m: number; kind?: "grade" | "structure" }[];
  };
  underlays?: Underlay[];
  buildings?: Building[];
  levels?: Level[];
  // Uids the 3D "Roof" level hides (resolve/roof_level.py); absent on older model.json.
  roof_level?: string[];
  storeys: Storey[];
  walls: Wall[];
  junctions?: Junction[];
  nodes?: PlanNode[]; // authored wall-graph vertices (→ _catalog sibling); absent on older json
  openings: Opening[];
  window_stools?: WindowStool[];
  base_runs?: BaseRun[]; // absent on older model.json: no derived trim drawn
  door_casings?: DoorCasing[];
  countertops?: Countertop[]; // absent on older model.json: cabinet symbols draw the counter
  roofs?: Roof[];
  solids?: Solid[];
  plant_models?: PlantModel[]; // absent on older model.json: plants draw as their prisms
  plants?: PlantInstance[];
  panelings?: Paneling[];
  construction_returns?: ConstructionReturn[];
  footing_beddings?: FootingBedding[];
  wall_columns?: WallColumn[];
  excavations?: Excavation[];
  solar_panels?: SolarPanel[];
  light_runs?: LightRun[];
  floors?: Floor[];
  stairs?: Stair[];
  braces?: Brace[];
  soffits?: SoffitFraming[];
  rebar?: RebarSummary[]; // one row per reinforced host; bars are lazy (→ RebarPayload)
  fixtures?: Fixture[];
  furniture?: Furniture[];
  alarms?: Alarm[];
  floor_heat?: FloorHeat[];
  variants?: VariantsBlock;
  baseRevision?: string; // only with variants picked: the revision of the house as drawn
  canvas_objects?: CanvasObject[];
  rooms: Room[];
  space_summary?: SpaceSummary;
  building_height_summary?: BuildingHeightSummary;
  conditions: Condition[];
  transitions?: Transition[]; // library transition documentation; absent on older model.json
  electrical?: Electrical | null; // the electrical take-off; absent on older model.json
  hvac?: Hvac | null; // the HVAC take-off; null without preferences, absent on older model.json
  plumbing?: Plumbing | null; // the plumbing take-off; absent on older model.json
  stack_edges: StackEdge[];
  layout_lines?: LayoutLine[]; // derived wall-line chains; absent on older model.json
  building_science?: BuildingScience | null;
  catalog?: Catalog; // authoring palette (→ _catalog); absent on older model.json
  ok?: boolean; // server/offline resolve status (state.py / bootstrap.py add this)
  // Server-only diagnostics (→ state.py `model_json`) — absent from a CLI-written model.json.
  perf?: Record<string, number>;
  checksPending?: boolean;
  notRun?: string[]; // one line per code book the place does not adopt; its checks did not run
}
