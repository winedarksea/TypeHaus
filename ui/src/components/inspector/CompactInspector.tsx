import { useState, type ReactNode } from "react";
import { Sheet } from "../ui/Sheet";

// On a phone a selection starts as a one-line peek, so the thing just tapped (or jumped to)
// stays on screen; Details opens the full sheet, and closing the sheet returns to the peek.
// The peek's × clears the selection — the old sheet-close behaviour, now an explicit choice.
export function CompactInspector({ uid, title, onClear, children }: {
  uid: string; title: string; onClear: () => void; children: ReactNode;
}) {
  const [expandedFor, setExpandedFor] = useState<string | null>(null);
  if (expandedFor === uid) {
    return <Sheet title={title} onClose={() => setExpandedFor(null)}>{children}</Sheet>;
  }
  return (
    <div className="inspector-peek" role="region" aria-label="Selection">
      <span className="inspector-peek-title">{title}</span>
      <button className="btn" onClick={() => setExpandedFor(uid)}>Details</button>
      <button className="btn" onClick={onClear} aria-label="Clear selection">×</button>
    </div>
  );
}
