// A material's authored coursing (`surface`, engine model/surface.py) as a masonry recipe.
import type { MasonrySurface } from "../model/types";
import type { MasonryStyle } from "./materials";

const INCH = 0.0254;

export function masonryStyleFromSurface(surface: MasonrySurface): MasonryStyle {
  const [length, course] = surface.unit_in;
  return {
    key: JSON.stringify(surface), unitM: [length * INCH, course * INCH],
    unitsPerTile: surface.units_per_repeat, coursesPerTile: surface.courses_per_repeat,
    jointFraction: surface.joint_fraction, halfLap: surface.half_lap, mortar: surface.mortar,
    base: surface.base ?? null, jitterHSL: surface.jitter,
    ...(surface.coating ? { coating: true as const } : {}),
  };
}
