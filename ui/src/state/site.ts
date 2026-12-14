// The site surface's slice: the two payloads, the writers, and the cache that keeps the
// board readable when the server is not there.
//
// Deliberately NOT part of the design surface's state. `surface` is a top-level switch in
// App.tsx — the design workbench OR the site pages, never both — so a phone on a job site
// mounts no canvas, no WebGL and no three.js chunk. The two are one app because they share
// the model and the click-to-locate path, not because they share a screen.
//
// Three rules this slice exists to hold.
//
// **Writes are item-level and queued one at a time.** Posting the whole `checked` array
// from possibly stale client state is how two thumbs on two checklist items delete each
// other's tick; `tick_handoff` names one item. The queue is a promise chain rather than
// parallel fetches so the engine's `if_revision` check sees one writer.
//
// **An offline board takes no writes at all.** A tick recorded against a cached payload
// lands nowhere, and an optimistic paint would tell the owner they had recorded something.
// `writable` is false while the payloads came from the cache, and every control reads it.
//
// **A cached board belongs to one house** (→ siteCache.ts). Nothing is read from the cache
// until the model names the house; offline with no name, the owner picks a snapshot.
//
// **A failed save stays visible until it is dismissed.** The optimistic paint reverts, the
// error does not.

import type { StateCreator } from "zustand";
import type {
  AddAttemptOp,
  Inspection,
  InspectionOp,
  InspectionsPayload,
  SchedulePayload,
  SetInspectionOp,
  SetVisitOp,
  Visit,
  VisitOp,
} from "../model/scheduleTypes";
import type { ProjectInfo } from "../engine/projectTypes";
import {
  browserStore, currentOrigin, houseIdentity, listSnapshots, readSnapshot, writeSnapshot,
  type HouseIdentity, type SnapshotSummary,
} from "./siteCache";
import { SITE_NAV_RESET, type SiteNavSlice } from "./siteNav";

export type Surface = "design" | "site";
export type SitePage = "board" | "inspections";

export interface SiteSlice {
  surface: Surface;
  sitePage: SitePage;
  schedule: SchedulePayload | null;
  inspections: InspectionsPayload | null;
  siteLoading: boolean;
  /** Set when the payloads on screen came from the cache, not from the engine. */
  siteStale: boolean;
  /** Epoch ms of the cached payloads, so the banner can say how old they are. */
  siteCachedAt: number;
  siteError: string | null;
  /** False while the board is an offline snapshot: every write control is disabled. */
  writable: boolean;
  /** The house the payloads on screen belong to; null until the model names it. */
  siteHouse: HouseIdentity | null;
  /** Offline, house unknown, nothing on screen: the snapshots to choose from explicitly. */
  siteSnapshots: SnapshotSummary[];
  chooseSiteSnapshot: (houseId: string) => void;
  /** Bumped when the model names a different house; async work compares it before writing. */
  siteGeneration: () => number;

  setSurface: (surface: Surface) => void;
  setSitePage: (page: SitePage) => void;
  loadSite: () => Promise<void>;
  dismissSiteError: () => void;

  /** One visit op, folded through the engine's single write path. */
  sendVisitOp: (op: VisitOp) => Promise<boolean>;
  sendInspectionOp: (op: InspectionOp) => Promise<boolean>;

  setVisit: (op: Omit<SetVisitOp, "op">) => Promise<boolean>;
  setInspection: (op: Omit<SetInspectionOp, "op">) => Promise<boolean>;
  addAttempt: (op: Omit<AddAttemptOp, "op">) => Promise<boolean>;
  /** Tick or untick one handoff item on a visit — by item, never by array. */
  tickItem: (slug: string, itemId: string, next: boolean) => Promise<boolean>;
  skipItem: (slug: string, itemId: string, reason: string) => Promise<boolean>;
  setCheckpoint: (slug: string, checkpoint: string,
                  status: "todo" | "in_progress" | "done") => Promise<boolean>;
  /** Tick or untick one on-site document on an inspection. */
  tickOnSite: (id: string, label: string, next: boolean) => Promise<boolean>;
  /** Clear (or un-clear) one authored hold on a visit. */
  clearConstraint: (slug: string, label: string, date: string | null) => Promise<boolean>;
  addException: (slug: string, hold: string, note: string) => Promise<boolean>;
}

/** The visit as it would look after `op` lands. Used for the optimistic paint. */
export function applyVisitLocally(payload: SchedulePayload, op: VisitOp): SchedulePayload {
  return {
    ...payload,
    visits: payload.visits.map((visit): Visit => {
      if (visit.slug !== op.slug) return visit;
      const next: Visit = { ...visit };
      if (op.op === "set_visit") {
        if (op.status !== undefined) next.status = op.status;
        if (op.scheduled !== undefined) next.scheduled = op.scheduled;
        if (op.planned !== undefined) next.planned = op.planned;
        if (op.booked !== undefined) next.booked = op.booked;
        if (op.duration_days !== undefined) next.duration_days = op.duration_days;
        if (op.contractor !== undefined) next.contractor = op.contractor;
        if (op.assignee !== undefined) next.assignee = op.assignee;
        if (op.contact !== undefined) next.contact = op.contact;
        if (op.note !== undefined) next.note = op.note;
        if (op.cleared !== undefined) {
          next.constraints = visit.constraints.map((constraint) =>
            constraint.kind === "authored" && op.cleared![constraint.label] !== undefined
              ? { ...constraint, cleared: op.cleared![constraint.label] }
              : constraint);
        }
      } else if (op.op === "tick_handoff") {
        next.checked = Array.from(new Set([...visit.checked, op.item]));
        next.skipped = visit.skipped.filter((item) => item.id !== op.item);
        next.handoff = visit.handoff.map((item) =>
          item.id === op.item ? { ...item, checked: true } : item);
      } else if (op.op === "skip_handoff") {
        next.checked = visit.checked.filter((id) => id !== op.item);
        next.skipped = [...visit.skipped.filter((x) => x.id !== op.item),
                        { id: op.item, reason: op.reason }];
        next.handoff = visit.handoff.map((item) =>
          item.id === op.item ? { ...item, checked: false } : item);
      } else if (op.op === "set_checkpoint") {
        next.checkpoints = visit.checkpoints.map((point) =>
          point.id === op.checkpoint
            ? { ...point, status: op.status ?? point.status }
            : point);
      } else if (op.op === "clear_hold") {
        next.constraints = visit.constraints.map((constraint) =>
          constraint.label === op.label
            ? { ...constraint, cleared: op.cleared ?? new Date().toISOString() }
            : constraint);
      } else if (op.op === "add_exception") {
        next.exceptions = [...visit.exceptions,
                           { at: new Date().toISOString(), hold: op.hold,
                             note: op.note ?? "" }];
      }
      return next;
    }),
  };
}

export function applyInspectionLocally(payload: InspectionsPayload, op: InspectionOp)
: InspectionsPayload {
  if (op.op !== "set_inspection" && op.op !== "add_attempt") return payload;
  return {
    ...payload,
    inspections: payload.inspections.map((record): Inspection => {
      if (record.id !== op.id) return record;
      const next: Inspection = { ...record };
      if (op.op === "set_inspection") {
        if (op.checked !== undefined) {
          next.on_site = record.on_site.map((item) => ({
            ...item, checked: op.checked!.includes(item.label),
          }));
        }
        // The optimistic state, not the derived one: the engine owns the ladder
        // (requested -> scheduled -> passed) and re-derives it on the response. Guessing
        // more than the obvious here is how an optimistic UI starts disagreeing with its
        // server.
        if (op.scheduled) next.state = "scheduled";
        else if (op.requested) next.state = "requested";
      } else {
        // An attempt is APPENDED. The failure this replaces was a single result slot that
        // the second call overwrote, losing the corrections the reinspection answers.
        next.attempts = [...record.attempts, {
          date: op.date, result: op.result, inspector: op.inspector ?? null,
          corrections: op.corrections ?? [], approved: op.approved ?? [],
          note: op.note ?? null,
        }];
        next.state = op.result === "pass" ? "passed" : "failed";
        if (op.result === "partial") next.approved = [...record.approved, ...(op.approved ?? [])];
        if (op.result === "pass") next.approved = ["*"];
      }
      return next;
    }),
  };
}

interface SiteClient {
  getSchedule: () => Promise<SchedulePayload>;
  getInspections: () => Promise<InspectionsPayload>;
  patchVisits: (ops: VisitOp[], ifRevision?: string) => Promise<SchedulePayload>;
  patchInspections: (ops: InspectionOp[], ifRevision?: string)
    => Promise<InspectionsPayload>;
}

const OFFLINE = new Error(
  "This board is an offline snapshot — reconnect before recording anything.");
const HOUSE_CHANGED = new Error("The house changed before this was sent — nothing was recorded.");
const HOUSE_CHANGED_MIDWAY = new Error(
  "The house changed while this was saving — check the board before recording it again.");

type SiteHost = SiteSlice & Pick<SiteNavSlice, "setSiteNav"> & {
  client: SiteClient;
  model: { project: { name: string; uuid?: string } } | null;
  project: ProjectInfo | null;
};

export const createSiteSlice: StateCreator<SiteHost, [], [], SiteSlice> = (set, get, api) => {
  const store = browserStore();
  const origin = currentOrigin();
  // A live payload that arrived before the model named its house: written once it does.
  let unpersisted = false;
  // Bumped when the model names a different house: any load or write begun under the old
  // generation is discarded rather than filed under the new house.
  let generation = 0;
  // Latest loadSite wins; an earlier one resolving late is dropped.
  let loadSeq = 0;
  // One promise chain, so two thumbs on two controls do not race the engine's revision
  // check. Failures are swallowed here and reported by the caller that queued the write.
  let queue: Promise<unknown> = Promise.resolve();

  function enqueue<T>(work: () => Promise<T>): Promise<T> {
    const next = queue.then(work, work);
    queue = next.catch(() => undefined);
    return next;
  }

  function fail(cause: unknown): false {
    set({ siteError: cause instanceof Error ? cause.message : String(cause) });
    return false;
  }

  function persist(): void {
    const { siteHouse, schedule, inspections, siteCachedAt } = get();
    unpersisted = !siteHouse;
    if (siteHouse) writeSnapshot(store, origin, { house: siteHouse, schedule, inspections, at: siteCachedAt });
  }

  function showSnapshot(houseId: string): boolean {
    const snap = readSnapshot(store, origin, houseId);
    if (!snap) return false;
    set({ schedule: snap.schedule, inspections: snap.inspections, siteHouse: snap.house,
          siteCachedAt: snap.at, siteStale: true, writable: false, siteSnapshots: [] });
    return true;
  }

  // The model names the house. A board on screen that belongs to another house is dropped
  // rather than shown under this one's name; an empty offline board takes this house's own
  // snapshot, and only that one.
  let lastId: string | null = null;
  api.subscribe((s) => {
    const house = houseIdentity(s.model, s.project);
    if (!house || house.id === lastId) return;
    if (lastId !== null) generation++;
    lastId = house.id;
    const { siteHouse, schedule, inspections, surface } = get();
    if (siteHouse && siteHouse.id !== house.id) {
      unpersisted = false;
      set({ schedule: null, inspections: null, siteHouse: null, siteStale: false,
            writable: false, siteCachedAt: 0, siteSnapshots: [] });
      // An open visit, a return chip or a scroll belong to the old house's board.
      get().setSiteNav(SITE_NAV_RESET);
      if (surface === "site") void get().loadSite();
    } else if (schedule === null && inspections === null) {
      if (!showSnapshot(house.id)) set({ siteSnapshots: [] });
      // The house is named now: try the engine again rather than settle for the snapshot.
      if (surface === "site") void get().loadSite();
    } else if (!siteHouse) {
      set({ siteHouse: house });
      if (unpersisted) persist();
    }
  });

  return {
    surface: "design",
    sitePage: "board",
    // Nothing until a house is named: a snapshot read here could only be keyed by origin.
    schedule: null,
    inspections: null,
    siteLoading: false,
    siteStale: false,
    siteCachedAt: 0,
    siteError: null,
    writable: false,
    siteHouse: null,
    siteSnapshots: [],

    setSurface: (surface) => {
      set({ surface });
      if (surface === "site") void get().loadSite();
    },
    setSitePage: (sitePage) => set({ sitePage }),
    dismissSiteError: () => set({ siteError: null }),
    chooseSiteSnapshot: (houseId) => { showSnapshot(houseId); },
    siteGeneration: () => generation,

    loadSite: async () => {
      const seq = ++loadSeq;
      const gen = generation;
      // Superseded by a later load, or begun under another house: dropped, never labelled.
      const current = () => {
        if (seq === loadSeq && gen === generation) return true;
        if (seq === loadSeq) set({ siteLoading: false });
        return false;
      };
      set({ siteLoading: true });
      try {
        // Both at once: the board links to inspections and the inspections page names
        // visits, so one arriving without the other renders half a screen of dashes.
        const [schedule, inspections] = await Promise.all([
          get().client.getSchedule(),
          get().client.getInspections(),
        ]);
        if (!current()) return;
        // Same generation, so the house named now is the one named (or not yet) at the start.
        const s = get();
        set({ schedule, inspections, siteLoading: false, siteStale: false, siteSnapshots: [],
              siteCachedAt: Date.now(), writable: true, siteError: null,
              siteHouse: houseIdentity(s.model, s.project) });
        persist();
      } catch (cause) {
        if (!current()) return;
        // The last good payload stays on screen with the stale flag raised, and the board
        // goes read-only. A board that blanked itself when the laptop went to sleep would
        // be useless in a basement; one that took ticks it could not send would be worse.
        if (get().schedule === null && get().inspections === null) {
          const s = get();
          const house = houseIdentity(s.model, s.project);
          if (!house || !showSnapshot(house.id)) {
            set({ siteSnapshots: house ? [] : listSnapshots(store, origin) });
          }
        }
        set({
          siteLoading: false,
          siteStale: get().schedule !== null || get().inspections !== null,
          writable: false,
          siteError: cause instanceof Error ? cause.message : String(cause),
        });
      }
    },

    sendVisitOp: (op) => {
      const gen = generation;
      return enqueue(async () => {
        if (gen !== generation) return fail(HOUSE_CHANGED);
        if (!get().writable) return fail(OFFLINE);
        const before = get().schedule;
        const optimistic = before ? applyVisitLocally(before, op) : null;
        if (optimistic) set({ schedule: optimistic });
        try {
          const schedule = await get().client
            .patchVisits([op], before?.revision ?? undefined);
          if (gen !== generation) return fail(HOUSE_CHANGED_MIDWAY);
          set({ schedule, siteStale: false, siteError: null, siteCachedAt: Date.now() });
          persist();
          return true;
        } catch (cause) {
          // Only undo our own paint: a refresh that landed meanwhile stands.
          if (get().schedule === optimistic) set({ schedule: before });
          return fail(cause);
        }
      });
    },

    sendInspectionOp: (op) => {
      const gen = generation;
      return enqueue(async () => {
        if (gen !== generation) return fail(HOUSE_CHANGED);
        if (!get().writable) return fail(OFFLINE);
        const before = get().inspections;
        const optimistic = before ? applyInspectionLocally(before, op) : null;
        if (optimistic) set({ inspections: optimistic });
        try {
          const inspections = await get().client
            .patchInspections([op], before?.revision ?? undefined);
          if (gen !== generation) return fail(HOUSE_CHANGED_MIDWAY);
          set({ inspections, siteStale: false, siteError: null, siteCachedAt: Date.now() });
          persist();
          // A passed inspection un-blocks visits, so the board is stale the moment this lands.
          const schedule = await get().client.getSchedule().catch(() => null);
          if (schedule && gen === generation) { set({ schedule }); persist(); }
          return true;
        } catch (cause) {
          if (get().inspections === optimistic) set({ inspections: before });
          return fail(cause);
        }
      });
    },

    setVisit: (op) => get().sendVisitOp({ op: "set_visit", ...op }),
    setInspection: (op) => get().sendInspectionOp({ op: "set_inspection", ...op }),
    addAttempt: (op) => get().sendInspectionOp({ op: "add_attempt", ...op }),

    // Unticking records a SKIP with a reason rather than silently deleting the evidence
    // that somebody walked the item. That is the whole difference between a checklist and
    // an audit trail, and it is why the vocabulary has no "untick".
    tickItem: (slug, itemId, next) => next
      ? get().sendVisitOp({ op: "tick_handoff", slug, item: itemId })
      : get().skipItem(slug, itemId, "unticked on the walk"),

    skipItem: (slug, itemId, reason) =>
      get().sendVisitOp({ op: "skip_handoff", slug, item: itemId, reason }),

    setCheckpoint: (slug, checkpoint, status) =>
      get().sendVisitOp({ op: "set_checkpoint", slug, checkpoint, status }),

    tickOnSite: (id, label, next) => {
      const record = get().inspections?.inspections.find((r) => r.id === id);
      if (!record) return Promise.resolve(false);
      const current = record.on_site.filter((item) => item.checked).map((item) => item.label);
      const checked = next
        ? Array.from(new Set([...current, label]))
        : current.filter((one) => one !== label);
      return get().setInspection({ id, checked });
    },

    clearConstraint: (slug, label, date) => date === null
      ? get().setVisit({ slug, cleared: { [label]: null } })
      : get().sendVisitOp({ op: "clear_hold", slug, label, cleared: date }),

    addException: (slug, hold, note) =>
      get().sendVisitOp({ op: "add_exception", slug, hold, note }),
  };
};
