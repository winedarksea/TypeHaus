import { useEffect } from "react";
import { useStore } from "../state/store";
import { drawnRevision, hasOptions, variantLabel } from "../state/variants";
import { formatChange } from "../model/variantPrice";
import type { Variant, VariantArea, VariantPrices } from "../model/types";
import { Icon } from "../icons/Icon";

/** The house's variants, one radio group per area (variants.toml), and what each would cost. */
export function OptionsPanel() {
  const open = useStore((s) => s.activePanel === "options");
  const setActivePanel = useStore((s) => s.setActivePanel);
  const model = useStore((s) => s.model);
  const available = useStore(hasOptions);
  const picks = useStore((s) => s.variantPicks);
  const pending = useStore((s) => s.variantPending);
  const failed = useStore((s) => s.variantError);
  const prices = useStore((s) => s.variantPrices);
  const loadPrices = useStore((s) => s.loadVariantPrices);
  const revision = drawnRevision(model);

  useEffect(() => {
    if (open && available) void loadPrices();
  }, [open, available, revision, loadPrices]);

  if (!open) return null;

  const block = model?.variants;
  const rows = (block?.declared ?? []).filter((v) => v.area !== null);
  const areas = (block?.areas ?? []).filter((a) => rows.some((v) => v.area === a.name));
  // A failure lands on the options it was switching to; with none to hang it on, at the top.
  const failedRows = rows.filter((v) => failed?.picks.includes(v.name) && !picks.includes(v.name))
    .map((v) => v.name);

  return (
    <div className="options-panel" role="region" aria-label="Variants">
      <div className="drawer-header">
        <h3>Variants</h3>
        <button className="btn icon-btn" onClick={() => setActivePanel(null)} title="Close variants">
          <Icon name="close" />
        </button>
      </div>
      {block?.error && <p className="options-error" role="alert">{block.error}</p>}
      {block?.notes.map((note) => <p key={note} className="options-note">{note}</p>)}
      {failed && !failedRows.length && <SwitchError message={failed.message} />}
      {!areas.length && <p className="muted">This house has no variants.</p>}
      {areas.map((area) => (
        <AreaGroup key={area.name} area={area} variants={rows.filter((v) => v.area === area.name)}
          failedRows={failedRows} />
      ))}
      {areas.length > 0 && <PriceControls prices={prices} />}
      {pending && <span className="options-sr" role="status">Building…</span>}
    </div>
  );
}

function SwitchError({ message }: { message: string }) {
  const dismiss = useStore((s) => s.dismissVariantError);
  return (
    <div className="options-error" role="alert">
      <span>{message}</span>
      <button className="btn" onClick={dismiss}>Dismiss</button>
    </div>
  );
}

function AreaGroup({ area, variants, failedRows }: {
  area: VariantArea;
  variants: Variant[];
  failedRows: string[];
}) {
  const model = useStore((s) => s.model);
  const picks = useStore((s) => s.variantPicks);
  const pending = useStore((s) => s.variantPending);
  const failed = useStore((s) => s.variantError);
  const results = useStore((s) => s.variantPrices?.results);
  const pickVariant = useStore((s) => s.pickVariant);
  const inArea = (names: string[]) => variants.find((v) => names.includes(v.name))?.name ?? null;
  const chosen = inArea(pending ?? picks);
  const switching = pending !== null && chosen !== inArea(picks);

  const row = (name: string | null, label: string, description: string, price?: React.ReactNode) => (
    <div key={name ?? ""}>
      <label className="options-row">
        <input type="radio" name={`options-${area.name}`} checked={chosen === name}
          onChange={() => void pickVariant(area.name, name)} />
        <span className="options-text">
          <span className="options-label">{label}</span>
          {description && <span className="options-desc" title={description}>{description}</span>}
        </span>
        {price}
      </label>
      {switching && chosen === name && (
        <p className="options-building" role="status">
          Building {name ? variantLabel(model, name) : "the base house"}…
        </p>
      )}
      {name && failed && failedRows.includes(name) && <SwitchError message={failed.message} />}
    </div>
  );

  return (
    <fieldset className="options-area">
      <legend>{area.label}</legend>
      {row(null, "Base house", area.as_drawn)}
      {variants.map((v) => row(v.name, v.label, v.description,
        <Price entry={results?.variants[v.name]} stale={!!results?.stale} />))}
    </fieldset>
  );
}

type PriceEntry = NonNullable<VariantPrices["results"]>["variants"][string] | undefined;

function Price({ entry, stale }: { entry: PriceEntry; stale: boolean }) {
  if (!entry) return null;
  if ("error" in entry) {
    return <span className="options-price is-stale" title={entry.error}>Could not price</span>;
  }
  return (
    <span className={stale ? "options-price is-stale" : "options-price"}>
      <span className="reader-mono">{formatChange(entry.bid_total)}</span>
      {entry.unpriced.length > 0 && (
        <span className="options-unpriced" title={entry.unpriced.join("\n")}>
          {entry.unpriced.length} {entry.unpriced.length === 1 ? "item" : "items"} unpriced
        </span>
      )}
    </span>
  );
}

function PriceControls({ prices }: { prices: VariantPrices | null }) {
  const price = useStore((s) => s.priceVariants);
  const results = prices?.results;
  return (
    <div className="options-pricing">
      <button className="btn" disabled={prices?.running} onClick={() => void price()}>
        {prices?.running ? "Pricing…" : "Price variants"}
      </button>
      {prices?.error && <p className="options-error" title={prices.error}>Could not price the variants.</p>}
      {results && !results.priced && (
        <p className="muted">This house has no price book, so variants have no prices.</p>
      )}
      {results?.priced && (
        <p className="muted">
          Each priced alone against the base house.{results.stale && " Out of date."}
        </p>
      )}
    </div>
  );
}
