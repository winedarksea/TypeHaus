// Findings, normalized once where a payload enters the store (model load, the WS "checks"
// patch). The engine sends `check_id` + authored `element_tags` (typehaus/findings.py); every
// reader — issue rows, status counts, inspector, plan markers, the agent handoff — reads the
// derived fields here instead of re-guessing the wire shape. Older UI-side fixtures carried
// `code` / `element` / `elements` (uids or tags); those are accepted on the way in only.
import type { Finding, FindingTarget, Model, Severity, WireFinding } from "./types";
import { storeyLabel, tagRecords, type TagRecord } from "./tagIndex";

type RawFinding = Omit<Partial<WireFinding>, "severity"> & {
  code?: string;
  element?: string | null;
  elements?: string[];
  file?: string | null;
  line?: number | null;
  severity?: string;
};

function targetFor(tag: string, record: TagRecord | undefined): FindingTarget {
  return {
    tag, uid: record?.uid ?? null, kind: record?.kind ?? null,
    storey: record?.storey ?? null, label: record?.label ?? tag,
  };
}

function normalizeOne(
  raw: RawFinding, records: Map<string, TagRecord>, tagOfUid: Map<string, string>,
): Finding {
  const checkId = raw.check_id ?? raw.code ?? "";
  const legacy = [raw.element, ...(raw.elements ?? [])]
    .filter((value): value is string => typeof value === "string" && value.length > 0)
    .map((value) => tagOfUid.get(value) ?? value);
  const tags = [...new Set([...(raw.element_tags ?? []), ...legacy])];
  const severity = raw.severity === "error" ? "error" : "warn";
  const advisory = raw.result === "advisory";
  const tier: Severity = severity === "error" ? "error"
    : advisory || raw.severity === "info" ? "info" : "warn";
  const sourceLoc = raw.source_loc ?? (raw.file ? { file: raw.file, line: raw.line ?? 0 } : null);
  return {
    ...raw,
    severity,
    check_id: checkId,
    message: raw.message ?? "",
    element_tags: tags,
    source_loc: sourceLoc,
    targets: tags.map((tag) => targetFor(tag, records.get(tag))),
    advisory,
    tier,
    // A stable identity across revisions, so the key leaves out the message (it carries live
    // numbers) unless nothing else tells two findings apart. Whether a stored disposition
    // still applies is decided by its evidence hash (issueStates.ts), which does include it.
    key: `${checkId}::${tags.length ? tags.join(",") : raw.message ?? ""}`,
  };
}

export function normalizeFindings(raw: readonly unknown[] | null | undefined, model: Model): Finding[] {
  const records = tagRecords(model);
  const tagOfUid = new Map([...records].map(([tag, record]) => [record.uid, tag]));
  // One check can name the same elements more than once (one finding per layer, per leg).
  // Number repeats in wire order, which the engine keeps deterministic, so no two share a
  // disposition.
  const seen = new Map<string, number>();
  return (raw ?? []).map((entry) => {
    const finding = normalizeOne(entry as RawFinding, records, tagOfUid);
    const repeat = seen.get(finding.key) ?? 0;
    seen.set(finding.key, repeat + 1);
    return repeat ? { ...finding, key: `${finding.key}#${repeat + 1}` } : finding;
  });
}

export function withNormalizedFindings(model: Model): Model {
  return { ...model, findings: normalizeFindings(model.findings, model) };
}

/** Targets the locator can place: an indexed record of a selectable family. */
export function locatableTargets(finding: Finding): FindingTarget[] {
  return finding.targets.filter((target) => target.uid !== null && target.kind !== null);
}

/** "48" linear dining chandelier · Main floor", "Wall W-M-E1 + 1 more", or null (no targets). */
export function findingHeadline(finding: Finding): string | null {
  const [first, ...rest] = finding.targets;
  if (!first) return null;
  const where = first.storey ? ` · ${storeyLabel(first.storey)}` : "";
  const more = rest.length === 0 ? "" : rest.length === 1 ? ` + ${rest[0].label}` : ` + ${rest.length} more`;
  return `${first.label}${more}${where}`;
}

export interface FindingCounts { error: number; warn: number; advisory: number; total: number }

export function findingCounts(findings: readonly Finding[]): FindingCounts {
  const counts = { error: 0, warn: 0, advisory: 0, total: findings.length };
  for (const finding of findings) {
    if (finding.tier === "error") counts.error++;
    else if (finding.tier === "warn") counts.warn++;
    else counts.advisory++;
  }
  return counts;
}

/** Plain text for the clipboard / an agent chat: the human line first, ids after. */
export function formatFinding(finding: Finding): string {
  const label = finding.tier === "error" ? "ERROR" : finding.tier === "info" ? "ADVISORY" : "WARNING";
  const headline = findingHeadline(finding);
  const lines = [`[${label}] ${finding.check_id}: ${finding.message}`];
  if (headline) lines.push(`On: ${headline}`);
  if (finding.element_tags.length) {
    lines.push(`Element${finding.element_tags.length === 1 ? "" : "s"}: ${finding.element_tags.join(", ")}`);
  }
  if (finding.source_loc) lines.push(`Source: ${finding.source_loc.file}:${finding.source_loc.line}`);
  if (finding.fix_hint) lines.push(`Hint: ${finding.fix_hint}`);
  return lines.join("\n");
}
