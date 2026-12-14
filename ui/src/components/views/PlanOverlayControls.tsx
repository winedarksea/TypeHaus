// "On the plan": the Services isolation, clearance zones and the sun card. They floated over
// the drawing as their own HUD (on a phone, Services sat over the garage); they are view-recipe
// choices, so they live here and the plan only reads them (→ state/planOverlays.ts).
import { useEffect, useMemo } from "react";
import { useStore } from "../../state/store";
import type { Model } from "../../model/types";

export function planServiceOptions(model: Model): string[] {
  return [...new Set((model.catalog?.canvas_object_types ?? [])
    .flatMap((type) => type.ports.map((port) => port.service)))].sort();
}

export function PlanOverlayControls({ model }: { model: Model }) {
  const activeService = useStore((s) => s.activeService);
  const setActiveService = useStore((s) => s.setActiveService);
  const showClearances = useStore((s) => s.showClearances);
  const setShowClearances = useStore((s) => s.setShowClearances);
  const sunOpen = useStore((s) => s.sunIndicatorOpen);
  const setSunOpen = useStore((s) => s.setSunIndicatorOpen);
  const services = useMemo(() => planServiceOptions(model), [model]);
  // A reload that drops the service would otherwise leave the plan dimmed with no option
  // selected that could undo it.
  useEffect(() => {
    if (activeService && !services.includes(activeService)) setActiveService("");
  }, [activeService, services, setActiveService]);

  return (
    <>
      <h3>On the plan</h3>
      <label className="views-field">
        <span>Services</span>
        <select value={activeService} onChange={(e) => setActiveService(e.target.value)}>
          <option value="">All</option>
          {services.map((service) => <option key={service} value={service}>{service}</option>)}
        </select>
      </label>
      <div className="seg-row views-toggles">
        <button className={`seg-btn${showClearances ? " active" : ""}`} aria-pressed={showClearances}
          onClick={() => setShowClearances(!showClearances)}
          title="Fixture and appliance clearance zones">Clearances</button>
        {model.site && (
          <button className={`seg-btn${sunOpen ? " active" : ""}`} aria-pressed={sunOpen}
            onClick={() => setSunOpen(!sunOpen)} title="Solar orientation card">Sun</button>
        )}
      </div>
    </>
  );
}
