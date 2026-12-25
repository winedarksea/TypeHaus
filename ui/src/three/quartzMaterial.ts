import * as THREE from "three";
import { textureTimer } from "./buildTimings";
import { authoredAppearance, type MaterialAppearance } from "../nordic/palette";
import { tiledValueNoise } from "./valueNoise";

// Fine translucent aggregate in a polished ground, the ground being the material's colour.
// Drawn from MSI's Frost White close-up; scale is an estimate, to confirm against a sample.
export const QUARTZ_SURFACE = {
  tileSizeM: 0.24,
  textureSizePx: 512,
  roughness: 0.19,
  clearcoat: 0.35,
  clearcoatRoughness: 0.13,
  grainFrequency: 160,
  cloudFrequency: 19,
  grainContrast: 0.12,
  cloudContrast: 0.025,
} as const;

/** A slab whose material declares the aggregate finish. */
export function isQuartzAggregate(materialRef: string,
  materials: readonly MaterialAppearance[] | undefined): boolean {
  return authoredAppearance(materialRef, materials)?.finish === "quartz-aggregate";
}

export function quartzLuminance(u: number, v: number): number {
  const config = QUARTZ_SURFACE;
  const grain = tiledValueNoise(u, v, config.grainFrequency);
  const cloud = tiledValueNoise(u, v, config.cloudFrequency);
  return 1 - config.grainContrast * Math.pow(grain, 4) - config.cloudContrast * cloud;
}

let aggregateMap: THREE.DataTexture | undefined;
export function quartzMap(): THREE.DataTexture {
  if (aggregateMap) return aggregateMap;
  const timed = textureTimer("quartz");
  const size = QUARTZ_SURFACE.textureSizePx;
  const pixels = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const index = (y * size + x) * 4;
      const value = Math.round(255 * quartzLuminance(x / size, y / size));
      pixels[index] = pixels[index + 1] = pixels[index + 2] = value;
      pixels[index + 3] = 255;
    }
  }
  aggregateMap = new THREE.DataTexture(pixels, size, size);
  aggregateMap.colorSpace = THREE.SRGBColorSpace;
  aggregateMap.wrapS = aggregateMap.wrapT = THREE.RepeatWrapping;
  aggregateMap.magFilter = THREE.LinearFilter;
  aggregateMap.minFilter = THREE.LinearMipmapLinearFilter;
  aggregateMap.generateMipmaps = true;
  aggregateMap.anisotropy = 4;
  aggregateMap.needsUpdate = true;
  timed();
  return aggregateMap;
}

export function createQuartzMaterial(color: THREE.ColorRepresentation): THREE.MeshPhysicalMaterial {
  const config = QUARTZ_SURFACE;
  // A polished slab is smooth: aggregate changes colour, not the surface's relief.
  return new THREE.MeshPhysicalMaterial({
    color, map: quartzMap(), metalness: 0,
    roughness: config.roughness, clearcoat: config.clearcoat,
    clearcoatRoughness: config.clearcoatRoughness,
  });
}
