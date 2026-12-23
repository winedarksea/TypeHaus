export interface BundledHouse {
  id: string;
  label: string;
  required: readonly string[];
}
export const BUNDLED_HOUSES: readonly [BundledHouse, ...BundledHouse[]];
export const HOUSES_DIR: string;
export function houseAssetDir(id: string): string;
