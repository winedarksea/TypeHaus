// Test data: authored tile surfaces as the catalog serves them.
import type { TileSurface } from "../model/types";
import { tileStyleOrNull, type TileStyle } from "./tilePixels";

export const TILE_SURFACES: Readonly<Record<string, TileSurface>> = {
  "tile-gatsby-grid": {kind: "tile", pattern: "grid", size_in: [9.0, 9.0], joint_in: 0.0625, color: "#f5f5f5", grout: "#b0b1af", roughness: 0.4, variation: "none", vein_weight: 0.0, joint_roughness: 0.4, joint_depth_in: 0.0, repeat: [2, 2], inlay: "gatsby"},
  "tile-kaleo-running-bond": {kind: "tile", pattern: "running-bond", size_in: [14.17, 7.08], joint_in: 0.125, color: "#bb7353", grout: "#e8dab4", roughness: 0.82, variation: "terracotta", vein_weight: 0.0, repeat: [2, 2]},
  "tile-limestone-grid": {kind: "tile", pattern: "grid", size_in: [12.0, 24.0], joint_in: 0.1875, color: "#cdbea9", grout: "#b4a591", roughness: 0.58, clearcoat: 0.0, variation: "none", vein_weight: 0.0, repeat: [5, 2], photo: "lifeproof-limestone"},
  "tile-onyx-jume-blue-grid": {kind: "tile", pattern: "grid", size_in: [23.62, 47.24], joint_in: 0.0625, color: "#7894a9", grout: "#c8c9c8", roughness: 0.16, variation: "none", vein_weight: 0.0, repeat: [2, 2], photo: "jume-onyx-blue"},
  "tile-swanstone-modern-subway": {kind: "tile", pattern: "running-bond", size_in: [24.0, 6.0], joint_in: 0.125, color: "#f4f4f2", grout: "#f4f4f2", roughness: 0.35, variation: "none", vein_weight: 0.0, joint_roughness: 0.45, repeat: [2, 2]},
};

export const tileStyle = (name: string): TileStyle => tileStyleOrNull(
  { finish: name, surface: TILE_SURFACES[name] })!;
