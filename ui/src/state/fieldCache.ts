// "Save for field": a visit's sheets and board, kept on this device for a basement with no
// signal. The PDF goes into the Cache API under a per-house key (sw.js keeps that cache
// across worker updates); the board is the site snapshot site.ts already writes.
//
// The service worker never caches `/sheets` itself: it cannot know which house an origin
// is serving, so only the page, which does, may read the field copy back (→ DrawingsTab).
import type { EngineClient, SheetManifest } from "../engine/EngineClient";
import type { Visit } from "../model/scheduleTypes";
import { browserStore, currentOrigin, readSnapshot, type HouseIdentity } from "./siteCache";

export const FIELD_CACHE = "typehaus-field";

export interface FieldItem {
  label: string;
  ok: boolean;
  /** Epoch ms the item was saved (or, for the board, last synced). */
  at: number | null;
  detail: string;
}

export interface FieldRecord {
  at: number;
  items: FieldItem[];
}

function fieldUrl(houseId: string, name: string): string {
  return `${currentOrigin()}/__typehaus-field/${encodeURIComponent(houseId)}/${name}`;
}

function recordKey(houseId: string, slug: string): string {
  return `typehaus.field:${houseId}:${slug}`;
}

async function fieldCache(): Promise<Cache | null> {
  try {
    return typeof caches === "undefined" ? null : await caches.open(FIELD_CACHE);
  } catch {
    return null;
  }
}

export function readFieldRecord(houseId: string, slug: string): FieldRecord | null {
  try {
    const raw = browserStore()?.getItem(recordKey(houseId, slug));
    return raw ? (JSON.parse(raw) as FieldRecord) : null;
  } catch {
    return null;
  }
}

/** The field copy of the sheet index, or null. */
export async function fieldSheets(houseId: string | null): Promise<SheetManifest | null> {
  if (!houseId) return null;
  const hit = await (await fieldCache())?.match(fieldUrl(houseId, "permit_set.json"));
  return hit ? ((await hit.json()) as SheetManifest) : null;
}

export async function fieldPdf(houseId: string | null): Promise<Blob | null> {
  if (!houseId) return null;
  const hit = await (await fieldCache())?.match(fieldUrl(houseId, "permit_set.pdf"));
  return hit ? await hit.blob() : null;
}

function message(cause: unknown): string {
  return cause instanceof Error ? cause.message : String(cause);
}

/**
 * Keep this visit's sheets and the board on the device; report each item honestly.
 * Null when `isCurrent` turns false (the house changed): nothing more is filed under `house`.
 */
export async function saveForField(
  client: EngineClient, house: HouseIdentity, visit: Visit, sheets: string[],
  isCurrent: () => boolean,
): Promise<FieldRecord | null> {
  const items: FieldItem[] = [];
  const now = Date.now();
  const snap = readSnapshot(browserStore(), currentOrigin(), house.id);
  items.push(snap
    ? { label: "Board and inspections", ok: true, at: snap.at, detail: "the snapshot as last synced" }
    : { label: "Board and inspections", ok: false, at: null,
        detail: "no snapshot on this device yet — open the board online once" });

  const cache = await fieldCache();
  if (!cache) {
    items.push({ label: "Permit set PDF", ok: false, at: null,
                 detail: "this browser keeps files offline only over https or localhost" });
  } else if (sheets.length > 0) {
    try {
      const [manifest, pdf] = await Promise.all([client.getSheets(), client.getArtifact("permit_pdf")]);
      // Fetched from whichever house the engine serves now: never filed under another's key.
      if (!isCurrent()) return null;
      // PDF first, index last: an index in the cache promises its PDF is there too.
      await cache.put(fieldUrl(house.id, "permit_set.pdf"), new Response(pdf,
        { headers: { "content-type": "application/pdf" } }));
      await cache.put(fieldUrl(house.id, "permit_set.json"), new Response(JSON.stringify(manifest),
        { headers: { "content-type": "application/json" } }));
      const printed = new Set(manifest.sheets.map((sheet) => sheet.number));
      // A series ref ("S-103") may name several printed sheets; only a ref with none is missing.
      const missing = sheets.filter((ref) => !printed.has(ref)
        && !manifest.sheets.some((sheet) => sheet.number.startsWith(`${ref}.`)));
      items.push({ label: `Permit set PDF (${sheets.join(", ")})`, ok: true, at: Date.now(),
                   detail: `the whole printed set, ${Math.round(pdf.size / 1e5) / 10} MB` });
      if (missing.length) {
        items.push({ label: missing.join(", "), ok: false, at: null,
                     detail: "not in the printed set — run haus print" });
      }
    } catch (cause) {
      items.push({ label: "Permit set PDF", ok: false, at: null, detail: message(cause) });
    }
  }

  // The drawing viewer's own code: fetched now so the service worker holds it.
  try {
    await import("../components/documents/DocumentsView");
    const worker = (await import("pdfjs-dist/build/pdf.worker.min.mjs?url")).default;
    await Promise.all([import("pdfjs-dist"), fetch(worker)]);
    const sw = typeof navigator !== "undefined" && navigator.serviceWorker?.controller;
    items.push(sw
      ? { label: "Drawing viewer", ok: true, at: Date.now(), detail: "held by the offline app" }
      : { label: "Drawing viewer", ok: false, at: null,
          detail: "no service worker controls this page, so the app will not open offline" });
  } catch (cause) {
    items.push({ label: "Drawing viewer", ok: false, at: null, detail: message(cause) });
  }

  if (!isCurrent()) return null;
  const record = { at: now, items };
  try {
    browserStore()?.setItem(recordKey(house.id, visit.slug), JSON.stringify(record));
  } catch {
    /* shown this session only */
  }
  return record;
}
