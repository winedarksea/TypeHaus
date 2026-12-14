// The optimistic write and its revert, and the cache that keeps the board readable in a
// basement. Pure functions only — the slice's async half is exercised through them.
import type { InspectionsPayload, SchedulePayload } from "../model/scheduleTypes";
import {
  makeConstraint,
  makeInspection,
  makeInspections,
  makeSchedule,
  makeVisit,
} from "../model/scheduleFixtures";
import { createStore } from "zustand/vanilla";
import { applyInspectionLocally, applyVisitLocally, createSiteSlice, type SiteSlice } from "./site";
import { createSiteNavSlice, type SiteNavSlice } from "./siteNav";
import {
  cacheKey, houseIdentity, legacyCacheKey, listSnapshots, readSnapshot, writeSnapshot,
  type KeyStore,
} from "./siteCache";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const SCHEDULE: SchedulePayload = makeSchedule({
  visits: [makeVisit({
    slug: "task/concrete/building/footings", package: "task/concrete/building",
    label: "Footings", status: "scheduled", scheduled: "2027-05-04", implicit: false,
    constraints: [
      makeConstraint({ label: "rebar delivered" }),
      makeConstraint({ kind: "visit", ref: "task/earth/building",
                       label: "earth complete" }),
    ],
    handoff: [
      { id: "sleeves:SL-B-FLOOR", label: "5 sleeves", count: 5, element_tags: [],
        sheet_ref: "S-100", derived: "", checked: false },
      { id: "holdowns", label: "12 holdowns", count: 12, element_tags: [],
        sheet_ref: "S-100", derived: "", checked: false },
    ],
  })],
});

const INSPECTIONS: InspectionsPayload = makeInspections({
  inspections: [makeInspection({
    id: "footing", label: "Footing", sequence: 1,
    on_site: [{ label: "permit card posted", checked: false },
              { label: "forms braced", checked: false }],
  })],
});

export async function runSiteStoreTests(): Promise<void> {
  const slug = "task/concrete/building/footings";

  const onSite = applyVisitLocally(SCHEDULE, { op: "set_visit", slug,
                                               status: "in_progress" });
  assert(onSite.visits[0].status === "in_progress", "status paints immediately");
  assert(SCHEDULE.visits[0].status === "scheduled",
    "and the payload it came from is untouched, so a failed write can revert to it");

  // Item-level, not a whole array: two thumbs on two items used to post each other's
  // stale `checked` list and delete a tick nobody unticked.
  const ticked = applyVisitLocally(SCHEDULE, { op: "tick_handoff", slug,
                                               item: "holdowns" });
  assert(ticked.visits[0].checked.join() === "holdowns", "the item joins the tick list");
  assert(ticked.visits[0].handoff.find((i) => i.id === "holdowns")!.checked === true,
    "and the handoff item shows it under the thumb that pressed it");
  assert(ticked.visits[0].handoff.find((i) => i.id.startsWith("sleeves"))!.checked === false,
    "without disturbing the others");

  const skipped = applyVisitLocally(SCHEDULE, {
    op: "skip_handoff", slug, item: "holdowns", reason: "supplied by the next sub" });
  assert(skipped.visits[0].skipped[0].reason === "supplied by the next sub",
    "a skip records its reason — removing evidence silently is what this prevents");

  const cleared = applyVisitLocally(SCHEDULE, {
    op: "set_visit", slug, cleared: { "rebar delivered": "2027-04-28" } });
  assert(cleared.visits[0].constraints[0].cleared === "2027-04-28", "a hold clears");
  assert(cleared.visits[0].constraints[1].cleared === null,
    "and a DERIVED constraint is never touched by an authored clearance");

  const other = applyVisitLocally(SCHEDULE, { op: "set_visit",
                                              slug: "task/earth/building",
                                              status: "done" });
  assert(other.visits[0].status === "scheduled", "an op for another visit changes nothing");

  const requested = applyInspectionLocally(INSPECTIONS, {
    op: "set_inspection", id: "footing", requested: "2027-05-04" });
  assert(requested.inspections[0].state === "requested", "the obvious transition paints");
  const passed = applyInspectionLocally(INSPECTIONS, {
    op: "add_attempt", id: "footing", date: "2027-05-05", result: "pass" });
  assert(passed.inspections[0].state === "passed", "and so does a pass");
  assert(passed.inspections[0].attempts.length === 1, "which ARRIVES as an attempt");
  const failed = applyInspectionLocally(passed, {
    op: "add_attempt", id: "footing", date: "2027-05-08", result: "partial",
    approved: ["FT-B-*"] });
  assert(failed.inspections[0].state === "failed", "partial is a failed visit, not a pass");
  assert(failed.inspections[0].attempts.length === 2,
    "and the first attempt is still there — a second call used to overwrite it");

  const oneTick = applyInspectionLocally(INSPECTIONS, {
    op: "set_inspection", id: "footing", checked: ["permit card posted"] });
  assert(oneTick.inspections[0].on_site[0].checked === true, "the tick lands");
  assert(oneTick.inspections[0].on_site[1].checked === false, "and only that one");
  assert(INSPECTIONS.inspections[0].on_site[0].checked === false,
    "the original payload survives for the revert");

  // Two houses served in turn on one origin never share a snapshot, and the v1 key —
  // which ended in the literal "house" — is never offered as anyone's board.
  const origin = "http://localhost:8765";
  assert(cacheKey("catlin", origin) !== cacheKey("catlin", "http://localhost:8766"),
    "two servers do not share a cache entry");
  const store = memoryStore();
  store.setItem(legacyCacheKey(origin), JSON.stringify({ schedule: SCHEDULE, inspections: null, at: 1 }));
  const catlin = houseIdentity({ project: { name: "Catlin", uuid: "u-catlin" } }, null)!;
  const starter = houseIdentity({ project: { name: "Starter", uuid: "u-starter" } }, null)!;
  assert(houseIdentity(null, null) === null, "no model, no identity — never a default");
  assert(listSnapshots(store, origin).length === 0, "the legacy key is not listed");
  writeSnapshot(store, origin, { house: catlin, schedule: SCHEDULE, inspections: null, at: 5 });
  assert(readSnapshot(store, origin, starter.id) === null, "starter cannot read catlin's board");
  assert(readSnapshot(store, origin, catlin.id)?.house.name === "Catlin", "catlin reads its own");
  assert(store.getItem(legacyCacheKey(origin)) === null, "a keyed write retires the legacy key");
  writeSnapshot(store, origin, { house: starter, schedule: null, inspections: INSPECTIONS, at: 9 });
  assert(listSnapshots(store, origin).map((s) => s.house.name).join() === "Starter,Catlin",
    "an unknown house is offered both, by name, newest first");
  assert(listSnapshots(store, "http://localhost:8766").length === 0, "per origin");

  await houseSwitchDropsTheLoad();
  console.log("Site optimistic-write tests passed.");
}

function memoryStore(): KeyStore {
  const map = new Map<string, string>();
  return {
    get length() { return map.size; },
    key: (i) => [...map.keys()][i] ?? null,
    getItem: (k) => map.get(k) ?? null,
    setItem: (k, v) => { map.set(k, v); },
    removeItem: (k) => { map.delete(k); },
  };
}

// A board fetched while house A was served, landing after the model names house B, must be
// dropped — not shown, and never filed under B's key.
async function houseSwitchDropsTheLoad(): Promise<void> {
  let land!: (payload: SchedulePayload) => void;
  const client = {
    getSchedule: () => new Promise<SchedulePayload>((resolve) => { land = resolve; }),
    getInspections: async () => INSPECTIONS,
    patchVisits: async () => SCHEDULE,
    patchInspections: async () => INSPECTIONS,
  };
  type Host = SiteSlice & SiteNavSlice & {
    client: typeof client;
    model: { project: { name: string; uuid: string } } | null;
    project: null;
  };
  const store = createStore<Host>()((set, get, api) => ({
    client, project: null, model: { project: { name: "A", uuid: "a" } },
    ...createSiteNavSlice(set, get, api),
    ...createSiteSlice(set, get, api),
  }));
  const loading = store.getState().loadSite();
  store.setState({ model: { project: { name: "B", uuid: "b" } } });
  land(SCHEDULE);
  await loading;
  assert(store.getState().schedule === null, "A's board is not shown once B is served");
  assert(store.getState().siteHouse === null, "and is not labelled B");
  assert(store.getState().siteLoading === false, "and the refresh control is released");
}
