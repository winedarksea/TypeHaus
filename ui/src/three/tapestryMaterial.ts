// A hanging's artwork, on the engine's room-facing sheet: the image its type names.
import * as THREE from "three";

const TAPESTRY_TEXTURE_ANISOTROPY = 4;
const textureReadyListeners = new Set<() => void>();
const cachedTapestryTextures = new Map<string, THREE.Texture>();

export function isTapestry(role: string | null | undefined): boolean {
  return role === "tapestry";
}

/** Render-on-demand viewers need a frame when the static artwork finishes loading. */
export function onTapestryMapReady(listener: () => void): () => void {
  textureReadyListeners.add(listener);
  return () => { textureReadyListeners.delete(listener); };
}

/** The house's own image (→ CanvasObjectType.artwork); null without one, or outside a page. */
export function buildTapestryMap(artworkUrl: string | null | undefined): THREE.Texture | null {
  if (!artworkUrl || typeof document === "undefined") return null;
  const cached = cachedTapestryTextures.get(artworkUrl);
  if (cached) return cached;
  const texture = new THREE.TextureLoader().load(artworkUrl, () => {
    if (cachedTapestryTextures.get(artworkUrl) !== texture) return;
    for (const listener of textureReadyListeners) listener();
  });
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = TAPESTRY_TEXTURE_ANISOTROPY;
  cachedTapestryTextures.set(artworkUrl, texture);
  return texture;
}

/** A matte cloth material around the shared map, or null where the part keeps its flat colour. */
export function createTapestryMaterial(artworkUrl: string | null | undefined): THREE.MeshStandardMaterial | null {
  const map = buildTapestryMap(artworkUrl);
  return map ? new THREE.MeshStandardMaterial({ map, roughness: 1, metalness: 0 }) : null;
}

/** Drop the shared texture — teardown in tests/hot reload only. */
export function disposeTapestryTextures(): void {
  for (const texture of cachedTapestryTextures.values()) texture.dispose();
  cachedTapestryTextures.clear();
}
