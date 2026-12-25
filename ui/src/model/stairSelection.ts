// Which stair the designer is about. An applied stair the resolver could not build leaves
// `model.stairs`, so it is remembered by tag and never traded for another one.
import { visibleFindings } from "../state/locate";
import type { Finding, Model, Stair } from "./types";

export type StairPick =
  | { stair: Stair; unbuilt?: undefined }
  | { stair?: undefined; unbuilt: string; findings: Finding[] };

/** `wanted` null is a fresh designer, which opens on the first stair. */
export function pickStair(model: Model, wanted: string | null): StairPick | null {
  const stairs = model.stairs ?? [];
  const stair = wanted === null ? stairs[0] : stairs.find((item) => item.tag === wanted);
  if (stair) return { stair };
  if (wanted === null) return null;
  return { unbuilt: wanted, findings: visibleFindings(
    model.findings.filter((finding) => finding.element_tags.includes(wanted))) };
}

// The inspector selects by uid, which a missing stair no longer resolves: keep its tag.
const applied = new Map<string, string>();
export const rememberAppliedStair = (stair: Stair) => { applied.set(stair.uid, stair.tag); };
export const appliedStairTag = (uid: string) => applied.get(uid) ?? null;
