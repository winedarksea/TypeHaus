// Which conditions each Transition binds. The engine decides (model/patterns.py::first_match)
// and serves the binding on the condition: a pattern may name an assembly's tag or its role.

import type { Condition, Transition } from "./types";

/** Conditions each transition binds, and the conditions no transition covers. */
export function transitionCoverage(transitions: Transition[], conditions: Condition[]): {
  matchesByTransition: Map<string, Condition[]>;
  uncovered: Condition[];
} {
  const matchesByTransition = new Map<string, Condition[]>(
    transitions.map((transition) => [transition.tag, []]));
  const uncovered: Condition[] = [];
  for (const condition of conditions) {
    if (condition.transition) matchesByTransition.get(condition.transition)?.push(condition);
    else uncovered.push(condition);
  }
  return { matchesByTransition, uncovered };
}
