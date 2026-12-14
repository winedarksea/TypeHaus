// The engine names elements by `element_tags`; every jump and count reads the normalized form.
import { findingCounts, findingHeadline, locatableTargets, normalizeFindings } from "./findings";
import { storeyLabel } from "./tagIndex";
import { dispositionOf, withDisposition } from "./issueStates";
import type { Model } from "./types";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const model = {
  walls: [{ tag: "W-M-E1", uid: "wall-uid", storey: "main", layers: [] }],
  openings: [], rooms: [],
  canvas_objects: [
    { tag: "ED-M-DINING-PEND", uid: "QTM0005AAA", storey: "main", kind: "light", type: "ED-T-LT-PENDANT" },
    { tag: "FURN-S-STUDY-TABLE", uid: "table-uid", storey: "second", kind: "table", type: null },
  ],
  solar_panels: [{ tag: "SP-1", uid: "pv-uid", storey: "roof" }],
  catalog: { canvas_object_types: [{ tag: "ED-T-LT-PENDANT", name: "linear dining chandelier" }] },
} as unknown as Model;

export function runFindingNormalizerTests(): void {
  const [pendant, study, legacy, orphan, advisory] = normalizeFindings([
    { severity: "warn", check_id: "advisory.luminaire_placement", message: "over a tall body",
      element_tags: ["ED-M-DINING-PEND"], result: "fail" },
    { severity: "warn", check_id: "placeable.clearance", message: "overlap",
      element_tags: ["FURN-S-STUDY-TABLE", "SP-1", "GONE"], result: "fail" },
    { severity: "error", code: "legacy.check", message: "old", element: "wall-uid", elements: ["W-M-E1"] },
    { severity: "warn", check_id: "mep.x", message: "no tags", result: "unknown" },
    { severity: "warn", check_id: "advisory.y", message: "fyi", result: "advisory" },
  ], model);

  // The bug this exists for: a finding with only check_id + element_tags led nowhere.
  assert(pendant.targets[0].uid === "QTM0005AAA" && pendant.targets[0].kind === "canvas_object",
    "an element tag resolves to its uid and selection kind");
  assert(findingHeadline(pendant) === "Linear dining chandelier · Main floor",
    "the headline is the type name and the floor, not the tag");

  assert(study.targets.length === 3 && locatableTargets(study).length === 1,
    "a PV module and an unknown tag stay listed but are not offered as jumps");

  // Older fixtures: `code` and `element`/`elements` (uid or tag) fold into the same fields.
  assert(legacy.check_id === "legacy.check", "a legacy code is the check id");
  assert(legacy.element_tags.length === 1 && legacy.element_tags[0] === "W-M-E1",
    "a legacy uid maps back to its tag, deduped against the same tag");

  assert(orphan.targets.length === 0 && findingHeadline(orphan) === null, "no tags, no headline");
  assert(advisory.advisory && advisory.tier === "info", "result advisory is the third count");
  const counts = findingCounts([pendant, study, legacy, orphan, advisory]);
  assert(counts.error === 1 && counts.warn === 3 && counts.advisory === 1, "counts split by tier");
  assert(pendant.key === normalizeFindings([{ ...pendant, message: "moved 2 in" }], model)[0].key,
    "a disposition key survives a reworded message");

  const twice = normalizeFindings([pendant, { ...pendant, message: "second leg" }], model);
  assert(twice[0].key !== twice[1].key, "a repeated check on the same elements keeps its own disposition");

  // A waiver is about the evidence it saw: a changed message reopens the issue.
  const waived = withDisposition({}, pendant, "waived");
  assert(dispositionOf(waived, pendant) === "waived", "a disposition holds while the finding is unchanged");
  assert(dispositionOf(waived, { ...pendant, message: "now 3 in off" }) === "open",
    "changed evidence makes a waiver read as unset");

  assert(storeyLabel("main") === "Main floor" && storeyLabel("court-upper") === "Court upper",
    "storey tags read as floors");
  console.log("Finding normalizer tests passed.");
}
