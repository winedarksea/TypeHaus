// A house that does not build: GET /model answers without `storeys`, carrying only the errors.
import type { Model, WireFinding } from "./types";

export interface BuildFailure {
  revision: string;
  errors: WireFinding[];
  // The engine itself may be the broken part, and then only a restart picks up its fix.
  engineStale: boolean;
}

/** The failure a payload reports, or null for a real model. */
export function buildFailureOf(payload: Model): BuildFailure | null {
  if (Array.isArray(payload.storeys)) return null;
  const findings = (payload.findings ?? []) as WireFinding[];
  const errors = findings.filter((finding) => finding.severity === "error");
  return {
    revision: payload.revision,
    errors: errors.length > 0 ? errors : findings,
    engineStale: payload.engine?.stale === true,
  };
}

export function sourceLabel(loc: WireFinding["source_loc"]): string | null {
  return loc ? `${loc.file}:${loc.line}` : null;
}
