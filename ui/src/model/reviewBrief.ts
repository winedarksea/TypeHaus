// The review brief: Markdown a reviewer pastes back into the coding session — both snapshot
// identities, every row with its measured delta and the reviewer's decision, and what the checks
// still report. Pure. Sibling of model/handoff.ts, which covers browser edits instead.
import type { ReviewChange, ReviewChanges, ReviewFinding } from "../engine/reviewTypes";
import { statusOf, evidenceHash, type ReviewDecisions } from "./reviewDecisions";
import { classWord, KIND_LABEL, movedLayers, orderedChanges, type ReviewStoreyGroup } from "./reviewRows";
import { storeyLabel } from "./tagIndex";

const STATUS_WORD = { unreviewed: "not reviewed", reviewed: "reviewed", "sent-back": "SENT BACK" } as const;

function findingLine(finding: ReviewFinding): string {
  const tags = finding.element_tags.length ? ` (${finding.element_tags.map((t) => `\`${t}\``).join(", ")})` : "";
  return `- ${finding.result.toUpperCase()} \`${finding.check_id}\`${tags}: ${finding.message}`;
}

function rowLine(change: ReviewChange, decisions: ReviewDecisions): string[] {
  const where = [change.storey && storeyLabel(change.storey), change.room].filter(Boolean).join(" · ") || "—";
  const was = change.was_tag ? ` (was \`${change.was_tag}\`)` : "";
  const decision = decisions[evidenceHash(change)];
  const lines = [`- \`${change.tag}\`${was} ${classWord(change.ifc_class)} — ${KIND_LABEL[change.kind]}: `
    + `${change.delta || "no measured delta"} · ${where} · ${STATUS_WORD[statusOf(decisions, change)]}`];
  if (decision?.note) lines.push(`  - Reviewer note: ${decision.note}`);
  return lines;
}

export function buildReviewBrief(
  changes: ReviewChanges, groups: readonly ReviewStoreyGroup[], decisions: ReviewDecisions,
  selection: { tag: string; link: string } | null,
): string {
  const base = changes.baseline;
  const now = changes.current;
  const rows = orderedChanges(groups);
  const sentBack = rows.filter((c) => statusOf(decisions, c) === "sent-back");
  const lines = [
    `# Type:Haus review — ${base.house}`,
    "",
    "| | Baseline | Current |",
    "|---|---|---|",
    `| Snapshot | \`${base.baseline_id}\` ${base.label ? `“${base.label}”` : ""} ${base.created_at} | revision \`${now.revision ?? "—"}\` |`,
    `| Plan source | \`${base.source_hash}\` | \`${now.source_hash}\` |`,
    `| Engine | \`${base.engine_fingerprint}\` | \`${now.engine_fingerprint}\`${now.engine_stale ? " (server running stale engine code)" : ""} |`,
    `| Resolved output | \`${base.output_hash}\` | \`${now.output_hash}\` |`,
    "",
    `Changed since the baseline: ${movedLayers(changes).join(", ") || "nothing"}.`,
  ];
  if (selection) lines.push(`Selected: \`${selection.tag}\` — ${selection.link}`);

  lines.push("", `## Measured differences (${rows.length})`, "");
  if (!rows.length) {
    lines.push(changes.engine_changed || changes.output_changed
      ? "No reviewable element moved, but the resolved model differs (floors, roofs, stairs, framing and finishes are not compared)."
      : "None.");
  }
  rows.forEach((c) => lines.push(...rowLine(c, decisions)));
  if (sentBack.length) lines.push("", `${sentBack.length} sent back — see the reviewer notes above.`);

  lines.push("", "## Findings");
  if (changes.findings.status !== "ok") {
    lines.push("", changes.findings.status === "checks_pending"
      ? "Checks pending: finding deltas are withheld until the check tier finishes."
      : `Finding deltas unavailable (${changes.findings.status}).`);
  } else {
    lines.push("", `### New, unresolved (${changes.findings.new.length})`, "",
      ...(changes.findings.new.length ? changes.findings.new.map(findingLine) : ["None."]));
    if (changes.findings.changed.length) {
      lines.push("", `### Result changed (${changes.findings.changed.length})`, "",
        ...changes.findings.changed.map((f) => `${findingLine(f)} (was ${f.was_result ?? "?"})`));
    }
    lines.push("", `Resolved since the baseline: ${changes.findings.resolved.length}.`);
  }
  return lines.join("\n") + "\n";
}
