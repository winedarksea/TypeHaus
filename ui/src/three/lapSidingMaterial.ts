// ── Vinyl lap siding (Double-4 clapboard) ────────────────────────────────────────────────
// Procedural canvas maps at true module, like masonry/plank finishes: two 4" exposures per 8"
// panel, a lit butt lip with a shadow line under it, a faint embossed grain. Luminance maps
// tinted by `material.color`, so the authored colour stays the answer. No canvas -> null and
// the caller keeps its flat fill.
import * as THREE from "three";
import type { PlanCenter } from "./planGeometry";
import { applyMasonryWallUv } from "./materials";

const INCH = 0.0254;
const COURSE_M = 4 * INCH;
const COURSES_PER_TILE = 2; // Double 4: one 8" panel
const TILE_ALONG_M = 0.4064; // 16", grain repeat only
const COURSE_PX = 128;
const TILE_W_PX = 512;
/** Authored `Material.finish` that selects this recipe. */
export const LAP_SIDING_FINISH = "vinyl-lap-d4";

export const isLapSidingFinish = (finish?: string | null): boolean => finish === LAP_SIDING_FINISH;
export const lapSidingTileSizeM = (): readonly [number, number] =>
  [TILE_ALONG_M, COURSE_M * COURSES_PER_TILE];

let cache: { colorMap: THREE.CanvasTexture; normalMap: THREE.CanvasTexture } | null = null;

function rng(seed: number) {
  let s = seed >>> 0;
  return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
}

/** Cached colour (luminance) + normal pair, or null without a canvas (Node tests). */
export function buildLapSidingMaps() {
  if (cache) return cache;
  if (typeof document === "undefined") return null;
  const H = COURSE_PX * COURSES_PER_TILE;
  const mk = () => {
    const c = document.createElement("canvas");
    c.width = TILE_W_PX; c.height = H;
    return c;
  };
  const colorCanvas = mk(), normalCanvas = mk();
  const cctx = colorCanvas.getContext("2d"), nctx = normalCanvas.getContext("2d");
  if (!cctx || !nctx) return null;

  // Height profile of one course, rows top (hidden under the lip above) to bottom (butt).
  // The face leans outward going down, ends in a rounded butt lip, then steps back in.
  const prof = new Float32Array(COURSE_PX);
  const lip = 10;
  for (let r = 0; r < COURSE_PX; r++) {
    const t = r / (COURSE_PX - 1);
    let h = 0.35 * t; // outward lean
    const fromBottom = COURSE_PX - 1 - r;
    if (fromBottom < lip) h += 0.35 * Math.sin((1 - fromBottom / lip) * Math.PI / 2); // butt roll
    prof[r] = h;
  }
  // Light + shadow luminance per row (shadow cast onto the course under the butt above).
  const lum = new Float32Array(COURSE_PX);
  for (let r = 0; r < COURSE_PX; r++) {
    const fromBottom = COURSE_PX - 1 - r;
    let l = 0.97 - 0.05 * (r / COURSE_PX);
    if (r < 22) l *= 0.62 + 0.38 * (r / 22) ** 1.5; // shadow under the lip above
    if (fromBottom < 6) l = Math.min(1, l + 0.04 * (1 - fromBottom / 6)); // lit butt edge
    lum[r] = l;
  }

  const rand = rng(4817);
  const rowJit = Float32Array.from({ length: H }, () => (rand() - 0.5) * 0.02);
  const streaks = Array.from({ length: 36 }, () => ({
    y: Math.floor(rand() * H), cycles: 1 + Math.floor(rand() * 3),
    phase: rand() * 6.28, amp: 0.012 + rand() * 0.016,
  }));
  const colorImg = cctx.createImageData(TILE_W_PX, H);
  const normImg = nctx.createImageData(TILE_W_PX, H);
  const grain = new Float32Array(TILE_W_PX * H);
  for (const s of streaks) {
    for (let x = 0; x < TILE_W_PX; x++) {
      grain[s.y * TILE_W_PX + x] += s.amp * Math.sin(x / TILE_W_PX * 6.283 * s.cycles + s.phase);
    }
  }
  for (let y = 0; y < H; y++) {
    const r = y % COURSE_PX;
    const hPrev = prof[Math.max(0, r - 1)], hNext = prof[Math.min(COURSE_PX - 1, r + 1)];
    // dh/drow (rows run down); butt-to-top step-back at the course seam is the sharp edge.
    const dh = r === 0 ? prof[0] - prof[COURSE_PX - 1] : (hNext - hPrev) / 2;
    const ny = Math.max(-1, Math.min(1, dh * 3));
    const inv = 1 / Math.hypot(ny, 1);
    for (let x = 0; x < TILE_W_PX; x++) {
      const i = (y * TILE_W_PX + x) * 4;
      const v = Math.max(0, Math.min(1, lum[r] + rowJit[y] + grain[y * TILE_W_PX + x])) * 255;
      colorImg.data[i] = colorImg.data[i + 1] = colorImg.data[i + 2] = v;
      colorImg.data[i + 3] = 255;
      normImg.data[i] = 128;
      normImg.data[i + 1] = Math.round((ny * inv * 0.5 + 0.5) * 255);
      normImg.data[i + 2] = Math.round((inv * 0.5 + 0.5) * 255);
      normImg.data[i + 3] = 255;
    }
  }
  cctx.putImageData(colorImg, 0, 0);
  nctx.putImageData(normImg, 0, 0);

  const finishTex = (canvas: HTMLCanvasElement, srgb: boolean) => {
    const t = new THREE.CanvasTexture(canvas);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = 8;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    return t;
  };
  cache = { colorMap: finishTex(colorCanvas, true), normalMap: finishTex(normalCanvas, false) };
  return cache;
}

/** Low-gloss vinyl; null when maps cannot be built (caller keeps flat fill). */
export function createLapSidingMaterial(
  mode: "nordic" | "schematic", color: THREE.ColorRepresentation,
): THREE.Material | null {
  if (mode === "schematic") return null;
  const maps = buildLapSidingMaps();
  if (!maps) return null;
  return new THREE.MeshStandardMaterial({
    color: new THREE.Color(color), map: maps.colorMap, normalMap: maps.normalMap,
    normalScale: new THREE.Vector2(1, 1), roughness: 0.65, metalness: 0,
  });
}

/** Courses start at the wall's own base datum, run along its axis. */
export function applyLapSidingUv(
  geo: THREE.BufferGeometry,
  wallAxis: readonly [readonly [number, number], readonly [number, number]],
  center: PlanCenter, baseZM: number,
): void {
  applyMasonryWallUv(geo, wallAxis, center, lapSidingTileSizeM(), baseZM);
}

export function disposeLapSidingTextures(): void {
  cache?.colorMap.dispose();
  cache?.normalMap.dispose();
  cache = null;
}
