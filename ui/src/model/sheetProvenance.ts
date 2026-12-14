// Whether the printed set came from the plan source on screen. DOM-free, so testable.
//
// The two hashes are both sha256 prefixes of the plan source: a match means the same source,
// nothing more (engine version and derived data can still differ), and a mismatch does not
// prove that THIS sheet changed. Neither says which is newer: the manifest has a print date
// but the model carries no source time, so a mismatch reads "different", never "newer".
import type { SheetManifest } from "../engine/EngineClient";

export type ProvenanceKind = "match" | "different" | "unavailable";

export interface SheetProvenance {
  kind: ProvenanceKind;
  /** One line for beside the sheet heading. */
  summary: string;
}

// A shorter prefix would make an accidental match plausible.
const MIN_COMPARABLE_HASH = 12;

function sameSource(printed: string, live: string): boolean {
  const a = printed.trim().toLowerCase();
  const b = live.trim().toLowerCase();
  if (Math.min(a.length, b.length) < MIN_COMPARABLE_HASH) return false;
  return a.length <= b.length ? b.startsWith(a) : a.startsWith(b);
}

/** "2026-12-05" → "Dec 5" (year added when not this year); anything else verbatim. */
export function printedDate(printedAt: string, today: Date = new Date()): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(printedAt.trim());
  if (!match) return printedAt.trim();
  const date = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
  return date.toLocaleDateString("en-US", {
    month: "short", day: "numeric",
    ...(date.getFullYear() === today.getFullYear() ? {} : { year: "numeric" }),
  });
}

export function sheetProvenance(
  manifest: Pick<SheetManifest, "content_hash" | "printed_at">,
  liveHash: string | null | undefined,
  today?: Date,
): SheetProvenance {
  const printed = manifest.content_hash?.trim() ?? "";
  const live = liveHash?.trim() ?? "";
  if (!printed || !live) return { kind: "unavailable", summary: "Comparison unavailable" };
  if (sameSource(printed, live)) return { kind: "match", summary: "Matches current model source" };
  const when = manifest.printed_at?.trim() ? `Printed ${printedDate(manifest.printed_at, today)} · ` : "";
  return { kind: "different", summary: `${when}Different model source` };
}
