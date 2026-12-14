import type { Model } from "../../model/types";
import { findingsFor } from "../../state/locate";

// What the checks say about the selected element, read off the same normalized targets the
// issues drawer jumps by — so a finding that names this element shows here, and only here.
export function SelectionFindings({ model, uid }: { model: Model; uid: string }) {
  const findings = findingsFor(model, uid);
  if (!findings.length) return null;
  return (
    <ul className="selection-findings" aria-label="Findings on this element">
      {findings.map((finding, index) => (
        <li key={`${finding.key}-${index}`} title={finding.check_id}>
          <span className={`sev-dot sev-${finding.tier}`} aria-hidden />
          <span>{finding.message}</span>
        </li>
      ))}
    </ul>
  );
}
