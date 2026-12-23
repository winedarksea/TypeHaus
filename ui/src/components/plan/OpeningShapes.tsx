// Opening and stair plan symbols, plus the host-resolution predicates the placement tool uses
// to decide which wall a click belongs to.
//
// Split out of components/Canvas2D.tsx. The door/window symbol is the fiddliest drawing in the
// plan — hinge side, swing side, arc sweep, the sill/head line weights — and memoizing it is
// what keeps a pan from redrawing every door in the house.
import { useStore } from "../../state/store";
import { canEditNow } from "../../hooks/useCanEdit";
import { memo, useRef, useState } from "react";
import type { DoorOperation, Model, Opening, Stair, Vec2, Wall, WindowOperation } from "../../model/types";
import { doorStrokeGlyph, doorSymbolPoint, hostWallThicknessM, passageStrokes, windowStrokeGlyph } from "../../model/doorSymbols";
import { openingHostWall, pointAlong } from "../../model/geometry";
import { swingDoorDimensions, swingDoorGeometry } from "../../model/swingDoorSymbols";
import { memberFootprint } from "../../model/memberFootprint";
import { NORDIC_ACCENT, NORDIC_INK } from "../../nordic/palette";
import { PLAN_TEXT_HALO, PlanLabel } from "./PlanLabelLayer";
import type { LabelMode, Selection } from "../../state/vocabulary";

export function hostStorey(model: Model, opening: Opening): string {
  return openingHostWall(model.walls, opening)?.storey ?? "";
}

// Even-odd ray cast — used to resolve a select-tool tap that lands inside a filled shape
// (e.g. a stair footprint) since the viewport's pointer capture swallows child <g> clicks.
export function pointInPolygon(point: Vec2, polygon: Vec2[]): boolean {
  const [x, y] = point;
  let inside = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const [xi, yi] = polygon[i];
    const [xj, yj] = polygon[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

export function nearestOpeningHost(walls: Wall[], storey: string, point: Vec2):
  { wall: Wall; along_m: number; distance_m: number } | null {
  let best: { wall: Wall; along_m: number; distance_m: number } | null = null;
  for (const wall of walls) {
    if (wall.storey !== storey) continue;
    const [a, b] = wall.axis;
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const length = Math.hypot(dx, dy);
    if (length < 1e-9) continue;
    const raw = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (length * length);
    const t = Math.max(0, Math.min(1, raw));
    const projected: Vec2 = [a[0] + t * dx, a[1] + t * dy];
    const distance_m = Math.hypot(point[0] - projected[0], point[1] - projected[1]);
    if (best === null || distance_m < best.distance_m) best = { wall, along_m: t * length, distance_m };
  }
  return best;
}

export const OpeningShape = memo(function OpeningShape({ o, host, project, scale, selected, operation, onSelect, onEdit,
  toWorld, onMove, onPreview, onPreviewEnd, preview, labelMode = "all" }: {
  o: Opening;
  host: Wall;
  project: (p: Vec2) => Vec2;
  scale: number;
  selected: boolean;
  // The host type's operation: a `DoorOperation` for a door, a `WindowOperation` for a
  // window. One prop rather than two because the caller already knows which kind it holds
  // (`o.is_door`) and the two vocabularies are disjoint.
  operation?: DoorOperation | WindowOperation;
  onSelect: (kind: Selection["kind"], uid: string) => void;
  onEdit: (o: Opening, screen: Vec2) => void;
  toWorld: (clientX: number, clientY: number) => Vec2;
  onMove: (opening: Opening, host: Wall, position: Vec2) => void;
  onPreview?: (opening: Opening, host: Wall, position: Vec2) => void;
  onPreviewEnd?: () => void;
  preview?: "valid" | "invalid";
  // The Views panel's label toggle, same contract as the room and object labels: a window's
  // tag is a label too.
  labelMode?: LabelMode;
}) {
  const center = pointAlong(host, o.center_along_m);
  const [cx, cy] = project(center);
  const halfPx = (o.width_m / 2) * scale;
  const [a, b] = host.axis;
  const ang = Math.atan2(-(b[1] - a[1]), b[0] - a[0]);
  const dx = Math.cos(ang) * halfPx;
  const dy = Math.sin(ang) * halfPx;
  const hingeDirection = o.flip_hinge ? -1 : 1;
  const swingSign = o.flip_swing ? -1 : 1;
  const windowTick = Math.min(6, Math.max(3, scale * 0.08));
  // Null for the hinged operations, which draw a leaf plus a swing arc instead.
  const strokeGlyph = o.is_door ? doorStrokeGlyph({
    operation: operation as DoorOperation | undefined,
    center: [cx, cy], angleRadians: ang, operatingSign: swingSign,
    parkJambSign: hingeDirection, widthM: o.width_m, heightM: o.height_m,
    hostWallThicknessM: hostWallThicknessM(host.layers),
    sliding: o.sliding_door_dimensions, pixelsPerMeter: scale,
  }) : null;
  // A sliding pair draws its own frame and leaves, so no opening line runs through them.
  const framedSlider = operation === "slide" && !!strokeGlyph?.length;
  const swingGlyph = o.is_door && !strokeGlyph ? swingDoorGeometry({
    center: [cx, cy], angleRadians: ang, operatingSign: swingSign,
    hingeSign: hingeDirection, doubleSwing: operation === "double_swing",
    maximumOpeningDegrees: o.maximum_opening_degrees ?? 90,
    dimensions: swingDoorDimensions(o, hostWallThicknessM(host.layers)), pixelsPerMeter: scale,
  }) : null;
  const hitHalfDepth = hostWallThicknessM(host.layers) * scale / 2;
  const frameHitPoints = swingGlyph || framedSlider ? [
    [-halfPx, -hitHalfDepth], [halfPx, -hitHalfDepth],
    [halfPx, hitHalfDepth], [-halfPx, hitHalfDepth],
  ].map(([along, normal]) => doorSymbolPoint([cx, cy], ang, 1, along, normal)) : [];
  // A leafless walk-through hole: its jambs, never a window's sill line or sash.
  const passageGlyph = !o.is_door && o.is_passage
    ? passageStrokes([cx, cy], ang, o.width_m * scale, hitHalfDepth) : null;
  // Empty for a fixed (picture) unit and for an unknown operation: a sash tick is drawn
  // only when the catalog actually says the window opens.
  const sashGlyph = o.is_door || passageGlyph ? [] : windowStrokeGlyph({
    operation: operation as WindowOperation | undefined,
    center: [cx, cy], angleRadians: ang, operatingSign: swingSign,
    parkJambSign: hingeDirection, widthM: o.width_m, pixelsPerMeter: scale,
  });
  // Press → drag vs. click discrimination (mirrors CanvasObjectFootprint): the ghost
  // preview only follows once the pointer has been captured AND moved past a small px
  // threshold, so a bare hover never drifts the symbol. A press that never crosses the
  // threshold is a click → select + open settings; one that does → commit the move.
  const downRef = useRef<Vec2 | null>(null);
  const movedRef = useRef(false);
  const [hovered, setHovered] = useState(false);
  const DRAG_THRESHOLD_PX = 4;
  return (
    <g onDoubleClick={() => !preview && canEditNow() && onEdit(o, [cx, cy])}
      onPointerEnter={() => setHovered(true)}
      onPointerLeave={() => setHovered(false)}
      onPointerDown={(event) => {
        if (preview || useStore.getState().tool !== "select") return;
        // Review: a tap selects (the inspector opens); no drag, no settings popover.
        if (!canEditNow()) { event.stopPropagation(); onSelect("opening", o.uid); return; }
        event.stopPropagation(); event.currentTarget.setPointerCapture(event.pointerId);
        downRef.current = [event.clientX, event.clientY];
        movedRef.current = false;
      }}
      onPointerMove={(event) => {
        if (preview || useStore.getState().tool !== "select") return;
        if (!event.currentTarget.hasPointerCapture(event.pointerId)) return;
        if (!movedRef.current && downRef.current &&
          Math.hypot(event.clientX - downRef.current[0], event.clientY - downRef.current[1]) < DRAG_THRESHOLD_PX) return;
        movedRef.current = true;
        onPreview?.(o, host, toWorld(event.clientX, event.clientY));
      }}
      onPointerUp={(event) => {
        if (preview || useStore.getState().tool !== "select") return;
        if (!event.currentTarget.hasPointerCapture(event.pointerId)) return;
        event.currentTarget.releasePointerCapture(event.pointerId);
        downRef.current = null;
        onPreviewEnd?.();
        if (movedRef.current) {
          const next = toWorld(event.clientX, event.clientY);
          if (Math.hypot(next[0] - center[0], next[1] - center[1]) > 0.001) onMove(o, host, next);
        } else {
          onSelect("opening", o.uid);
          onEdit(o, [cx, cy]);
        }
        movedRef.current = false;
      }}
      onPointerCancel={() => { if (!preview) { downRef.current = null; movedRef.current = false; onPreviewEnd?.(); } }}
      pointerEvents={preview ? "none" : undefined}
      opacity={preview ? .65 : 1}
      style={{ cursor: preview ? undefined : "pointer" }}>
      {frameHitPoints.length > 0 && <polygon points={frameHitPoints.map(point => point.join(",")).join(" ")}
        fill="transparent" pointerEvents={preview ? "none" : "all"} />}
      {!swingGlyph && !framedSlider && <>
        <line x1={cx - dx} y1={cy - dy} x2={cx + dx} y2={cy + dy}
          stroke={selected ? NORDIC_ACCENT : "var(--canvas-white)"} strokeWidth={selected ? 6 : 5} />
        {!passageGlyph && <line x1={cx - dx} y1={cy - dy} x2={cx + dx} y2={cy + dy}
          stroke={o.is_door ? "var(--canvas-wood)" : NORDIC_ACCENT} strokeWidth={2}
          strokeDasharray={o.is_door ? undefined : "3 2"} />}
      </>}
      {o.is_door ? (strokeGlyph ? <>
        {/* The non-swinging operations — overhead, bifold, slider, pocket — are pure
            stroke glyphs resolved by the shared symbol module, arc-free by construction. */}
        {strokeGlyph.map((stroke, index) => (
          <polyline key={index} points={stroke.points.map((point) => point.join(",")).join(" ")}
            fill="none" stroke={selected && framedSlider ? NORDIC_ACCENT : "var(--canvas-wood)"}
            strokeWidth={stroke.dashed ? 1 : 1.5}
            strokeDasharray={stroke.dashed ? "4 3" : undefined} />
        ))}
      </> : <>
        {swingGlyph && [...swingGlyph.jambs, ...swingGlyph.leaves].map((points, index) => (
          <polyline key={index} points={points.map(point => point.join(",")).join(" ")}
            fill="none" stroke={selected ? NORDIC_ACCENT : "var(--canvas-wood)"} strokeWidth={1.5} />
        ))}
        {swingGlyph?.arcs.map((arc, index) => (
          <path key={index}
            d={`M ${arc.closedTip.join(" ")} A ${arc.radius} ${arc.radius} 0 0 ${arc.sweepFlag} ${arc.openTip.join(" ")}`}
            fill="none" stroke="var(--canvas-wood)" strokeWidth={1} />
        ))}
      </>) : passageGlyph ? passageGlyph.map((stroke, index) => (
        <polyline key={index} points={stroke.points.map((point) => point.join(",")).join(" ")}
          fill="none" stroke={selected ? NORDIC_ACCENT : "var(--canvas-wood)"} strokeWidth={1.5} />
      )) : <>
        <line x1={cx - dx} y1={cy - dy} x2={cx + dx} y2={cy + dy}
          stroke={NORDIC_ACCENT} strokeWidth={3} />
        <line x1={cx - Math.sin(ang) * windowTick} y1={cy + Math.cos(ang) * windowTick}
          x2={cx + Math.sin(ang) * windowTick} y2={cy - Math.cos(ang) * windowTick}
          stroke="var(--canvas-white)" strokeWidth={1.2} />
        {/* Sash notation — a casement tick, an awning chevron, a hung check-rail or a
            slider track. A fixed unit contributes nothing here, which is precisely how a
            picture window reads as one: the plain sill/head line above and no hardware. */}
        {sashGlyph.map((stroke, index) => (
          <polyline key={index} points={stroke.points.map((point) => point.join(",")).join(" ")}
            fill="none" stroke={NORDIC_ACCENT} strokeWidth={stroke.dashed ? 1 : 1.5}
            strokeDasharray={stroke.dashed ? "4 3" : undefined} />
        ))}
        {(labelMode === "all" || selected || (labelMode === "hover" && hovered)) &&
        <PlanLabel>
          <text x={cx - Math.sin(ang) * 14} y={cy + Math.cos(ang) * 14} textAnchor="middle"
            fill={NORDIC_ACCENT} fontSize={9} fontWeight={700}
            style={PLAN_TEXT_HALO}>{o.tag}</text>
        </PlanLabel>}
      </>}
      {selected && <circle cx={cx} cy={cy} r={5} fill={NORDIC_ACCENT} />}
      {preview && <circle cx={cx} cy={cy} r={Math.max(6, scale * .08)} fill="none"
        stroke={preview === "valid" ? "var(--success)" : "var(--error)"} strokeWidth={2} />}
    </g>
  );
});

export const StairShape = memo(function StairShape({ stair, project, selected, hovered, labelMode = "all", onSelect, onHover }: {
  stair: Stair;
  project: (p: Vec2) => Vec2;
  selected: boolean;
  hovered: boolean;
  // "UP n R" is a label like any other — the Views toggle governs it too.
  labelMode?: LabelMode;
  onSelect: (kind: Selection["kind"], uid: string) => void;
  onHover: (uid: string | null) => void;
}) {
  if (stair.outline.length < 3) return null;
  const outline = stair.outline.map(project).map((point) => point.join(",")).join(" ");
  const xs = stair.outline.map((point) => point[0]);
  const ys = stair.outline.map((point) => point[1]);
  const minX = Math.min(...xs); const maxX = Math.max(...xs);
  const minY = Math.min(...ys); const maxY = Math.max(...ys);
  const start: Vec2 = stair.run_direction === "x"
    ? [minX, (minY + maxY) / 2] : [(minX + maxX) / 2, minY];
  const end: Vec2 = stair.run_direction === "x"
    ? [maxX, (minY + maxY) / 2] : [(minX + maxX) / 2, maxY];
  const [directionStart, directionEnd] = stair.run_reversed ? [end, start] : [start, end];
  const [labelX, labelY] = project([(minX + maxX) / 2, (minY + maxY) / 2]);
  const stroke = selected ? NORDIC_ACCENT : hovered ? NORDIC_INK : "var(--canvas-wood)";
  const [arrowStartX, arrowStartY] = project(directionStart);
  const [arrowEndX, arrowEndY] = project(directionEnd);
  return <g onClick={() => onSelect("stair", stair.uid)}
    onPointerEnter={() => onHover(stair.uid)} onPointerLeave={() => onHover(null)}
    style={{ cursor: "pointer" }}>
    <polygon points={outline} fill="var(--canvas-wood-soft)" stroke={stroke}
      strokeWidth={selected ? 2.5 : 1.25} />
    {stair.members.filter((member) => (member.category === "tread" || member.category === "winder" || member.category === "landing")
      // A vertical member (landing post / newel) is a point in plan, not a line.
      && (member.p0[0] !== member.p1[0] || member.p0[1] !== member.p1[1])).map((member) => {
      if (member.plan_outline && member.plan_outline.length >= 3) {
        return <polygon key={member.key} points={member.plan_outline.map(project).map((point) => point.join(",")).join(" ")}
          fill="none" stroke={stroke} strokeWidth={1} />;
      }
      if (member.category === "landing") {
        // A landing's symbol is its outline, not its axis: the deck member is a board
        // with a width, and one centreline down the middle of a platform is the "weird
        // split on the landing" the engine emitter already fixed (_member_footprint).
        return <polygon key={member.key}
          points={memberFootprint(member).map(project).map((point) => point.join(",")).join(" ")}
          fill="none" stroke={stroke} strokeWidth={1} />;
      }
      // A tread's mark is its riser face (going * i), not its board centreline — the
      // centreline sits half a going past the riser, which made uniform flights read as
      // unevenly stepped at both ends. The engine emitter draws the same line.
      const [a, b] = member.riser_line ?? [member.p0, member.p1];
      const [x0, y0] = project(a); const [x1, y1] = project(b);
      return <line key={member.key} x1={x0} y1={y0} x2={x1} y2={y1} stroke={stroke} strokeWidth={1} />;
    })}
    {stair.layout !== "spiral" && <line x1={arrowStartX} y1={arrowStartY} x2={arrowEndX} y2={arrowEndY} stroke={stroke}
      strokeWidth={1.5} markerEnd="url(#stair-arrow)" />}
    {(labelMode === "all" || selected || (labelMode === "hover" && hovered)) &&
    <PlanLabel>
      <text x={labelX} y={labelY - 5} textAnchor="middle" fontSize={10} fill={stroke}
        style={PLAN_TEXT_HALO}>UP {stair.riser_count} R</text>
    </PlanLabel>}
  </g>;
});
