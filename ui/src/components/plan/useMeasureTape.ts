// The tape's state, lifted out of Canvas2D: the two-tap draft, the snap toggle, Shift for
// ortho, and the live target the next tap would fix. Read-only — nothing here writes.
import { useEffect, useMemo, useState, type MutableRefObject } from "react";
import type { Vec2 } from "../../model/types";
import type { Node as GeoNode } from "../../model/geometry";
import type { Tool } from "../../state/vocabulary";
import type { MeasureDraft } from "./canvasTypes";
import { resolveMeasurement } from "./measurement";
import { useMeasurementShift } from "./useMeasurementShift";

export function useMeasureTape({ tool, cursor, shiftRef, snapNodes, tolM, gridM, activeStorey }: {
  tool: Tool;
  cursor: Vec2 | null;
  shiftRef: MutableRefObject<boolean>;
  snapNodes: Map<string, GeoNode>;
  tolM: number;
  gridM: number | null;
  activeStorey: string | null;
}) {
  const [measure, setMeasure] = useState<MeasureDraft | null>(null);
  const [snappingEnabled, setSnappingEnabled] = useState(false);
  const [shiftPressed, setShiftPressed] = useMeasurementShift(tool === "measure", shiftRef);

  useEffect(() => { if (tool !== "measure") setMeasure(null); }, [tool]);
  useEffect(() => { setMeasure(null); }, [activeStorey]);

  const target = useMemo(() => {
    if (tool !== "measure" || !cursor) return null;
    return resolveMeasurement(cursor, {
      snappingEnabled, nodes: snapNodes, toleranceM: tolM,
      gridM, start: measure && !measure.end ? measure.start : null, shiftPressed,
    });
  }, [tool, cursor, measure, snappingEnabled, snapNodes, tolM, gridM, shiftPressed]);

  return { measure, setMeasure, snappingEnabled, setSnappingEnabled, setShiftPressed, target };
}
