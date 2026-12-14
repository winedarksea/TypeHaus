// Panel3D's chrome: the geographic compass (its labels are placed per frame by the scene,
// through `data-compass-bearing`) and the pan/zoom cluster.
import type { RefObject } from "react";
import type { PanDirection } from "../../three/cameraFraming";
import { ZoomControls } from "../ZoomControls";

export function ViewCompass({ compassRef }: { compassRef: RefObject<SVGSVGElement> }) {
  return (
    <svg
      ref={compassRef}
      className="hud"
      aria-label="Geographic orientation compass"
      viewBox="0 0 72 72"
      style={{ top: 96, bottom: "auto", left: 76, width: 72, height: 72, padding: 0, pointerEvents: "none" }}
    >
      <circle cx="36" cy="36" r="27" fill="var(--panel)" fillOpacity="0.82"
        stroke="var(--line)" strokeWidth="1" />
      <circle cx="36" cy="36" r="2" fill="var(--muted)" />
      {(["N", "E", "S", "W"] as const).map((label, index) => (
        <text key={label} data-compass-bearing={index * 90} x="36" y="15"
          textAnchor="middle" dominantBaseline="middle" fontSize="11"
          fontWeight={label === "N" ? 800 : 600}
          fill={label === "N" ? "var(--accent)" : "var(--ink)"}>
          {label}
        </text>
      ))}
    </svg>
  );
}

// Pan and zoom are one cluster: a flex box owns the corner, so neither has to know how
// wide the other is (→ styles/shell.css .canvas-nav-controls).
export function ViewNavControls({ onPan, onReset, onZoom }: {
  onPan: (direction: PanDirection) => void;
  onReset: () => void;
  onZoom: (factor: number) => void;
}) {
  return (
    <div className="canvas-nav-controls">
      <div
        className="hud"
        aria-label="3D view navigation"
        style={{ display: "grid", gridTemplateColumns: "repeat(3, var(--hit))", gap: 4, padding: 4 }}
      >
        <span />
        <button className="seg-btn" aria-label="Pan view up" title="Pan up" onClick={() => onPan("up")}>↑</button>
        <span />
        <button className="seg-btn" aria-label="Pan view left" title="Pan left" onClick={() => onPan("left")}>←</button>
        <button className="seg-btn" aria-label="Reset 3D view"
          title="Frame the whole model (three-quarter view)"
          onClick={onReset}>⌾</button>
        <button className="seg-btn" aria-label="Pan view right" title="Pan right" onClick={() => onPan("right")}>→</button>
        <span />
        <button className="seg-btn" aria-label="Pan view down" title="Pan down" onClick={() => onPan("down")}>↓</button>
        <span />
      </div>
      <ZoomControls label="3D view zoom" onZoom={onZoom} />
    </div>
  );
}
