// A reviewer's per-row decisions, keyed by the row's EVIDENCE rather than its tag: if the
// model changes mid-review, a decision survives only while what it was made about is
// unchanged (plans/frontend-design-review.md §5). Review status is the reviewer's, never the
// model's verification. Pure apart from the guarded localStorage pair at the bottom.
import type { ReviewChange, ReviewFootprint } from "../engine/reviewTypes";

export type ReviewStatus = "unreviewed" | "reviewed" | "sent-back";

export interface ReviewDecision {
  status: Exclude<ReviewStatus, "unreviewed">;
  note?: string;
}

/** Evidence hash → decision. */
export type ReviewDecisions = Record<string, ReviewDecision>;

// Whole millimetres: float noise below that is not a different measurement. `|| 0` folds -0,
// which toFixed would print as "-0.000" for a coordinate a hair under zero.
const bboxKey = (footprint: ReviewFootprint | null): string =>
  footprint ? footprint.bbox.map((v) => Math.round(v * 1000) || 0).join(",") : "-";

// cyrb53: a compact, stable 53-bit string hash; collisions only cost a lost decision.
function hash53(text: string): string {
  let h1 = 0xdeadbeef;
  let h2 = 0x41c6ce57;
  for (let i = 0; i < text.length; i++) {
    const ch = text.charCodeAt(i);
    h1 = Math.imul(h1 ^ ch, 2654435761);
    h2 = Math.imul(h2 ^ ch, 1597334677);
  }
  h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
  h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
  return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(36);
}

export function evidenceHash(change: ReviewChange): string {
  return hash53([change.kind, change.tag, change.delta, bboxKey(change.old), bboxKey(change.new)].join("|"));
}

export function statusOf(decisions: ReviewDecisions, change: ReviewChange): ReviewStatus {
  return decisions[evidenceHash(change)]?.status ?? "unreviewed";
}

export function countUnreviewed(changes: readonly ReviewChange[], decisions: ReviewDecisions): number {
  return changes.filter((c) => statusOf(decisions, c) === "unreviewed").length;
}

/** Only the decisions whose evidence is still in `changes`; the rest are dropped for good. */
export function retainDecisions(decisions: ReviewDecisions, changes: readonly ReviewChange[]): ReviewDecisions {
  const live = new Set(changes.map(evidenceHash));
  return Object.fromEntries(Object.entries(decisions).filter(([key]) => live.has(key)));
}

/** Scoped to house + baseline: another house on the same port inherits nothing. */
export function decisionsStorageKey(house: string, baselineId: string): string {
  return `typehaus.review.${house}.${baselineId}`;
}

const STORED_STATUSES: ReadonlySet<unknown> = new Set(["reviewed", "sent-back"]);

/** Hand-edited or older-format storage reads as no decisions rather than as a crash. */
export function loadDecisions(key: string): ReviewDecisions {
  let parsed: unknown;
  try {
    parsed = JSON.parse(globalThis.localStorage?.getItem(key) ?? "{}");
  } catch {
    return {};
  }
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return {};
  return Object.fromEntries(Object.entries(parsed).filter(([, value]) => {
    const entry = value as Partial<ReviewDecision> | null;
    return !!entry && typeof entry === "object" && STORED_STATUSES.has(entry.status)
      && (entry.note === undefined || typeof entry.note === "string");
  })) as ReviewDecisions;
}

/** A new baseline supersedes the house's older ones: their decisions can never apply again.
 *  `null` keeps none (the baseline was deleted). */
export function pruneOtherBaselines(house: string, baselineId: string | null): void {
  try {
    const storage = globalThis.localStorage;
    if (!storage) return;
    const prefix = decisionsStorageKey(house, "");
    // The id is the last dotted part: "Catlin." must not prune house "Catlin.Old".
    const keep = baselineId === null ? null : decisionsStorageKey(house, baselineId);
    const stale = Array.from({ length: storage.length }, (_, i) => storage.key(i))
      .filter((key): key is string => !!key && key.startsWith(prefix)
        && !key.slice(prefix.length).includes(".") && key !== keep);
    stale.forEach((key) => storage.removeItem(key));
  } catch {
    /* private browsing */
  }
}

export function saveDecisions(key: string, decisions: ReviewDecisions): void {
  try {
    globalThis.localStorage?.setItem(key, JSON.stringify(decisions));
  } catch {
    /* private browsing */
  }
}
