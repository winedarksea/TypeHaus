// Laminated asphalt shingle (OC Duration: 13-1/4" x 39-3/8", 5-5/8" exposure). Courses step up
// the fall line from the eave; each course's tabs are offset at random, with a shorter top
// layer notched at the butt over a darker under layer. Luminance only: `material.color`
// (the authored chip) tints it. Typed buffers, so it builds without a canvas.
import * as THREE from "three";
import { textureTimer } from "./buildTimings";
import { writeHeightNormals } from "./heightNormals";
import { hashNoise2, tiledFbm } from "./valueNoise";
import { standardMaterial, type ShadingMode } from "./surfaces";

const IN = 0.0254;
export const SHINGLE = {
  exposureM: 5.625 * IN,
  tabM: 13.125 * IN,            // three tabs per 39-3/8" shingle
  tabsPerTile: 6,
  coursesPerTile: 8,
  widthPx: 512,
  heightPx: 512,
  roughness: 0.92,
  anisotropy: 8,
  reliefM: 0.004,
} as const;
const TILE_W_M = SHINGLE.tabM * SHINGLE.tabsPerTile;
const TILE_H_M = SHINGLE.exposureM * SHINGLE.coursesPerTile;

export function isLaminatedShingleFinish(finish: string | null | undefined): boolean {
  return finish === "laminated-shingle";
}

/** World metres of one texture repeat (u across the roof, v up the fall line). */
export const shingleTileM: readonly [number, number] = [TILE_W_M, TILE_H_M];

const NOTCHES = [0, 0, 0.12, 0.22, 0.34] as const; // top-layer cutout height / exposure

interface Maps { color: THREE.DataTexture; normal: THREE.DataTexture }
let shared: Maps | null = null;

function buildPixels() {
  const { widthPx: w, heightPx: h, tabsPerTile: tabs, coursesPerTile: courses } = SHINGLE;
  const lum = new Uint8Array(w * h * 4);
  const heights = new Float32Array(w * h);
  const tabPx = w / tabs, coursePx = h / courses;
  for (let y = 0; y < h; y++) {
    const course = Math.floor(y / coursePx);
    const t = (y - course * coursePx) / coursePx; // 0 at the butt, 1 at the course above
    const offset = hashNoise2(course, 7, 3) * w;
    const courseTone = (hashNoise2(course, 11, 5) - 0.5) * 0.02;
    for (let x = 0; x < w; x++) {
      const xs = (((x - offset) % w) + w) % w;
      const tab = Math.floor(xs / tabPx);
      const tx = (xs - tab * tabPx) / tabPx;
      const seed = course * 17 + tab;
      const notch = NOTCHES[Math.floor(hashNoise2(seed, 1, 9) * NOTCHES.length)];
      const tabTone = (hashNoise2(seed, 2, 13) - 0.5) * 0.05;
      const grain = (hashNoise2(x, y, 21) - 0.5) * 0.10 + (hashNoise2(x >> 1, y >> 1, 22) - 0.5) * 0.05;
      const wash = tiledFbm(x / w, y / h, [[4, 0.03], [16, 0.02]]);
      let L = 0.93 + tabTone + courseTone + wash + grain;
      let ht = 1;
      const gap = tx < 0.012 || tx > 0.988;
      if (t < notch) {                     // under layer showing through the notch
        L = 0.74 + courseTone + grain * 0.8 + wash; ht = 0.45;
        if (t > notch - 0.05 && !gap) L *= 0.82; // shaded against the top layer's edge
      } else if (t > 0.9) {                // shadow cast below the next course's butt
        L *= 0.74 + 0.26 * (1 - (t - 0.9) / 0.1) ** 0.5;
      }
      if (gap && t >= notch) L *= 0.9;
      if (t >= notch && t < notch + 0.035) L *= 1.04; // lit butt edge
      const index = y * w + x, offsetPx = index * 4;
      heights[index] = ht * SHINGLE.reliefM;
      const level = Math.round(255 * Math.max(0, Math.min(1, L)));
      lum[offsetPx] = lum[offsetPx + 1] = lum[offsetPx + 2] = level;
      lum[offsetPx + 3] = 255;
    }
  }
  return { lum, heights };
}

export function buildShingleMaps(): Maps {
  if (shared) return shared;
  const timed = textureTimer("shingle");
  const { widthPx: w, heightPx: h, anisotropy } = SHINGLE;
  const { lum, heights } = buildPixels();
  const normalPixels = new Uint8Array(w * h * 4);
  for (let i = 3; i < normalPixels.length; i += 4) normalPixels[i] = 255;
  writeHeightNormals(heights, w, h, w / (2 * TILE_W_M), h / (2 * TILE_H_M), normalPixels);
  const texture = (pixels: Uint8Array<ArrayBuffer>, colorSpace: THREE.ColorSpace) => {
    const map = new THREE.DataTexture(pixels, w, h);
    map.wrapS = map.wrapT = THREE.RepeatWrapping;
    map.magFilter = THREE.LinearFilter;
    map.minFilter = THREE.LinearMipmapLinearFilter;
    map.generateMipmaps = true;
    map.colorSpace = colorSpace;
    map.anisotropy = anisotropy;
    map.needsUpdate = true;
    return map;
  };
  shared = { color: texture(lum, THREE.SRGBColorSpace), normal: texture(normalPixels, THREE.NoColorSpace) };
  timed();
  return shared;
}

export function createShingleMaterial(
  mode: ShadingMode, color: THREE.ColorRepresentation,
): THREE.MeshStandardMaterial {
  if (mode === "schematic") return standardMaterial(color, mode, { side: THREE.DoubleSide });
  const maps = buildShingleMaps();
  return standardMaterial(color, mode, {
    map: maps.color, normalMap: maps.normal, roughness: SHINGLE.roughness, metalness: 0,
    side: THREE.DoubleSide,
  });
}

export function disposeShingleTextures(): void {
  if (shared) Object.values(shared).forEach((map) => map.dispose());
  shared = null;
}
