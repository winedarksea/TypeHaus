// Non-element SVG layers of the floorplan: resolved slab outlines, the plain node dots and
// their heal affordance, the clickable diagnostic markers, the wall tool's draft rubber-band
// and snap indicator, and the DOCUMENT workspace's detail (D-tag) markers. Split from
// components/Canvas2D.tsx — each layer is a pure projection of model + gesture state handed
// in as props; no store subscriptions live here.
//
// Every layer but WallDraftLayer is memo()'d: their inputs are the storey memos in
// useStoreySlice.ts and the stable callbacks in useCanvasInteractions.ts, so a hover or a
// selection change re-renders Canvas2D without redrawing any of them. WallDraftLayer is left
// plain on purpose — its props are the live rubber-band, which changes on every pointer move,
// so a comparator would only add work.
import { memo, useMemo, useState } from "react";
import type { PreviewGeometry } from "../../engine/EngineClient";
import { projectedExtentPx, spaceLabel, spaceLabelLineBudget } from "../../model/spaceLabels";
import type { Model, Room, Solid, Vec2, Wall } from "../../model/types";
import { nameFitsRoom, nameLabelBox, placeLabels } from "../../model/roomLabelPlacement";
import {
  formatFtIn, normalizeRect, snapWorld, type Node as GeoNode,
} from "../../model/geometry";
import { NORDIC_ACCENT, NORDIC_INK, NORDIC_LINE } from "../../nordic/palette";
import { PLAN_TEXT_HALO, PlanLabel } from "./PlanLabelLayer";
import { collinearAt } from "./PlanChrome";
import type { LabelMode } from "../../state/vocabulary";
import type { MeasureDraft, RoomRectDraft, RubberBand, WallDraft } from "./canvasTypes";
import type { MeasurementPoint, MeasurementSnap } from "./measurement";

// Rooms (tinted fills, behind walls) — a live drag's preview cascades into neighboring
// rooms' clear-face polygons, matched by tag against the last preview. "all" labels every room,
// dropping lines from the bottom up (name → id → area) as space runs out; "hover" (shown as
// Auto) names the largest rooms that fit without colliding, more as the user zooms, and gives
// the hovered room its full label (→ model/roomLabelPlacement.ts).
export const RoomLayer = memo(function RoomLayer({ rooms, previewGeom, tool, labelMode, scale, project, onSelect }: {
  rooms: Room[];
  previewGeom: PreviewGeometry | null;
  tool: string;
  labelMode: LabelMode;
  /** px/m. Placement depends on zoom only, so a pan (a new `project`) reuses it. */
  scale: number;
  project: (p: Vec2) => Vec2;
  onSelect: (room: Room) => void;
}) {
  // Rooms are few (tens, not thousands), so one hovered-uid state for the whole layer is
  // cheaper than the store round-trip a shared hover would cost.
  const [hoveredUid, setHoveredUid] = useState<string | null>(null);
  // Laid out in a pan-free frame (world × scale, y down); only the draw below translates.
  const { drawn, autoNamed } = useMemo(() => {
    const drawn = rooms.map((r) => {
      const clearFace = previewGeom?.rooms.find((x) => x.tag === r.tag)?.clear_face ?? r.clear_face;
      const centroid: Vec2 = clearFace.length ? [
        clearFace.reduce((sum, point) => sum + point[0], 0) / clearFace.length,
        clearFace.reduce((sum, point) => sum + point[1], 0) / clearFace.length,
      ] : [0, 0];
      const extent = projectedExtentPx(clearFace, ([x, y]) => [x * scale, -y * scale]);
      return { r, clearFace, label: spaceLabel(r), extent, centroid };
    });
    const autoNamed = labelMode === "hover" ? placeLabels(drawn
      .filter((d) => d.clearFace.length > 0 && d.r.uid !== hoveredUid
        && nameFitsRoom(d.label.name, d.extent[0], d.extent[1]))
      .map((d) => ({ key: d.r.uid, priority: d.extent[0] * d.extent[1],
        box: nameLabelBox(d.label.name, d.centroid[0] * scale, -d.centroid[1] * scale) }))) : null;
    return { drawn, autoNamed };
  }, [rooms, previewGeom, labelMode, hoveredUid, scale]);
  return (
    <>
      {drawn.map(({ r, clearFace, label, extent, centroid }) => {
        const [x, y] = project(centroid);
        const full = labelMode === "all" || (labelMode === "hover" && hoveredUid === r.uid);
        const nameOnly = !full && autoNamed?.has(r.uid);
        // Name (occupancy) on top, then the id a plan edit references, then area.
        const lines = full ? spaceLabelLineBudget(extent[0], extent[1]) : 0;
        return (
          <g key={r.uid} onClick={() => tool === "select" && onSelect(r)}
            onPointerEnter={() => labelMode === "hover" && setHoveredUid(r.uid)}
            onPointerLeave={() => labelMode === "hover" && setHoveredUid((uid) => uid === r.uid ? null : uid)}
            style={{ cursor: tool === "select" ? "pointer" : undefined }}>
            <polygon points={clearFace.map(project).map((p) => p.join(",")).join(" ")}
              fill="var(--canvas-selection)" stroke="none" />
            {nameOnly && <PlanLabel><text x={x} y={y + 4} textAnchor="middle" pointerEvents="none"
              fill="var(--canvas-ink)" fontSize={12} fontWeight={700} style={PLAN_TEXT_HALO}>
              {label.name}</text></PlanLabel>}
            {lines > 0 && <PlanLabel><text x={x} y={y - (lines - 1) * 7} textAnchor="middle" pointerEvents="none"
              fill="var(--canvas-ink)" fontSize={12} fontWeight={700} style={PLAN_TEXT_HALO}>
              <tspan x={x}>{lines >= 2 ? label.name : label.id}</tspan>
              {lines >= 2 && (
                <tspan x={x} dy={14} fontSize={10} fontWeight={600} className="space-label-id">
                  {label.id}
                </tspan>
              )}
              {lines >= 3 && (
                <tspan x={x} dy={13} fontSize={10} fontWeight={500}>{label.area}</tspan>
              )}
            </text></PlanLabel>}
          </g>
        );
      })}
    </>
  );
});

// Resolved slabs on the active storey, drawn under the rooms the way the sheet emitters draw
// them (emit/draw/foundationplan.py::_emit_slabs): the plan outline as a concrete-toned edge
// with a whisper of fill, and every void (a stairwell, a sump pit) as a dashed inner ring.
// Purely graphical — slabs are derived geometry, selected and inspected in 3D, so the layer
// never intercepts the plan's pointer gestures.
export const SlabOutlines = memo(function SlabOutlines({ slabs, project }: {
  slabs: Solid[];
  project: (p: Vec2) => Vec2;
}) {
  const ring = (outline: Vec2[]) => outline.map(project).map((p) => p.join(",")).join(" ");
  return (
    <g pointerEvents="none">
      {slabs.map((slab) => (
        <g key={slab.uid}>
          <polygon points={ring(slab.outline)} fill="var(--material-concrete)"
            fillOpacity={0.12} stroke="var(--material-concrete)" strokeWidth={1.5} />
          {(slab.voids ?? []).filter((v) => v.length >= 3).map((v, i) => (
            <polygon key={i} points={ring(v)} fill="var(--bg)" fillOpacity={0.6}
              stroke="var(--material-concrete)" strokeWidth={1} strokeDasharray="5 3" />
          ))}
        </g>
      ))}
    </g>
  );
});

// Cast grade beams: buried below the cut, so a dashed hidden outline and never a wall
// (the sheet mirror is emit/draw/floorplan.py::_emit_grade_beams).
export const GradeBeamOutlines = memo(function GradeBeamOutlines({ beams, project }: {
  beams: Solid[];
  project: (p: Vec2) => Vec2;
}) {
  return (
    <g pointerEvents="none">
      {beams.map((beam) => (
        <polygon key={beam.uid} points={beam.outline.map(project).map((p) => p.join(",")).join(" ")}
          fill="none" stroke="var(--material-concrete)" strokeWidth={1.25} strokeDasharray="6 4">
          <title>{`Grade beam ${beam.tag} (below)`}</title>
        </polygon>
      ))}
    </g>
  );
});

// Guards and handrails on the active storey. A railing's frame resolves to one solid per post
// and per rail (engine resolve/railings/frame.py), and each is drawn as its own plan outline:
// a post reads at its true section, a rail as the 1 1/2" band it sweeps along the path. That
// band is the line down the guard, so an open well edge and a guarded one read differently.
// The infill is filtered out upstream in useStoreySlice, where the reasoning lives.
//
// `rail_count` rails share one footprint (they are stacked in Z, which plan cannot show), so
// coincident outlines are drawn once. Graphical only, like SlabOutlines: a railing is derived
// geometry and is selected in 3D, so the layer never takes the plan's pointer gestures.
export const RailingOutlines = memo(function RailingOutlines({ railings, project }: {
  railings: Solid[];
  project: (p: Vec2) => Vec2;
}) {
  const seen = new Set<string>();
  return (
    <g pointerEvents="none">
      {railings.map((railing) => {
        const points = railing.outline.map(project).map((p) => p.join(",")).join(" ");
        if (seen.has(points)) return null;
        seen.add(points);
        return <polygon key={railing.uid} points={points} fill="var(--material-metal)"
          fillOpacity={0.35} stroke="var(--material-metal)" strokeWidth={1.25} />;
      })}
    </g>
  );
});

// Sump pits on the active storey. A sump resolves to its own standalone solid rather than a
// void carved into a slab (resolve/accessories.py::_resolve_sump) — the "dashed inner ring"
// this comment block on SlabOutlines advertises never actually fires for one — so it gets its
// own small dashed-square glyph in the same visual language instead. Color matches the
// generated `vocabulary.json` solidColors.sump entry, so the plan and the 3D basin agree.
export const SumpOutlines = memo(function SumpOutlines({ sumps, project }: {
  sumps: Solid[];
  project: (p: Vec2) => Vec2;
}) {
  return (
    <g pointerEvents="none">
      {sumps.map((sump) => (
        <polygon key={sump.uid} points={sump.outline.map(project).map((p) => p.join(",")).join(" ")}
          fill="#4c5257" fillOpacity={0.3} stroke="#4c5257" strokeWidth={1.25} strokeDasharray="4 3" />
      ))}
    </g>
  );
});

// Plain nodes; heal affordance on collinear 2-wall joints (select tool).
export const PlanNodesLayer = memo(function PlanNodesLayer({ nodes, openEnds, model, tool, editable, project, nearestNodeTag, onHeal }: {
  nodes: Map<string, GeoNode>;
  openEnds: Set<string>;
  model: Model;
  tool: string;
  project: (p: Vec2) => Vec2;
  nearestNodeTag: (p: Vec2) => string | null;
  onHeal: (tag: string) => void;
  /** Healing a joint is a write: Edit mode only. */
  editable: boolean;
}) {
  const pinned = new Set((model.nodes ?? []).filter((n) => n.anchored).map((n) => n.tag));
  return (
    <>
      {[...nodes.values()].filter((n) => !openEnds.has(n.id)).map((n) => {
        const [x, y] = project(n.p);
        const tag = tool === "select" || pinned.size ? nearestNodeTag(n.p) : null;
        if (tag && pinned.has(tag)) {
          return <rect key={n.id} x={x - 4.5} y={y - 4.5} width={9} height={9} fill={NORDIC_LINE}
            pointerEvents="none"><title>Pinned node {tag}</title></rect>;
        }
        const healable = editable && tool === "select" && n.walls.length === 2 && collinearAt(n, model);
        return (
          <g key={n.id}>
            <circle
              cx={x} cy={y} r={healable ? 6 : 3.5}
              fill={healable ? NORDIC_ACCENT : NORDIC_LINE}
              opacity={healable ? 0.85 : 0.5}
              style={{ cursor: healable ? "pointer" : "default" }}
              onClick={healable && tag ? () => onHeal(tag) : undefined}
            />
            {healable && <title>Heal joint</title>}
          </g>
        );
      })}
    </>
  );
});

// Diagnostic markers live in their own module (shapes, labels, overview clustering).
export { WarningMarkerLayer } from "./WarningMarkerLayer";

// Wall draft (start marker + rubber band + live length) and the snap indicator for the wall
// tool's next click.
export function WallDraftLayer({ draft, rubber, cursor, snapNodes, tolM, gridM, project }: {
  draft: WallDraft | null;
  rubber: RubberBand | null;
  cursor: Vec2 | null;
  snapNodes: Map<string, GeoNode>;
  tolM: number;
  gridM: number | null;
  project: (p: Vec2) => Vec2;
}) {
  return (
    <>
      {draft && (() => {
        const [sx, sy] = project(draft.start);
        const end = rubber?.end ?? draft.start;
        const [ex, ey] = project(end);
        const [mx, my] = [(sx + ex) / 2, (sy + ey) / 2];
        return (
          <g pointerEvents="none">
            <line x1={sx} y1={sy} x2={ex} y2={ey} stroke={NORDIC_ACCENT} strokeWidth={2}
              strokeDasharray="6 4" />
            <circle cx={sx} cy={sy} r={5} fill={NORDIC_ACCENT} />
            <circle cx={ex} cy={ey} r={5} fill="var(--canvas-white)" stroke={NORDIC_ACCENT} strokeWidth={2} />
            {rubber && rubber.len > 0.01 && (
              <text x={mx} y={my - 8} fill={NORDIC_INK} fontSize={12} textAnchor="middle"
                style={{ paintOrder: "stroke" }} stroke="var(--canvas-white)" strokeWidth={3}>
                {formatFtIn(rubber.len)}
              </text>
            )}
          </g>
        );
      })()}
      {cursor && (() => {
        const snap = snapWorld(cursor, snapNodes, tolM, gridM);
        if (!snap.nodeId && !gridM) return null;
        const [x, y] = project(snap.point);
        return <circle cx={x} cy={y} r={snap.nodeId ? 7 : 4} fill="none"
          stroke={snap.nodeId ? "var(--error)" : NORDIC_ACCENT} strokeWidth={1.5} pointerEvents="none" />;
      })()}
    </>
  );
}

// Detail markers (Phase 8): D-tags at junctions, shown in the DOCUMENT workspace.
export const DetailMarkerLayer = memo(function DetailMarkerLayer({ model, activeStorey, project, onSelectWall }: {
  model: Model;
  activeStorey: string | null;
  project: (p: Vec2) => Vec2;
  onSelectWall: (wall: Wall) => void;
}) {
  return (
    <>
      {(model.conditions ?? []).map((c, i) => {
        const wall = model.walls.find((w) => c.elements.includes(w.tag) && w.storey === activeStorey);
        if (!wall) return null;
        const mid: Vec2 = [(wall.axis[0][0] + wall.axis[1][0]) / 2, (wall.axis[0][1] + wall.axis[1][1]) / 2];
        const [x, y] = project(mid);
        return (
          <g key={`detail-${c.key}`} pointerEvents="auto" style={{ cursor: "pointer" }}
            onClick={() => onSelectWall(wall)}>
            <circle cx={x} cy={y} r={9} fill="var(--canvas-white)" stroke={NORDIC_ACCENT} strokeWidth={1.5} />
            <text x={x} y={y + 3} fill={NORDIC_ACCENT} fontSize={9} textAnchor="middle" fontWeight={700}>
              D{i + 1}
            </text>
          </g>
        );
      })}
    </>
  );
});

// The measure tape: a scratch two-tap segment with a dual-unit readout, never written back.
// The room tool's rectangle in progress: dashed outline from the first corner to `end` (the
// snapped cursor) with a `w × h` readout. Plain, like WallDraftLayer: it moves with the pointer.
export function RoomRectDraftLayer({ draft, end, project }: {
  draft: RoomRectDraft;
  end: Vec2;
  project: (p: Vec2) => Vec2;
}) {
  const { min, max, w, h } = normalizeRect(draft.start, end);
  const [x0, y0] = project(min);
  const [x1, y1] = project(max);
  const [sx, sy] = project(draft.start);
  return (
    <g pointerEvents="none">
      <rect x={Math.min(x0, x1)} y={Math.min(y0, y1)} width={Math.abs(x1 - x0)} height={Math.abs(y1 - y0)}
        fill={NORDIC_ACCENT} fillOpacity={0.08} stroke={NORDIC_ACCENT} strokeWidth={2} strokeDasharray="6 4" />
      <circle cx={sx} cy={sy} r={5} fill={NORDIC_ACCENT} />
      {w > 0.01 && h > 0.01 && (
        <text x={(x0 + x1) / 2} y={(y0 + y1) / 2} fill={NORDIC_INK} fontSize={12} textAnchor="middle"
          dominantBaseline="middle" style={{ paintOrder: "stroke" }} stroke="var(--canvas-white)" strokeWidth={3}>
          {`${formatFtIn(w)} × ${formatFtIn(h)}`}
        </text>
      )}
    </g>
  );
}

// Endpoint feedback: a node snap is a filled accent square, a grid snap a ringed cross, a free
// point a plain ring — so a reader can tell a corner-to-corner figure from an eyeballed one.
function TapeEnd({ point, snap, project }: { point: Vec2; snap?: MeasurementSnap; project: (p: Vec2) => Vec2 }) {
  const [x, y] = project(point);
  if (snap === "node") {
    return <rect x={x - 5} y={y - 5} width={10} height={10} fill={NORDIC_ACCENT}
      stroke="var(--canvas-white)" strokeWidth={1.5} />;
  }
  return <>
    <circle cx={x} cy={y} r={snap === "grid" ? 6 : 4} fill="var(--canvas-white)"
      stroke="var(--canvas-ink)" strokeWidth={1.5} />
    {snap === "grid" && <path d={`M ${x - 4} ${y} H ${x + 4} M ${x} ${y - 4} V ${y + 4}`}
      stroke="var(--canvas-ink)" strokeWidth={1} />}
  </>;
}

export function MeasurementTargetLayer({ target, project }: { target: MeasurementPoint; project: (p: Vec2) => Vec2 }) {
  return <g pointerEvents="none"><TapeEnd point={target.point} snap={target.snap} project={project} /></g>;
}

export function MeasureTapeLayer({ measure, end, endSnap, project }: {
  measure: MeasureDraft;
  end: Vec2;
  endSnap?: MeasurementSnap;
  project: (p: Vec2) => Vec2;
}) {
  const [sx, sy] = project(measure.start);
  const [ex, ey] = project(end);
  const d_m = Math.hypot(end[0] - measure.start[0], end[1] - measure.start[1]);
  return (
    <g pointerEvents="none" aria-label="Measurement">
      <line x1={sx} y1={sy} x2={ex} y2={ey} stroke="var(--canvas-ink)" strokeWidth={1.5}
        strokeDasharray={measure.end ? undefined : "5 4"} />
      <TapeEnd point={measure.start} snap={measure.startSnap} project={project} />
      <TapeEnd point={end} snap={endSnap} project={project} />
      {d_m > 0.001 && (
        <text x={(sx + ex) / 2} y={(sy + ey) / 2 - 8} fill="var(--canvas-ink)" fontSize={12}
          textAnchor="middle" style={{ paintOrder: "stroke" }}
          stroke="var(--canvas-white)" strokeWidth={3}>
          {`${formatFtIn(d_m)} / ${d_m.toFixed(2)} m`}
        </text>
      )}
    </g>
  );
}
