// Builders for the resolver's *derived* geometry: concrete solids, a footing's gravel bedding,
// framed floors, roofs and stairs.
//
// Split out of components/Panel3D.tsx. What these five share is that none of them is authored
// — each is geometry the resolver computed from something else — so all of them extrude a
// resolved outline or lay out a member list, and none carries an editing path.
import * as THREE from "three";
import { createFloorDeckGeometry } from "../floorDeckGeometry";
import { createSurfaceMeshGeometry } from "../surfaceMesh";
import { createProfiledMetalSkinMaterial } from "../boardBattenMaterial";
import { createShingleMaterial, isLaminatedShingleFinish, shingleTileM } from "../shingleMaterial";
import { applySprayFoamUv, createSprayFoamMaterial, isSprayFoamFinish } from "../sprayFoamMaterial";
import { soffitPanelGeometry } from "./soffitPanels";
import type {
  Brace, Catalog, FinishPart, FootingBedding, Floor, Member, Paneling, Roof, Room, Solid,
  SoffitFraming, SolarPanel, Stair, Vec2,
} from "../../model/types";
import { layerTrades, memberTrades, primaryTrade, type VisibilityKey } from "../../model/tradeVisibility";
import type { Trade } from "../../state/vocabulary";
import {
  authoredAppearance, finishBaseColor, floorSurface, materialColor, type MaterialAppearance,
  type ResolvedNordicPalette,
} from "../../nordic/palette";
import {
  applyPerforatedMap, applyPerforatedUv, createStandingSeamMaterial, isPerforatedFinish,
  isStandingSeam,
  metalPanelProfileForFinish, SEAM_PROFILE, SURFACE_COATING_POLYGON_OFFSET,
} from "../materials";
import { applyTileUv, createTileMaterial, tileRepeatSizeM, tileStyleOrNull } from "../tileMaterial";
import { createMarbleMaterial, isVeinedMarble, MARBLE_TILE_M } from "../marbleMaterial";
import { applyCarpetUv, createCarpetMaterial, isCarpetPile } from "../carpetMaterial";
import { applyCarpetLoopUv, createCarpetLoopMaterial, isCarpetRefineStructural } from "../carpetLoopMaterial";
import { buildMembers, isRoofFramingMember, memberColor, type SkinLine } from "../members";
import { buildBoardMembers } from "./millwork";
import { addStairFinishParts } from "./stairFinish";
import {
  applyPlankPlaneUv, applyPlankWallUv, createPlankMaterial, planLongAxis, plankStyleOrNull,
  plankTileSizeM,
} from "../plankMaterial";
import {
  createPlanPrismGeometry, createProjectedSurfaceGeometry, type PlanCenter,
  type ProjectVertex,
} from "../planGeometry";
import {
  aboveStructureLayers, applyShingleRoofUv, applyStandingSeamRoofUv, boundaryEdges, layerInsetRect, roofOffsetter,
  roofPlaneTriangles,
} from "../roofGeometry";
import { assemblyFaceMaterial } from "../../model/solidLabels";
import { BACKFILL_CATEGORIES, createSolidMaterial, solidColor } from "../solidMaterials";
import { createSweepGeometry } from "../tubeGeometry";
import { applyPieceGrainUv, pieceSeed, woodMaterialsForGeometry } from "../woodPiece";
import { createSolidBodyMesh } from "../solidBodyMesh";
import { makeSurfaceMesh, NORDIC_ROUGHNESS, standardMaterial } from "../surfaces";
import type { SelectionKind } from "../../state/vocabulary";
import { registerSelectable, tagTrades } from "./registry";
import { aggregateKindOfSolid, stoneMaterial, uvForAggregate } from "./aggregate";
import { applyEarthOpacity } from "./site";
import { tagElectrical } from "../electricalHighlight";

// A resolved solid: a plan prism, or — when it carries a `sweep` — the mitred tube of a run.
//
// Still ONE mesh and ONE registerSelectable either way, which is the whole point: a handrail
// is one click, one pick target, one Inspector row — not one per solid. Picking, highlighting,
// SolidInspector and solidCategoryLabel are untouched below the fork.
export function buildSolid(parent: THREE.Group, solid: Solid, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette, catalog: Catalog | undefined,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>,
  materials?: readonly MaterialAppearance[], earthOpacity?: number, pickUid?: string) {
  const geo = solid.finish_panels ? soffitPanelGeometry(solid.finish_panels, center)
    : solid.body_mesh ? createSolidBodyMesh(solid, center) : solid.sweep
    ? createSweepGeometry(solid, center)
    : (solid.outline.length < 3 ? null
      : createPlanPrismGeometry(solid.outline, solid.z0_m,
        // The served z0..z1 as-is (gaskets, flashing, films): a thickened sliver
        // disagrees with the engine and exported solids. Guard only z1 <= z0.
        solid.z1_m > solid.z0_m ? solid.z1_m : solid.z0_m + 1e-4, solid.voids ?? [], center));
  if (!geo) return;
  // A boarded ceiling: `resolve/ceilings.py` puts the ceiling stack's FINISH layer material
  // straight on the solid, so the sauna's shiplap arrives here as `material: "sauna-shiplap"` with no
  // assembly to walk. Boards run along the room's long axis — a ceiling's furring is
  // authored "horizontal", which says nothing about which horizontal.
  const woodRef = solid.material ?? assemblyFaceMaterial(catalog, solid.assembly);
  const appearances = materials ?? catalog?.materials;
  const plankStyle = plankStyleOrNull(woodRef, authoredAppearance(woodRef, appearances)?.finish,
    authoredAppearance(woodRef, appearances)?.species);
  if (plankStyle && !solid.sweep) {
    if (plankStyle.key === "solid-board" || plankStyle.key === "oak-board") {
      const [gx, gy] = planLongAxis(solid.outline);
      const grain = solid.category === "column" || solid.category === "post"
        ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(gx, 0, -gy);
      applyPieceGrainUv(geo, grain, plankStyle, pieceSeed(solid.uid));
    } else applyPlankPlaneUv(geo, center, planLongAxis(solid.outline), plankTileSizeM(plankStyle));
  }
  const foam = !plankStyle && isSprayFoamFinish(authoredAppearance(woodRef, appearances)?.finish);
  if (foam) applySprayFoamUv(geo, center);
  const perforated = !plankStyle && !foam
    && isPerforatedFinish(authoredAppearance(woodRef, appearances)?.finish);
  if (perforated) applyPerforatedUv(geo, center);
  const stoneKind = plankStyle || foam || perforated ? null : aggregateKindOfSolid(solid, woodRef);
  if (stoneKind) uvForAggregate(geo, center, stoneKind);
  const firstChildIndex = parent.children.length;
  const material =
    plankStyle
      ? createPlankMaterial(mode, plankStyle,
        materialColor(woodRef, palette, appearances), undefined,
        authoredAppearance(woodRef, appearances))
      : foam ? createSprayFoamMaterial(mode, materialColor(woodRef!, palette, appearances))
      : stoneKind ? stoneMaterial(mode, solidColor(solid, catalog, palette), stoneKind)
      : createSolidMaterial(solid, catalog, mode, palette);
  // Holes are a nordic look only; with no canvas the flat metal stays.
  if (perforated && mode === "nordic") applyPerforatedMap(material as THREE.MeshStandardMaterial);
  // A joint's seal is tooled flush over what it caps (an isolation board's edge, a slab joint):
  // it wins that coplanar tie, as a coating does.
  if (SEAL_CATEGORIES.has(solid.category)) Object.assign(material, SURFACE_COATING_POLYGON_OFFSET);
  const mesh = makeSurfaceMesh(geo, woodMaterialsForGeometry(material, geo));
  if (
    solid.category === "electrical_box" ||
    solid.category === "electrical_box_support" ||
    solid.category === "wall_plate"
  )
    tagElectrical(mesh);
  // Backfill rides the site sheet's opacity slider (→ Panel3D setEarthOpacity).
  if (BACKFILL_CATEGORIES.has(solid.category)) {
    mesh.userData.earthBackfill = true;
    if (earthOpacity !== undefined) applyEarthOpacity(material, earthOpacity);
  }
  parent.add(mesh);
  // A grouped solid answers to its group's first solid, so the whole part picks and lights up.
  registerSelectable(parent, firstChildIndex, pickUid ?? solid.uid, "solid", picks, byUid);
}

const SEAL_CATEGORIES = new Set(["movement_joint", "sealant_joint"]);

// PV module glass — mirrors "solar" in emit/gltf/palette.py `_PALETTE`.
export const SOLAR_PANEL_COLOR = 0x1a2447;

// A rooftop PV module: the resolver's tilted box (two matching corner rings in metres),
// turned into 12 triangles directly — no plan-prism helper can express a sloped plate.
export function buildSolarPanel(parent: THREE.Group, panel: SolarPanel, center: PlanCenter,
  mode: "nordic" | "schematic", picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>) {
  if (panel.corners_bottom.length !== 4 || panel.corners_top.length !== 4) return;
  const scene = (point: number[]) =>
    [point[0] - center[0], point[2], -(point[1] - center[1])] as const;
  const bottom = panel.corners_bottom.map(scene);
  const top = panel.corners_top.map(scene);
  const positions: number[] = [];
  const push = (...points: (readonly [number, number, number])[]) => {
    for (const point of points) positions.push(point[0], point[1], point[2]);
  };
  push(bottom[2], bottom[1], bottom[0], bottom[3], bottom[2], bottom[0]);
  push(top[0], top[1], top[2], top[0], top[2], top[3]);
  for (let index = 0; index < 4; index++) {
    const next = (index + 1) % 4;
    push(bottom[index], bottom[next], top[next], bottom[index], top[next], top[index]);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.computeVertexNormals();
  const firstChildIndex = parent.children.length;
  const mat = standardMaterial(SOLAR_PANEL_COLOR, mode, {
    roughness: mode === "nordic" ? 0.25 : 0.6, // glassy face under the nordic sun
    metalness: mode === "nordic" ? 0.4 : 0.1,
    flatShading: false, // a module is a single flat plate; faceting it adds nothing in schematic
  });
  parent.add(makeSurfaceMesh(geo, mat));
  registerSelectable(parent, firstChildIndex, panel.uid, "solid", picks, byUid);
}

// Compacted washed-stone footing bed: a below-grade gravel prism under a strip footing.
// Rendered granular (flat-shaded, high roughness) so it reads as aggregate, not concrete.
export const FOOTING_BEDDING_COLOR = 0x8b8478;
// The flood course below the drained section: darker, the drywell's soakaway stone.
export const SOAKAWAY_COURSE_COLOR = 0x857f78;

export function buildFootingBedding(parent: THREE.Group, bedding: FootingBedding, center: PlanCenter,
  mode: "nordic" | "schematic", picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>) {
  if (bedding.outline.length < 3 || bedding.z1_m <= bedding.z0_m) return;
  const geo = createPlanPrismGeometry(bedding.outline, bedding.z0_m, bedding.z1_m, [], center);
  if (!geo) return;
  const firstChildIndex = parent.children.length;
  uvForAggregate(geo, center);
  parent.add(makeSurfaceMesh(geo, stoneMaterial(mode, FOOTING_BEDDING_COLOR)));
  const stoneZ0 = bedding.stone_z0_m ?? bedding.z0_m;
  if (stoneZ0 < bedding.z0_m) {
    const course = createPlanPrismGeometry(bedding.outline, stoneZ0, bedding.z0_m, [], center);
    if (course) {
      uvForAggregate(course, center);
      parent.add(makeSurfaceMesh(course, stoneMaterial(mode, SOAKAWAY_COURSE_COLOR)));
    }
  }
  if (mode === "nordic") {
    parent.add(new THREE.LineSegments(
      new THREE.EdgesGeometry(geo, 20),
      new THREE.LineBasicMaterial({ color: 0x5c574d, transparent: true, opacity: 0.4 }),
    ));
  }
  registerSelectable(parent, firstChildIndex, bedding.uid, "footing_bedding", picks, byUid);
}

export function buildFloor(parent: THREE.Group, floor: Floor, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>, framingGroup: THREE.Group,
  materials?: readonly MaterialAppearance[]) {
  const firstChildIndex = parent.children.length;
  if (floor.subfloor && floor.members.length) {
    const geometry = createFloorDeckGeometry(floor, center);
    if (!geometry) return;
    const materialRef = floor.subfloor.material;
    const appearance = authoredAppearance(materialRef, materials);
    const plankStyle = plankStyleOrNull(materialRef, appearance?.finish, appearance?.species);
    if (plankStyle) {
      // Deck boards run perpendicular to their joists. `Floor.direction` is the joist span
      // axis, so this uses the existing material recipe without inventing a second finish.
      const boardRun: [number, number] = floor.direction === "x" ? [0, 1] : [1, 0];
      applyPlankPlaneUv(geometry, center, boardRun, plankTileSizeM(plankStyle));
    }
    // A plywood subfloor takes the sheathing facet, so dropping it shows the joists under it.
    // A deck board is the finished walking surface: it views as flooring, though it bids
    // as framing (decision #115).
    const deckMaterial = plankStyle
      ? createPlankMaterial(mode, plankStyle,
        materialColor(materialRef, palette, materials), undefined, appearance)
      : standardMaterial(new THREE.Color(materialColor(materialRef, palette, materials)), mode);
    const deck = new THREE.Mesh(geometry, deckMaterial);
    deck.userData.trades = plankStyle ? ["flooring"] : layerTrades({
      function: "sheathing", trades: floor.subfloor.trades,
    } as Parameters<typeof layerTrades>[0]);
    parent.add(deck);
  }
  registerSelectable(parent, firstChildIndex, floor.uid, "floor", picks, byUid);
  // Joists are framing, and belong under the framing toggle with every other stick in the
  // building — not hidden behind the floors toggle. Same split roof/wall framing use.
  const framingFirstChildIndex = framingGroup.children.length;
  buildMembers(framingGroup, floor.members, center, mode, palette, floor.uid, materials);
  tagTrades(framingGroup, framingFirstChildIndex, ["framing"]);
  registerSelectable(framingGroup, framingFirstChildIndex, floor.uid, "floor", picks, byUid);
}

/** Legacy display depth for catalogs without installed assembly thickness. */
export const ROOM_FINISH_THICKNESS_M = 0.02;

/**
 * The top of the deck a storey's rooms sit on: the subfloor's upper face where the storey has
 * a framed floor, else the storey elevation (a slab-on-grade storey — basement, garage — has
 * no `Floor` at all). Returning the storey elevation rather than 0 is what keeps an upper
 * storey's finishes off the ground plane.
 */
export function storeyFloorTopM(floors: readonly Floor[], storeyTag: string,
  storeyElevationM: number): number {
  let top = storeyElevationM;
  for (const floor of floors) {
    if (floor.storey !== storeyTag || !floor.subfloor || !floor.members.length) continue;
    const deck = Math.max(...floor.members.map((member) => member.z1_m))
      + floor.subfloor.thickness_m;
    top = Math.max(top, deck);
  }
  return top;
}

/**
 * A room's floor finish — carpet, oak, LVP, tile — as a thin slab over the deck.
 *
 * `Room.floor_finish` has been resolved and exported since M1, but nothing ever drew it:
 * `buildFloor` above renders `floor.subfloor` and stops, so every room read as bare deck no
 * matter what was authored. Colour comes from the catalog material whose tag *is* the finish
 * string, so the library is the single definition the viewer, the .glb and the takeoff all
 * key off; the surface (roughness) comes from `floorSurface`, because four flat fills of
 * similar value are hard to tell apart under one light and the sheen is what separates them.
 *
 * The engine derives what the finish covers (`room.field_finish`, resolve/room_finish.py): the
 * clear face less zones, fixture installations and deck voids, every hole strictly inside
 * its part. Cutting every storey opening out of every room here instead capped a well flush
 * with a room edge (Earcut can't cut it) and bridged one outside the room into its neighbour.
 *
 * `Room.finish_zones` are cut out of the field, not laid over it. A zone is an *override*
 * — a hearth pad, or the band of a room sitting on a slab whose cap is itself the finished floor
 * — so the field finish stops at its edge rather than running under it. Cutting rather than
 * covering is what makes a COATING zone right: polished concrete has no plane of its own, so the
 * hole alone is the drawing, and the slab solid below shows through it, which is the real
 * condition. A covering zone draws its own slab in the hole.
 */
export function buildRoomFloor(parent: THREE.Group, room: Room, floorTopM: number,
  center: PlanCenter, mode: "nordic" | "schematic",
  palette: ResolvedNordicPalette, materials: readonly MaterialAppearance[] | undefined,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>) {
  if (room.clear_face.length < 3) return;
  const zones = (room.finish_zones ?? []).filter((zone) => zone.outline.length >= 3);
  // An older model.json has no `field_finish`: the clear face cut by its zones, no wells.
  const field: FinishPart[] = room.field_finish
    ?? [{ outline: room.clear_face, holes: zones.map((zone) => zone.outline) }];
  // A coating (sealed concrete) is a sealer on the deck, not a covering over it: it has no
  // thickness of its own, so drawing a plane for it would put a second floor a hair above
  // the slab that already carries the colour. It still bills — takeoff/finishes.py.
  if (room.floor_finish && !authoredAppearance(room.floor_finish, materials)?.coating) {
    for (const part of field) {
      addFinishPlane(parent, room, room.floor_finish, part.outline, part.holes, floorTopM,
        center, mode, palette, materials, picks, byUid);
    }
  }
  for (const zone of zones) {
    if (authoredAppearance(zone.material_ref, materials)?.coating) continue;
    for (const part of zone.parts ?? [{ outline: zone.outline, holes: [] }]) {
      addFinishPlane(parent, room, zone.material_ref, part.outline, part.holes, floorTopM,
        center, mode, palette, materials, picks, byUid);
    }
  }
}

/** One finish plane — the room's field, or one of its zones — over the deck at `floorTopM`. */
function addFinishPlane(parent: THREE.Group, room: Room, finish: string,
  outline: readonly Vec2[], holes: readonly (readonly Vec2[])[], floorTopM: number,
  center: PlanCenter, mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  materials: readonly MaterialAppearance[] | undefined,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>) {
  const installedDepthIn = authoredAppearance(finish, materials)?.finish_thickness_in;
  const finishDepthM = installedDepthIn == null
    ? ROOM_FINISH_THICKNESS_M : installedDepthIn * 0.0254;
  const geometry = createPlanPrismGeometry(
    outline, floorTopM, floorTopM + finishDepthM, holes, center);
  if (!geometry) return;
  const firstChildIndex = parent.children.length;
  // A plank floor is boards, not a sheet: oak, owner-milled plank and LVP take the board
  // treatment, by declared recipe first so a house-local tag needs no needle (#57). A
  // veined-marble print takes one world-fixed tile, so the pattern runs on unbroken from
  // room to room as one sheet would. Tile uses product-sized joints and surface maps;
  // cut-pile carpet takes tuft, sheen and roughness maps. Boards run along the room's long axis.
  const declared = authoredAppearance(finish, materials)?.finish;
  const surface = floorSurface(finish, declared);
  const plankStyle = plankStyleOrNull(finish, declared);
  const marble = !plankStyle && isVeinedMarble(declared);
  const tileStyle = tileStyleOrNull(declared);
  const plain = !plankStyle && !tileStyle && !marble;
  const carpet = plain && isCarpetPile(declared);
  const loop = plain && isCarpetRefineStructural(declared);
  if (plankStyle) {
    applyPlankPlaneUv(geometry, center, planLongAxis(outline), plankTileSizeM(plankStyle));
  } else if (tileStyle) {
    applyTileUv(geometry, center, tileStyle);
  } else if (marble) {
    applyPlankPlaneUv(geometry, center, [1, 0], [MARBLE_TILE_M, MARBLE_TILE_M]);
  } else if (carpet) {
    applyCarpetUv(geometry, center);
  } else if (loop) {
    applyCarpetLoopUv(geometry, center);
  }
  const roughness = mode === "nordic" ? surface.roughness : 1;
  const mesh = new THREE.Mesh(geometry,
    plankStyle
      ? createPlankMaterial(mode, plankStyle, materialColor(finish, palette, materials), roughness,
        authoredAppearance(finish, materials))
      : tileStyle
      ? createTileMaterial(mode, tileStyle, materialColor(finish, palette, materials))
      : marble
      ? createMarbleMaterial(mode, materialColor(finish, palette, materials), roughness)
      : carpet
      ? createCarpetMaterial(mode, materialColor(finish, palette, materials), roughness)
      : loop
      ? createCarpetLoopMaterial(mode, materialColor(finish, palette, materials), roughness)
      : standardMaterial(new THREE.Color(materialColor(finish, palette, materials)), mode, {
        roughness,
        metalness: mode === "nordic" ? surface.metalness : 0,
      }));
  // The walking plane uses the declared installed depth; it receives shadows from the room.
  mesh.receiveShadow = true;
  parent.add(mesh);
  // A zone belongs to its room: clicking the band selects RM-M-LIVING, not a nameless plane.
  registerSelectable(parent, firstChildIndex, room.uid, "room", picks, byUid);
}

/**
 * A `WallPaneling` band — the study's walnut wainscot, the sauna shower's tile splash — as a
 * thin prism on the room side of its wall.
 *
 * It resolved to quantities and nothing else until 2026-08-25: `resolve/paneling.py` computed
 * the wall, the run and the band height, billed the area and threw the geometry away, so a
 * wainscot appeared on the order and nowhere in the model. That is also why the sauna liner
 * needed this: `WP-B-SAUNA-SPLASH` REPLACES the wall finish over two 3' stretches, so without
 * a band drawn over them the basswood T&G would run straight through a tiled shower wall.
 *
 * Selecting one resolves to the paneling element itself, not to the wall it sits on — a click
 * on the walnut should say `WP-M-STUDY-WAINSCOT`.
 */
export function buildPaneling(parent: THREE.Group, band: Paneling, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  materials: readonly MaterialAppearance[] | undefined,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>) {
  // A band with no derivable side resolves area-only (see resolve/paneling.py). Nothing to
  // draw is the honest outcome, not a degenerate prism at the wall's centreline.
  if (band.outline.length < 3 || band.z0_m === null || band.z1_m === null) return;
  const bandZ0 = band.z0_m;
  // `pieces` is the band net of its openings — the gross outline runs across a door.
  const pieces = band.pieces ?? [{ outline: band.outline, z0_m: bandZ0, z1_m: band.z1_m }];
  const plankStyle = plankStyleOrNull(band.material_ref,
    authoredAppearance(band.material_ref, materials)?.finish,
    authoredAppearance(band.material_ref, materials)?.species);
  const declaredFinish = authoredAppearance(band.material_ref, materials)?.finish;
  const marble = !plankStyle && isVeinedMarble(declaredFinish);
  const tileStyle = plankStyle || marble ? null : tileStyleOrNull(declaredFinish);
  const material = plankStyle
    ? createPlankMaterial(mode, plankStyle, materialColor(band.material_ref, palette, materials),
      undefined, authoredAppearance(band.material_ref, materials))
    : marble ? createMarbleMaterial(mode, materialColor(band.material_ref, palette, materials), 0.3)
    : tileStyle ? createTileMaterial(mode, tileStyle, materialColor(band.material_ref, palette, materials))
    : standardMaterial(
      new THREE.Color(materialColor(band.material_ref, palette, materials)), mode);
  // UVs off the GROSS band's axis and base, so the boards stay in phase across a door.
  const axis = bandAxis(band.outline);
  const firstChildIndex = parent.children.length;
  for (const piece of pieces) {
    const geometry = createPlanPrismGeometry(piece.outline, piece.z0_m, piece.z1_m, [], center);
    if (!geometry) continue;
    if (plankStyle) {
      // A wainscot's boards stand vertical unless its wall says otherwise. The band is
      // applied OVER a finished wall rather than fastened to furring, so there is no furring
      // layer for `board_run` to derive from — and vertical is what a board wainscot is.
      applyPlankWallUv(geometry, axis, center, plankTileSizeM(plankStyle), bandZ0, "vertical");
    } else if (marble) {
      applyPlankWallUv(geometry, axis, center, [MARBLE_TILE_M, MARBLE_TILE_M], bandZ0, "vertical");
    } else if (tileStyle) {
      // "vertical" maps u along the wall and v up it, so the tile's long side runs along and
      // its courses stack from the band base.
      applyPlankWallUv(geometry, axis, center, tileRepeatSizeM(tileStyle), bandZ0, "vertical");
    }
    parent.add(makeSurfaceMesh(geometry, material));
  }
  for (const piece of band.trim_pieces ?? []) {
    const geometry = createPlanPrismGeometry(piece.outline, piece.z0_m, piece.z1_m, [], center);
    if (!geometry) continue;
    const trimMaterial = standardMaterial(
      new THREE.Color(materialColor(piece.material_ref, palette, materials)), mode);
    parent.add(makeSurfaceMesh(geometry, trimMaterial));
  }
  registerSelectable(parent, firstChildIndex, band.uid, "paneling", picks, byUid);
}

/**
 * The long axis of a band's rectangle — its run along the wall. Taken from the outline rather
 * than looked up on the wall, so the builder needs only the record it was handed.
 */
function bandAxis(outline: readonly Vec2[]): [Vec2, Vec2] {
  let best: [Vec2, Vec2] = [outline[0], outline[1]];
  let bestLen = -1;
  for (let index = 0; index < outline.length; index++) {
    const a = outline[index];
    const b = outline[(index + 1) % outline.length];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (len > bestLen) {
      bestLen = len;
      best = [a, b];
    }
  }
  return best;
}

// One owner's skin bands, merged per trade set so the trade chips reach them. `skinLines`
// reaches only here: a closure band is a wall's own panel carried up past the top plate, and
// it takes its module phase from the facade the wall was laid out on so the ribs cross the
// joint unbroken.
function buildSkinByTrade(group: THREE.Group, members: Member[], ownerUid: string,
  center: PlanCenter, mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  catalog: Catalog | undefined, skinLines?: readonly SkinLine[]) {
  const byTrades = new Map<string, { trades: VisibilityKey[]; members: Member[] }>();
  for (const member of members) {
    const trades = memberTrades(member);
    const key = trades.join("+");
    const bucket = byTrades.get(key) ?? { trades, members: [] };
    bucket.members.push(member);
    byTrades.set(key, bucket);
  }
  for (const { trades, members: bucket } of byTrades.values()) {
    const firstIndex = group.children.length;
    buildMembers(group, bucket, center, mode, palette, ownerUid, catalog?.materials, skinLines);
    tagTrades(group, firstIndex, trades);
  }
}

// Sloped quads from footprint/eave_z/ridge_z/ridge_direction — mirrors
// emit/gltf/emitter.py's _add_roof — thickened into the authored assembly, plus the
// roof's own members (rafters, ridge beam).
export function buildRoof(parent: THREE.Group, roof: Roof, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette, catalog: Catalog | undefined,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>, framingGroup?: THREE.Group,
  skinLines?: readonly SkinLine[], tradeGroups?: Record<Trade, THREE.Group>) {
  const firstChildIndex = parent.children.length;
  const triangles = roofPlaneTriangles(roof);
  const offsetAt = roofOffsetter(triangles);
  const perimeter = boundaryEdges(triangles);
  const assembly = catalog?.assemblies.find((a) => a.tag === roof.assembly);
  // eave_z_m/ridge_z_m is the rafter *top* (deck plane), so the stack starts at zero and
  // grows up. Engine-computed per-layer edge setbacks (golden eave detail clips) give
  // each layer its own inset rectangle; layers without an entry keep the footprint.
  const layers = aboveStructureLayers(assembly);
  const setbacks = new Map((roof.layer_edge_setbacks ?? []).map((e) => [e.layer, e]));
  const stack = layers.length ? layers
    : [{ name: "roofing", function: "cladding", material: "standing-seam", thickness_m: 0.05 }];
  // The engine's verdict per catalog layer, by identity into the assembly's own list — the
  // stack above is `aboveStructureLayers`, a FILTERED view of it, so the indices differ.
  // Without this the standing seam graded on its function alone and landed on the wall's
  // siding chip; a roof's cladding is the roofer's.
  const roofLayerTrade = new Map<unknown, string>(
    (assembly?.layers ?? []).map((layer, index) => [layer, roof.layer_trades?.[index] ?? ""]));

  let base = 0;
  for (const layer of stack) {
    const top = base + layer.thickness_m;
    const surface = roof.layer_surface_meshes?.find(item => item.layer === layer.name);
    if (surface) {
      const paint = new THREE.Color(finishBaseColor(
        authoredAppearance(layer.material, catalog?.materials)?.finish) ?? 0xE8E8E2).getHex();
      const mesh = makeSurfaceMesh(createSurfaceMeshGeometry(surface.surface_mesh, center),
        createProfiledMetalSkinMaterial(mode, paint));
      const stamped = roofLayerTrade.get(layer);
      mesh.userData.trades = layerTrades({ function: layer.function,
        trades: stamped ? [stamped] : undefined } as Parameters<typeof layerTrades>[0]);
      parent.add(mesh);
      base = top;
      continue;
    }
    const entry = setbacks.get(layer.name);
    let layerTriangles = triangles, layerOffsetAt = offsetAt, layerPerimeter = perimeter;
    if (entry) {
      layerTriangles = roofPlaneTriangles(roof, layerInsetRect(roof, entry, base));
      layerOffsetAt = roofOffsetter(layerTriangles);
      layerPerimeter = boundaryEdges(layerTriangles);
    }
    // A roof a dormer cuts draws the engine's bands, so the hole stays open (no double deck).
    const cut = roof.cut_bands?.find((band) => band.layer === layer.name);
    const faces: ProjectVertex[][] = cut
      ? cut.faces.map((tri) => tri.map(([x, y, z]) => [[x, y], z] as ProjectVertex))
      : [];
    if (cut) { layerTriangles = []; layerPerimeter = []; }
    for (const tri of layerTriangles) {
      faces.push([layerOffsetAt(tri[0], top), layerOffsetAt(tri[1], top), layerOffsetAt(tri[2], top)]);
      faces.push([layerOffsetAt(tri[0], base), layerOffsetAt(tri[2], base), layerOffsetAt(tri[1], base)]);
    }
    // Close the eave and rake so the layer stack reads as real thickness from outside.
    for (const [a, b] of layerPerimeter) {
      faces.push([layerOffsetAt(a, base), layerOffsetAt(b, base), layerOffsetAt(b, top)]);
      faces.push([layerOffsetAt(a, base), layerOffsetAt(b, top), layerOffsetAt(a, top)]);
    }
    const geo = createProjectedSurfaceGeometry(faces, center);
    // The same declared-finish-first dispatch every WALL panel goes through (→
    // builders/walls.ts): the material's authored `finish` names the profile, and only one
    // that declares nothing falls back to the `isStandingSeam` substring test, which would
    // draw a seam recipe on a ribbed or corrugated roof left untagged.
    const roofAppearance = authoredAppearance(layer.material, catalog?.materials);
    const seamProfile = layer.function === "cladding"
      ? (metalPanelProfileForFinish(roofAppearance?.finish)
        ?? (isStandingSeam(layer.material) ? SEAM_PROFILE : null))
      : null;
    const seam = seamProfile !== null;
    const foam = isSprayFoamFinish(roofAppearance?.finish);
    const shingle = layer.function === "cladding" && isLaminatedShingleFinish(roofAppearance?.finish);
    const roofPaint = finishBaseColor(roofAppearance?.finish);
    // World-scaled UVs, applied to the geometry below: a roof plane carries none of its own
    // (`createProjectedSurfaceGeometry` sets position and normal only), which is why the
    // seam had nothing to sample and every roof read as flat paint.
    const mat = seam
      ? createStandingSeamMaterial(mode, [1, 1],
        roofPaint ? new THREE.Color(roofPaint).getHex() : 0xE8E8E2, true, seamProfile)
      : foam ? createSprayFoamMaterial(mode, materialColor(layer.material, palette, catalog?.materials))
      : shingle ? createShingleMaterial(mode, materialColor(layer.material, palette, catalog?.materials))
      : standardMaterial(new THREE.Color(materialColor(layer.material, palette, catalog?.materials)), mode, {
        roughness: mode === "nordic" ? NORDIC_ROUGHNESS.matte : 1,
        side: THREE.DoubleSide,
      });
    if (foam) {
      applySprayFoamUv(geo, center);
      mat.side = THREE.DoubleSide;
    } else if (shingle) applyShingleRoofUv(geo, roof, center, shingleTileM);
    else if (seam) applyStandingSeamRoofUv(geo, roof, center, seamProfile);
    const mesh = makeSurfaceMesh(geo, mat);
    // Through `layerTrades` rather than used raw, so the roof's own sheathing deck takes the
    // framing FACET the wall's does. Without that the deck and the rafter band sat on the
    // bare `framing` token, and turning Roof off left the whole shell standing.
    const stamped = roofLayerTrade.get(layer);
    mesh.userData.trades = layerTrades({
      function: layer.function, trades: stamped ? [stamped] : undefined,
    } as Parameters<typeof layerTrades>[0]);
    parent.add(mesh);
    base = top;
  }
  // Skin (fascia/soffit, the roof-edge cladding) finishes the shell and stays with it; the
  // sticks go to the framing group so rafters, trusses and gable studs sit under the framing
  // toggle with the rest of the building's framing. Both still select as the roof. The skin is
  // merged per layer group so the assembly-layer toggles reach it too.
  //
  // The closure bands are the exception, and they are why `owner` is asked at all: the roof
  // resolves them (only the roof planes say how high each layer climbs) but they are the
  // *wall's* own layer stack carried past the top plate, and they carry the wall's uid. They
  // build into `wallsGroup` under that uid, so the walls toggle takes them and a click lands on
  // the wall. Filing them by container instead put a gable end's whole raking face — five
  // layers, ten feet of wall, not a 12" eave strip — behind the roof toggle. Each band files
  // under the container of its own trade (a cladding closure with the siding).
  const skin = roof.members.filter((m) => !isRoofFramingMember(m));
  const framing = roof.members.filter(isRoofFramingMember);
  const owned = skin.filter((m) => !m.parent_uid || m.parent_uid === roof.uid);
  const foreign = skin.filter((m) => m.parent_uid && m.parent_uid !== roof.uid);
  buildSkinByTrade(parent, owned, roof.uid, center, mode, palette, catalog, skinLines);
  registerSelectable(parent, firstChildIndex, roof.uid, "roof", picks, byUid);
  if (tradeGroups && foreign.length) {
    for (const owner of [...new Set(foreign.map((m) => m.parent_uid as string))].sort()) {
      const bands = foreign.filter((m) => m.parent_uid === owner);
      const byContainer = new Map<THREE.Group, Member[]>();
      for (const band of bands) {
        const container = tradeGroups[primaryTrade(memberTrades(band))];
        byContainer.set(container, [...(byContainer.get(container) ?? []), band]);
      }
      for (const [container, members] of byContainer) {
        const ownerFirstIndex = container.children.length;
        buildSkinByTrade(container, members, owner, center, mode, palette, catalog, skinLines);
        registerSelectable(container, ownerFirstIndex, owner, "wall", picks, byUid);
      }
    }
  }
  if (framingGroup && framing.length) {
    const framingFirstIndex = framingGroup.children.length;
    buildMembers(framingGroup, framing, center, mode, palette, roof.uid, catalog?.materials);
    tagTrades(framingGroup, framingFirstIndex, ["framing"]);
    registerSelectable(framingGroup, framingFirstIndex, roof.uid, "roof", picks, byUid);
  }
}

// A stair is nothing but its generated members (stringers, treads, risers), so its whole
// framing bucket is what a click has to land on. Oak treads draw as boards; the rest bucket.
export function buildStair(parent: THREE.Group, stair: Stair, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>,
  materials?: readonly MaterialAppearance[]) {
  const firstChildIndex = parent.children.length;
  const rest = buildBoardMembers(parent, stair.members, center, mode, palette, materials, stair.uid);
  buildMembers(parent, rest, center, mode, palette, stair.uid, materials);
  for (const member of rest) {
    if (!member.plan_outline || member.plan_outline.length < 3) continue;
    const geo = createPlanPrismGeometry(member.plan_outline, member.z0_m, member.z1_m, [], center);
    if (!geo) continue;
    const mesh = makeSurfaceMesh(geo, standardMaterial(memberColor(member, palette, materials), mode));
    mesh.userData.memberKey = member.key;
    parent.add(mesh);
  }
  addStairFinishParts(parent, stair.finish_parts ?? [], center, mode, palette, materials);
  registerSelectable(parent, firstChildIndex, stair.uid, "stair", picks, byUid);
}

// Same shape as a stair: a brace is only its diagonal, so the member bucket is the click target.
// A host that is nothing but its own sticks: a brace, a soffit's ladder framing. Both were
// the same six lines, and this file is against AGENTS.md's 500-line limit, so they share one.
// `kind` is what differs and it is not cosmetic — a brace selects as "brace", while a
// soffit's framing selects as "solid" on the soffit's own uid, so picking a rung highlights
// the finished box with it, the way picking a stud highlights its wall.
function buildFramedHost(parent: THREE.Group, host: { uid: string; members: Member[] },
  kind: SelectionKind, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>,
  materials?: readonly MaterialAppearance[]) {
  const firstChildIndex = parent.children.length;
  buildMembers(parent, host.members, center, mode, palette, host.uid, materials);
  registerSelectable(parent, firstChildIndex, host.uid, kind, picks, byUid);
}

export function buildBrace(parent: THREE.Group, brace: Brace, center: PlanCenter,
  mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>,
  materials?: readonly MaterialAppearance[]) {
  buildFramedHost(parent, brace, brace.kind === "wedge" ? "wedge" : "brace",
    center, mode, palette, picks, byUid, materials);
}

export function buildSoffitFraming(parent: THREE.Group, soffit: SoffitFraming,
  center: PlanCenter, mode: "nordic" | "schematic", palette: ResolvedNordicPalette,
  picks: THREE.Mesh[], byUid: Map<string, THREE.Material[]>,
  materials?: readonly MaterialAppearance[]) {
  buildFramedHost(parent, soffit, "solid", center, mode, palette, picks, byUid, materials);
}
