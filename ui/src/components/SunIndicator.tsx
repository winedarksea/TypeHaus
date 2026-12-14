import { useEffect, useMemo, useState } from "react";
import type { Model } from "../model/types";
import { useStore } from "../state/store";
import { Icon } from "../icons/Icon";

// NOAA's fractional-year solar-position approximation. It is deliberately an orientation
// aid only: the editor reports azimuth/altitude but never claims a shadow simulation. Opened
// from the Views panel (→ state/planOverlays.ts), so no launcher sits on the drawing.
export function SunIndicator({ model }: { model: Model }) {
  const open = useStore((s) => s.sunIndicatorOpen);
  const setOpen = useStore((s) => s.setSunIndicatorOpen);
  const [day, setDay] = useState(172);
  const [hour, setHour] = useState(12);
  const position = useMemo(() => model.site ? solarPosition(model.site.lat, day, hour) : null,
    [model.site, day, hour]);
  // A house with no site has no sun: drop the flag so Views does not show it on.
  useEffect(() => { if (!model.site && open) setOpen(false); }, [model.site, open, setOpen]);

  if (!model.site || !open || !position) return null;
  return (
    // Placement belongs to the cluster that hosts it (→ .canvas-nav-controls.side).
    <div className="hud sun-card" style={{ width: 206 }}>
      <div className="sun-card-head">
        <span className="sun-card-title">Sun</span>
        <button className="btn icon-btn" onClick={() => setOpen(false)} aria-label="Close sun"
          title="Close sun"><Icon name="close" size={16} /></button>
      </div>
      <div style={{ display: "grid", gap: 5, fontSize: 12 }}>
        <span>Az {position.azimuth.toFixed(0)}° · Alt {position.altitude.toFixed(0)}°</span>
        <label>Day {day}<input type="range" min="1" max="365" value={day}
          onChange={(event) => setDay(Number(event.target.value))} /></label>
        <label>Solar time {hour.toFixed(1)}<input type="range" min="0" max="24" step="0.5" value={hour}
          onChange={(event) => setHour(Number(event.target.value))} /></label>
        <span className="muted">True north {model.site.true_north_deg.toFixed(0)}° · no shadow casting</span>
      </div>
    </div>
  );
}

function solarPosition(latitudeDeg: number, day: number, solarHour: number) {
  const toRad = Math.PI / 180;
  const latitude = latitudeDeg * toRad;
  // Fractional-year declination, sufficient for an on-canvas orientation aid. The slider is
  // expressed as solar time, avoiding a hidden time-zone or daylight-savings assumption.
  const gamma = (2 * Math.PI / 365) * (day - 1 + (solarHour - 12) / 24);
  const declination = 0.006918 - 0.399912 * Math.cos(gamma) + 0.070257 * Math.sin(gamma)
    - 0.006758 * Math.cos(2 * gamma) + 0.000907 * Math.sin(2 * gamma)
    - 0.002697 * Math.cos(3 * gamma) + 0.00148 * Math.sin(3 * gamma);
  const hourAngle = (solarHour - 12) * 15 * toRad;
  const altitude = Math.asin(Math.sin(latitude) * Math.sin(declination)
    + Math.cos(latitude) * Math.cos(declination) * Math.cos(hourAngle));
  const azimuth = Math.atan2(Math.sin(hourAngle), Math.cos(hourAngle) * Math.sin(latitude)
    - Math.tan(declination) * Math.cos(latitude)) / toRad + 180;
  return { altitude: altitude / toRad, azimuth: azimuth % 360 };
}
