import { useEffect, useRef, useState } from "react";
import { Icon } from "../../icons/Icon";
import { MAX_ZOOM, usePdfZoom, ZOOM_STEP } from "./usePdfZoom";

/**
 * One page of the permit set, rendered to a canvas by pdf.js.
 *
 * Why not `<iframe src=blob>` and let the browser's viewer do it: on iPad Safari a native
 * PDF embed renders page one and stops — no scroll, no pager — and the iPad is the target
 * form factor for reading a drawing on site (decision #14). A canvas render is the same on
 * every device, and it is the only way the sheet list can *drive* the page.
 *
 * pdf.js is a lazy `import()` inside the component and a named chunk in vite.config.ts, so
 * it stays out of the entry bundle. The worker URL is a `?url` import rather than a
 * `new URL(…, import.meta.url)`: under `base: "./"` the latter resolves against the chunk's
 * own location and breaks when the app is served from `/app/`.
 */

// The type surface we actually use, hand-declared: `pdfjs-dist`'s own types would have to be
// imported eagerly to be referenced, which is exactly what the lazy chunk is avoiding.
interface RenderTask { promise: Promise<void>; cancel: () => void }
interface PdfPageProxy {
  getViewport(options: { scale: number }): { width: number; height: number };
  render(options: { canvasContext: CanvasRenderingContext2D; viewport: unknown }): RenderTask;
  cleanup(): void;
}
interface PdfDocumentProxy {
  numPages: number;
  getPage(page: number): Promise<PdfPageProxy>;
  destroy(): Promise<void>;
}

// iOS caps a canvas at roughly 16.7 megapixels and, past it, silently hands back a blank
// bitmap rather than throwing. A 24x36 sheet at 4x on a 3x-DPR display is well over that, so
// the device-pixel scale is clamped down until the canvas fits — the page renders slightly
// softer instead of white.
const MAX_CANVAS_PIXELS = 15_000_000;
// A pinch or wheel burst settles before the bitmap is redrawn; meanwhile the old one stretches.
const RENDER_SETTLE_MS = 120;

export function PdfPage({ blob, page, label }: {
  blob: Blob | null;
  /** 1-based, from the sheet manifest. */
  page: number;
  /** Accessible name for the canvas — the sheet number and title. */
  label: string;
}) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const docRef = useRef<PdfDocumentProxy | null>(null);
  const pageRef = useRef<PdfPageProxy | null>(null);
  const taskRef = useRef<RenderTask | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ready, setReady] = useState(false);
  // The page's size at zoom 1, in CSS px; set once the page is fetched, read by the fit modes.
  const [pageSize, setPageSize] = useState<{ w: number; h: number } | null>(null);
  const { zoom, fit, minZoom, fitTo, zoomBy, actualSize } = usePdfZoom(scrollRef, canvasRef, pageSize);

  // One `getDocument` per blob. Re-parsing the whole set on every page turn is what made an
  // early version take a second per sheet on a 40-page catlin print.
  useEffect(() => {
    let live = true;
    setReady(false);
    setError(null);
    if (!blob) return;
    void (async () => {
      try {
        const pdfjs = await import("pdfjs-dist");
        const workerUrl = (await import("pdfjs-dist/build/pdf.worker.min.mjs?url")).default;
        pdfjs.GlobalWorkerOptions.workerSrc = workerUrl;
        const data = await blob.arrayBuffer();
        const doc = await pdfjs.getDocument({ data }).promise;
        if (!live) { void doc.destroy(); return; }
        docRef.current = doc as unknown as PdfDocumentProxy;
        setReady(true);
      } catch (err) {
        if (live) setError(err instanceof Error ? err.message : String(err));
      }
    })();
    return () => {
      live = false;
      const doc = docRef.current;
      docRef.current = null;
      if (doc) void doc.destroy();
    };
  }, [blob]);

  // Fetch the page (its size drives the fit) before anything renders it.
  useEffect(() => {
    const doc = docRef.current;
    if (!ready || !doc) return;
    let live = true;
    setError(null);
    // Not clamped: a page past the end means the index and the PDF are different prints.
    if (page < 1 || page > doc.numPages) {
      setError(`the index names page ${page}, but this PDF has ${doc.numPages}.`);
      return;
    }
    // The previous size stays until this one lands: sheets in a set share a paper size.
    void (async () => {
      try {
        const proxy = await doc.getPage(page);
        if (!live) return;
        pageRef.current = proxy;
        const base = proxy.getViewport({ scale: 1 });
        setPageSize({ w: base.width, h: base.height });
      } catch (err) {
        // A destroyed doc means a new blob is already loading; anything else is this page.
        if (live && docRef.current === doc) setError(err instanceof Error ? err.message : String(err));
      }
    })();
    return () => {
      live = false;
      taskRef.current?.cancel();
      pageRef.current?.cleanup();
      pageRef.current = null;
    };
  }, [ready, page]);

  // Redraw once the zoom settles, cancelling whatever was still drawing: pdf.js throws if two
  // renders share a canvas, and paging fast is exactly how a reader finds a sheet. It draws
  // off screen and copies in, so the sheet on show never blanks mid-render.
  useEffect(() => {
    const proxy = pageRef.current;
    const canvas = canvasRef.current;
    if (!pageSize || !proxy || !canvas) return;
    let live = true;
    const timer = window.setTimeout(() => void (async () => {
      taskRef.current?.cancel();
      const dpr = Math.min(window.devicePixelRatio || 1, 3);
      const wanted = zoom * dpr;
      const pixels = pageSize.w * pageSize.h * wanted * wanted;
      const scale = pixels > MAX_CANVAS_PIXELS ? wanted * Math.sqrt(MAX_CANVAS_PIXELS / pixels) : wanted;
      const viewport = proxy.getViewport({ scale });
      const buffer = document.createElement("canvas");
      buffer.width = Math.floor(viewport.width);
      buffer.height = Math.floor(viewport.height);
      const bufferCtx = buffer.getContext("2d");
      if (!bufferCtx) return;
      let task: RenderTask | null = null;
      try {
        // Inside the try: a synchronous throw would otherwise be an unhandled rejection.
        task = proxy.render({ canvasContext: bufferCtx, viewport });
        taskRef.current = task;
        await task.promise;
        // A page turn mid-render: the old sheet must not paint under the new one's label.
        if (!live || pageRef.current !== proxy) return;
        canvas.width = buffer.width;
        canvas.height = buffer.height;
        canvas.getContext("2d")?.drawImage(buffer, 0, 0);
      } catch {
        /* cancelled by the next render — not an error */
      } finally {
        if (task && taskRef.current === task) taskRef.current = null;
        // Free the copy now: iOS counts every live canvas against one memory budget.
        buffer.width = 0;
        buffer.height = 0;
      }
    })(), RENDER_SETTLE_MS);
    return () => { live = false; window.clearTimeout(timer); };
  }, [page, pageSize, zoom]);

  useEffect(() => () => { taskRef.current?.cancel(); }, []);

  const percent = Math.round(zoom * 100);
  return (
    <>
      {!error && <div className="doc-chip-row doc-zoom-row" role="toolbar" aria-label="Sheet zoom">
        <button className={`btn${fit === "sheet" ? " active" : ""}`} aria-pressed={fit === "sheet"}
          onClick={() => fitTo("sheet")} title="Show the whole sheet">Fit sheet</button>
        <button className={`btn${fit === "width" ? " active" : ""}`} aria-pressed={fit === "width"}
          onClick={() => fitTo("width")} title="Fill the width">Fit width</button>
        <button className="btn icon-btn" onClick={() => zoomBy(1 / ZOOM_STEP)} aria-label="Zoom out"
          title="Zoom out" disabled={zoom <= minZoom + 1e-3}>
          <Icon name="zoom-out" size={18} />
        </button>
        <span className="doc-meta doc-zoom-readout" aria-live="polite">{percent}%</span>
        <button className="btn icon-btn" onClick={() => zoomBy(ZOOM_STEP)} aria-label="Zoom in"
          title="Zoom in" disabled={zoom >= MAX_ZOOM - 1e-3}>
          <Icon name="zoom-in" size={18} />
        </button>
        <button className="btn" onClick={actualSize} disabled={!fit && percent === 100}
          title="Reset zoom to 100%">100%</button>
      </div>}
      {/* Ctrl/⌘+wheel (a trackpad pinch arrives as exactly that) and a two-finger pinch zoom
          under the pointer; a plain wheel or one finger keeps scrolling the sheet. Mounted even
          on an error: usePdfZoom binds its listeners and observer to this node once. */}
      <div className="doc-pdf-scroll" ref={scrollRef}>
        {error
          ? <div className="doc-pdf-empty" role="alert">Could not open the drawing set: {error}</div>
          : ready
            ? <canvas ref={canvasRef} className="doc-pdf-canvas" role="img" aria-label={label}
                style={pageSize ? { width: Math.floor(pageSize.w * zoom), height: Math.floor(pageSize.h * zoom) }
                  : undefined} />
            : <div className="doc-pdf-empty">Opening the drawing set…</div>}
      </div>
    </>
  );
}
