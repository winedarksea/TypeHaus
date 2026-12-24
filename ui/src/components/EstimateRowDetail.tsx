// The panel under an expanded estimate row: everything the payload knows about one line.
//
// Why it exists: the ranked table answers "what moves the number", and it earns that by
// showing eight columns out of the eighteen fields a row carries. The other ten — the
// material/labour split, the waste treatment, whether tax was already paid, the NAHB and CSI
// accounts — were in the payload, typed in EngineClient.ts, and rendered nowhere, which made
// `haus takeoff --csv` a strictly richer breakdown than this page. This closes that.
//
// Read-only, like the rest of the Estimate reader: the house's price files carry
// hand-written provenance, and a writeback path from a browser table is how
// that gets quietly flattened.

import type { EngineEstimateRow, EngineEstimateSection } from "../engine/EngineClient";
import { formatRange } from "../model/engineCosts";
import { categoryLabel, tradeLabel } from "../model/estimateGroups";
import { rowAuthoredIn, rowBasisShares, rowDetailFacts, type DetailFact } from "../model/estimateRowDetail";

/** The row's own material/labour/merged proportions, in the Basis block's colours. */
function BasisBar({ row }: { row: EngineEstimateRow }) {
  const shares = rowBasisShares(row);
  if (!shares.length) return null;
  return (
    <div className="estimate-detail-bar" role="presentation">
      {shares.map((slice) => (
        <span
          key={slice.key}
          className={`estimate-basis-slice is-${slice.key}`}
          style={{ width: `${slice.share * 100}%` }}
        />
      ))}
    </div>
  );
}

function Fact({ fact }: { fact: DetailFact }) {
  return (
    <div className={fact.flag ? "estimate-fact is-flagged" : "estimate-fact"}>
      <dt>{fact.label}</dt>
      <dd>
        <span className={fact.basisPart ? "reader-mono" : undefined}>{fact.text}</span>
        {fact.url && (
          <a className="estimate-fact-note" href={fact.url} target="_blank" rel="noreferrer">
            source page
          </a>
        )}
        {fact.note && <span className="muted estimate-fact-note">{fact.note}</span>}
      </dd>
    </div>
  );
}

function spreadNote(row: EngineEstimateRow): string {
  const spread = row.cost.high - row.cost.low;
  if (!spread) return "priced exactly";
  const mid = (row.cost.low + row.cost.high) / 2;
  return `${formatRange({ low: spread, high: spread })} unknown, ${Math.round((spread / mid) * 100)}% of the expected`;
}

/**
 * `section` is the row's block from the payload — the basis note and the waste treatment live
 * there, and the row cannot answer for either on its own.
 */
export function EstimateRowDetail({ row, section, sectionName, asOf }: {
  row: EngineEstimateRow;
  section?: EngineEstimateSection;
  sectionName: string;
  asOf?: string | null;
}) {
  const facts = rowDetailFacts(row, section, asOf);
  const authored = rowAuthoredIn(row, sectionName);
  return (
    <div className="estimate-detail">
      <BasisBar row={row} />
      <dl className="estimate-facts">
        <Fact fact={{
          key: "filed", label: "Filed under",
          text: `${tradeLabel(row.trade)} · ${categoryLabel(row.category)}`,
          note: row.level ? `level: ${row.level === "building" ? "whole building" : row.level}`
            : undefined,
        }} />
        <Fact fact={{
          key: "spread", label: "Range",
          text: formatRange(row.cost) ?? "—",
          note: spreadNote(row),
        }} />
        {facts.map((fact) => <Fact key={fact.key} fact={fact} />)}
        <div className="estimate-fact">
          <dt>Authored in</dt>
          <dd>
            <span className="reader-mono">{authored.text}</span>
            <span className="muted estimate-fact-note">{authored.note}</span>
          </dd>
        </div>
      </dl>
    </div>
  );
}
