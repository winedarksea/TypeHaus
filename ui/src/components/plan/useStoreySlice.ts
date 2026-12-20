// The active-storey slice of the model: every memoized derivation the SVG floorplan draws
// from, plus the plan-warning marker set and the node/file lookups the macros need. Split
// from components/Canvas2D.tsx along its documented seam — everything here is a pure
// function of (model, activeStorey, view scale); no gesture state, no popovers.
import { useCallback, useMemo } from "react";
import type { CanvasObjectType, Model, PlanNode, Solid, Stair, Vec2, Wall } from "../../model/types";
import {
  junctionDiagnosticMarkers,
  openEndMarker,
  type PlanWarningMarker,
} from "../../model/planWarnings";
import { defaultWallAssembly, deriveNodes, type Node as GeoNode } from "../../model/geometry";
import { openEndKeys } from "./PlanChrome";
import { storeysAtDatum } from "../../model/levels";

export interface StoreySlice {
  wallsOnStorey: Wall[];
  nodes: Map<string, GeoNode>;
  openEnds: Set<string>;
  storeyNodes: PlanNode[];
  stairsOnStorey: Stair[];
  slabsOnStorey: Solid[];
  railingsOnStorey: Solid[];
  sumpsOnStorey: Solid[];
  gradeBeamsOnStorey: Solid[];
  snapNodes: Map<string, GeoNode>;
  defaultAssembly: string;
  serviceOptions: string[];
  canvasTypes: Map<string, CanvasObjectType>;
  warningMarkers: PlanWarningMarker[];
  nearestNodeTag: (p: Vec2) => string | null;
  storeyHintFile: () => string | undefined;
}

export function useStoreySlice(model: Model, activeStorey: string | null, tolM: number): StoreySlice {
  // The LEVEL, not the storey: a plan is a horizontal cut, and the cut at 0'-0" crosses the
  // house's main floor, the garage deck, the porch and the north entry. Filtering on the one
  // tag drew a main floor with no porch on it (→ model/levels.ts). `activeStorey` stays a
  // single tag because it is also the authoring target — where a drawn wall is filed.
  const here = useMemo(() => storeysAtDatum(model, activeStorey), [model, activeStorey]);
  const onLevel = useMemo(
    () => (storey: string | null | undefined) => !here || (storey != null && here.has(storey)),
    [here],
  );
  const wallsOnStorey = useMemo(
    // A dormer's walls stand on the roof deck, above any floor plan's cut.
    () => model.walls.filter((w) => onLevel(w.storey) && !w.on_roof_deck),
    [model.walls, onLevel],
  );
  // Node markers are view-local: deriving them from every storey makes unrelated
  // endpoints appear on the active floorplan when storeys share coordinates.
  const nodes = useMemo(() => deriveNodes(wallsOnStorey), [wallsOnStorey]);
  const openEnds = useMemo(() => openEndKeys(wallsOnStorey), [wallsOnStorey]);
  // Authored nodes on the active storey → the snap/heal/stretch vocabulary (addressed by tag).
  const storeyNodes = useMemo(
    () => (model.nodes ?? []).filter((n) => onLevel(n.storey)),
    [model.nodes, onLevel],
  );
  const stairsOnStorey = useMemo(() => {
    const candidates = (model.stairs ?? [])
      .filter((stair) => onLevel(stair.storey) || onLevel(stair.to_storey))
      .sort((a, b) => Number(!onLevel(a.storey)) - Number(!onLevel(b.storey)) || a.uid.localeCompare(b.uid));
    const seenOutlines = new Set<string>();
    return candidates.filter((stair) => {
      const outlineKey = stair.outline.map(([x, y]) => `${x.toFixed(6)},${y.toFixed(6)}`).sort().join(";");
      if (seenOutlines.has(outlineKey)) return false;
      seenOutlines.add(outlineKey);
      return true;
    });
  }, [model.stairs, onLevel]);
  // Resolved slabs on the active storey, drawn as concrete outlines under the walls — the
  // plan's mirror of the sheet emitters' slab pass (emit/draw/foundationplan.py::_emit_slabs).
  const slabsOnStorey = useMemo(
    () => (model.solids ?? []).filter((solid) =>
      (solid.category === "slab" || solid.category.startsWith("slab_")) &&
      onLevel(solid.storey) && solid.outline.length >= 3),
    [model.solids, onLevel],
  );
  // Guards and handrails, drawn the way the sheet emitter draws them
  // (emit/draw/floorplan.py::_emit_railings): every post and rail as its own plan outline, so
  // a guarded well edge reads differently from an open one.
  //
  // `category === "railing"` is the FRAME only. Guard infill resolves to `railing_infill` /
  // `railing_glass` (engine resolve/railings/parts.py) and is excluded on purpose: at plan
  // scale a 3/4" picket is 0.016" of paper on a 0.10" pitch, so the balcony guard's 92
  // pickets read as a smudge down the guard line and swamp the rail band that carries the
  // meaning. A plan says *this edge is guarded*; what the infill IS belongs on the section,
  // which cuts every solid unfiltered. Keeping the filter on category also keeps this dedup
  // set at ~2 entries per railing instead of ~145.
  const railingsOnStorey = useMemo(
    () => (model.solids ?? []).filter((solid) => solid.category === "railing" &&
      onLevel(solid.storey) && solid.outline.length >= 3),
    [model.solids, onLevel],
  );
  // Sump pits, drawn on the same slab pass they sit in: a sump is a basin cast at the
  // storey's own elevation (resolve/accessories.py::_resolve_sump), not a buried run like
  // the rest of the "drainage" trade (drain tile, downspouts) that a horizontal cut through
  // the storey never crosses — so unlike those, it belongs in plan.
  const sumpsOnStorey = useMemo(
    () => (model.solids ?? []).filter((solid) => solid.category === "sump" &&
      onLevel(solid.storey) && solid.outline.length >= 3),
    [model.solids, onLevel],
  );
  // Cast beams (a buried grade beam): a "beam" solid the engine files under concrete.
  const gradeBeamsOnStorey = useMemo(
    () => (model.solids ?? []).filter((solid) => solid.category === "beam" &&
      (solid.trades ?? []).includes("concrete") && onLevel(solid.storey) &&
      solid.outline.length >= 3),
    [model.solids, onLevel],
  );
  const snapNodes = useMemo(() => {
    const m = new Map<string, GeoNode>();
    for (const n of storeyNodes) m.set(n.tag, { id: n.tag, p: [n.x_m, n.y_m], walls: [] });
    return m;
  }, [storeyNodes]);

  const defaultAssembly = useMemo(
    () => defaultWallAssembly(wallsOnStorey, activeStorey, model.catalog?.assemblies[0]?.tag),
    [wallsOnStorey, activeStorey, model.catalog]);

  const serviceOptions = useMemo(() => [...new Set((model.catalog?.canvas_object_types ?? [])
    .flatMap((type) => type.ports.map((port) => port.service)))].sort(), [model.catalog?.canvas_object_types]);
  const canvasTypes = useMemo(() => new Map((model.catalog?.canvas_object_types ?? [])
    .map((item) => [item.tag, item])), [model.catalog?.canvas_object_types]);

  // Every plan marker that carries a diagnostic: unjoined wall ends (derived from the drawn
  // wall graph, so the marker set matches exactly what the canvas paints) plus any junction the
  // resolver annotated. `tolM` is the same node tolerance the snap/heal affordances use.
  const warningMarkers = useMemo(() => {
    const wallByUid = new Map(wallsOnStorey.map((wall) => [wall.uid, wall]));
    return [
      ...[...nodes.values()].filter((node) => openEnds.has(node.id)).map((node) =>
        openEndMarker(model, activeStorey, node.p,
          node.walls.map((uid) => wallByUid.get(uid)).filter((wall): wall is Wall => wall != null),
          tolM)),
      ...junctionDiagnosticMarkers(model, activeStorey),
    ];
  }, [model, activeStorey, nodes, openEnds, wallsOnStorey, tolM]);

  const nearestNodeTag = useCallback((p: Vec2): string | null => {
    let best: string | null = null;
    let bestD = Infinity;
    for (const n of storeyNodes) {
      const d = Math.hypot(p[0] - n.x_m, p[1] - n.y_m);
      if (d < bestD) [best, bestD] = [n.tag, d];
    }
    return best;
  }, [storeyNodes]);

  const storeyHintFile = useCallback(
    // Only *editable* provenance may route adds — a params-generated node's file would
    // send the coordinator to a file writeback can't touch.
    //
    // Scoped to `activeStorey`, NOT to the level. The level is what gets *drawn*; this picks
    // the file a new element is *written* to, and the porch and the main floor are drawn
    // together but authored apart. Taking the level's first editable file would file a wall
    // drawn on the main floor into the court's source.
    () => storeyNodes.find((n) => n.storey === activeStorey && n.provenance?.editable)
      ?.provenance?.file
      ?? wallsOnStorey.find((w) => w.storey === activeStorey && w.provenance?.editable)
        ?.provenance?.file
      ?? storeyNodes.find((n) => n.provenance?.editable)?.provenance?.file
      ?? wallsOnStorey.find((w) => w.provenance?.editable)?.provenance?.file
      // An empty storey module (Add floor) has no element to read provenance from.
      ?? `plan/storeys/${activeStorey}.py`,
    [storeyNodes, wallsOnStorey, activeStorey],
  );

  return {
    wallsOnStorey, nodes, openEnds, storeyNodes, stairsOnStorey, slabsOnStorey, railingsOnStorey,
    sumpsOnStorey, gradeBeamsOnStorey,
    snapNodes,
    defaultAssembly, serviceOptions, canvasTypes, warningMarkers, nearestNodeTag, storeyHintFile,
  };
}
