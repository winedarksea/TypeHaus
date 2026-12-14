// One issue: what it is about and what is wrong, in words, with the ids one level down. The
// row only offers a jump it can complete — a target with no geometry reads as plain text.
import type { Finding } from "../model/types";
import { findingHeadline, locatableTargets } from "../model/findings";
import { useStore } from "../state/store";

import { ISSUE_STATES, type IssueState } from "../model/issueStates";

/** "mep.fixture_drain_reach" → "Fixture drain reach": the headline of a finding with no element. */
function checkTitle(checkId: string): string {
  const leaf = checkId.split(".").pop()?.replace(/_/g, " ") ?? "";
  return leaf ? leaf[0].toUpperCase() + leaf.slice(1) : "Finding";
}

export function IssueRow({ finding, state, onState, onCopy }: {
  finding: Finding;
  state: IssueState;
  onState: (next: IssueState) => void;
  onCopy: () => void;
}) {
  const locateUids = useStore((s) => s.locateUids);
  const targets = locatableTargets(finding);
  const headline = findingHeadline(finding) ?? checkTitle(finding.check_id);
  const frame = (uids: string[]) => locateUids(uids, headline);
  const where = finding.source_loc ? `${finding.source_loc.file}:${finding.source_loc.line}` : null;

  return (
    <div className={`issue-row state-${state}`}>
      <span className={`sev-dot sev-${finding.tier}`} aria-hidden />
      <div className="issue-main">
        {targets.length === 1 ? (
          <button className="issue-jump" onClick={() => frame([targets[0].uid!])} title={`Show ${targets[0].tag}`}>
            <b className="issue-headline">{headline}</b>
          </button>
        ) : (
          <b className="issue-headline">{headline}</b>
        )}
        <span className="issue-text">{finding.message}</span>
        {targets.length > 1 && (
          <span className="issue-targets">
            {targets.map((target) => (
              <button key={target.tag} className="reader-tag" onClick={() => frame([target.uid!])} title={target.tag}>
                {target.label}
              </button>
            ))}
            <button className="reader-tag" onClick={() => frame(targets.map((target) => target.uid!))}>
              {targets.length === 2 ? "Frame both" : "Frame all"}
            </button>
          </span>
        )}
        <details className="issue-details">
          <summary>Details</summary>
          <div className="kv">
            <span className="k">Check</span><span className="reader-mono">{finding.check_id}</span>
            {finding.element_tags.length > 0 && <>
              <span className="k">Elements</span>
              <span className="reader-mono">
                {finding.targets.map((target) => target.uid && target.kind ? target.tag : `${target.tag} (no geometry)`).join(", ")}
              </span>
            </>}
            {where && <><span className="k">Source</span><span className="reader-mono">{where}</span></>}
            {finding.code_ref && <><span className="k">Code</span><span>{finding.code_ref}</span></>}
            {finding.fix_hint && <><span className="k">Hint</span><span>{finding.fix_hint}</span></>}
            {finding.result && <><span className="k">Result</span><span>{finding.result}</span></>}
          </div>
          <div className="issue-detail-actions">
            <select className="issue-state" value={state} aria-label="Issue state"
              onChange={(e) => onState(e.target.value as IssueState)}>
              {ISSUE_STATES.map((option) => <option key={option} value={option}>{option}</option>)}
            </select>
            <button className="btn issue-copy" onClick={onCopy} aria-label={`Copy issue: ${finding.check_id}`}>
              Copy
            </button>
          </div>
        </details>
      </div>
    </div>
  );
}
