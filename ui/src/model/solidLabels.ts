import type { Catalog } from "./types";

// How a resolved solid's category and material are spelled for a reader.
//
// Split out of three/solidMaterials.ts, which is about how a solid is *shaded*: this is a
// naming table with no geometry in it, and the Inspector that needs it (DerivedInspectors) is
// on the 2D side, where importing the material module dragged all of three.js into the entry
// bundle for the sake of a string lookup.

// Solid category → what a person calls it. The raw category reads fine for `slab` and badly
// for anything with an underscore — worst of all for a family name: "pipe accessory" is true
// of a shutoff, a backflow preventer and a can of foam alike, telling a reader nothing about
// the thing they just clicked. Categories are per-device (see SOLID_CATEGORY_TRADE above);
// this map gives the rest of them sentence case too.
//
// Anything absent falls back to the category with its underscores opened out, so a new
// category is readable on the day it lands and gets a proper name when someone has one.
const SOLID_CATEGORY_LABEL: Record<string, string> = {
  // `connector` had no entry and worked only by the underscore fallback, which reads fine by
  // luck. Its two carved-off families do not: "connector embedded" says nothing.
  connector: "Connector",
  connector_embedded: "Cast-in connector",
  connector_hanger: "Joist hanger",
  main_shutoff: "Main shutoff valve",
  shutoff: "Isolation valve",
  backflow_preventer: "Backflow preventer",
  vacuum_breaker: "Vacuum breaker",
  water_hammer_arrestor: "Water-hammer arrestor",
  ro_stub: "RO tap provision (capped)",
  penetration_seal: "Envelope penetration seal",
  pipe_drain: "Waste pipe",
  pipe_vent: "Vent pipe",
  pipe_water_hot: "Hot water pipe",
  pipe_water_cold: "Cold water pipe",
  pipe_gas: "Gas pipe",
  pipe_radon: "Radon pipe",
  pipe_sump_discharge: "Sump discharge",
  pipe_refrigerant: "Refrigerant lineset",
  pipe_flue: "Burner vent (flue)",
  pipe_combustion_air: "Combustion-air pipe",
  pipe_sleeve: "Cast-in sleeve",
  conduit_power: "Power conduit",
  conduit_data: "Data conduit",
  grounding_electrode: "Ground rod",
  grounding_conductor: "Grounding conductor",
  electrical_box: "Device box",
  electrical_box_support: "Box mount",
  wall_plate: "Wall plate",
  duct_supply: "Supply duct",
  duct_return: "Return duct",
  duct_exhaust: "Exhaust duct",
  duct_dryer: "Dryer exhaust duct",
  duct_transfer: "Transfer opening",
  duct_outdoor_air: "Outdoor-air duct",
  insulation_wrap: "Duct insulation",
  terminal_neck: "Grille boot / valve collar",
  duct_fitting: "Duct fitting",
  duct_damper: "Collar damper",
  duct_connector: "Flex / vibration connector",
  duct_support: "Duct hanger",
  equipment_hanger: "Equipment hanger",
  wall_sleeve: "Wall sleeve",
  penetration_boot: "Pipe boot",
  lineset_inlet: "Lineset wall inlet",
  mount_block: "Mounting block",
  mount_strut: "Strut standoff",
  lineset_cover: "Lineset cover",
  drain_tile: "Drain tile",
  french_drain: "French drain",
  drywell: "Drywell",
  rain_garden_media: "Rain garden media",
  rain_garden_stone: "Rain garden stone",
  leader_extension: "Leader extension",
  area_drain: "Area drain",
  area_drain_riser: "Area drain riser",
  plant: "Plant",
  trellis: "Trellis",
  planting_soil: "Planting soil",
  planting_fill: "Planting bed fill",
  sub_slab: "Under-slab layer",
  drain_column: "Drain column (#57 stone)",
  backfill_native: "Native backfill",
  backfill_cap: "Backfill cap (clay)",
  backfill_stone: "Stone backfill",
  window_well_wall: "Window well wall",
  window_well_cap: "Window well cap",
  window_well_footing: "Window well footing",
  window_well_slab: "Window well floor slab",
  window_well_stone: "Window well stone",
  window_well_drain_column: "Window well drain column",
  window_well_cover: "Window well cover",
  window_well_ladder: "Window well ladder",
  attic_access: "Attic access hatch",
  attic_access_block: "Attic access block",
  opening_buck: "Window buck",
  opening_termination_bar: "Termination bar",
  downspout: "Downspout",
  sump: "Sump pit",
  thermal_break: "Thermal break",
  bug_screen: "Insect screen",
  glazing_trim: "Glazing trim",
  window_trim: "Window casing",
  opening_frame: "Opening frame",
  ridge_cap: "Ridge cap",
  corner_trim: "Corner trim",
  drip_edge: "Drip edge",
};

// A bug_screen solid is one of three closures, told apart by its `product`.
const BUG_SCREEN_KIND_LABEL: Record<string, string> = {
  BASE_SCREEN: "Rainscreen base screen",
  PANEL_END_STRIP: "Panel-end strip",
  BAND_OUTLET_STRIP: "Band outlet strip",
};

/** The heading for one whole solid: its kind where `product` names one, else its category. */
export function solidLabel(solid: { category?: string | null; product?: string | null }): string {
  const kind = solid.category?.trim().toLowerCase() === "bug_screen" && solid.product
    ? BUG_SCREEN_KIND_LABEL[solid.product] : undefined;
  return kind ?? solidCategoryLabel(solid.category);
}

export function solidCategoryLabel(category: string | null | undefined): string {
  if (!category) return "Solid";
  const key = category.trim().toLowerCase();
  const known = SOLID_CATEGORY_LABEL[key];
  if (known) return known;
  const opened = key.replace(/_/g, " ");
  return opened.charAt(0).toUpperCase() + opened.slice(1);
}

/** The material an assembly shows on its face — its STRUCTURE layer, else its first.
 *
 *  The same ladder three/solidMaterials.ts climbs for colour and opacity, kept here because
 *  the Inspector needs it as a string and importing the shading module drags three.js in.
 */
export function assemblyFaceMaterial(
  catalog: Catalog | undefined, assemblyTag: string | null | undefined,
): string | null {
  if (!assemblyTag) return null;
  const layers = catalog?.assemblies.find((one) => one.tag === assemblyTag)?.layers ?? [];
  const layer = layers.find((one) => one.function === "structure") ?? layers[0];
  return layer?.material ?? null;
}

/** The material tag to print for a solid, and to join to a product.
 *
 *  The trim-run family names a material outright. Everything else names an ASSEMBLY, and
 *  the Inspector printed an em dash for all of it — a glazing panel that is nothing but its
 *  polycarbonate sheet said "—" where the sheet belongs. One hop through the assembly's
 *  face layer answers the question the row is asking.
 */
export function solidMaterialRef(
  solid: { material?: string | null; assembly?: string | null },
  catalog: Catalog | undefined,
): string | null {
  return solid.material ?? assemblyFaceMaterial(catalog, solid.assembly);
}
