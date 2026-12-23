// What a tap means under each tool: the Canvas2D tap dispatcher, split out along its
// documented seam. Pure dispatch — every commit and every piece of gesture state is handed
// in through `TapDeps`, so this module owns the routing (marker > wall > stair under the
// select tool; snap/ortho under the wall and measure tools; placement popovers; the dimension
// pick) and nothing else.
import { resolveMeasurement } from "./measurement";
import type { MutableRefObject } from "react";
import type { PlanWarningMarker } from "../../model/planWarnings";
import type { Stair, Vec2, Wall } from "../../model/types";
import type { Node as GeoNode } from "../../model/geometry";
import { nearestWallHit, orthoLock, snapWorld } from "../../model/geometry";
import type { RoomMode, Selection, Tool } from "../../state/vocabulary";
import { EDIT_NEEDS_LOCAL } from "../../state/editMode";
import { pointInPolygon } from "./OpeningShapes";
import {
  HIT_PX, WARNING_MARKER_HIT_PX,
  type DoorPopup, type MeasureDraft, type Placement, type RoomRectDraft, type WallDraft,
} from "./canvasTypes";

export interface TapDeps {
  tool: Tool;
  offline: boolean;
  canEdit: boolean; // Edit mode (state/editMode.ts); setTool already refuses, this is the backstop
  scale: number; // view.scale, for screen-px hit tests
  placement: Placement | null;
  draft: WallDraft | null;
  measure: MeasureDraft | null;
  measurementSnappingEnabled: boolean;
  shiftRef: MutableRefObject<boolean>;
  wallsOnStorey: Wall[];
  stairsOnStorey: Stair[];
  warningMarkers: PlanWarningMarker[];
  snapNodes: Map<string, GeoNode>;
  tolM: number;
  gridM: number | null;
  activeStorey: string | null;
  project: (p: Vec2) => Vec2;
  select: (kind: Selection["kind"], uid: string | null) => void;
  toast: (message: string, kind?: "info" | "error") => void;
  setPlacement: (placement: Placement | null) => void;
  setDraft: (draft: WallDraft | null) => void;
  setMeasure: (measure: MeasureDraft | null) => void;
  setDimWall: (wall: Wall | null) => void;
  setWarningPopup: (popup: { marker: PlanWarningMarker; screen: Vec2 } | null) => void;
  setDoorPopup: (popup: DoorPopup | null) => void;
  setWindowPopup: (popup: DoorPopup | null) => void;
  commitWall: (start: Vec2, end: Vec2) => Promise<void>;
  commitStair: (seed: Vec2) => Promise<void>;
  // The Place tool: the armed catalog type, the tap commit, and the catalog to open when
  // nothing is armed yet.
  placementType: string | null;
  commitPlaceable: (world: Vec2) => Promise<void>;
  openPlacementCatalog: () => void;
  // The Room tool: rect mode draws two snapped corners; claim mode opens the seed popover.
  roomMode: RoomMode;
  roomDraft: RoomRectDraft | null;
  setRoomDraft: (draft: RoomRectDraft | null) => void;
  commitRoomRect: (a: Vec2, b: Vec2) => Promise<void>;
}

export function dispatchTap(deps: TapDeps, world: Vec2, screen: Vec2): void {
  const {
    tool, offline, canEdit, scale, placement, draft, measure, measurementSnappingEnabled, shiftRef, wallsOnStorey, stairsOnStorey,
    warningMarkers, snapNodes, tolM, gridM, activeStorey, project, select, toast,
    setPlacement, setDraft, setMeasure, setDimWall, setWarningPopup,
    setDoorPopup, setWindowPopup, commitWall, commitStair, placementType, commitPlaceable,
    openPlacementCatalog, roomMode, roomDraft, setRoomDraft, commitRoomRect,
  } = deps;
  if (placement) { setPlacement(null); return; }
  // Measure is read-only (nothing is journaled), so it survives offline and outside Edit
  // alongside select; every other tool authors and needs both.
  if (tool !== "select" && tool !== "measure") {
    if (offline) { toast(EDIT_NEEDS_LOCAL, "info"); return; }
    if (!canEdit) { toast("Turn on Edit to use this tool", "error"); return; }
  }
  switch (tool) {
    case "select": {
      // Diagnostic markers win the tap. They sit on top of the walls they annotate, and the
      // whole point of them is to be answerable — resolving them here (rather than trusting
      // the per-<g> click) is what actually makes them clickable under pointer capture.
      const markerHit = warningMarkers.find((marker) => {
        const [mx, my] = project(marker.position);
        return Math.hypot(mx - screen[0], my - screen[1]) <= WARNING_MARKER_HIT_PX;
      });
      if (markerHit) {
        setWarningPopup({ marker: markerHit, screen });
        break;
      }
      setWarningPopup(null);
      // Resolve wall taps here instead of relying solely on SVG click bubbling. Pointer
      // capture keeps pan/touch gestures reliable, but can make child click delivery vary
      // across browsers and installed-PWA shells.
      const hit = nearestWallHit(wallsOnStorey, world);
      if (hit && hit.dist_m * scale < HIT_PX) {
        select("wall", hit.wall.uid);
      } else {
        // Pointer capture on the viewport keeps pan/touch reliable but swallows the
        // per-<g> click on filled shapes, so stairs (unlike rooms/placeables, which run
        // their own onPointerDown) must be resolved here by containment.
        const stairHit = stairsOnStorey.find((stair) => pointInPolygon(world, stair.outline));
        if (stairHit) {
          select("stair", stairHit.uid);
          setDoorPopup(null);
          setWindowPopup(null);
        } else {
          select(null, null);
          setDoorPopup(null);
          setWindowPopup(null);
        }
      }
      break;
    }
    case "wall": {
      const snap = snapWorld(world, snapNodes, tolM, gridM);
      if (!draft) {
        setDraft({ start: snap.point, startNode: snap.nodeId });
      } else {
        const end = shiftRef.current ? orthoLock(draft.start, snap.point) : snap.point;
        void commitWall(draft.start, end);
      }
      break;
    }
    case "opening": {
      const hit = nearestWallHit(wallsOnStorey, world);
      if (hit && hit.dist_m * scale < HIT_PX) {
        const [sx, sy] = project(hit.point);
        setPlacement({ kind: "opening", screen: [sx, sy], wall: hit.wall, along_m: hit.along_m });
      } else {
        toast("Tap on a wall to place an opening", "error");
      }
      break;
    }
    case "placeable": {
      if (!placementType) {
        toast("Choose a component to place", "info");
        openPlacementCatalog();
        break;
      }
      void commitPlaceable(world);
      break;
    }
    case "room": {
      if (roomMode === "rect") {
        const corner = snapWorld(world, snapNodes, tolM, gridM).point;
        if (!roomDraft) {
          setRoomDraft({ start: corner });
        } else {
          setRoomDraft(null);
          void commitRoomRect(roomDraft.start, corner);
        }
        break;
      }
      const [sx, sy] = project(world);
      setPlacement({ kind: "room", screen: [sx, sy], seed: world });
      break;
    }
    case "stair": {
      if (!activeStorey) { toast("Pick a storey first", "error"); return; }
      void commitStair(world);
      break;
    }
    case "dimension": {
      const hit = nearestWallHit(wallsOnStorey, world);
      if (hit && hit.dist_m * scale < HIT_PX) {
        select("wall", hit.wall.uid);
        setDimWall(hit.wall);
      }
      break;
    }
    case "measure": {
      const start = measure && !measure.end ? measure.start : null;
      const { point, snap } = resolveMeasurement(world, {
        snappingEnabled: measurementSnappingEnabled, nodes: snapNodes, toleranceM: tolM,
        gridM, start, shiftPressed: shiftRef.current,
      });
      setMeasure(start ? { ...measure!, end: point, endSnap: snap } : { start: point, end: null, startSnap: snap });
      break;
    }
  }
}
