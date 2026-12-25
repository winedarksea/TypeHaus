import { appliedStairTag, pickStair, rememberAppliedStair } from "./stairSelection";
import type { Model, Stair } from "./types";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

export function runStairSelectionTests() {
  const stair = (tag: string) => ({ uid: `uid-${tag}`, tag }) as Stair;
  const finding = (tag: string, result: string) => ({ element_tags: [tag], result });
  const model = { stairs: [stair("ST-1")], findings: [finding("ST-2", "fail"),
    finding("ST-2", "pass"), finding("ST-1", "fail")] } as unknown as Model;

  assert(pickStair(model, null)?.stair?.tag === "ST-1", "A fresh designer opens on the first");
  const gone = pickStair(model, "ST-2");
  assert(gone && !gone.stair && gone.unbuilt === "ST-2",
    "A stair that did not build is never swapped for another");
  assert(gone.findings.length === 1 && gone.findings[0].element_tags[0] === "ST-2",
    "Its own open findings, by tag");
  assert(pickStair({ ...model, stairs: [] }, "ST-2")?.unbuilt === "ST-2", "Even with no stair left");
  assert(pickStair({ ...model, stairs: [] }, null) === null, "No stairs, nothing to design");
  rememberAppliedStair(stair("ST-2"));
  assert(appliedStairTag("uid-ST-2") === "ST-2" && appliedStairTag("uid-x") === null,
    "The inspector finds the tag of the stair it applied");
  console.log("Stair selection tests passed.");
}
