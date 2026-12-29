import type { EngineeringCalculations } from "./engineeringTypes";
// The single typed boundary through which all engine access flows (#15). No
// component touches the network directly. The M2 implementation is
// HttpEngineClient; PyodideEngineClient (in-browser engine in a Web Worker) serves the
// offline PWA.

import type { EnginePriceSource, EngineProvenance } from "./priceSources";
import type { Model, RebarPayload, WireFinding, VariantPrices, VersusBase } from "../model/types";
// The site surface's payloads. They live in model/scheduleTypes.ts rather than here
// because that file is the frozen contract the engine was built against, and it deliberately
// imports nothing.
import type {
  InspectionOp,
  InspectionsPayload,
  SchedulePayload,
  VisitOp,
  SetVisitOp,
} from "../model/scheduleTypes";

export type { InspectionOp, InspectionsPayload, SchedulePayload, SetVisitOp, VisitOp };
// House-level routes (server/storeys_api.py) — their payloads live in projectTypes.ts.
import type {
  AddStoreyRequest, AddStoreyResult, NewProjectRequest, NewProjectResult, ProjectInfo,
} from "./projectTypes";
export type { AddStoreyRequest, AddStoreyResult, NewProjectRequest, NewProjectResult, ProjectInfo };
import type { ReviewChangesPayload, ReviewIdentity } from "./reviewTypes"; // docs/review-baseline-format.md

// A patch op mirrors the server's PatchOp (source/ops.py): element-level and flat.
// `fields` carry authored-unit strings ("12'-6\"") and plain scalars; the server encodes
// them into dialect source via libcst writeback.
export interface PatchOp {
  op: "add" | "update" | "delete";
  type: string; // element kind name, e.g. "Wall"
  tag: string;
  fields?: Record<string, unknown>;
  hint_file?: string | null;
  hint_list?: string | null;
}

export interface PatchResult {
  revision: string;
  minted: Record<string, string>;
  undo: number;
  redo: number;
}

export interface HistoryResult {
  revision: string;
  undo: number;
  redo: number;
}

export interface BuildResult {
  ok: boolean;
  revision: string;
}

// Reduced-resolve geometry for a live drag preview (→ responsiveness plan, Phase 4). Only
// what a ghost overlay draws — no layers/members/findings; not the model.json contract.
export interface PreviewWall {
  tag: string;
  storey: string;
  axis: [[number, number], [number, number]];
}
export interface PreviewOpening {
  tag: string;
  host: string;
  kind: "door" | "window" | "rough_opening";
  is_door: boolean;
  width_m: number;
  center_along_m: number;
}
export interface PreviewRoom {
  tag: string;
  storey: string;
  area_m2: number;
  clear_face: [number, number][];
}
export interface PreviewGeometry {
  walls: PreviewWall[];
  openings: PreviewOpening[];
  rooms: PreviewRoom[];
  // What the macro would do to the elements around it, had it been run. A destructive macro
  // is shown before it lands: `delete_wall` reports the references it is about to leave
  // dangling instead of refusing, and the editor asks. Absent on an older server.
  impacts?: Impact[];
  deleted?: string[];
}

export interface UnderlayCalibration {
  path: string;
  storey: string;
  origin_x_m: number;
  origin_y_m: number;
  width_m: number;
  height_m: number;
  rotation_deg: number;
  opacity: number;
}

// Server push events over the WebSocket (server/app.py broadcasts).
export type EngineEvent =
  | { type: "patched"; revision: string; minted: Record<string, string>; undo: number; redo: number }
  | { type: "build"; revision: string }
  | { type: "undo"; revision: string; undo: number; redo: number }
  | { type: "redo"; revision: string; undo: number; redo: number }
  // origin: watcher = "external"; this server's own POST/PUT = "request"; absent on older servers
  | { type: "file-changed"; revision: string; ok: boolean; origin?: "external" | "request" | "writeback" }
  // A queued source writeback failed; the server reverted to source truth, so the edit the
  // user already saw applied is gone. Detail is the engine's WritebackError message.
  | { type: "writeback-failed"; revision: string; detail: string }
  // The source writeback queue drained: every accepted edit is on disk.
  | { type: "saved"; revision: string }
  // The background check tier landed for `revision`; `variants` names the picks of a variant view.
  | { type: "checks"; revision: string; ok: boolean; findings: WireFinding[]; notRun?: string[]; variants?: string }
  | { type: "variant-costs" } // a pricing run ended
  | { type: "review-baseline"; baseline_id: string | null }; // marked or cleared

export type EngineArtifact = "ifc" | "glb" | "permit_pdf";

// --- The contractor reference: drawings and notes (→ Documents hub) ---------------------
//
// Both are read-only and both exist on either surface: `haus serve` serves what `haus print`
// left in `out/`, and the standalone PWA reads a copy bundled at deploy time. Neither is
// composed in the browser — matplotlib does not run in pyodide, which is exactly why the
// published site ships a pre-rendered PDF rather than drawing one.

/** One sheet in the printed set. `page` is 1-based, into the single permit-set PDF. */
export interface SheetEntry {
  number: string;
  title: string;
  page: number;
  /** What is drawn on it; absent from a manifest printed before views were listed. */
  views?: { id: string; title: string; bubble: string; scale: string | null }[];
}

/** `out/permit_set.json` — written beside the PDF by `haus print` (emit/draw/sheet_manifest.py). */
export interface SheetManifest {
  sheets: SheetEntry[];
  pdf: string;
  paper: string;
  /** The issue stamp every sheet in this set carries ("NOT FOR CONSTRUCTION"). */
  issue: string;
  printed_at: string;
  engine_version: string;
  /** The model hash the set was printed from — how a stale set becomes visible. */
  content_hash: string;
}

/** One crew's sheets in `out/packets/`, left by `haus print --packet` (GET /packets). */
export interface TradePacket extends SheetManifest {
  crew: string;
  title: string;
  /** The set's own sheets, or (`field`) their 11x17 site pages. */
  edition: "sheet" | "field";
  href: string;
}

/** One `haus render` view in `out/render/` and the formats written for it (GET /renders). */
export interface RenderImage {
  stem: string;
  group: "plan" | "elevation" | "section" | "site" | "detail" | "other";
  files: { name: string; format: string; bytes: number; href: string }[];
}

/** One markdown note in the house (emit/notes_index.py::NoteEntry). */
export interface NoteEntry {
  /** `brief.md` or `notes/<...>.md`, relative to the house. */
  path: string;
  title: string;
  kind: "brief" | "detail" | "calc" | "design" | "superseded";
  /** Sheet numbers this note's prose prints on. */
  on_sheets: string[];
  chars: number;
}

export type { MacroRequest } from "./macroTypes";
import type { MacroRequest } from "./macroTypes";

// A transition detail — a live-cut junction drawing. The index lists scaffolded
// details; getDetail returns the scene JSON (rendered client-side by DetailCanvas) plus its
// annotations and notes. Keys carry '|'/':' so getDetail passes them as a query param.
export interface DetailIndexEntry {
  key: string;
  kind: string;
  title: string;
  transition: string | null;
  overlay: string | null;
  elements: string[];
  state: "authored" | "seed";
  // The *effective* curation flag for this condition key (Transition.stars(key)): starred
  // details make the primary drawing export (`haus print --details primary`) and are
  // highlighted in the navigator.
  star: boolean;
  // The raw authored state behind it — the transition's pattern-wide default plus the
  // per-condition overrides, so a star toggle can edit the right list instead of flipping
  // the default out from under every sibling condition (model/detailStar.ts).
  transition_star: boolean;
  starred_conditions: string[];
  unstarred_conditions: string[];
}
export interface DetailAnnotationSpec {
  uid: string | null;
  // The authored element tag (e.g. "DA-WALL-ROOF-1") — the PatchOp address for an offset edit.
  tag: string;
  kind: string;
  anchor_uid: string;
  anchor_face: string;
  text: string;
  offset: [number, number] | null;
  state: string;
}
export interface DetailFrame {
  paper: [number, number];
  viewport: [number, number, number, number];
  center: [number, number];
  /** ARCH_SCALES' number: paper inches per model foot (1.5 for 1-1/2" = 1'-0"). */
  scale: number;
  scale_label: string;
  bands: Record<string, [number, number, number, number]>;
}

export interface DetailPayload {
  key: string;
  // The drawing IR scene (emit/draw/scene.py Scene.model_dump) — DetailCanvas renders it.
  // scene.notes carries pre-wrapped note lines that live OUTSIDE the drawing's coordinate
  // space; the UI shows the richer notes_markdown in its panel instead and never draws them.
  scene: {
    name: string;
    units: "in" | "mm";
    nodes: Record<string, unknown>[];
    notes?: string[];
    // The paper the drawing was laid out on (emit/draw/scene.py Frame). Present once the
    // engine has chosen a sheet and a scale; null means the frameless fit-to-content path.
    frame?: DetailFrame | null;
  };
  annotations: DetailAnnotationSpec[];
  // House-relative path of the Transition.notes markdown file (identity, not content)…
  notes: string | null;
  // …and its raw content, rendered by the NotesPanel. null when the detail has no notes file.
  notes_markdown: string | null;
  findings: { check_id: string; message: string }[];
}

/**
 * The engine's bill of materials, verbatim.
 *
 * `takeoff/bom.py::bill_of_materials` returns a dict of sections: mostly `list[dict]` row
 * sets, plus a few scalar/dict summaries (`service_load`, `lighting_load`). It is deliberately
 * NOT remapped to a browser row type here — the browser's own second BOM implementation is
 * what this replaces, and re-shaping the payload would just rebuild the drift. The section
 * keys are the contract; `packages/engine/tests/test_bom_sweep.py` pins them, and
 * `ui/src/model/engineBom.ts` infers columns from whatever the rows actually carry so a new
 * engine section cannot silently vanish from the view.
 */
export type EngineBom = Record<string, unknown>;

// --- Cost tracking (server/costs_api.py over takeoff/costs.py) ---------------------------
// State lives in the house's costs.toml, durable and git-versioned; the UI only edits it
// through PUT /costs ops. Deliberately outside the plan patch/undo journal — paying a bill
// is not a plan edit.

export interface EnginePriceRange {
  low: number;
  high: number;
}
export interface EngineCostEntry {
  paid: boolean;
  paid_date: string | null;
  product: string | null;
  actual_cost: number | null;
  note: string | null;
}
export interface EngineExtraItem {
  id: string;
  name: string;
  cost: EnginePriceRange | null;
  paid: boolean;
  product: string | null;
  category: string | null;
  note: string | null;
}
export interface EngineEstimateRow {
  key: string;
  // Absent on a row the price table names but the BOM does not describe (an allowance).
  description?: string | null;
  quantity: number;
  unit: string;
  unit_price: EnginePriceRange;
  cost: EnginePriceRange;
  cost_fmt: string;
  // "material" | "labour" | "installed" — how the authored unit price is meant. An
  // `installed` price with no declared split lands wholly in `merged`, and a merged number
  // is never divided (→ pricing/cost_model.py).
  basis?: string;
  material?: EnginePriceRange;
  labour?: EnginePriceRange;
  merged?: EnginePriceRange;
  waste_pct?: number;
  tax_included?: boolean;
  // True for a section whose BOM quantity already carries its waste, so `order_quantity`
  // equals `quantity` rather than growing by `waste_pct`.
  waste_in_quantity?: boolean;
  order_quantity?: number;
  // The product the PLAN specifies for this line — "LG WKHC252HBA" — where a material or a
  // product type names one (→ takeoff/product_labels.py). A label and nothing more: it is
  // never a price and takes no part in any total. Absent where the plan specifies no
  // particular product, which is the ordinary state of most of a house.
  product?: string | null;
  // Cost codes (takeoff/cost_codes.py): the NAHB account, the CSI division where one
  // applies, and the viewer trade — the same 13-value vocabulary as `Trade`.
  nahb_code?: string;
  csi_code?: string | null;
  trade?: string;
  // One source, or one each for material and labour.
  sources?: EnginePriceSource[];
  // The level under trade (takeoff/cost_categories.py) and the one level the row's elements
  // stand on, or "building" (takeoff/tasks.row_level). Labels only, never arithmetic.
  category?: string;
  level?: string;
}
/** One rung of the `net → waste → ordered → contingency → overhead → profit → tax → total`
 *  ladder. `rate` is present only on the stages that are a percentage of something. */
export interface EngineBidStage {
  label: string;
  low: number;
  high: number;
  fmt: string;
  rate?: number;
}
export interface EngineEstimateSection {
  rows: EngineEstimateRow[];
  subtotal: EnginePriceRange;
  subtotal_fmt: string;
  // False for a section reported beside the construction total (furnishings).
  in_total?: boolean;
  basis?: string;
  basis_note?: string | null;
  basis_subtotals?: Record<string, EnginePriceRange>;
  waste?: EnginePriceRange;
  material_tax_already_paid?: EnginePriceRange;
  waste_in_quantity?: boolean;
}
/** `{low, high}` per named denominator ("conditioned", "gross"). */
export type EnginePerSf = Record<string, EnginePriceRange>;
export interface EngineEstimate {
  sections: Record<string, EngineEstimateSection>;
  // The *construction* total: sections with in_total false are not in it.
  total: EnginePriceRange;
  total_fmt: string;
  excluded_sections?: string[];
  excluded_total?: EnginePriceRange;
  excluded_total_fmt?: string;
  grand_total?: EnginePriceRange;
  grand_total_fmt?: string;
  // False when prices.toml declares no [basis] at all — the material/labour split is then
  // a default, not a statement, and the page says so rather than implying precision.
  basis_declared?: boolean;
  basis?: Record<string, string>;
  basis_notes?: Record<string, string | null>;
  bid?: {
    // material / labour / merged, plus a parallel `fmt` map of the same three as strings —
    // hence the union: a consumer reads the three names it knows and ignores the rest.
    net: Record<string, EnginePriceRange | Record<string, string>>;
    stages: EngineBidStage[];
    subtotal_net: EnginePriceRange;
    subtotal_ordered: EnginePriceRange;
    total: EnginePriceRange;
    total_fmt: string;
    // Material+labour the tax stage could not see, because the price is merged.
    untaxed_merged: EnginePriceRange;
    // Material the tax stage skipped because its authored price already carries tax.
    material_tax_already_paid: EnginePriceRange;
    taxable_material: EnginePriceRange;
  };
  // Where the totals probably land (pricing/likely_range.py): p25, middle, p90.
  likely?: Record<"net" | "bid", EnginePriceRange & { mid: number }>;
  provenance?: EngineProvenance;
  // Both present only when the caller supplied denominators (server/costs_api.py does).
  areas?: Record<string, number>;
  per_sf?: {
    total: EnginePerSf;
    bid_total: EnginePerSf;
    sections: Record<string, EnginePerSf>;
  };
  unpriced: { section: string; key: string; quantity: number; unit: string }[];
}
export interface EngineCostsJoin {
  bom_key: string;
  key_field: string;
  quantity_field: string;
  unit: string;
  // False for a section reported beside the construction total. Two sections can share a
  // bom_key (placeables feeds both "placeables" and "furnishings").
  in_total?: boolean;
}
export interface EngineCosts {
  prices_loaded: boolean;
  estimate: EngineEstimate | null;
  // How each estimate section maps onto BOM rows — authored once in pricing/prices.py
  // ESTIMATE_PLANS, so the client never re-guesses the (section, key) join.
  join: Record<string, EngineCostsJoin>;
  entries: Record<string, Record<string, EngineCostEntry>>;
  extra: EngineExtraItem[];
  // Entries whose (section, key) matches no current BOM row — surfaced, never dropped.
  stale: { section: string; key: string }[];
  totals: Record<string, unknown>;
  versus_base?: VersusBase | null; // only with variants picked; null without a price book
}

export type CostsOp =
  | { op: "set_entry"; section: string; key: string; entry: Partial<Omit<EngineCostEntry, never>> }
  | { op: "set_extra"; item: Partial<EngineExtraItem> & { name: string; cost?: EnginePriceRange | number | null } }
  | { op: "delete_extra"; id: string };

export interface ReferenceRemap {
  renamed: Record<string, string>;
  deleted: string[];
  rehost: Record<string, string>;
}

// What an edit did to the elements around it (edit/remap.py Impact).
export interface Impact {
  tag: string;
  kind: "carried" | "left_behind" | "needs_review";
  reason: string;
}

export interface MacroResult extends PatchResult {
  remap: ReferenceRemap;
  deleted: string[];
  warnings: string[];
  // Absent on an older server, which reports only `warnings`.
  impacts?: Impact[];
}

export interface EngineClient {
  getModel(signal?: AbortSignal): Promise<Model>;
  // The same engine reading the house with these variants picked; [] is the house as drawn.
  // Every write still reaches the base house. Absent where variants cannot be built.
  withPicks?(picks: string[]): EngineClient;
  getVariantPrices?(): Promise<VariantPrices>;
  priceVariants?(): Promise<void>;
  getEngineeringCalculations(): Promise<EngineeringCalculations>;
  // Transition details — read-only scene JSON, rendered client-side.
  getDetailIndex(): Promise<DetailIndexEntry[]>;
  getDetail(key: string): Promise<DetailPayload>;
  // The bill of materials — computed by the engine, never in the browser (see EngineBom).
  getBom(): Promise<EngineBom>;
  // Every laid-out bar, filed under its host (decision #75). Lazy and large: callers go
  // through engine/rebarCache.ts, which fetches once per model revision.
  getRebar(): Promise<RebarPayload>;
  // Cost tracking: the costs.toml state joined against the live BOM and price estimate.
  getCosts(): Promise<EngineCosts>;
  // Fold ops over costs.toml and return the fresh payload; rejects OfflineUnsupported
  // without a server (the offline house snapshot is read-only).
  patchCosts(ops: CostsOp[]): Promise<EngineCosts>;
  // The site surface (→ docs/site-state-format.md). The board is derived from the model,
  // the findings and the owner's tasks.toml/inspections.toml; the two patch calls write
  // those two files and return the fresh payload.
  getSchedule(): Promise<SchedulePayload>;
  getInspections(): Promise<InspectionsPayload>;
  // `if_revision` is the content hash the caller's own GET echoed. A mismatch is a 409
  // carrying the fresh payload, so the caller re-applies against what is on disk rather
  // than overwriting an edit somebody made in their editor thirty seconds ago.
  patchVisits(ops: VisitOp[], ifRevision?: string): Promise<SchedulePayload>;
  patchInspections(ops: InspectionOp[], ifRevision?: string): Promise<InspectionsPayload>;
  // Append one construction note to the detail's Transition.notes markdown file.
  // Resolves to the updated file content; rejects OfflineUnsupported without a server.
  appendDetailNote(key: string, text: string): Promise<string>;
  patchPlan(ops: PatchOp[], revision: string): Promise<PatchResult>;
  runMacro(request: MacroRequest, revision: string): Promise<MacroResult>;
  // Read-only, no revision precondition — never journaled, safe to call at drag-move
  // frequency. Rejects (OfflineUnsupported offline) if the macro's ops can't preview in
  // memory. Mirrors runMacro's request shape so a drag can reuse the same MacroRequest it
  // will later commit with runMacro on mouseup.
  //
  // ``rehearse`` additionally asks the server whether this edit could ever be written back,
  // rejecting with a 422 EngineError when it can't. It re-reads every editable source file,
  // so callers pass it on a gesture's *first* preview only — never per drag-move frame.
  previewMacro(request: MacroRequest, rehearse?: boolean): Promise<PreviewGeometry>;
  build(): Promise<BuildResult>;
  undo(): Promise<HistoryResult>;
  redo(): Promise<HistoryResult>;
  getArtifact(kind: EngineArtifact): Promise<Blob>;
  // The printed permit set's table of contents. Rejects with a 404 EngineError when
  // `haus print` has not run (served) or no set was bundled (offline).
  getSheets(): Promise<SheetManifest>;
  // Rendered images to download. Empty when none exist, and always offline (none bundled).
  getRenders(): Promise<RenderImage[]>;
  // Trade packets already printed; null where none can be (offline).
  getPackets(): Promise<TradePacket[] | null>;
  // The house's markdown notes, and one note's text. Read-only on both surfaces.
  getNotes(): Promise<NoteEntry[]>;
  getNote(path: string): Promise<string>;
  calibrateUnderlay(calibration: UnderlayCalibration): Promise<void>;
  // The house this engine serves and what it can do; controls a client lacks stay hidden.
  getProject(): Promise<ProjectInfo>;
  // Replaces the server process with the engine code on disk. Resolves once the old server
  // agrees to go; rejects, leaving it up, when that code does not import.
  restartEngine(): Promise<void>;
  // Writes plan/storeys/<tag>.py (seals undo); `copy_from` then copies that floor's layout
  // as one undoable edit. Rejects OfflineUnsupported without `haus serve`.
  addStorey(request: AddStoreyRequest): Promise<AddStoreyResult>;
  // Scaffolds a house into a new/empty directory; the server keeps serving this one.
  newProject(request: NewProjectRequest): Promise<NewProjectResult>;
  getReviewBaseline(): Promise<ReviewIdentity | null>; // review loop: OfflineUnsupported offline
  markReviewed(request: { label?: string; note?: string }): Promise<ReviewIdentity>;
  clearReviewBaseline(): Promise<void>;
  getReviewChanges(): Promise<ReviewChangesPayload>;
  // Subscribe to server push; returns an unsubscribe function.
  events(onEvent: (e: EngineEvent) => void, onStatus?: (up: boolean) => void): () => void;
}

// Raised on a 409 revision precondition failure — the conflict banner path (#30).
export class RevisionConflict extends Error {
  constructor(message: string) {
    super(message);
    this.name = "RevisionConflict";
  }
}

export class EngineError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
    this.name = "EngineError";
  }
}
