// The tape's card: where the next tap lands, what it snapped to, the figure, Copy and Clear.
// It measures model geometry in the plan, never a printed sheet (those are reduced PDFs).
import { formatFtIn } from "../../model/geometry";
import type { Vec2 } from "../../model/types";
import { useStore } from "../../state/store";
import type { MeasureDraft } from "./canvasTypes";
import type { MeasurementPoint, MeasurementSnap } from "./measurement";

const SNAP_LABEL: Record<MeasurementSnap, string> = {
  node: "Snapped to a node", grid: "Snapped to the 1 ft grid", free: "Free point",
};

export function MeasureCard({ measure, target, snappingEnabled, onSnappingChange, onClear }: {
  measure: MeasureDraft | null;
  target: MeasurementPoint | null;
  snappingEnabled: boolean;
  onSnappingChange: (enabled: boolean) => void;
  onClear: () => void;
}) {
  const toast = useStore((s) => s.toast);
  const end: Vec2 | null = measure?.end ?? (measure ? target?.point ?? null : null);
  const dx = measure && end ? end[0] - measure.start[0] : 0;
  const dy = measure && end ? end[1] - measure.start[1] : 0;
  const distance = Math.hypot(dx, dy);
  const fixed = !!measure?.end;
  const status = !measure ? "Tap the first point" : !fixed
    ? "Tap the second point · Shift = ortho" : "Measured · tap to start a new one · Esc clears";
  const liveSnap = fixed ? measure?.endSnap : target?.snap;

  const copy = () => {
    const text = `${formatFtIn(distance)} (${distance.toFixed(3)} m)`;
    // Clipboard needs a secure context; say so rather than pretend.
    const refused = () => toast("Clipboard unavailable here", "error");
    if (!navigator.clipboard) { refused(); return; }
    navigator.clipboard.writeText(text).then(() => toast(`Copied ${text}`), refused);
  };

  return (
    <div className="measure-card" role="group" aria-label="Measure">
      <div className="measure-card-title">Measure <span className="muted">· model geometry</span></div>
      <div className="measure-card-status muted" aria-live="polite">{status}</div>
      {measure && end && distance > 0.0005 && (
        <div className="measure-card-readout">
          <span className="measure-card-distance">{formatFtIn(distance)}</span>
          <span className="muted">{distance.toFixed(3)} m · Δx {formatFtIn(Math.abs(dx))} · Δy {formatFtIn(Math.abs(dy))}</span>
        </div>
      )}
      <label className="measure-card-snap">
        <input type="checkbox" checked={snappingEnabled}
          onChange={(event) => onSnappingChange(event.target.checked)} />{" "}
        Snap to nodes / grid
        {liveSnap && <span className={`measure-snap-chip ${liveSnap}`}>{SNAP_LABEL[liveSnap]}</span>}
      </label>
      <div className="measure-card-actions">
        <button className="btn" disabled={!measure || distance <= 0.0005} onClick={copy}>Copy distance</button>
        <button className="btn" disabled={!measure} onClick={onClear}>Clear</button>
      </div>
    </div>
  );
}
