import type { TradePacket } from "../../engine/EngineClient";
import { Icon } from "../../icons/Icon";

const PAPER: Record<string, string> = { "arch-d": "24x36", ledger: "11x17" };

/** The trade packets `haus print --packet` left, one link each, and how to print more: like
 *  the set, a packet is behind the permit gate and never composed here. `null` hides it. */
export function TradePacketsMenu({ packets, liveHash }: {
  packets: TradePacket[] | null;
  liveHash: string | undefined;
}) {
  if (packets === null) return null;
  return (
    <details className="doc-download">
      <summary className="btn"><Icon name="open-in-new" size={16} /> Trade packets</summary>
      <div className="doc-download-panel">
        {packets.map((p) => (
          <div key={p.pdf} className="doc-download-row">
            <span className="doc-download-stem" title={p.title}>{p.title}</span>
            {liveHash && p.content_hash !== liveHash
              && <span className="doc-meta" title={`Printed ${p.printed_at}`}>older model</span>}
            <a className="doc-chip" href={p.href} target="_blank" rel="noreferrer"
              title={`Open ${p.pdf}: ${p.sheets.length} pages, ${p.issue}`}>
              {PAPER[p.paper] ?? p.paper}
            </a>
          </div>
        ))}
        <p className="doc-meta">
          {packets.length === 0 ? "No packet is printed yet. " : ""}
          Run <code>haus print &lt;house&gt; --packet all</code> for every crew, or name one crew.
        </p>
      </div>
    </details>
  );
}
