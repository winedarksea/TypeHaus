// What the estimate's prices rest on: dollars by kind of source and by age. The engine
// counts them (pricing/price_provenance.py); this only prints.

import type { EngineEstimate } from "../engine/EngineClient";
import type { EnginePriceTally } from "../engine/priceSources";
import { Money } from "./EstimateSummary";
import { ReaderSection } from "./ReaderShell";

const KIND_LABELS: Record<string, string> = {
  retail: "Retail", list: "List price", guide: "Cost guide", quote: "Quote", paid: "Paid",
  guess: "Guess", unsourced: "Typed into prices.toml",
};

function Tallies({ title, tallies, label }: {
  title: string;
  tallies: Record<string, EnginePriceTally>;
  label: (name: string) => string;
}) {
  const entries = Object.entries(tallies);
  if (!entries.length) return null;
  const mid = (tally: EnginePriceTally) => (tally.low + tally.high) / 2;
  const total = entries.reduce((acc, [, tally]) => acc + mid(tally), 0);
  return (
    <>
      <p className="muted estimate-ladder-note">{title}</p>
      <ul className="estimate-ladder">
        {entries.map(([name, tally]) => (
          <li key={name} className="estimate-ladder-row">
            <span className="estimate-ladder-label">{label(name)}</span>
            <span className="reader-mono muted estimate-ladder-rate">
              {total ? `${Math.round((mid(tally) / total) * 100)}%` : ""}
            </span>
            <Money value={tally} className="estimate-ladder-value" />
          </li>
        ))}
      </ul>
    </>
  );
}

export function PriceSourcesBlock({ estimate }: { estimate: EngineEstimate }) {
  const provenance = estimate.provenance;
  if (!provenance) return null;
  const materialOnly = Object.values(provenance.material_only)
    .reduce((acc, tally) => acc + tally.rows, 0);
  const counts: [string, number][] = [
    ["Expired prices", provenance.expired.length],
    ["Rows with tied sources", provenance.ties.length],
    ["Undated rows", provenance.undated.length],
    ["Rows priced for material only", materialOnly],
  ];
  return (
    <ReaderSection
      title="Price sources"
      note="Where the construction total's prices came from and how old they are. Shares are
        of the expected cost."
      count={provenance.sheets}
    >
      <Tallies title="By kind of source" tallies={provenance.by_kind}
        label={(name) => KIND_LABELS[name] ?? name} />
      <Tallies title="By age" tallies={provenance.by_age} label={(name) => name} />
      <p className="muted estimate-ladder-note">
        {counts.map(([name, count]) => `${name}: ${count.toLocaleString()}`).join(" · ")}
      </p>
    </ReaderSection>
  );
}
