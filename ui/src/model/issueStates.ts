// Local issue dispositions (waived, acknowledged…), kept per house and tied to the evidence
// they were made against. One origin serves many houses over time, so the house identity is
// the one site snapshots use (state/siteCache.ts). A disposition whose finding has since
// changed — message, result or elements — no longer applies and reads as unset.
//
// The old global `typehaus.issue-states` key is not migrated: it names no house, and its keys
// were built from fields the engine never sent, so nothing in it maps onto a finding safely.
import type { Finding } from "./types";
import type { KeyStore } from "../state/siteCache";

export type IssueState = "open" | "acknowledged" | "resolved" | "waived" | "n-a" | "stale";
export const ISSUE_STATES: IssueState[] = ["open", "acknowledged", "resolved", "waived", "n-a", "stale"];

const PREFIX = "typehaus.issue-states.v2";

interface StoredDisposition { state: IssueState; evidence: string }
export type Dispositions = Record<string, StoredDisposition>;

/** A cheap, stable fingerprint of what the finding says (FNV-1a over its evidence). */
export function evidenceOf(finding: Pick<Finding, "message" | "result" | "element_tags">): string {
  const text = `${finding.message}\u0000${finding.result ?? ""}\u0000${finding.element_tags.join(",")}`;
  let hash = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) hash = Math.imul(hash ^ text.charCodeAt(i), 0x01000193);
  return (hash >>> 0).toString(36);
}

export function readDispositions(store: KeyStore | null, houseId: string | null): Dispositions {
  if (!store || !houseId) return {};
  try {
    const parsed: unknown = JSON.parse(store.getItem(`${PREFIX}:${houseId}`) ?? "{}");
    // A corrupt entry ("null", an array) must not throw in the drawer's render.
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed as Dispositions : {};
  } catch {
    return {};
  }
}

export function writeDispositions(store: KeyStore | null, houseId: string | null, value: Dispositions): void {
  if (!store || !houseId) return;
  try {
    store.setItem(`${PREFIX}:${houseId}`, JSON.stringify(value));
  } catch {
    /* private browsing or quota: the disposition lasts this session only */
  }
}

export function dispositionOf(dispositions: Dispositions, finding: Finding): IssueState {
  const stored = dispositions[finding.key];
  return stored && stored.evidence === evidenceOf(finding) && ISSUE_STATES.includes(stored.state)
    ? stored.state : "open";
}

export function withDisposition(dispositions: Dispositions, finding: Finding, state: IssueState): Dispositions {
  const next = { ...dispositions };
  if (state === "open") delete next[finding.key];
  else next[finding.key] = { state, evidence: evidenceOf(finding) };
  return next;
}
