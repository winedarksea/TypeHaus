// Site and placed-object builders: the translucent ground sheet the building sits on, and the
// furniture / fixtures / equipment dropped onto it.
//
// Split out of components/Panel3D.tsx. These two share nothing with the envelope builders but
// the registry contract — the earth is context with no uid at all, and a canvas object is a
// glb (or a parametric massing) placed by position + rotation rather than resolved geometry.
import * as THREE from "three";
import type { CanvasObject, CanvasObjectType, Model, ModelPart, PackedMesh } from "../../model/types";
import { authoredAppearance, type MaterialAppearance, type ResolvedNordicPalette } from "../../nordic/palette";
import {
  createPlanPrismGeometry, projectPlanRotationToSceneRadians, projectPointToScene,
  type PlanCenter,
} from "../planGeometry";
import {
  createPlankMaterial, planLongAxis,
} from "../plankMaterial";
import { makeSurfaceMesh, NORDIC_ROUGHNESS, standardMaterial } from "../surfaces";
import { applyPieceGrainUv, boardBoxGeometry, pieceSeed, woodMaterialsForGeometry } from "../woodPiece";
import { boardStyleFor } from "./millwork";
import { decodeMesh } from "../mesh";
import { createSolidBodyMesh } from "../solidBodyMesh";
import { createModelPartMeshGeometry } from "../modelPartMesh";
import { applyPlankPlaneUv } from "../plankMaterial";
import { createTapestryMaterial, isTapestry } from "../tapestryMaterial";
import { createMarbleMaterial, isVeinedMarble, MARBLE_TILE_M } from "../marbleMaterial";
import { mergePartDraws, type MergedGeometryCache, type PartDraw } from "../mergeParts";
import {
  DEFAULT_EARTH_OPACITY, DEFAULT_EARTH_TONE, EARTH_TONE_HEX, type EarthTone,
} from "../../state/vocabulary";

/** The default translucency of the site sheet (→ state/vocabulary DEFAULT_EARTH_OPACITY, which
 * owns the number so the store can default to it without importing three). The Views panel can
 * drive it anywhere from here to fully opaque (→ `applyEarthOpacity`). */
export const EARTH_PLANE_OPACITY = DEFAULT_EARTH_OPACITY;
/** And its default colour (→ state/vocabulary EARTH_TONE_HEX), driven the same way. */
export const EARTH_PLANE_TONE = DEFAULT_EARTH_TONE;
export const EARTH_PLANE_THICKNESS_M = 0.01;
export const EARTH_FALLBACK_HALF_SIZE_M = 50;

export function earthOutline(model: Model, center: PlanCenter): [number, number][] {
  const parcel = model.site?.parcel;
  if (parcel && parcel.length >= 3) return parcel.map(([x, y]) => [x, y]);
  const [cx, cz] = center;
  const half = EARTH_FALLBACK_HALF_SIZE_M;
  return [[cx - half, cz - half], [cx + half, cz - half],
    [cx + half, cz + half], [cx - half, cz + half]];
}

export function earthElevation(model: Model): number {
  return model.site?.grade_m ?? 0;
}

// Holes punched in the site sheet so the translucent earth stops where the ground was dug
// away. The rings are resolved server-side (resolve/site_earth.py → `site.earth_voids`) from
// slabs finishing at or below grade and the below-grade enclosure shared with earthwork,
// unioned into disjoint outer boundaries. The enclosure includes walls and separation joints.
//
// Deriving this from `model.rooms` on the lowest storey would be structurally incapable of
// seeing more than one storey of one structure: a detached garage and an open-air sunken
// garden share no storey, no room set and no wall loop with the house. Deriving it once
// engine-side also means the viewer, the IFC lot slab, and any future earth emitter cut
// exactly the same rings.
export function earthVoids(model: Model): [number, number][][] {
  return (model.site?.earth_voids ?? [])
    .filter((ring) => ring.length >= 3)
    .map((ring) => ring.map(([x, y]) => [x, y] as [number, number]));
}

/** The sheet the engine draped on the authored grade, or a flat one at the site grade. */
export function earthGeometry(model: Model, center: PlanCenter): THREE.BufferGeometry | null {
  if (model.site?.earth_mesh) {
    const { positions, index } = decodeMesh(model.site.earth_mesh, center);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geometry.setIndex(new THREE.BufferAttribute(index, 1));
    geometry.computeVertexNormals();
    return geometry;
  }
  const grade = earthElevation(model);
  return createPlanPrismGeometry(earthOutline(model, center), grade - EARTH_PLANE_THICKNESS_M,
    grade, earthVoids(model), center);
}

export function buildEarth(
  parent: THREE.Group, model: Model, center: PlanCenter, mode: "nordic" | "schematic",
  opacity: number = EARTH_PLANE_OPACITY,
  tone: EarthTone = EARTH_PLANE_TONE,
) {
  const geometry = earthGeometry(model, center);
  if (!geometry) return;
  const material = standardMaterial(EARTH_TONE_HEX[tone], mode, {
    side: THREE.DoubleSide,
    roughness: mode === "nordic" ? NORDIC_ROUGHNESS.ground : 1,
  });
  applyEarthOpacity(material, opacity);
  const mesh = new THREE.Mesh(geometry, material);
  mesh.userData.earthSheet = true;
  parent.add(mesh);
}

/**
 * Point the sheet's material at an opacity, live — the Views panel slider drives this without
 * a scene rebuild (→ Panel3D setEarthOpacity).
 *
 * `depthWrite` is the part that is not decoration. A translucent sheet must stay out of the
 * depth buffer or it z-fights the slabs poking through it; a fully opaque one must write depth,
 * or the basement keeps drawing straight through the dirt that is supposed to bury it — which
 * is the whole point of dragging the slider to 100%.
 */
export function applyEarthOpacity(material: THREE.Material, opacity: number): void {
  const clamped = Math.min(1, Math.max(0, opacity));
  const solid = clamped >= 1;
  material.opacity = clamped;
  material.transparent = !solid;
  material.depthWrite = solid;
  material.needsUpdate = true;
}

/**
 * The same live retarget for the sheet's colour (→ Panel3D setEarthTone). Only a
 * `MeshStandardMaterial`-shaped material has a `color`, so anything else is left alone rather
 * than cast — the sheet is the only mesh this is ever handed, and a silent no-op beats a throw.
 */
export function applyEarthTone(material: THREE.Material, tone: EarthTone): void {
  const colored = material as THREE.Material & { color?: THREE.Color };
  if (!colored.color) return;
  colored.color.setHex(EARTH_TONE_HEX[tone]);
  material.needsUpdate = true;
}

export function buildCanvasObject(
  parent: THREE.Group,
  item: CanvasObject,
  type: CanvasObjectType | undefined,
  center: PlanCenter,
  mode: "nordic" | "schematic",
  palette: ResolvedNordicPalette,
  elevation: number,
  picks: THREE.Mesh[],
  byUid: Map<string, THREE.Material[]>,
  materials?: readonly MaterialAppearance[],
  meshes: readonly PackedMesh[] = [],
  shared?: PartGeometries,
): THREE.Object3D | null {
  if (!item.position_m) return null;
  const resolvedGeometry = createSolidBodyMesh(item, center);
  if (resolvedGeometry) {
    const material = standardMaterial(type?.body_color ? new THREE.Color(type.body_color) : 0xf0f0ed, mode,
      { roughness: mode === "nordic" ? NORDIC_ROUGHNESS.massing : 1 });
    const mesh = new THREE.Mesh(resolvedGeometry, material);
    mesh.userData.uid = item.uid;
    mesh.userData.selectionKind = "canvas_object";
    parent.add(mesh);
    picks.push(mesh);
    byUid.set(item.uid, [material]);
    return mesh;
  }
  const [width, depth] = type?.footprint_m ?? [0.45, 0.45];
  const height = type?.height_m ?? 0.25;
  // A host under a drawn countertop slab drops its symbol's grey counter (→ millwork.ts).
  const parts = (type?.model_parts ?? []).filter(
    (part) => !(item.countertop_ref && part.role === "counter"));
  if (parts.length) {
    const mount = item.mount ?? type?.mount;
    const base = mount?.kind === "floor" && mount.recessed_into_host_surface
      ? elevation - height : elevation;
    return buildCanvasObjectParts(parent, item, parts, center, mode, base, picks, byUid,
      materials, meshes, shared);
  }
  const color = item.domain === "electrical" ? 0xd69e2e
    : item.domain === "plumbing" ? 0x4299e1 : item.domain === "mechanical" ? 0x718096 : palette.member.wood;
  const material = standardMaterial(color, mode,
    { roughness: mode === "nordic" ? NORDIC_ROUGHNESS.massing : 1 });
  // Keep a configured primitive visible while a potentially large GLB loads.
  const mesh = new THREE.Mesh(canvasObjectFallbackGeometry(
    item.model_primitive ?? type?.model_primitive, width, height, depth,
  ), material);
  const mount = item.mount ?? type?.mount;
  const recessedFloor = mount?.kind === "floor" && mount.recessed_into_host_surface;
  const bodyCenterElevation = elevation + (recessedFloor ? -height / 2 : height / 2);
  mesh.position.copy(projectPointToScene(item.position_m, bodyCenterElevation, center));
  mesh.rotation.y = projectPlanRotationToSceneRadians(item.rotation ?? 0);
  mesh.userData.uid = item.uid;
  mesh.userData.selectionKind = "canvas_object";
  parent.add(mesh);
  picks.push(mesh);
  byUid.set(item.uid, [material]);
  return mesh;
}

/**
 * A hung body's cable up to the surface it hangs from, and the canopy there — one pair per
 * hang point, the boxes emit/gltf/canvas_objects.py::_add_suspension writes. Both select the
 * fixture.
 */
export function buildSuspension(
  parent: THREE.Group,
  item: CanvasObject,
  center: PlanCenter,
  mode: "nordic" | "schematic",
  picks: THREE.Mesh[],
  byUid: Map<string, THREE.Material[]>,
): void {
  const hang = item.suspension;
  if (!hang || !item.position_m) return;
  const material = standardMaterial(0x9ea3a8, mode,
    { roughness: mode === "nordic" ? NORDIC_ROUGHNESS.massing : 1 });
  const [px, py] = item.position_m;
  const turn = ((item.rotation ?? 0) * Math.PI) / 180;
  const hangs: [number, number, number][] = hang.points?.length
    ? hang.points.map(([dx, dy, z1]) => [px + dx * Math.cos(turn) - dy * Math.sin(turn),
                                          py + dx * Math.sin(turn) + dy * Math.cos(turn), z1])
    : [[px, py, hang.z1_m]];
  for (const [x, y, top] of hangs) {
    const boxes: [number, number, number][] = [
      [hang.cable_m, hang.z0_m, top],
      [hang.canopy_m, top - hang.canopy_thickness_m, top],
    ];
    for (const [side, z0, z1] of boxes) {
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(side, z1 - z0, side), material);
      mesh.position.copy(projectPointToScene([x, y], (z0 + z1) / 2, center));
      mesh.userData.uid = item.uid;
      mesh.userData.selectionKind = "canvas_object";
      parent.add(mesh);
      picks.push(mesh);
    }
  }
  byUid.set(item.uid, [...(byUid.get(item.uid) ?? []), material]);
}

/**
 * Product part geometry built once per scene and drawn by every instance of its type: catlin
 * places hundreds of the same few products. Keyed by the catalog's own part object, so it lives
 * exactly as long as the model; flagged `shared` so `disposeGroup` leaves it to `dispose`.
 */
export class PartGeometries implements MergedGeometryCache {
  private readonly byPart = new Map<ModelPart, THREE.BufferGeometry>();
  // A type's parts folded into one mesh per material (→ mergeParts.ts), keyed by what went in.
  private readonly byMerge = new Map<string, THREE.BufferGeometry>();
  private readonly ids = new Map<ModelPart, number>();

  /** A stable name for a catalog part, for merge keys. */
  idOf(part: ModelPart): number {
    let id = this.ids.get(part);
    if (id === undefined) this.ids.set(part, id = this.ids.size);
    return id;
  }

  merged(key: string, make: () => THREE.BufferGeometry | null): THREE.BufferGeometry | null {
    let geometry = this.byMerge.get(key);
    if (!geometry) {
      const made = make();
      if (!made) return null;
      geometry = made;
      geometry.userData.shared = true;
      this.byMerge.set(key, geometry);
    }
    return geometry;
  }

  get(part: ModelPart, make: () => THREE.BufferGeometry): THREE.BufferGeometry {
    let geometry = this.byPart.get(part);
    if (!geometry) {
      geometry = make();
      geometry.userData.shared = true;
      this.byPart.set(part, geometry);
    }
    return geometry;
  }

  dispose(): void {
    for (const geometry of [...this.byPart.values(), ...this.byMerge.values()]) geometry.dispose();
    this.byPart.clear();
    this.byMerge.clear();
    this.ids.clear();
  }
}

/**
 * A generated multi-part massing: one mesh per part, one material per distinct
 * colour (a part made of a board material — oak shelving — is textured as that board), all
 * under a single group. Every mesh carries the object's uid and lands in `picks`
 * and `byUid`, so clicking any part selects the whole object and highlights all of it — the
 * same contract the GLB-loaded branch honours.
 *
 * Parts arrive in the type's local frame (origin at the footprint centre, z=0 at the base);
 * the group carries the placement, exactly as the single-box fallback does.
 */
export function buildCanvasObjectParts(
  parent: THREE.Group,
  item: CanvasObject,
  parts: ModelPart[],
  center: PlanCenter,
  mode: "nordic" | "schematic",
  elevation: number,
  picks: THREE.Mesh[],
  byUid: Map<string, THREE.Material[]>,
  catalog?: readonly MaterialAppearance[],
  meshes: readonly PackedMesh[] = [],
  shared?: PartGeometries,
): THREE.Object3D {
  const group = new THREE.Group();
  const materials = new Map<string, THREE.Material>();
  const draws: PartDraw[] = [];
  for (const [index, part] of parts.entries()) {
    const board = boardStyleFor(part.material_ref, catalog);
    const marble = !board && isVeinedMarble(authoredAppearance(part.material_ref, catalog)?.finish);
    const opacity = part.opacity ?? 1;
    const key = `${part.role === "tapestry" ? "tapestry" : ""}|${board ? board.key : ""}|${part.material_ref}|${part.color}|${opacity}|${part.metalness}|${part.roughness}`;
    let material = materials.get(key);
    if (!material) {
      material = (isTapestry(part.role) && mode === "nordic" ? createTapestryMaterial(item.type) : null)
        ?? (board ? createPlankMaterial(mode, board, part.color, part.roughness,
        authoredAppearance(part.material_ref, catalog))
        : marble ? createMarbleMaterial(mode, part.color, 0.3)
        : standardMaterial(new THREE.Color(part.color), mode,
          { roughness: mode === "nordic" ? (part.roughness ?? NORDIC_ROUGHNESS.massing) : 1,
            metalness: mode === "nordic" ? (part.metalness ?? 0) : 0 }));
      const treatments: THREE.Material[] = material.userData.endGrainMaterial
        ? [material, material.userData.endGrainMaterial] : [material];
      for (const treatment of treatments) {
        treatment.opacity = opacity;
        treatment.transparent = opacity < 1;
        treatment.depthWrite = opacity >= 1;
      }
      materials.set(key, material);
    }
    const [sx, sy, sz] = part.size;
    // Scene axes are (plan x, height, -plan y); projectPointToScene owns that mapping for the
    // object's origin, so a part only needs its own local offset expressed the same way.
    const [cx, cy, cz] = part.center;
    const packed = part.mesh_index === undefined ? undefined : meshes[part.mesh_index];
    // A ringed part sweeps its own plan outline — a neo-angle shower pan is a pentagon, and a
    // box would draw a square where the room's diagonal is. Meshes and rings land in the local
    // frame already; boxes and cylinders are centred and take the part's offset on their mesh
    // (`userData.centred`, which survives the PartGeometries cache).
    const build = (): THREE.BufferGeometry => {
      const seed = pieceSeed(`${item.uid}|${index}`);
      if (packed) {
        const curved = createModelPartMeshGeometry(packed);
        if (board && part.grain_axis) {
          const [gx, gy, gz] = part.grain_axis;
          applyPieceGrainUv(curved, new THREE.Vector3(gx, gz, -gy), board, seed);
        }
        return curved;
      }
      const ring = part.points && part.points.length >= 3
        ? createPlanPrismGeometry(part.points, cz - sz / 2, cz + sz / 2) : null;
      if (ring) {
        if (board) {
          const [gx, gy] = planLongAxis(part.points!);
          applyPieceGrainUv(ring, new THREE.Vector3(gx, 0, -gy), board, seed);
        }
        return ring;
      }
      const centred = part.shape === "cylinder-depth"
        ? new THREE.CylinderGeometry(sx / 2, sx / 2, sy, part.radial_segments ?? 16)
          .rotateX(Math.PI / 2)
        // A board part bakes its placement into the geometry, so its grain can follow its
        // longest side; a plain box keeps a mesh offset.
        : board ? null : new THREE.BoxGeometry(sx, sz, sy);
      if (!centred) {
        return boardBoxGeometry(new THREE.Matrix4().makeTranslation(cx, cz, -cy)
          .scale(new THREE.Vector3(sx, sz, sy)), board!, seed);
      }
      centred.userData.centred = true;
      return centred;
    };
    const makeGeometry = (): THREE.BufferGeometry => {
      const geometry = build();
      if (marble) applyPlankPlaneUv(geometry, [0, 0], [1, 0], [MARBLE_TILE_M, MARBLE_TILE_M]);
      return geometry;
    };
    // A board's grain is seeded per instance, so it owns its geometry; everything else is the
    // type's and is built once per scene for every instance (→ PartGeometries).
    const geometry = shared && !board ? shared.get(part, makeGeometry) : makeGeometry();
    draws.push({
      geometry, material: woodMaterialsForGeometry(material, geometry),
      offset: geometry.userData.centred ? [cx, cz, -cy] : null,
      shareKey: shared && !board ? `${key}#${shared.idOf(part)}` : null,
    });
  }
  // Parts sharing a material draw as one mesh (→ mergeParts.ts).
  for (const draw of mergePartDraws(draws, shared)) {
    const mesh = makeSurfaceMesh(draw.geometry, draw.material);
    if (draw.offset) mesh.position.set(...draw.offset);
    mesh.userData.uid = item.uid;
    mesh.userData.selectionKind = "canvas_object";
    group.add(mesh);
    picks.push(mesh);
  }
  group.position.copy(projectPointToScene(item.position_m!, elevation, center));
  group.rotation.y = projectPlanRotationToSceneRadians(item.rotation ?? 0);
  if (item.model_frame) {
    const { origin: [x, y, z], up: [upX, upY, upZ] } = item.model_frame;
    group.position.copy(projectPointToScene([x, y], z, center));
    const tilt = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0), projectPointToScene([upX, upY], upZ));
    group.quaternion.premultiply(tilt);
  }
  parent.add(group);
  byUid.set(item.uid, [...materials.values()].flatMap(material =>
    material.userData.endGrainMaterial ? [material, material.userData.endGrainMaterial] : [material]));
  return group;
}

export function canvasObjectFallbackGeometry(
  primitive: string | null | undefined,
  width: number,
  height: number,
  depth: number,
): THREE.BufferGeometry {
  switch (primitive?.toLowerCase()) {
    case "cylinder":
      return new THREE.CylinderGeometry(Math.max(width, depth) / 2, Math.max(width, depth) / 2, height, 24);
    case "sphere":
      return new THREE.SphereGeometry(Math.max(width, height, depth) / 2, 24, 16);
    default:
      return new THREE.BoxGeometry(width, height, depth);
  }
}

// A ToRoof wall's raked top elevation at a plan point, interpolated along the wall axis
// (mirrors emit/draw/section.py::_wall_top_at_cut). Falls back to the flat z1_m top for
// ordinary rectangular walls (top_z0_m/top_z1_m both null).
