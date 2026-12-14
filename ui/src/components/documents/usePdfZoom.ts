import { useCallback, useEffect, useLayoutEffect, useRef, useState, type RefObject } from "react";

// Zoom for one PDF page in a scroll box: fit modes that follow the box through resizes and
// rotation, a manual zoom that survives them, and pinch / ctrl+wheel anchored under the
// fingers or cursor. Only the CSS size follows a gesture live; the caller re-renders the
// bitmap once `zoom` settles.

export type FitMode = "sheet" | "width";

export const MAX_ZOOM = 4;
// Never smaller than the whole sheet, and never forced above 50% when the sheet fits larger.
const MIN_ZOOM_CEILING = 0.5;
export const ZOOM_STEP = Math.SQRT2;
// A mouse notch arrives as deltaY ≈ 100, a trackpad pinch as many small deltas: one factor
// per event, clamped so a notch is one step rather than a leap.
const WHEEL_SENSITIVITY = 0.01;
const WHEEL_FACTOR_LIMIT = 1.25;
// Line-mode deltas (Firefox, ~3 per notch) in px; page mode uses the box height.
const WHEEL_LINE_PX = 16;
// Finger spread changing less than this is pan jitter, not a pinch, so Fit survives a pan.
const PINCH_DEADBAND = 0.04;

interface Size { w: number; h: number }
/** A page point (CSS px at zoom 1) to keep under a screen point. */
interface Anchor { u: number; v: number; x: number; y: number }

const clamp = (value: number, lo: number, hi: number) => Math.min(Math.max(value, lo), hi);

export interface PdfZoom {
  zoom: number;
  fit: FitMode | null;
  minZoom: number;
  fitTo: (mode: FitMode) => void;
  /** Step about the box's centre (the − / + buttons). */
  zoomBy: (factor: number) => void;
  actualSize: () => void;
}

export function usePdfZoom(scrollRef: RefObject<HTMLDivElement | null>,
                           canvasRef: RefObject<HTMLCanvasElement | null>,
                           page: Size | null): PdfZoom {
  const [fit, setFit] = useState<FitMode | null>("sheet");
  const [manual, setManual] = useState(1);
  const [box, setBox] = useState<Size | null>(null);

  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;
    const measure = () => setBox({ w: el.clientWidth, h: el.clientHeight });
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    return () => observer.disconnect();
  }, [scrollRef]);

  const fitZoom = (mode: FitMode): number | null => {
    if (!page || !box || page.w <= 0 || page.h <= 0 || box.w <= 0 || box.h <= 0) return null;
    return mode === "sheet" ? Math.min(box.w / page.w, box.h / page.h) : box.w / page.w;
  };
  const sheetZoom = fitZoom("sheet");
  const minZoom = Math.min(MIN_ZOOM_CEILING, sheetZoom ?? MIN_ZOOM_CEILING);
  const zoom = fit ? (fitZoom(fit) ?? 1) : manual;

  // `committed` is the zoom the canvas is laid out at; `target` a request not yet rendered,
  // so two wheel events between renders compound instead of the second undoing the first.
  const committed = useRef(zoom);
  committed.current = zoom;
  const target = useRef<number | null>(null);
  const anchor = useRef<Anchor | null>(null);
  const bounds = useRef({ lo: minZoom, hi: MAX_ZOOM });
  bounds.current = { lo: minZoom, hi: MAX_ZOOM };

  const anchorAt = useCallback((x: number, y: number): Anchor | null => {
    const rect = canvasRef.current?.getBoundingClientRect();
    if (!rect) return null;
    return { u: (x - rect.left) / committed.current, v: (y - rect.top) / committed.current, x, y };
  }, [canvasRef]);

  const applyZoom = useCallback((next: number, at: Anchor | null) => {
    const settled = clamp(next, bounds.current.lo, bounds.current.hi);
    // No change (a two-finger pan, a step at a limit) keeps Fit mode and leaves no anchor to
    // jump the scroll on some later zoom.
    if (Math.abs(settled - (target.current ?? committed.current)) < 1e-4) return;
    target.current = settled;
    anchor.current = at;
    setFit(null);
    setManual(settled);
  }, []);

  // After the canvas takes its new CSS size, scroll so the anchored page point is back under
  // the finger or cursor. Layout effect: before paint, so the sheet never visibly jumps.
  useLayoutEffect(() => {
    target.current = null;
    const at = anchor.current;
    anchor.current = null;
    const el = scrollRef.current;
    const rect = canvasRef.current?.getBoundingClientRect();
    if (!at || !el || !rect) return;
    el.scrollLeft += rect.left + at.u * zoom - at.x;
    el.scrollTop += rect.top + at.v * zoom - at.y;
  }, [zoom, scrollRef, canvasRef]);

  const zoomBy = useCallback((factor: number) => {
    const rect = scrollRef.current?.getBoundingClientRect();
    const base = target.current ?? committed.current;
    applyZoom(base * factor, rect ? anchorAt(rect.left + rect.width / 2, rect.top + rect.height / 2) : null);
  }, [anchorAt, applyZoom, scrollRef]);

  const fitTo = useCallback((mode: FitMode) => {
    anchor.current = null;
    target.current = null;
    setFit(mode);
    scrollRef.current?.scrollTo(0, 0);
  }, [scrollRef]);

  const actualSize = useCallback(() => zoomBy(1 / (target.current ?? committed.current)), [zoomBy]);

  // Native listeners: React's wheel and touch handlers are passive, so they cannot stop the
  // page scrolling or zooming underneath.
  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;

    const onWheel = (event: WheelEvent) => {
      if (!event.ctrlKey && !event.metaKey) return;
      event.preventDefault();
      const unit = event.deltaMode === 1 ? WHEEL_LINE_PX : event.deltaMode === 2 ? el.clientHeight : 1;
      const factor = clamp(Math.exp(-event.deltaY * unit * WHEEL_SENSITIVITY),
        1 / WHEEL_FACTOR_LIMIT, WHEEL_FACTOR_LIMIT);
      applyZoom((target.current ?? committed.current) * factor, anchorAt(event.clientX, event.clientY));
    };

    // Touch events, not pointer events: once one finger has started a native pan the browser
    // cancels its pointer, so a two-pointer pinch never sees both fingers.
    let pinch: { distance: number; zoom: number; at: Anchor; x: number; y: number; scale: number;
                 pinching: boolean } | null = null;
    const pair = (touches: TouchList) => {
      const [a, b] = [touches[0], touches[1]];
      return { distance: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY),
               x: (a.clientX + b.clientX) / 2, y: (a.clientY + b.clientY) / 2 };
    };
    const onTouchStart = (event: TouchEvent) => {
      const canvas = canvasRef.current;
      if (event.touches.length !== 2 || !canvas) return;
      const { distance, x, y } = pair(event.touches);
      const at = anchorAt(x, y);
      if (!at || distance <= 0) return;
      pinch = { distance, zoom: committed.current, at, x, y, scale: 1, pinching: false };
      canvas.style.transformOrigin = `${at.u * committed.current}px ${at.v * committed.current}px`;
    };
    const onTouchMove = (event: TouchEvent) => {
      const canvas = canvasRef.current;
      if (!pinch || event.touches.length !== 2 || !canvas) return;
      event.preventDefault();
      const { distance, x, y } = pair(event.touches);
      const ratio = distance / pinch.distance;
      // Latched once past the deadband, so a pinch back toward 1 does not snap.
      if (Math.abs(ratio - 1) >= PINCH_DEADBAND) pinch.pinching = true;
      const settled = pinch.pinching ? clamp(pinch.zoom * ratio, bounds.current.lo, bounds.current.hi) : pinch.zoom;
      pinch.scale = settled / pinch.zoom;
      pinch.x = x;
      pinch.y = y;
      canvas.style.transform =
        `translate(${x - pinch.at.x}px, ${y - pinch.at.y}px) scale(${pinch.scale})`;
    };
    const onTouchEnd = (event: TouchEvent) => {
      if (!pinch || event.touches.length >= 2) return;
      const done = pinch;
      pinch = null;
      const canvas = canvasRef.current;
      if (canvas) { canvas.style.transform = ""; canvas.style.transformOrigin = ""; }
      // A pinch that did not scale was a two-finger pan: scroll by what the fingers moved.
      if (Math.abs(done.scale - 1) < 1e-4) el.scrollBy(done.at.x - done.x, done.at.y - done.y);
      else applyZoom(done.zoom * done.scale, { ...done.at, x: done.x, y: done.y });
    };

    el.addEventListener("wheel", onWheel, { passive: false });
    el.addEventListener("touchstart", onTouchStart, { passive: true });
    el.addEventListener("touchmove", onTouchMove, { passive: false });
    el.addEventListener("touchend", onTouchEnd);
    el.addEventListener("touchcancel", onTouchEnd);
    return () => {
      el.removeEventListener("wheel", onWheel);
      el.removeEventListener("touchstart", onTouchStart);
      el.removeEventListener("touchmove", onTouchMove);
      el.removeEventListener("touchend", onTouchEnd);
      el.removeEventListener("touchcancel", onTouchEnd);
    };
  }, [scrollRef, canvasRef, anchorAt, applyZoom]);

  return { zoom, fit, minZoom, fitTo, zoomBy, actualSize };
}
