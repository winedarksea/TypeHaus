// Arrangement for the printed sheet index — which series a sheet belongs to, in what order,
// and what "next sheet" means. DOM-free so it is testable without a browser, the same split
// model/engineBom.ts makes for the BOM.
//
// The engine numbers sheets to the National CAD Standard's discipline series (emit/draw/
// sheets.py): G general, S structural, A architectural, P plumbing, M mechanical, E
// electrical. That order is a convention a contractor already knows — it is the order the
// sheets are bound in — so the list follows it rather than sorting alphabetically, which
// would put the architectural plans in front of the cover.

import type { SheetEntry } from "../engine/EngineClient";

/** NCS discipline order. `C` (civil) is here for a house that grows a site set. */
export const SERIES_ORDER = ["G", "C", "S", "A", "P", "M", "E"] as const;
export type Series = (typeof SERIES_ORDER)[number] | "?";

export const SERIES_LABEL: Record<Series, string> = {
  G: "General",
  C: "Civil",
  S: "Structural",
  A: "Architectural",
  P: "Plumbing",
  M: "Mechanical",
  E: "Electrical",
  "?": "Other",
};

/** `"A-101"` → `"A"`. A number the engine numbered some other way falls to `"?"`. */
export function seriesOf(number: string): Series {
  const letter = number.trim().charAt(0).toUpperCase();
  return (SERIES_ORDER as readonly string[]).includes(letter) ? (letter as Series) : "?";
}

export interface SheetGroup {
  readonly series: Series;
  readonly label: string;
  readonly sheets: readonly SheetEntry[];
}

/**
 * Sheets grouped by series, in NCS order, each group in page order.
 *
 * Page order rather than number order within a group: the page is where the sheet actually
 * is in the set, and the two agree except when the engine composes a series out of numeric
 * sequence. When they disagree the set itself is the authority.
 */
export function groupSheets(sheets: readonly SheetEntry[]): SheetGroup[] {
  const buckets = new Map<Series, SheetEntry[]>();
  for (const sheet of sheets) {
    const series = seriesOf(sheet.number);
    const bucket = buckets.get(series);
    if (bucket) bucket.push(sheet);
    else buckets.set(series, [sheet]);
  }
  const groups: SheetGroup[] = [];
  for (const series of [...SERIES_ORDER, "?"] as Series[]) {
    const bucket = buckets.get(series);
    if (!bucket) continue;
    groups.push({
      series,
      label: SERIES_LABEL[series],
      sheets: [...bucket].sort((a, b) => a.page - b.page),
    });
  }
  return groups;
}

/** What a requested sheet number names in this set. */
export type SheetResolution =
  | { kind: "none" }
  | { kind: "exact"; sheet: SheetEntry }
  | { kind: "ambiguous"; requested: string; candidates: SheetEntry[] }
  | { kind: "missing"; requested: string };

const normalised = (number: string) => number.trim().toUpperCase();

/**
 * Resolve `requested` against the set. Exact number first. A series number ("S-103" where the
 * set prints S-103.1…) is exact only when one sheet carries it, or when `levelHint` (a storey
 * tag such as "main") names exactly one candidate's title; otherwise it is ambiguous, because
 * the first sheet of a series is a different floor, not a better guess. Never a bare prefix:
 * "S-10" is no sheet.
 */
export function resolveSheet(sheets: readonly SheetEntry[], requested: string | null,
                             levelHint: string | null = null): SheetResolution {
  if (!requested?.trim()) return { kind: "none" };
  const wanted = normalised(requested);
  const exact = sheets.find((sheet) => normalised(sheet.number) === wanted);
  if (exact) return { kind: "exact", sheet: exact };
  const candidates = sheets.filter((sheet) => normalised(sheet.number).startsWith(`${wanted}.`))
    .sort((a, b) => a.page - b.page);
  if (candidates.length === 1) return { kind: "exact", sheet: candidates[0] };
  if (!candidates.length) return { kind: "missing", requested: requested.trim() };
  const hint = levelHint?.trim().toLowerCase();
  if (hint) {
    const word = new RegExp(`\\b${hint.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`, "i");
    const named = candidates.filter((sheet) => word.test(sheet.title));
    if (named.length === 1) return { kind: "exact", sheet: named[0] };
  }
  return { kind: "ambiguous", requested: requested.trim(), candidates };
}

/** Step through the set in page order. Returns null at the ends rather than wrapping: a
 *  wrap would make "next" past the last sheet look like nothing happened. */
export function stepSheet(sheets: readonly SheetEntry[], current: string | null,
                          delta: 1 | -1): SheetEntry | null {
  const ordered = [...sheets].sort((a, b) => a.page - b.page);
  if (!ordered.length) return null;
  const index = ordered.findIndex((sheet) => sheet.number === current);
  if (index < 0) return delta === 1 ? ordered[0] : ordered[ordered.length - 1];
  const next = ordered[index + delta];
  return next ?? null;
}

export const nextSheet = (sheets: readonly SheetEntry[], current: string | null) =>
  stepSheet(sheets, current, 1);
export const prevSheet = (sheets: readonly SheetEntry[], current: string | null) =>
  stepSheet(sheets, current, -1);
