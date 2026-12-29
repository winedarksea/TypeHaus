import { bootMark } from "./bootMarks";
import { decodeModel } from "./decodeModel";
import type { EngineeringCalculations } from "./engineeringTypes";
// The M2 EngineClient implementation: fetch + WebSocket against `haus serve`
// (server/app.py). Same-origin relative paths — the Vite dev proxy and the wheel-served
// production build both route these to the engine.

import type { Model, RebarPayload, VariantPrices } from "../model/types";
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
  type PreviewGeometry,
  type RenderImage,
  type SchedulePayload,
  type VisitOp,
  RevisionConflict,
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

const ARTIFACT_PATHS: Record<EngineArtifact, string> = {
  ifc: "/model.ifc",
  glb: "/model.glb",
  // Served, never composed on demand: `haus print` is gated on the permit checklist and a
  // route that rendered a set would be a second door around that gate (server/documents_api.py).
  permit_pdf: "/sheets/permit_set.pdf",
};

async function readError(res: Response): Promise<string> {
  try {
    const body = (await res.json()) as { error?: string };
    return body.error ?? res.statusText;
  } catch {
    return res.statusText;
  }
}

interface RequestOptions {
  method: "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  revisionChecked?: boolean;
}

/** The reads that answer for the picked variants (server/read_api.py); the rest is always the
 *  house as drawn. */
const VARIANT_READS = new Set([
  "/model", "/model/rebar", "/details", "/detail", "/bom", "/costs", "/reports/engineering",
  "/model.glb", "/model.ifc",
]);

export class HttpEngineClient implements EngineClient {
  constructor(
    private readonly base = "",
    private readonly picks: readonly string[] = [],
    private readonly drawn: HttpEngineClient | null = null,
  ) {}

  withPicks(picks: string[]): HttpEngineClient {
    const drawn = this.drawn ?? this;
    return picks.length ? new HttpEngineClient(this.base, picks, drawn) : drawn;
  }

  private url(path: string): string {
    return `${this.base}${path}`;
  }

  /** `path` with the picks, when it is a read of the house itself. */
  private forPicks(path: string, init?: RequestOptions): string {
    if (init || !this.picks.length || !VARIANT_READS.has(path.split("?", 1)[0])) return path;
    const picks = this.picks.map(encodeURIComponent).join(",");
    return `${path}${path.includes("?") ? "&" : "?"}variants=${picks}`;
  }

  async getModel(signal?: AbortSignal): Promise<Model> {
    const t0 = performance.now();
    const bytes = await (await this.send("/model", undefined, signal)).arrayBuffer();
    bootMark("modelFetch", performance.now() - t0);
    return decodeModel(bytes);
  }

  getEngineeringCalculations(): Promise<EngineeringCalculations> {
    return this.json("/reports/engineering");
  }

  async getDetailIndex(): Promise<DetailIndexEntry[]> {
    return (await this.json<{ details: DetailIndexEntry[] }>("/details")).details;
  }

  getDetail(key: string): Promise<DetailPayload> {
    return this.json(`/detail?key=${encodeURIComponent(key)}`);
  }

  getBom(): Promise<EngineBom> {
    return this.json("/bom");
  }

  getRebar(): Promise<RebarPayload> {
    return this.json("/model/rebar");
  }

  getCosts(): Promise<EngineCosts> {
    return this.json("/costs");
  }

  patchCosts(ops: CostsOp[]): Promise<EngineCosts> {
    return this.json("/costs", { method: "PUT", body: { ops } });
  }

  getVariantPrices(): Promise<VariantPrices> {
    return this.json("/variants/costs");
  }

  async priceVariants(): Promise<void> {
    await this.send("/variants/costs", { method: "POST" });
  }

  getSchedule(): Promise<SchedulePayload> {
    return this.json("/schedule");
  }

  getInspections(): Promise<InspectionsPayload> {
    return this.json("/inspections");
  }

  patchVisits(ops: VisitOp[], ifRevision?: string): Promise<SchedulePayload> {
    // Every visit op rides PUT /schedule, which folds them through the engine's one write
    // path (`schedule/site_ops.py`) — the same one the CLI and a future in-UI agent use.
    return this.json("/schedule", {
      method: "PUT", body: ifRevision ? { ops, if_revision: ifRevision } : { ops } });
  }

  patchInspections(ops: InspectionOp[], ifRevision?: string): Promise<InspectionsPayload> {
    return this.json("/inspections", {
      method: "PUT", body: ifRevision ? { ops, if_revision: ifRevision } : { ops } });
  }

  async appendDetailNote(key: string, text: string): Promise<string> {
    return (await this.json<{ notes_markdown: string }>(
      "/detail/notes", { method: "POST", body: { key, text } })).notes_markdown;
  }

  patchPlan(ops: PatchOp[], revision: string): Promise<PatchResult> {
    return this.json("/plan", {
      method: "PATCH", body: { ops, revision }, revisionChecked: true });
  }

  runMacro(request: MacroRequest, revision: string): Promise<MacroResult> {
    return this.json("/macro", {
      method: "POST", body: { ...request, revision }, revisionChecked: true });
  }

  previewMacro(request: MacroRequest, rehearse = false): Promise<PreviewGeometry> {
    return this.json("/macro/preview", {
      method: "POST", body: rehearse ? { ...request, rehearse: true } : request });
  }

  build(): Promise<BuildResult> {
    return this.json("/build", { method: "POST" });
  }

  undo(): Promise<HistoryResult> {
    return this.json("/undo", { method: "POST" });
  }

  redo(): Promise<HistoryResult> {
    return this.json("/redo", { method: "POST" });
  }

  async getArtifact(kind: EngineArtifact): Promise<Blob> {
    const path = ARTIFACT_PATHS[kind];
    if (!path) throw new EngineError(`unknown artifact ${kind}`, 400);
    return await (await this.send(path)).blob();
  }

  getSheets(): Promise<SheetManifest> {
    return this.json("/sheets");
  }

  async getRenders(): Promise<RenderImage[]> {
    const body = await this.json<{ renders: RenderImage[] }>("/renders");
    return body.renders.map((r) => ({ ...r, files: r.files.map((f) => (
      { ...f, href: this.url(`/renders/${encodeURIComponent(f.name)}`) })) }));
  }

  async getPackets(): Promise<TradePacket[]> {
    const body = await this.json<{ packets: TradePacket[] }>("/packets");
    return body.packets.map((p) => (
      { ...p, href: this.url(`/packets/${encodeURIComponent(p.pdf)}`) }));
  }

  async getNotes(): Promise<NoteEntry[]> {
    return (await this.json<{ notes: NoteEntry[] }>("/notes")).notes;
  }

  async getNote(path: string): Promise<string> {
    // The path is a route segment, not a query param: `/notes/notes/foo.md`. Each segment
    // is encoded, so a name with a space or a '#' survives; the '/' separators do not.
    const encoded = path.split("/").map(encodeURIComponent).join("/");
    return (await this.json<{ markdown: string }>(`/notes/${encoded}`)).markdown;
  }

  async calibrateUnderlay(calibration: UnderlayCalibration): Promise<void> {
    await this.send("/underlays/calibrate", { method: "PUT", body: calibration });
  }

  getProject(): Promise<ProjectInfo> {
    return this.json("/project");
  }

  async restartEngine(): Promise<void> {
    await this.json("/restart", { method: "POST", body: {} });
  }

  addStorey(request: AddStoreyRequest): Promise<AddStoreyResult> {
    return this.json("/storeys", { method: "POST", body: request });
  }

  newProject(request: NewProjectRequest): Promise<NewProjectResult> {
    return this.json("/project/new", { method: "POST", body: request });
  }

  async getReviewBaseline(): Promise<ReviewIdentity | null> {
    return (await this.json<{ baseline: ReviewIdentity | null }>("/review/baseline")).baseline;
  }

  // Slow by design: the server waits for in-flight checks so the baseline's findings are whole.
  async markReviewed(request: { label?: string; note?: string }): Promise<ReviewIdentity> {
    return (await this.json<{ baseline: ReviewIdentity }>(
      "/review/baseline", { method: "POST", body: request })).baseline;
  }

  async clearReviewBaseline(): Promise<void> {
    await this.send("/review/baseline", { method: "DELETE" });
  }

  getReviewChanges(): Promise<ReviewChangesPayload> {
    return this.json("/review/changes");
  }

  /** One request: a non-2xx answer throws, a 409 as RevisionConflict when `revisionChecked`. */
  private async send(path: string, init?: RequestOptions, signal?: AbortSignal): Promise<Response> {
    const res = await fetch(this.url(this.forPicks(path, init)), {
      signal,
      method: init?.method,
      ...(init?.body === undefined ? {} : {
        headers: { "content-type": "application/json" }, body: JSON.stringify(init.body) }),
    });
    if (init?.revisionChecked && res.status === 409) {
      throw new RevisionConflict(await readError(res));
    }
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return res;
  }

  private async json<T>(path: string, init?: RequestOptions): Promise<T> {
    return (await (await this.send(path, init)).json()) as T;
  }

  events(onEvent: (e: EngineEvent) => void, onStatus?: (up: boolean) => void): () => void {
    let closed = false;
    let ws: WebSocket | null = null;
    let retry: ReturnType<typeof setTimeout> | null = null;

    const wsUrl = () => {
      const proto = location.protocol === "https:" ? "wss:" : "ws:";
      const host = this.base ? this.base.replace(/^https?:/, proto) : `${proto}//${location.host}`;
      return `${host}/events`;
    };

    const connect = () => {
      if (closed) return;
      ws = new WebSocket(wsUrl());
      ws.onopen = () => onStatus?.(true);
      ws.onmessage = (ev) => {
        try {
          onEvent(JSON.parse(ev.data) as EngineEvent);
        } catch {
          /* ignore malformed frames */
        }
      };
      ws.onclose = () => {
        onStatus?.(false);
        if (!closed) retry = setTimeout(connect, 1500);
      };
      ws.onerror = () => ws?.close();
    };

    connect();
    return () => {
      closed = true;
      if (retry) clearTimeout(retry);
      ws?.close();
    };
  }
}
