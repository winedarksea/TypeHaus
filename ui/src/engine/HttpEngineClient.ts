import { bootMark } from "./bootMarks";
import { decodeModel } from "./decodeModel";
import type { EngineeringCalculations } from "./engineeringTypes";
// The M2 EngineClient implementation: fetch + WebSocket against `haus serve`
// (server/app.py). Same-origin relative paths — the Vite dev proxy and the wheel-served
// production build both route these to the engine (→ 21 §EngineClient boundary).

import type { Model, RebarPayload } from "../model/types";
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

export class HttpEngineClient implements EngineClient {
  constructor(private readonly base = "") {}

  private url(path: string): string {
    return `${this.base}${path}`;
  }

  async getModel(): Promise<Model> {
    const t0 = performance.now();
    const res = await fetch(this.url("/model"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const bytes = await res.arrayBuffer();
    bootMark("modelFetch", performance.now() - t0);
    return decodeModel(bytes);
  }

  async getEngineeringCalculations(): Promise<EngineeringCalculations> {
    const res = await fetch(this.url("/reports/engineering"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as EngineeringCalculations;
  }

  async getDetailIndex(): Promise<DetailIndexEntry[]> {
    const res = await fetch(this.url("/details"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const body = (await res.json()) as { details: DetailIndexEntry[] };
    return body.details;
  }

  async getDetail(key: string): Promise<DetailPayload> {
    const res = await fetch(this.url(`/detail?key=${encodeURIComponent(key)}`));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as DetailPayload;
  }

  async getBom(): Promise<EngineBom> {
    const res = await fetch(this.url("/bom"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as EngineBom;
  }

  async getRebar(): Promise<RebarPayload> {
    const res = await fetch(this.url("/model/rebar"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as RebarPayload;
  }

  async getCosts(): Promise<EngineCosts> {
    const res = await fetch(this.url("/costs"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as EngineCosts;
  }

  async patchCosts(ops: CostsOp[]): Promise<EngineCosts> {
    const res = await fetch(this.url("/costs"), {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ ops }),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as EngineCosts;
  }

  async getSchedule(): Promise<SchedulePayload> {
    const res = await fetch(this.url("/schedule"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as SchedulePayload;
  }

  async getInspections(): Promise<InspectionsPayload> {
    const res = await fetch(this.url("/inspections"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as InspectionsPayload;
  }

  async patchVisits(ops: VisitOp[], ifRevision?: string): Promise<SchedulePayload> {
    // Every visit op rides PUT /schedule, which folds them through the engine's one write
    // path (`schedule/site_ops.py`) — the same one the CLI and a future in-UI agent use.
    const res = await fetch(this.url("/schedule"), {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(ifRevision ? { ops, if_revision: ifRevision } : { ops }),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as SchedulePayload;
  }

  async patchInspections(ops: InspectionOp[], ifRevision?: string)
  : Promise<InspectionsPayload> {
    const res = await fetch(this.url("/inspections"), {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(ifRevision ? { ops, if_revision: ifRevision } : { ops }),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as InspectionsPayload;
  }

  async appendDetailNote(key: string, text: string): Promise<string> {
    const res = await fetch(this.url("/detail/notes"), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ key, text }),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const body = (await res.json()) as { notes_markdown: string };
    return body.notes_markdown;
  }

  async patchPlan(ops: PatchOp[], revision: string): Promise<PatchResult> {
    const res = await fetch(this.url("/plan"), {
      method: "PATCH",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ ops, revision }),
    });
    if (res.status === 409) throw new RevisionConflict(await readError(res));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as PatchResult;
  }

  async runMacro(request: MacroRequest, revision: string): Promise<MacroResult> {
    const res = await fetch(this.url("/macro"), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ ...request, revision }),
    });
    if (res.status === 409) throw new RevisionConflict(await readError(res));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as MacroResult;
  }

  async previewMacro(request: MacroRequest, rehearse = false): Promise<PreviewGeometry> {
    const res = await fetch(this.url("/macro/preview"), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(rehearse ? { ...request, rehearse: true } : request),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as PreviewGeometry;
  }

  async build(): Promise<BuildResult> {
    const res = await fetch(this.url("/build"), { method: "POST" });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as BuildResult;
  }

  async undo(): Promise<HistoryResult> {
    return this.history("/undo");
  }

  async redo(): Promise<HistoryResult> {
    return this.history("/redo");
  }

  private async history(path: string): Promise<HistoryResult> {
    const res = await fetch(this.url(path), { method: "POST" });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as HistoryResult;
  }

  async getArtifact(kind: EngineArtifact): Promise<Blob> {
    const path = ARTIFACT_PATHS[kind];
    if (!path) throw new EngineError(`unknown artifact ${kind}`, 400);
    const res = await fetch(this.url(path));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return await res.blob();
  }

  async getSheets(): Promise<SheetManifest> {
    const res = await fetch(this.url("/sheets"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as SheetManifest;
  }

  async getRenders(): Promise<RenderImage[]> {
    const res = await fetch(this.url("/renders"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const body = (await res.json()) as { renders: RenderImage[] };
    return body.renders.map((r) => ({ ...r, files: r.files.map((f) => (
      { ...f, href: this.url(`/renders/${encodeURIComponent(f.name)}`) })) }));
  }

  async getPackets(): Promise<TradePacket[]> {
    const res = await fetch(this.url("/packets"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const body = (await res.json()) as { packets: TradePacket[] };
    return body.packets.map((p) => (
      { ...p, href: this.url(`/packets/${encodeURIComponent(p.pdf)}`) }));
  }

  async getNotes(): Promise<NoteEntry[]> {
    const res = await fetch(this.url("/notes"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const body = (await res.json()) as { notes: NoteEntry[] };
    return body.notes;
  }

  async getNote(path: string): Promise<string> {
    // The path is a route segment, not a query param: `/notes/notes/foo.md`. Each segment
    // is encoded, so a name with a space or a '#' survives; the '/' separators do not.
    const encoded = path.split("/").map(encodeURIComponent).join("/");
    const res = await fetch(this.url(`/notes/${encoded}`));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    const body = (await res.json()) as { markdown: string };
    return body.markdown;
  }

  async calibrateUnderlay(calibration: UnderlayCalibration): Promise<void> {
    const res = await fetch(this.url("/underlays/calibrate"), {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(calibration),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
  }

  async getProject(): Promise<ProjectInfo> {
    const res = await fetch(this.url("/project"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as ProjectInfo;
  }

  async restartEngine(): Promise<void> {
    await this.postJson("/restart", {});
  }

  addStorey(request: AddStoreyRequest): Promise<AddStoreyResult> {
    return this.postJson<AddStoreyResult>("/storeys", request);
  }

  newProject(request: NewProjectRequest): Promise<NewProjectResult> {
    return this.postJson<NewProjectResult>("/project/new", request);
  }

  async getReviewBaseline(): Promise<ReviewIdentity | null> {
    const res = await fetch(this.url("/review/baseline"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return ((await res.json()) as { baseline: ReviewIdentity | null }).baseline;
  }

  // Slow by design: the server waits for in-flight checks so the baseline's findings are whole.
  async markReviewed(request: { label?: string; note?: string }): Promise<ReviewIdentity> {
    return (await this.postJson<{ baseline: ReviewIdentity }>("/review/baseline", request)).baseline;
  }

  async clearReviewBaseline(): Promise<void> {
    const res = await fetch(this.url("/review/baseline"), { method: "DELETE" });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
  }

  async getReviewChanges(): Promise<ReviewChangesPayload> {
    const res = await fetch(this.url("/review/changes"));
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as ReviewChangesPayload;
  }

  private async postJson<T>(path: string, body: unknown): Promise<T> {
    const res = await fetch(this.url(path), {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new EngineError(await readError(res), res.status);
    return (await res.json()) as T;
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
