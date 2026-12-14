// The review loop's wire contract (docs/review-baseline-format.md, server/review_api.py).
// Snake_case and stable; mirrors the engine, so it imports nothing.

export interface ReviewIdentity {
  format: number;
  baseline_id: string;
  created_at: string;
  label: string | null;
  note: string | null;
  house: string;
  source_hash: string;
  engine_fingerprint: string;
  output_hash: string;
  /** False: marked before the check tier finished, so finding deltas are withheld. */
  findings_complete: boolean;
  element_count: number;
  open_finding_count: number;
}

/** Plan metres. `ring` is a closed outline, `line` a run's polyline. */
export interface ReviewFootprint {
  bbox: [number, number, number, number];
  ring: [number, number][] | null;
  line: [number, number][] | null;
}

export type ReviewChangeKind =
  | "added" | "deleted" | "replaced" | "moved" | "rotated" | "rehosted" | "resized" | "attr-changed";

export interface ReviewChange {
  kind: ReviewChangeKind;
  tag: string;
  was_tag: string | null;
  ifc_class: string;
  /** The current uid; the baseline's for `deleted`. */
  uid: string;
  storey: string | null;
  room: string | null;
  /** Measured, never a cause. */
  delta: string;
  confidence: number;
  old: ReviewFootprint | null;
  new: ReviewFootprint | null;
}

export interface ReviewFinding {
  check_id: string;
  element_tags: string[];
  severity: "error" | "warn";
  result: string;
  message: string;
  was_result?: string;
}

export interface ReviewChanges {
  baseline: ReviewIdentity;
  current: {
    source_hash: string;
    engine_fingerprint: string;
    output_hash: string;
    revision?: string;
    engine_stale?: boolean;
  };
  source_changed: boolean;
  engine_changed: boolean;
  output_changed: boolean;
  checks_pending: boolean;
  counts: Partial<Record<ReviewChangeKind, number>>;
  by_storey: Record<string, number>;
  changes: ReviewChange[];
  findings: {
    status: "ok" | "checks_pending" | "baseline_incomplete" | "not_run"; // not_run: CLI --no-checks
    new: ReviewFinding[];
    resolved: ReviewFinding[];
    changed: ReviewFinding[];
    unchanged_count: number | null;
  };
}

/** GET /review/changes: the comparison, or no baseline at all (never "no changes"). */
export type ReviewChangesPayload = ReviewChanges | { baseline: null };
