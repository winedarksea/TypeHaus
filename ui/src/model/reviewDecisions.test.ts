// A review decision is kept only while the row's evidence is unchanged (§5 "retain decisions
// only for unchanged evidence").
import type { ReviewChange } from "../engine/reviewTypes";
import { evidenceHash, retainDecisions, type ReviewDecisions } from "./reviewDecisions";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const moved: ReviewChange = {
  kind: "moved", tag: "W-102", was_tag: null, ifc_class: "IfcWall", uid: "W102AAAAAA", storey: "main",
  room: "RM-Main", delta: "moved 1'-0\" east", confidence: 1,
  old: { bbox: [0, 0, 4, 0.2], ring: null, line: null },
  new: { bbox: [0.3048, 0, 4.3048, 0.2], ring: null, line: null },
};

export function runReviewDecisionTests(): void {
  const decisions: ReviewDecisions = { [evidenceHash(moved)]: { status: "sent-back", note: "keep the corridor" } };

  // Same evidence on a later refresh (a fresh object, sub-millimetre float noise): kept.
  const same = { ...moved, new: { ...moved.new!, bbox: [0.30480001, 0, 4.3048, 0.2] as [number, number, number, number] } };
  assert(retainDecisions(decisions, [same])[evidenceHash(same)]?.note === "keep the corridor",
    "a decision survives an unchanged row");

  // A coordinate a hair either side of zero is the same millimetre.
  const nearZero = (v: number) => ({ ...moved, old: { ...moved.old!, bbox: [v, 0, 4, 0.2] as [number, number, number, number] } });
  assert(evidenceHash(nearZero(-1e-9)) === evidenceHash(nearZero(1e-9)), "-0 and +0 hash alike");

  // The agent moved it again: the delta differs, so the old decision is dropped.
  const movedAgain = { ...moved, delta: "moved 2'-0\" east" };
  assert(Object.keys(retainDecisions(decisions, [movedAgain])).length === 0,
    "a decision is dropped when the delta changes");
}
