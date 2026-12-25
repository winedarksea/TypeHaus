import { transitionCoverage } from "./transitions";
import type { Condition, Transition } from "./types";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

function transition(tag: string, pattern: string): Transition {
  return { tag, pattern, overlay: null, notes: null, continuity: [], joins: [] };
}
function condition(kind: string, key: string, bound: string | null): Condition {
  return { kind, key, elements: [], transition: bound };
}

export function runTransitionTests() {
  const transitions = [transition("TR-EAVE", "wall_roof:*"),
    transition("TR-RIM", "storey_stack:rim:*@exterior_wall*"), transition("TR-IDLE", "x:*")];
  const coverage = transitionCoverage(transitions, [
    condition("wall_roof", "wall_roof:ROOF|INT_2X4_PARTITION", "TR-EAVE"),
    condition("storey_stack", "storey_stack:rim:BASEMENT_10|EXT_2X6", "TR-RIM"),
    condition("roof_ridge", "roof_ridge:ROOF", null),
  ]);
  assert(coverage.matchesByTransition.get("TR-EAVE")?.length === 1, "Each transition reports its own");
  assert(coverage.matchesByTransition.get("TR-RIM")?.length === 1,
    "A binding by role is the engine's to decide, and is read as served");
  assert(coverage.matchesByTransition.get("TR-IDLE")?.length === 0, "One that binds nothing says so");
  assert(coverage.uncovered.length === 1 && coverage.uncovered[0].kind === "roof_ridge",
    "Conditions no transition documents are surfaced, not silently dropped");
}
