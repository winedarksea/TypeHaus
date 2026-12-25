import { bootMark } from "./bootMarks";
import { decodeModel } from "./decodeModel";
import { rebaseHouseAssets } from "./houseAssets";
import type { EngineeringCalculations } from "./engineeringTypes";
// The offline EngineClient. Runs the engine in a pyodide Web Worker; no server, no network
// after first load. The editor is view-only here: `canEnterEdit` (state/editMode.ts) is false
// offline, so patchPlan/undo/redo are a dormant path, kept for when offline editing returns.
// It folds ops through the pure-Python, libcst-free writeback backend into the in-tab files.
// Macros (generative params/ logic) stay local-serve features. IFC export live-loads the
// packaged extension tarball client-side (V6); until an ifcopenshell-wasm wheel is bundled it
// still surfaces a clear "requires local install" degradation. This is the second
// implementation of the same interface HttpEngineClient satisfies.

import type { Model, RebarPayload } from "../model/types";
import PyodideWorker from "./pyodide/worker?worker";
import {
  type BuildResult,
  type CostsOp,
  type DetailIndexEntry,
  type EngineBom,
  type EngineCosts,
  type DetailPayload,
  EngineError,
  type EngineArtifact,
  type EngineClient,
  type EngineEvent,
  type HistoryResult,
  type InspectionOp,
  type InspectionsPayload,
  type MacroRequest,
  type MacroResult,
  type PatchOp,
  type PatchResult,
  type NoteEntry,
  type RenderImage,
  type PreviewGeometry,
  type SchedulePayload,
  type SetVisitOp,
  type SheetManifest,
  type TradePacket,
  type UnderlayCalibration,
  type AddStoreyRequest,
  type AddStoreyResult,
  type NewProjectRequest,
  type NewProjectResult,
  type ProjectInfo,
} from "./EngineClient";
import type { ReviewChangesPayload, ReviewIdentity } from "./reviewTypes";

// A house loaded from disk via the File System Access API: relative path -> text content.
export type HouseFiles = Record<string, string>;

const PYODIDE_INDEX_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.2/full/";

// The optional IFC extension (built by scripts/build-pwa-assets.mjs). The tarball ships the
// `typehaus/emit/ifc` sources the core bundle excludes; it is fetched + unpacked lazily on the
// first IFC export, not at boot. `VITE_IFC_WASM_URL`, when set to an ifcopenshell-wasm wheel,
// completes the client-side export path; without it the user gets a precise "run haus serve
// locally" degradation (see worker.ts ensureIfc). Same-origin, so it works from the served PWA.
const IFC_EXT_TAR = "typehaus-ifc-ext.tar";
const IFC_WASM_URL: string | undefined = import.meta.env.VITE_IFC_WASM_URL || undefined;

// Thrown for calls that the offline engine cannot serve without a local install.
export class OfflineUnsupported extends EngineError {
  constructor(what: string) {
    super(`${what} requires the local engine — run \`haus serve\` (offline PWA is view-only)`, 501);
    this.name = "OfflineUnsupported";
  }
}

// A worker boot step (→ worker.ts mark). `at` is epoch ms; the page keeps it on its own clock.
interface BootMark {
  type: "boot";
  name: string;
  ms: number;
  at: number;
}

interface Pending {
  resolve: (v: unknown) => void;
  reject: (e: Error) => void;
}

export class PyodideEngineClient implements EngineClient {
  private readonly worker: Worker;
  private readonly pending = new Map<number, Pending>();
  private seq = 1;
  private initialized: Promise<void>;
  // The first model, requested with loadHouse (→ boot) and handed to the first getModel.
  private firstModel: Promise<Model> | null = null;
  private statusListeners = new Set<(up: boolean) => void>();

  private disposed = false;

  /** `sheetsBase` is the folder holding this house's printed set, null when it ships none. */
  constructor(
    private files: HouseFiles | Promise<HouseFiles>,
    private readonly sheetsBase: string | null,
    private readonly root = "/house",
  ) {
    this.worker = new PyodideWorker();
    this.worker.onmessage = (e: MessageEvent) => this.onMessage(e.data);
    this.worker.onerror = (e) => this.failAll(new Error(e.message || "worker error"));
    this.initialized = this.boot();
  }

  private onMessage(data: { id: number; ok: boolean; result?: unknown; error?: string } | BootMark): void {
    if ("type" in data) return bootMark(data.name, data.ms, data.at);
    const p = this.pending.get(data.id);
    if (!p) return;
    this.pending.delete(data.id);
    if (data.ok) p.resolve(data.result);
    else p.reject(new EngineError(data.error ?? "engine error", 500));
  }

  private failAll(err: Error): void {
    for (const p of this.pending.values()) p.reject(err);
    this.pending.clear();
    for (const l of this.statusListeners) l(false);
  }

  private call<T>(type: string, extra: Record<string, unknown> = {}): Promise<T> {
    if (this.disposed) return Promise.reject(new EngineError("this house was closed", 499));
    const id = this.seq++;
    return new Promise<T>((resolve, reject) => {
      this.pending.set(id, { resolve: resolve as (v: unknown) => void, reject });
      this.worker.postMessage({ id, type, ...extra });
    });
  }

  private async boot(): Promise<void> {
    const init = this.call("init", {
      pyodideIndexUrl: PYODIDE_INDEX_URL,
      engineTarUrl: new URL("typehaus-engine.tar.gz", document.baseURI).href,
      ifcExtTarUrl: new URL(IFC_EXT_TAR, document.baseURI).href,
      ifcWasmUrl: IFC_WASM_URL,
    });
    init.catch(() => undefined); // surfaced by the Promise.all below
    // Post loadHouse, and the first model after it, as soon as the files land; the worker queues
    // both behind init. Waiting for init here would leave them to the main thread, which the
    // snapshot's 3D build can hold for seconds.
    const files = await this.files;
    const loaded = this.call("loadHouse", { root: this.root, files });
    this.firstModel = this.model();
    this.firstModel.catch(() => undefined); // surfaced by getModel
    await Promise.all([init, loaded]);
    for (const l of this.statusListeners) l(true);
  }

  // Replace the loaded house (a new directory opened via FS Access) and re-resolve.
  async openHouse(files: HouseFiles): Promise<void> {
    this.files = files;
    await this.initialized;
    this.firstModel = null;
    await this.call("loadHouse", { root: this.root, files });
  }

  async getModel(): Promise<Model> {
    await this.initialized;
    const first = this.firstModel;
    this.firstModel = null;
    return first ?? this.model();
  }

  // The worker hands over the bytes `GET /model` serves; the round trip is `modelFetch`.
  private async model(): Promise<Model> {
    const t0 = performance.now();
    const bytes = await this.call<Uint8Array>("model");
    bootMark("modelFetch", performance.now() - t0);
    return rebaseHouseAssets(decodeModel(bytes),
      this.sheetsBase && new URL("../asset/", this.sheetsBase).href);
  }

  async getEngineeringCalculations(): Promise<EngineeringCalculations> {
    await this.initialized;
    return this.call<EngineeringCalculations>("engineering");
  }

  async getDetailIndex(): Promise<DetailIndexEntry[]> {
    await this.initialized;
    return this.call<DetailIndexEntry[]>("detailIndex");
  }

  async getBom(): Promise<EngineBom> {
    await this.initialized;
    return this.call<EngineBom>("bom");
  }

  async getRebar(): Promise<RebarPayload> {
    await this.initialized;
    return this.call<RebarPayload>("rebar");
  }

  async getDetail(key: string): Promise<DetailPayload> {
    await this.initialized;
    const payload = await this.call<DetailPayload | null>("detail", { key });
    if (payload === null) throw new EngineError(`no detail ${key}`, 404);
    return payload;
  }

  async getCosts(): Promise<EngineCosts> {
    // The worker reads the house snapshot's prices.toml/costs.toml off its own FS, so the
    // offline view shows the same join/estimate/check-off state the server would serve.
    await this.initialized;
    return this.call<EngineCosts>("costs");
  }

  patchCosts(_ops: CostsOp[]): Promise<EngineCosts> {
    // The offline house is a read-only snapshot — costs.toml has nowhere durable to go.
    return Promise.reject(new OfflineUnsupported("Recording costs"));
  }

  // The site surface is a *server* surface. The board is derived from tasks.toml and
  // inspections.toml, which the offline snapshot holds read-only, and a board you cannot
  // write to is a board that lies the first time you tick something on it. Better to say so.
  getSchedule(): Promise<SchedulePayload> {
    return Promise.reject(new OfflineUnsupported("The build board"));
  }

  getInspections(): Promise<InspectionsPayload> {
    return Promise.reject(new OfflineUnsupported("Inspections"));
  }

  patchVisits(_ops: SetVisitOp[]): Promise<SchedulePayload> {
    return Promise.reject(new OfflineUnsupported("Booking a visit"));
  }

  patchInspections(_ops: InspectionOp[]): Promise<InspectionsPayload> {
    return Promise.reject(new OfflineUnsupported("Recording an inspection"));
  }

  async appendDetailNote(): Promise<string> {
    // The offline house is a read-only snapshot — there is no notes/*.md to write back to.
    throw new OfflineUnsupported("Adding construction notes");
  }

  async build(): Promise<BuildResult> {
    await this.initialized;
    // A no-op re-resolve happened on load; report the current revision.
    const model = await this.getModel();
    return { ok: model.ok !== false, revision: model.revision };
  }

  async getArtifact(kind: EngineArtifact): Promise<Blob> {
    // The permit set is a bundled file, not something the engine emits, so it must not
    // queue behind a pyodide boot that has nothing to do with it.
    if (kind === "permit_pdf") return this.bundledPermitPdf();
    await this.initialized;
    if (kind === "ifc") {
      // Live-load the packaged IFC extension and emit client-side (V6). The worker fetches +
      // unpacks typehaus-ifc-ext.tar and, when a wasm wheel is configured, instantiates
      // ifcopenshell; otherwise it rejects with the documented "requires ifcopenshell-wasm /
      // run haus serve" message, which we normalise to OfflineUnsupported for the UI banner.
      try {
        const bytes = await this.call<Uint8Array>("ifc");
        return new Blob([bytes as unknown as BlobPart], { type: "application/x-step" });
      } catch (err) {
        // Surface the precise worker reason (no wasm wheel bundled, tarball fetch failure, …)
        // while keeping the OfflineUnsupported type the UI degradation banner keys off.
        const reason = err instanceof Error ? err.message : String(err);
        const wrapped = new OfflineUnsupported("IFC export");
        wrapped.message = reason;
        throw wrapped;
      }
    }
    const bytes = await this.call<Uint8Array>("glb");
    return new Blob([bytes as unknown as BlobPart], { type: "model/gltf-binary" });
  }

  // --- The contractor reference, offline ----------------------------------------------
  //
  // The notes come out of the worker's own virtual FS — the bundled house ships every .md
  // under it — so they are the same list the server would serve. The drawings cannot be:
  // matplotlib does not run in pyodide, so the deploy bundles a set `haus print` composed
  // in CI, in the house's own `sheets/` folder.

  /** The set `haus print` composed in CI, copied beside the app at deploy time.
   *
   *  The manifest's content hash rides along as a cache-buster: the PDF is same-origin and
   *  outside `/assets/`, so the service worker serves it stale-while-revalidate and a
   *  re-deployed set would otherwise show yesterday's drawings under today's manifest. */
  private async bundledPermitPdf(): Promise<Blob> {
    const manifest = await this.getSheets().catch(() => null);
    const suffix = manifest ? `?v=${encodeURIComponent(manifest.content_hash)}` : "";
    return (await this.fetchSheets(`permit_set.pdf${suffix}`)).blob();
  }

  async getSheets(): Promise<SheetManifest> {
    return (await this.fetchSheets("permit_set.json")).json() as Promise<SheetManifest>;
  }

  async getRenders(): Promise<RenderImage[]> {
    return [];
  }

  getPackets(): Promise<TradePacket[] | null> {
    return Promise.resolve(null);
  }

  async getNotes(): Promise<NoteEntry[]> {
    await this.initialized;
    return this.call<NoteEntry[]>("notes");
  }

  async getNote(path: string): Promise<string> {
    await this.initialized;
    const text = await this.call<string | null>("note", { path });
    if (text === null) throw new EngineError(`no note ${path}`, 404);
    return text;
  }

  /** The deploy-time copy (landing/build-site.mjs writes `app/houses/<id>/sheets/`).
   *
   *  A 404 is "no drawings shipped", not "the offline engine cannot do this": the Documents
   *  tab says so and stays usable, so it must not be an OfflineUnsupported. */
  private async fetchSheets(name: string): Promise<Response> {
    if (this.sheetsBase === null) {
      throw new EngineError("a house opened from a folder has no printed set here", 404);
    }
    const res = await fetch(new URL(name, this.sheetsBase));
    if (!res.ok) throw new EngineError("no permit set bundled with this build", res.status);
    return res;
  }

  calibrateUnderlay(_calibration: UnderlayCalibration): Promise<void> {
    return Promise.reject(new OfflineUnsupported("Saving underlay calibration"));
  }

  // No path to publish and no macros (runMacro rejects), so the capability subset is empty.
  getProject(): Promise<ProjectInfo> {
    return Promise.resolve({ house_dir: null, name: "", revision: "", templates: [], capabilities: [] });
  }

  restartEngine(): Promise<void> {
    return Promise.reject(new OfflineUnsupported("Restarting the engine"));
  }

  addStorey(_request: AddStoreyRequest): Promise<AddStoreyResult> {
    return Promise.reject(new OfflineUnsupported("Adding a floor"));
  }

  newProject(_request: NewProjectRequest): Promise<NewProjectResult> {
    return Promise.reject(new OfflineUnsupported("Creating a house"));
  }

  // No baseline file offline, and no fake comparison in its place.
  getReviewBaseline(): Promise<ReviewIdentity | null> {
    return Promise.reject(new OfflineUnsupported("Change review"));
  }
  markReviewed(_request: { label?: string; note?: string }): Promise<ReviewIdentity> {
    return Promise.reject(new OfflineUnsupported("Change review"));
  }
  clearReviewBaseline(): Promise<void> {
    return Promise.reject(new OfflineUnsupported("Change review"));
  }
  getReviewChanges(): Promise<ReviewChangesPayload> {
    return Promise.reject(new OfflineUnsupported("Change review"));
  }

  // --- Mutation surface: the pure-Python (libcst-free) writeback backend runs in-worker (U9).
  async patchPlan(ops: PatchOp[], revision: string): Promise<PatchResult> {
    await this.initialized;
    return this.call<PatchResult>("patch", { ops, revision });
  }
  // Macros (parametric multi-element edits, e.g. drag-to-add) remain a local-serve feature:
  // they run generative params/ logic the offline compute path doesn't host.
  runMacro(_request: MacroRequest, _revision: string): Promise<MacroResult> {
    return Promise.reject(new OfflineUnsupported("This tool"));
  }
  previewMacro(_request: MacroRequest, _rehearse?: boolean): Promise<PreviewGeometry> {
    return Promise.reject(new OfflineUnsupported("Drag preview"));
  }
  async undo(): Promise<HistoryResult> {
    await this.initialized;
    return this.call<HistoryResult>("undo");
  }
  async redo(): Promise<HistoryResult> {
    await this.initialized;
    return this.call<HistoryResult>("redo");
  }

  // No server push offline; report readiness once the worker has booted the house.
  events(_onEvent: (e: EngineEvent) => void, onStatus?: (up: boolean) => void): () => void {
    if (onStatus) {
      this.statusListeners.add(onStatus);
      const report = (up: boolean) => { if (this.statusListeners.has(onStatus)) onStatus(up); };
      this.initialized.then(() => report(true), () => report(false));
    }
    return () => {
      if (onStatus) this.statusListeners.delete(onStatus);
    };
  }

  /** Terminating the worker answers nothing, so anything still waiting is rejected here. */
  dispose(): void {
    this.disposed = true;
    this.statusListeners.clear();
    this.worker.terminate();
    this.failAll(new EngineError("this house was closed", 499));
  }
}
