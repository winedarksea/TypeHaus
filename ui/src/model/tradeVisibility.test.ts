// The generic facet table, pinned on its newest row: `concrete:rebar`. What must hold: it
// starts off, it is independent of the `concrete` chip (the x-ray view), links and saved
// views address it, and a view saved before it existed comes back with it off.
import * as THREE from "three";
import {
  ALL_VISIBILITY_KEYS, allVisibleTrades, anyTradeVisible, baseTrade, DEFAULT_OFF_KEYS, defaultVisibleTrades,
  expandRolePreset, groupState, layerTrades, memberTrades, migrateSavedVisibility, onlyTrades, primaryTrade,
  primaryTradeVisible, ROLE_PRESETS, visibilityKeyLabel, visibilityKeysOf,
  solidVisibilityKeys, visibilityState,
} from "./tradeVisibility";
import { FACETS, FLASHING_FACETS } from "./visibilityFacets";
import type { Model, RebarSet } from "./types";
import { parseViewParams, viewParamsFor } from "../state/viewUrl";
import { applyVisibility } from "../three/builders/registry";
import { buildRebarGroups } from "../three/builders/rebar";
import { wholeHouseGlbAssignment } from "../three/wholeHouseGlb";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

const REBAR = "concrete:rebar" as const;

function checkTable() {
  for (const facet of FACETS) {
    assert(ALL_VISIBILITY_KEYS.includes(facet.key), `${facet.key} is switchable`);
    assert(visibilityKeysOf(baseTrade(facet.key)).includes(facet.key),
      `${facet.key} is covered by its trade`);
    assert(visibilityKeyLabel(facet.key) === facet.label, `${facet.key} prints its label`);
    assert((DEFAULT_OFF_KEYS as readonly string[]).includes(facet.key) === facet.defaultOff,
      `${facet.key} default follows the table`);
  }
  assert(visibilityKeysOf("concrete").join() === `concrete,${REBAR}`, "concrete covers rebar");
  assert(visibilityLabel() === "Rebar", "the chip reads Rebar");
  assert(memberTrades({ category: "rebar" }).join() === REBAR,
    "a rebar member takes the facet from its category");
  assert(primaryTrade([REBAR]) === "concrete", "a bar files under concrete");
}

const visibilityLabel = () => visibilityKeyLabel(REBAR);

function checkDefaultsAndCascade() {
  const fresh = defaultVisibleTrades();
  assert(fresh.concrete && !fresh[REBAR], "concrete starts on, rebar off");
  assert(groupState("concrete_masonry", fresh) === "mixed", "the group opens mixed");

  // The x-ray view: the pour off, the cage on.
  const xray = { ...defaultVisibleTrades(), concrete: false, [REBAR]: true };
  assert(anyTradeVisible([REBAR], xray), "concrete off leaves rebar as set (on)");
  assert(!anyTradeVisible(["concrete"], xray), "…while the pour hides");
  assert(!anyTradeVisible([REBAR], { ...xray, [REBAR]: false }), "its own chip hides it");

  // Routed through the real layer builder and the scene's visibility walk.
  const sets = [{ uid: "FT1", tag: "F-1", storey: "L1", host_kind: "Footing", scope: "footing",
    trades: ["concrete"], provenance: null, members: [{
      key: "F-1/bottom-x/001-1", parent_uid: "FT1", category: "rebar", profile: "#5",
      shape: "bar", width_m: 0.016, depth_m: 0.016, p0: [0, 0], p1: [2, 0], z0_m: 0.1,
      z1_m: 0.1, length_m: 2, path: [[0, 0, 0.1], [2, 0, 0.1]], closed: false,
      rebar: { role: "bottom-x", bar: 5, coating: "black", spacing_in: 12, piece: 1, pieces: 1,
        placed_m: 2, lap_m: 0, hook_m: 0, cut_m: 2, hook_kinds: [], weight_lb: 7, note: null },
    }] }] as RebarSet[];
  const root = new THREE.Group();
  const [group] = buildRebarGroups(sets, [0, 0], "schematic");
  root.add(group);
  assert(group.userData.trades.join() === REBAR, "bars carry ONLY the facet key");
  applyVisibility(root, xray, new Set());
  assert(group.visible, "concrete chip off: the bars still draw");
  applyVisibility(root, defaultVisibleTrades(), new Set());
  assert(!group.visible, "the default hides them");
  applyVisibility(root, xray, new Set(["L1"]));
  assert(!group.visible, "a hidden level hides its bars");
  applyVisibility(root, onlyTrades(["masonry"]), new Set());
  assert(!group.visible, "an isolation that names neither hides them");

  // The glb path honours `extras.facet` the same way.
  const glb = wholeHouseGlbAssignment("", { trades: ["concrete"], facet: REBAR });
  assert(glb?.trade === "concrete" && glb.facet === REBAR, "a glb rebar node carries its facet");
  assert(wholeHouseGlbAssignment("", { trades: ["concrete"], facet: "nope" })?.facet === null,
    "an unknown facet is dropped");
}

function checkPresetsAndLinks() {
  const structure = onlyTrades(expandRolePreset(ROLE_PRESETS.Structure));
  assert(groupState("walls", structure) === "off", "Structure hides every Walls trade and facet");
  assert(!structure["framing:sheathing"] && !structure["framing:furring"],
    "Structure leaves the studs exposed");
  assert(structure.framing && structure["framing:connector"] && structure.concrete
    && structure[REBAR] && structure.roofing, "Structure keeps the frame, hardware, pour, rebar and roof");
  assert(!expandRolePreset(ROLE_PRESETS.Site).includes(REBAR),
    "Site keeps the concrete but not the cage");
  const rainscreen = expandRolePreset(ROLE_PRESETS.Rainscreen);
  assert(rainscreen.includes("siding:screen") && rainscreen.includes("insulation")
    && !rainscreen.includes("siding"), "Rainscreen shows screens and insulation, not the cladding");
  assert(!parseViewParams("?preset=framer").visible?.includes(REBAR),
    "the framer link stays on the sticks");

  assert(parseViewParams(`?show=${REBAR}`).visible?.join() === REBAR, "show= addresses rebar");
  const model = { storeys: [{ tag: "main" }] } as unknown as Model;
  const printed = viewParamsFor({
    viewMode: "2d", threeMode: "nordic", visibleTrades: onlyTrades(["concrete", REBAR]),
    hiddenLevels: [], activeStorey: "main", labelMode: "hover", activeLens: "none",
    activeWorkspace: "design", detailView: "none", model,
  });
  assert(printed === `show=concrete,${REBAR}`, `rebar prints unescaped: ${printed}`);
  assert(parseViewParams(`?${printed}`).visible?.join() === `concrete,${REBAR}`,
    "show=concrete:rebar round-trips");
  const on = viewParamsFor({
    viewMode: "2d", threeMode: "nordic", visibleTrades: { ...defaultVisibleTrades(), [REBAR]: true },
    hiddenLevels: [], activeStorey: "main", labelMode: "hover", activeLens: "none",
    activeWorkspace: "design", detailView: "none", model,
  });
  assert(on.includes(REBAR), "turning rebar on is a non-default view and prints");
}

function checkMigration() {
  // A recipe saved before the facet existed names every other key and not this one.
  const old = Object.fromEntries(ALL_VISIBILITY_KEYS.filter((k) => k !== REBAR).map((k) => [k, true]));
  assert(!migrateSavedVisibility(old)[REBAR], "an old saved view comes back with rebar off");
  assert(!migrateSavedVisibility({ concrete: true })[REBAR], "a partial one too");
  assert(!migrateSavedVisibility({ concrete: false })[REBAR], "concrete off takes rebar down");
  const xray = migrateSavedVisibility({ concrete: false, [REBAR]: true });
  assert(!xray.concrete && xray[REBAR], "a saved x-ray view keeps its cage");
  const reversed = migrateSavedVisibility({ [REBAR]: true, concrete: false });
  assert(reversed[REBAR], "…whatever order the keys were saved in");
  const framing = migrateSavedVisibility({ framing: false });
  assert(!framing["framing:connector"] && !framing[REBAR], "the framing cascade is unchanged");
}

// The primary-trade axis: an element answers to the FIRST trade in its set, so a body with
// several trades can be isolated away by the one it files under. Order is load-bearing here
// and the engine stamps it (vocabulary/trade_rules.py:166).
function checkPrimaryTradeVisible() {
  const all = allVisibleTrades();
  const foundation = ["concrete", "insulation"];
  assert(primaryTradeVisible(foundation, all), "everything on draws it");
  assert(!primaryTradeVisible(foundation, { ...all, concrete: false }),
    "concrete off hides a foundation wall — the whole point");
  assert(primaryTradeVisible(foundation, { ...all, insulation: false }),
    "…while a secondary trade off leaves it standing");
  assert(anyTradeVisible(foundation, { ...all, concrete: false }),
    "anyTradeVisible is unchanged and still draws it");

  // Order is what makes "primary" mean anything.
  assert(primaryTradeVisible(["insulation", "concrete"], { ...all, concrete: false }),
    "the same pair the other way round answers to insulation");

  // The unclassified and the unknown behave as they do for anyTradeVisible.
  assert(primaryTradeVisible([], { ...all, concrete: false }), "no trade is never hidden");
  assert(primaryTradeVisible(["no-such-trade"], all), "an unknown token is not a toggle");
  assert(!primaryTradeVisible(["no-such-trade", "concrete"], { ...all, concrete: false }),
    "…and is skipped, not taken as the primary");
  assert(primaryTradeVisible(undefined, all), "a missing set draws");

  // A facet key is read literally, the way anyTradeVisible reads it.
  assert(primaryTradeVisible([REBAR], { ...all, concrete: false }), "the x-ray cage stays");
  assert(!primaryTradeVisible([REBAR], { ...all, [REBAR]: false }), "its own chip hides it");
}

function checkFlashing() {
  const fresh = defaultVisibleTrades();
  assert(visibilityState(FLASHING_FACETS, fresh) === "on", "flashing defaults on");
  const off = { ...fresh, ...Object.fromEntries(FLASHING_FACETS.map((key) => [key, false])) };
  assert(visibilityState(FLASHING_FACETS, off) === "off", "one control hides every flashing trade");
  assert(visibilityState(FLASHING_FACETS, { ...off, "roofing:flashing": true }) === "mixed",
    "the combined flashing control reports a partially visible set");
  const isolated = onlyTrades(FLASHING_FACETS);
  const membraneKeys = layerTrades({ function: "membrane", trades: ["roofing"] });
  assert(anyTradeVisible(membraneKeys, isolated), "roof membranes draw in flashing-only");
  assert(!anyTradeVisible(membraneKeys, off), "roof membranes hide with Flashing off");
  const categories = ["flashing", "beam_cap", "wall_corner", "opening_head_flashing", "cladding_trim",
    "opening_sill_pan", "opening_flashing_membrane"];
  for (const category of categories) {
    const keys = solidVisibilityKeys({ category });
    assert(anyTradeVisible(keys, isolated), `${category} draws in flashing-only`);
    assert(!anyTradeVisible(keys, off), `${category} hides with flashing off`);
    const trade = baseTrade(keys[0]);
    assert(!anyTradeVisible(keys, migrateSavedVisibility({ [trade]: false })),
      `an old hidden ${trade} trade also hides its flashing`);
    const assignment = wholeHouseGlbAssignment("", { trades: [trade], category });
    assert(assignment?.facet === keys[0], `${category} GLB metadata selects the same facet`);
  }
  for (const category of ["drip_edge", "corner_trim", "ridge_cap"]) {
    assert(anyTradeVisible(memberTrades({ category }), isolated),
      `derived ${category} remains visible in flashing-only`);
  }
  for (const category of ["gutter", "connector", "glazing_trim"]) {
    assert(!anyTradeVisible(solidVisibilityKeys({ category }), isolated),
      `${category} is excluded from flashing-only`);
  }
  assert(!anyTradeVisible(["openings"], isolated), "the window product itself hides");
  assert(!anyTradeVisible(["roofing"], isolated), "the roof covering itself hides");
  assert(!migrateSavedVisibility({ roof: false })["roofing:flashing"],
    "legacy roof visibility reaches its flashing");
  assert(!migrateSavedVisibility({}, { cladding: false })["siding:flashing"],
    "legacy layer visibility reaches wall flashing");
  assert(migrateSavedVisibility({ siding: false, "siding:flashing": true })["siding:flashing"],
    "an explicitly isolated flashing facet survives migration");
  const model = { storeys: [{ tag: "main" }] } as unknown as Model;
  const printed = viewParamsFor({ viewMode: "3d", threeMode: "nordic", visibleTrades: isolated,
    hiddenLevels: [], activeStorey: "main", labelMode: "hover", activeLens: "none",
    activeWorkspace: "design", detailView: "none", model });
  const parsed = parseViewParams(`?${printed}`);
  assert(parsed.visible?.join() === FLASHING_FACETS.join(), "flashing-only links round-trip");
}

export function runTradeVisibilityFacetTests() {
  checkFlashing();
  checkPrimaryTradeVisible();
  checkTable();
  checkDefaultsAndCascade();
  checkPresetsAndLinks();
  checkMigration();
  console.log("Visibility facet (rebar) tests passed.");
}
