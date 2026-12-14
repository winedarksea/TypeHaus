// The floorplan's fixed chrome: the level selector in the corner (Services, Clearances and Sun
// moved to the Views panel), and the tool hint card shown while a drawing tool is armed. Split from
// components/Canvas2D.tsx — pure presentation over props; the canvas keeps the state.
import type { Model } from "../../model/types";
import type { Tool } from "../../state/vocabulary";
import { LevelSelector, ToolHint } from "./PlanChrome";
import { MeasureCard } from "./MeasureCard";
import type { MeasureDraft } from "./canvasTypes";
import type { MeasurementPoint } from "./measurement";

export function CanvasHud({ model, tool, draft, wallAssembly, onAssembly, onSplit, tape }: {
  model: Model;
  tape: {
    measure: MeasureDraft | null;
    target: MeasurementPoint | null;
    snappingEnabled: boolean;
    setSnappingEnabled: (enabled: boolean) => void;
    setMeasure: (measure: MeasureDraft | null) => void;
  };
  tool: Tool;
  draft: boolean;
  wallAssembly: string;
  onAssembly: (assembly: string) => void;
  onSplit: (() => void) | null;
}) {
  return (
    <div className="canvas-context-controls">
      <LevelSelector model={model} />
      {/* In the column, not pinned at a fixed left: that sat it under the rail. */}
      {tool !== "select" && (
        <div className="hud" style={{ maxWidth: 260 }}>
          {tool === "measure" ? <MeasureCard measure={tape.measure} target={tape.target}
            snappingEnabled={tape.snappingEnabled} onSnappingChange={tape.setSnappingEnabled}
            onClear={() => tape.setMeasure(null)} /> : <ToolHint tool={tool} draft={draft}
            assembly={tool === "wall" ? wallAssembly : null}
            assemblies={model.catalog?.assemblies.map((a) => a.tag) ?? []}
            onAssembly={onAssembly}
            onSplit={onSplit} />}
        </div>
      )}
    </div>
  );
}
