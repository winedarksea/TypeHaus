import { useStore } from "../state/store";
import { variantLabel } from "../state/variants";
import { formatChange, unpricedWarning } from "../model/variantPrice";
import type { VersusBase } from "../model/types";

/** What the estimate on screen is for, and how far it is from the house as drawn. */
export function VariantEstimateNote({ versus }: { versus: VersusBase | null | undefined }) {
  const model = useStore((s) => s.model);
  const picks = useStore((s) => s.variantPicks);
  if (!picks.length) return null;
  return (
    <div className="variant-note">
      <p>
        Showing: {picks.map((p) => variantLabel(model, p)).join(", ")}.
        {versus && <> <strong>{formatChange(versus.bid_total)}</strong> vs the base house</>}
      </p>
      {versus && versus.unpriced.length > 0 && (
        <p className="estimate-warn" title={versus.unpriced.join("\n")}>
          {unpricedWarning(versus.unpriced.length)}.
        </p>
      )}
    </div>
  );
}

/** For pages that only ever read the base house: drawings, notes, the site board. */
export function AsDrawnNote({ className = "muted" }: { className?: string }) {
  const showing = useStore((s) => s.variantPicks.length > 0);
  return showing ? <p className={className}>Shows the base house.</p> : null;
}
