import type { TradePacket } from "../../engine/EngineClient";
import { Icon } from "../../icons/Icon";

const PAPER: Record<string, string> = { "arch-d": "24x36", ledger: "11x17" };

/** A crew's packets on one row: site pages first, they are what goes to the site. */
export function packetRows(packets: TradePacket[]): TradePacket[][] {
  const rows = new Map<string, TradePacket[]>();
  for (const p of packets) rows.set(p.crew, [...(rows.get(p.crew) ?? []), p]);
  const rank = (p: TradePacket) => (p.edition === "field" ? 0 : p.paper === "arch-d" ? 1 : 2);
  return [...rows.values()].map((row) => row.sort((a, b) => rank(a) - rank(b)));
}

export function packetLabel(p: TradePacket): string {
  return p.edition === "field" ? "Site pages" : PAPER[p.paper] ?? p.paper;
}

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
        {packetRows(packets).map((row) => (
          <div key={row[0].crew} className="doc-download-row">
            <span className="doc-download-stem" title={row[0].title}>{row[0].title}</span>
            {row.map((p) => (
              <a key={p.pdf} className="doc-chip" href={p.href} target="_blank" rel="noreferrer"
                title={`Open ${p.pdf}: ${p.sheets.length} pages, ${p.issue}, printed ${p.printed_at}`}>
                {packetLabel(p)}{liveHash && p.content_hash !== liveHash ? " (older model)" : ""}
              </a>
            ))}
          </div>
        ))}
        <p className="doc-meta">
          {packets.length === 0 ? "No packet is printed yet. " : ""}
          Run <code>haus print &lt;house&gt; --packet all --field</code> for every crew&apos;s site
          pages, or name one crew. Leave out <code>--field</code> for the sheets reduced to 11x17.
        </p>
      </div>
    </details>
  );
}
