import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useStore } from "../../state/store";
import { Icon } from "../../icons/Icon";
import { nextSheet, prevSheet, resolveSheet } from "../../model/sheets";
import type { EngineClient, RenderImage, SheetEntry, SheetManifest, TradePacket } from "../../engine/EngineClient";
import { DownloadImagesMenu } from "./DownloadImagesMenu";
import { PdfPage } from "./PdfPage";
import { SheetIndex } from "./SheetIndex";
import { SheetPickerDialog, SheetPickerPanel } from "./SheetPicker";
import { SheetProvenanceLine, SheetResolutionNotice } from "./SheetStatus";
import { readRecentSheets, rememberSheet } from "./recentSheets";
import { TradePacketsMenu } from "./TradePacketsMenu";
import { useIsPhone } from "./useIsPhone";
import { fieldPdf, fieldSheets } from "../../state/fieldCache";
import { houseIdentity } from "../../state/siteCache";

// Offline, the set a Site visit saved for this house (→ state/fieldCache.ts).
function fieldHouse(): string | null {
  const s = useStore.getState();
  return houseIdentity(s.model, s.project)?.id ?? s.siteHouse?.id ?? null;
}

// Messages follow "Could not load the drawing set: ".
const OTHER_PRINT = "the saved field copy is from a different print.";

/** The live index, else the field copy; `field` says which, so the PDF can be paired. */
async function loadManifest(client: EngineClient): Promise<{ manifest: SheetManifest; field: boolean }> {
  try {
    return { manifest: await client.getSheets(), field: false };
  } catch (cause) {
    const copy = await fieldSheets(fieldHouse()).catch(() => null);
    if (copy === null) throw cause;
    return { manifest: copy, field: true };
  }
}

// One print's page numbers: same source and the same sheet on every page.
function samePrint(a: SheetManifest, b: SheetManifest): boolean {
  return !!a.content_hash && a.content_hash === b.content_hash && a.sheets.length === b.sheets.length
    && a.sheets.every((sheet, i) => sheet.number === b.sheets[i].number && sheet.page === b.sheets[i].page);
}

/** The PDF that matches the index's page numbers, never one from another print. */
async function pairedPdf(client: EngineClient, manifest: SheetManifest, field: boolean): Promise<Blob> {
  const house = fieldHouse();
  if (field) {
    const pdf = await fieldPdf(house).catch(() => null);
    if (pdf === null) throw new Error("no saved copy of the PDF is on this device.");
    return pdf;
  }
  try {
    return await client.getArtifact("permit_pdf");
  } catch (cause) {
    const [saved, pdf] = await Promise.all([
      fieldSheets(house).catch(() => null), fieldPdf(house).catch(() => null)]);
    if (saved === null || pdf === null) throw cause;
    if (!samePrint(saved, manifest)) throw new Error(OTHER_PRINT);
    return pdf;
  }
}

/**
 * The permit drawings: the sheet index on the left, the page on the right. On a phone the
 * page comes first and the index is a searchable picker behind the sheet number.
 *
 * The set is not composed here or on demand anywhere — `haus print` is gated on the permit
 * checklist, and a route or a button that rendered a set would be a second door around that
 * gate. This reads what `haus print` left in `out/`, and says so plainly when nothing is
 * there rather than offering a button that cannot work.
 */
export function DrawingsTab() {
  const client = useStore((s) => s.client);
  const selection = useStore((s) => s.documentsSelection);
  const openDocuments = useStore((s) => s.openDocuments);
  const levelHint = useStore((s) => s.sheetLevelHint);
  const setSheetLevelHint = useStore((s) => s.setSheetLevelHint);
  const liveHash = useStore((s) => s.model?.contentHash);
  const houseKey = useStore((s) => s.model?.project.uuid ?? s.model?.project.name ?? "house");
  const phone = useIsPhone();
  const [pickerOpen, setPickerOpen] = useState(false);
  const closePicker = useCallback(() => setPickerOpen(false), []);
  const [recent, setRecent] = useState<string[]>(() => readRecentSheets(houseKey));
  useEffect(() => setRecent(readRecentSheets(houseKey)), [houseKey]);

  const [manifest, setManifest] = useState<SheetManifest | null>(null);
  const [blob, setBlob] = useState<Blob | null>(null);
  const [error, setError] = useState<string | null>(null);
  // The PDF failing is not the manifest failing: the index still works, so only the page says so.
  const [pdfError, setPdfError] = useState<string | null>(null);
  const [renders, setRenders] = useState<RenderImage[]>([]);
  const [packets, setPackets] = useState<TradePacket[] | null>(null);

  useEffect(() => {
    let live = true;
    setError(null);
    setPdfError(null);
    // Another house's set must not show (or open) under this one's index while it loads.
    setManifest(null);
    setBlob(null);
    // Independent of the set: a missing render is no reason to hide the drawings.
    client.getRenders().then((found) => { if (live) setRenders(found); }, () => {});
    setPackets(null);
    client.getPackets().then((found) => { if (live) setPackets(found); }, () => {});
    void (async () => {
      let found: Awaited<ReturnType<typeof loadManifest>>;
      try {
        found = await loadManifest(client);
        if (live) setManifest(found.manifest);
      } catch (err) {
        if (live) setError(err instanceof Error ? err.message : String(err));
        return;
      }
      try {
        const pdf = await pairedPdf(client, found.manifest, found.field);
        if (live) setBlob(pdf);
      } catch (err) {
        if (live) setPdfError(err instanceof Error ? err.message : String(err));
      }
    })();
    return () => { live = false; };
  }, [client]);

  const sheets = manifest?.sheets ?? [];
  // The hint applies only to the request it came with (→ SheetLevelHint).
  const hint = levelHint && levelHint.ref === selection.sheet ? levelHint.hint : null;
  const resolution = useMemo(() => resolveSheet(sheets, selection.sheet, hint),
    [sheets, selection.sheet, hint]);
  // A set opens at page one only when nothing was asked for; a request that names no single
  // sheet says so rather than showing the cover in its place.
  const active: SheetEntry | null = resolution.kind === "exact" ? resolution.sheet
    : resolution.kind === "none" ? sheets[0] ?? null : null;

  const pick = useCallback((number: string) => {
    setSheetLevelHint(null);
    openDocuments("drawings", { sheet: number, note: selection.note ?? undefined });
  }, [openDocuments, selection.note, setSheetLevelHint]);

  // A series request resolved by its hint (or a single sheet) is rewritten to the sheet it
  // found, so the address bar names the exact sheet being shown.
  useEffect(() => {
    if (resolution.kind === "exact" && resolution.sheet.number !== selection.sheet) {
      pick(resolution.sheet.number);
    }
  }, [resolution, selection.sheet, pick]);

  useEffect(() => {
    if (resolution.kind === "exact") setRecent(rememberSheet(houseKey, resolution.sheet.number));
  }, [resolution, houseKey]);

  // Keep the highlighted row in the index's own scroll when Previous/Next pages past it. Only
  // the list scrolls: scrollIntoView would also move the body.
  const listRef = useRef<HTMLElement>(null);
  useEffect(() => {
    const list = listRef.current;
    const row = list?.querySelector<HTMLElement>('[aria-current="true"]');
    if (!list || !row || list.scrollHeight <= list.clientHeight) return;
    const top = row.getBoundingClientRect().top - list.getBoundingClientRect().top + list.scrollTop;
    if (top < list.scrollTop) list.scrollTop = top;
    else if (top + row.offsetHeight > list.scrollTop + list.clientHeight)
      list.scrollTop = top + row.offsetHeight - list.clientHeight;
  }, [active?.number]);

  if (error !== null) {
    return (
      <div className="muted" role="status">
        <p>{error}</p>
        <p>
          Run <code>haus print &lt;house&gt;</code> to compose the permit set. It refuses
          while the permit checklist has a failure or an unknown — which is the point: a set
          that does not pass should not exist.
        </p>
        <TradePacketsMenu packets={packets} liveHash={liveHash} />
      </div>
    );
  }

  if (manifest === null) return <div className="muted">Looking for the drawing set…</div>;

  const current = active?.number ?? null;
  const pickerProps = { sheets, current, recent, onPick: pick };
  const heading = active ? { number: active.number, title: active.title }
    : resolution.kind === "ambiguous" ? { number: resolution.requested, title: "Choose a sheet" }
      : resolution.kind === "missing" ? { number: resolution.requested, title: "Not in this set" }
        : { number: null, title: "No sheets in this set" };
  // Stepping from no sheet would jump to the set's ends, which is no answer to "which one?".
  const previous = active ? prevSheet(sheets, current) : null;
  const following = active ? nextSheet(sheets, current) : null;

  const detail = (
    <div className="doc-detail">
      <div className="doc-detail-head">
        <h3 className="doc-detail-title">
          {phone
            ? <button className="btn doc-sheet-button" onClick={() => setPickerOpen(true)}
                aria-haspopup="dialog" title="Choose a sheet">
                <span className="doc-list-item-number">{heading.number ?? "Sheets"}</span>
                <Icon name="chevron-down" size={16} />
              </button>
            : heading.number && <span className="doc-detail-number">{heading.number}</span>}
          <span>{heading.title}</span>
        </h3>
      </div>
      <SheetProvenanceLine manifest={manifest} liveHash={liveHash} />

      <div className="doc-chip-row doc-sheet-actions">
        <button className="btn" onClick={() => previous && pick(previous.number)} disabled={!previous}>
          <Icon name="arrow-left" size={16} /> Previous
        </button>
        <button className="btn" onClick={() => following && pick(following.number)} disabled={!following}>
          Next <Icon name="chevron-right" size={16} />
        </button>
        <span className="doc-meta">
          {active ? `page ${active.page} of ${sheets.length}` : "—"}
        </span>
        <span className="spacer" style={{ flex: 1 }} />
        <TradePacketsMenu packets={packets} liveHash={liveHash} />
        <DownloadImagesMenu renders={renders} />
        <OpenPdfButton blob={blob} name={manifest.pdf} />
      </div>

      {resolution.kind === "ambiguous" || resolution.kind === "missing"
        ? <SheetResolutionNotice resolution={resolution} onPick={pick}
            picker={phone ? <SheetPickerPanel {...pickerProps} /> : undefined} />
        : !active
          ? <div className="doc-pdf-empty">This set has no sheets.</div>
          : pdfError !== null
            ? <div className="doc-pdf-empty" role="alert">Could not load the drawing set: {pdfError}</div>
            : <PdfPage blob={blob} page={active.page}
                label={`Sheet ${active.number}, ${active.title}`} />}
    </div>
  );

  if (phone) {
    return (
      <>
        {detail}
        <SheetPickerDialog open={pickerOpen} onClose={closePicker} {...pickerProps} />
      </>
    );
  }
  return (
    <div className="doc-split">
      <SheetIndex sheets={sheets} current={current} onPick={pick} listRef={listRef} />
      {detail}
    </div>
  );
}

/** Opens the whole set in the browser's own PDF viewer — for printing, and for a reader who
 *  would rather page through it than click the index. */
function OpenPdfButton({ blob, name }: { blob: Blob | null; name: string }) {
  const [url, setUrl] = useState<string | null>(null);
  useEffect(() => {
    if (!blob) return;
    const made = URL.createObjectURL(blob);
    setUrl(made);
    return () => { URL.revokeObjectURL(made); setUrl(null); };
  }, [blob]);
  if (!url) return null;
  return (
    <a className="btn" href={url} target="_blank" rel="noreferrer" title={`Open ${name}`}>
      <Icon name="open-in-new" size={16} /> Open PDF
    </a>
  );
}
