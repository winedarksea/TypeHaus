import { modelFindEntries, rankFind, sheetFindEntries, type FindEntry } from "./findIndex";
import type { Model } from "./types";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

// Only the fields modelFindEntries reads.
function model(): Model {
  return {
    rooms: [{ uid: "room-uid", tag: "RM-M-LIVING", occupancy: "living", storey: "main" }],
    walls: [],
    openings: [],
    stairs: [],
    canvas_objects: [{ uid: "pend-uid", tag: "ED-M-DINING-PEND", type: "ED-T-LT-PENDANT", kind: "light",
      domain: "electrical", room: "RM-M-LIVING" }],
    catalog: { canvas_object_types: [{ tag: "ED-T-LT-PENDANT", name: "Pendant" }], products: [],
      door_types: [], window_types: [] },
  } as unknown as Model;
}

// A command whose title fuzzily spells the query, to prove an exact tag still wins.
const command = (title: string): FindEntry => ({
  id: `cmd:${title}`, title, group: "Tools", keys: [], text: "", target: { kind: "command", id: title },
});

export function runFindIndexTests() {
  const entries = [
    command("Toggle a-1 visibility 02"),
    ...modelFindEntries(model()),
    ...sheetFindEntries([{ number: "A-102", title: "Main floor plan", page: 3 },
      { number: "A-1020", title: "Enlarged plan", page: 9 }]),
  ];
  const first = (query: string) => rankFind(query, entries)[0]?.id;
  assert(first("A-102") === "sheet:A-102", `exact sheet number first, got ${first("A-102")}`);
  assert(first("ed-m-dining-pend") === "el:pend-uid", "exact tag beats everything, case-insensitive");
  assert(first("dining pendant") === "el:pend-uid", "every word prefixes a word of the element");
  const tog = rankFind("tog", entries);
  assert(tog[0]?.id === "cmd:Toggle a-1 visibility 02", "a command still answers its own name");
}
