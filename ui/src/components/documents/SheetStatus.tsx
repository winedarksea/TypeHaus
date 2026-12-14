import type { ReactNode } from "react";
import type { SheetEntry, SheetManifest } from "../../engine/EngineClient";
import type { SheetResolution } from "../../model/sheets";
import { sheetProvenance } from "../../model/sheetProvenance";

/** The issue stamp and whether the set came from the plan source on screen. */
export function SheetProvenanceLine({ manifest, liveHash }: {
  manifest: SheetManifest;
  liveHash: string | undefined;
}) {
  const status = sheetProvenance(manifest, liveHash);
  return (
    <div className="doc-provenance">
      {/* The stamp is the set's own, decided by the same gate that decided whether to print
          at all — never re-derived here, or the screen could claim a status the printed
          sheet does not carry. */}
      <span className="doc-stamp">{manifest.issue}</span>
      <span className={`doc-provenance-status is-${status.kind}`}>{status.summary}</span>
      <details className="doc-provenance-details">
        <summary>Details</summary>
        <dl>
          <dt>Printed</dt><dd>{manifest.printed_at || "—"} · {manifest.paper}</dd>
          <dt>Set's model</dt><dd className="doc-meta-hash">{manifest.content_hash || "—"}</dd>
          <dt>Current model</dt><dd className="doc-meta-hash">{liveHash || "—"}</dd>
          <dt>Engine</dt><dd>{manifest.engine_version || "—"}</dd>
        </dl>
        <p className="doc-meta">
          Both are hashes of the plan source. A match means the same source; a difference
          does not show which sheets changed, or which is newer.
        </p>
      </details>
    </div>
  );
}

/** What the reader says instead of a page when the request names no single sheet. */
export function SheetResolutionNotice({ resolution, onPick, picker }: {
  resolution: Extract<SheetResolution, { kind: "ambiguous" | "missing" }>;
  onPick: (number: string) => void;
  /** Shown under "not in this set" so the reader can go on from there. */
  picker?: ReactNode;
}) {
  if (resolution.kind === "missing") {
    return (
      <div className="doc-resolve" role="status">
        <p>Sheet <strong>{resolution.requested}</strong> is not in this set.</p>
        {picker ?? <p className="muted">Choose a sheet from the index.</p>}
      </div>
    );
  }
  return (
    <div className="doc-resolve" role="status">
      <p><strong>{resolution.requested}</strong> is printed as {resolution.candidates.length} sheets.
        Which one?</p>
      <div className="doc-resolve-list">
        {resolution.candidates.map((sheet: SheetEntry) => (
          <button key={sheet.number} className="doc-list-item" onClick={() => onPick(sheet.number)}>
            <span className="doc-list-item-number">{sheet.number}</span>
            {sheet.title}
          </button>
        ))}
      </div>
    </div>
  );
}
