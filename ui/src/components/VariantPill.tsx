import { useStore } from "../state/store";
import { variantLabel } from "../state/variants";
import { picksSummary } from "../model/variantPrice";

/** On the canvas while a variant shows or is being built, so neither view passes for the base house. */
export function VariantPill() {
  const model = useStore((s) => s.model);
  const picks = useStore((s) => s.variantPicks);
  const pending = useStore((s) => s.variantPending);
  const failed = useStore((s) => s.variantError);
  const panelOpen = useStore((s) => s.activePanel === "options");
  const show = useStore((s) => s.showVariants);
  const dismiss = useStore((s) => s.dismissVariantError);
  const summary = (names: string[]) => picksSummary(names.map((n) => variantLabel(model, n)));
  const added = pending?.filter((p) => !picks.includes(p)) ?? [];

  return (
    <>
      {pending ? (
        <div className="variant-pill" role="status">
          <span>Building {summary(added.length ? added : pending) || "the base house"}…</span>
        </div>
      ) : picks.length > 0 && (
        <div className="variant-pill">
          <span className="variant-pill-text"><span className="variant-pill-lead">Showing: </span>{summary(picks)}</span>
          <button className="btn" onClick={() => void show([])}>Back to base house</button>
        </div>
      )}
      {failed && !panelOpen && (
        <div className="variant-pill is-error" role="alert">
          <span className="variant-pill-text" title={failed.message}>{failed.message}</span>
          <button className="btn" onClick={dismiss} aria-label="Dismiss">×</button>
        </div>
      )}
    </>
  );
}
