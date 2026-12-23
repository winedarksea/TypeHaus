// Trade routing in the 3D scene: an element carries a SET of trades on its meshes and draws
// iff any of them is visible. Built with the real wall builder, so a change to how bands are
// tagged fails here rather than in the browser.
import * as THREE from "three";
import { levels3dOf, levelsOf, ROOF_LEVEL_KEY } from "../model/levels";
import type { Model, Solid, Wall } from "../model/types";
import {
  allVisibleTrades, baseTrade, defaultVisibleTrades, DEFAULT_OFF_KEYS, onlyTrades,
  expandRolePreset, primaryTrade, ROLE_PRESETS, solidTrades, solidVisibilityKeys,
} from "../model/tradeVisibility";
import { RESOLVED_NORDIC_PALETTE } from "../nordic/palette";
import { ALL_TRADES, type Trade } from "../state/vocabulary";
import { applyTradeVisibility, applyVisibility, tagTrades } from "./builders/registry";
import { type PopulateSceneOptions, snapshot, tagNew, tagStorey } from "./builders/scene";
import { sceneStages } from "./builders/sceneStages";
import { buildWall } from "./builders/walls";
import { buildSolid } from "./builders/structure";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

function groups(): Record<Trade, THREE.Group> {
  return Object.fromEntries(ALL_TRADES.map((trade) => [trade, new THREE.Group()])) as
    Record<Trade, THREE.Group>;
}

function wall(): Wall {
  const square: [number, number][] = [[0, 0], [4, 0], [4, 0.1], [0, 0.1]];
  const band = (name: string, fn: string, material: string, trades: string[]) => ({
    name, function: fn, material, thickness_m: 0.1, polygon: square, control: [], trades,
  });
  return {
    uid: "W", tag: "W-1", storey: "S-1", assembly: "A", provenance: null,
    axis: [[0, 0], [4, 0]], z0_m: 0, z1_m: 3, top_z0_m: null, top_z1_m: null,
    plate_base_z_m: null, plate_top_z_m: null, layout_axis: null, is_foundation: false,
    trades: ["siding", "insulation", "drywall", "framing"],
    layers: [
      band("cladding", "cladding", "board-batten-24", ["siding"]),
      band("foam", "insulation", "xps", ["insulation"]),
      band("ply", "sheathing", "struct-1-plywood", ["framing"]),
      band("studs", "structure", "spf", ["framing"]),
      { ...band("gwb-mudroom-upper", "finish", "gwb", ["drywall"]),
        z0_m: 1.8288, z1_m: 2.7432 },
    ],
    members: [],
  } as unknown as Wall;
}

export function runTradeRoutingTests() {
  // Resolved tub batts use the ordinary solid path: insulation can be isolated and each
  // fitted piece remains a pick target even with all framing and plywood hidden.
  const enclosure = new THREE.Group();
  const battPicks: THREE.Mesh[] = [];
  const battMaterials = new Map<string, THREE.Material[]>();
  for (const category of ["tub_batt", "tub_insulation_return"]) {
    const solid = {
      uid: category, tag: category, storey: "main", category,
      outline: [[0, 0], [0.3, 0], [0.3, 0.0889], [0, 0.0889]],
      z0_m: 0.01905, z1_m: 0.4, voids: [], assembly: null,
      material: "mineral-wool", host_ref: "FX-M-BATH2-TUB", trades: ["insulation"],
    } as unknown as Solid;
    const before = enclosure.children.length;
    buildSolid(enclosure, solid, [0, 0], "schematic", RESOLVED_NORDIC_PALETTE.light,
      undefined, battPicks, battMaterials);
    tagTrades(enclosure, before, solidVisibilityKeys(solid));
    assert(battMaterials.has(category), "Each tub insulation part has its own selection identity");
    assert(solidTrades({ ...solid, trades: undefined } as unknown as Solid)[0] === "insulation",
      "The generated vocabulary also routes tub insulation without an explicit trade");
  }
  assert(battPicks.length === 2, "Both fitted insulation parts are independently pickable");
  applyTradeVisibility(enclosure, onlyTrades(["insulation"]));
  assert(battPicks.every((mesh) => mesh.visible), "Insulation isolation exposes the batts");
  applyTradeVisibility(enclosure, onlyTrades(["framing"]));
  assert(battPicks.every((mesh) => !mesh.visible), "Framing visibility does not control the batts");
  const tradeGroups = groups();
  const root = new THREE.Group();
  for (const trade of ALL_TRADES) root.add(tradeGroups[trade]);
  buildWall(tradeGroups, wall(), [], [0, 0], "schematic", RESOLVED_NORDIC_PALETTE.light,
    [], new Map());
  const meshes = (trade: Trade) => tradeGroups[trade].children.filter((c) => c instanceof THREE.Mesh);
  // The body files under the wall's primary trade; every band carries its own set. The
  // framing stud band builds no prism: its studs draw as members.
  assert(meshes("siding").length === 4, "Four bands build into the siding container");
  const byTrade = (trade: string) => meshes("siding").filter((m) => (m.userData.trades as string[]).includes(trade));
  assert(byTrade("insulation").length === 1 && byTrade("drywall").length === 1,
    "Each band is tagged with its own trade");

  applyTradeVisibility(root, onlyTrades(["drywall"]));
  assert(byTrade("drywall").every((m) => m.visible),
    "The named upper mudroom GWB band activates with the drywall toggle");
  assert(meshes("siding").filter((m) => !byTrade("drywall").includes(m)).every((m) => !m.visible),
    "Drywall isolation leaves the other wall layers hidden");

  applyTradeVisibility(root, onlyTrades(["insulation"]));
  assert(byTrade("insulation").every((m) => m.visible), "Only insulation: the foam stays");
  assert(byTrade("siding").every((m) => !m.visible) && byTrade("drywall").every((m) => !m.visible),
    "…and the cladding and board go");
  assert(tradeGroups.siding.visible, "The container itself is never flipped");

  applyTradeVisibility(root, onlyTrades(expandRolePreset(ROLE_PRESETS.Structure)));
  assert(meshes("siding").every((m) => !m.visible), "Structure exposes the studs behind every wall band");

  applyTradeVisibility(root, allVisibleTrades());
  assert(meshes("siding").every((m) => m.visible), "Everything back on");

  // Fill-in: an outer tag never overwrites a finer inner one.
  const extra = new THREE.Mesh();
  tradeGroups.siding.add(extra);
  tagTrades(tradeGroups.siding, 0, ["concrete"]);
  assert((extra.userData.trades as string[]).join() === "concrete", "Untagged children take the outer set");
  assert(byTrade("insulation").length === 1, "Tagged children keep theirs");

  // --- the framing view --------------------------------------------------------------
  // The stud band draws no prism at all, and the sheathing nailed over the studs rides a facet
  // of its own, not the bare `framing` token the sticks do: "just the sticks" draws no box.
  assert(!meshes("siding").some((m) => (m.userData.trades as string[]).includes("framing")),
    "No wall band is left on the bare framing token (no structure prism)");
  assert(byTrade("framing:sheathing").length === 1, "The sheathing band takes its own facet");

  // Just the wooden sticks: framing on, both of its facets off — which is the default.
  const sticksOnly = defaultVisibleTrades();
  for (const trade of ALL_TRADES) if (trade !== "framing") sticksOnly[trade] = false;
  applyTradeVisibility(root, sticksOnly);
  assert(meshes("siding").every((m) => !m.visible), "Not one wall band draws");
  applyTradeVisibility(root, allVisibleTrades());

  // A multi-trade set answers to its PRIMARY trade — the first token, stamped by the engine.
  // It used to draw while ANY member was on, which meant a body on two trades could never be
  // isolated away: Concrete off still left a foundation wall on screen under Insulation.
  const shared = new THREE.Mesh();
  shared.userData.trades = ["drainage", "earth"];
  root.add(shared);
  applyTradeVisibility(root, onlyTrades(["drainage"]));
  assert(shared.visible, "A bedding tagged drainage+earth draws under its primary, Drainage");
  applyTradeVisibility(root, onlyTrades(["earth"]));
  assert(!shared.visible, "…and NOT under the secondary trade alone");
  applyTradeVisibility(root, onlyTrades(["concrete"]));
  assert(!shared.visible, "…nor when neither is on");
}

// The gap the Connectors toggle falls through without the `tagNew` narrowing in `scene.ts`.
//
// Facets were built for layer bands and were only ever derived from a layer FUNCTION. A solid
// has no layer function, and `tagNew` force-tags everything landing in the framing container
// with the bare `framing` token — so a connector marker arrived correctly routed and was
// immediately relabelled, and the toggle silently did nothing.
//
// Three properties have to hold together, and the middle one is the one that was broken: the
// marker is IN the framing container (so it needs no container of its own), it is TAGGED with
// its own facet (so its own toggle reaches it), and hiding the whole framing trade still hides
// it (so a facet is a refinement, never an escape hatch).
export function runConnectorFacetTests() {
  const solid = (category: string) => ({ category, trades: undefined });

  // In the framing container. `primaryTrade` maps a framing facet back to `framing`, so the
  // three connector categories need no container of their own.
  for (const category of ["connector", "connector_hanger", "connector_embedded"]) {
    assert(primaryTrade(solidTrades(solid(category))) === "framing",
      `${category} belongs in the framing container`);
  }

  // Tagged with the facet, not the bare token. Cast-in hardware separates from the rest
  // because on site it is the concrete sub's scope, not the framer's.
  assert(solidVisibilityKeys(solid("connector")).join() === "framing:connector",
    "A connector marker carries its own facet");
  assert(solidVisibilityKeys(solid("connector_hanger")).join() === "framing:connector",
    "A hanger is a connector to a viewer — one toggle, not two");
  assert(solidVisibilityKeys(solid("connector_embedded")).join() === "framing:connector-embedded",
    "Cast-in hardware separates: it is the concrete sub's scope");
  assert(["backfill_native", "backfill_cap"].every((category) =>
    solidVisibilityKeys(solid(category)).join() === "earth:excavation"),
    "The over-dig's backfill is the Excavation toggle, not the finished-site Earthwork chip");

  // …and `solidTrades` itself is untouched, so no non-viewer caller sees a facet.
  assert(solidTrades(solid("connector_embedded")).join() === "framing",
    "solidTrades still answers the bare trade for every caller that is not the viewer");

  // A facet is a refinement of framing, never an escape from it.
  for (const category of ["connector", "connector_hanger", "connector_embedded"]) {
    for (const key of solidVisibilityKeys(solid(category))) {
      assert(baseTrade(key) === "framing", `${key} still answers to the framing trade`);
    }
  }

  // Both start ON — unlike the three bands, which are interior sandwich layers. These are
  // what somebody asked to be able to see.
  assert(!(DEFAULT_OFF_KEYS as readonly string[]).includes("framing:connector")
    && !(DEFAULT_OFF_KEYS as readonly string[]).includes("framing:connector-embedded"),
    "The connector facets default visible");

  // Hiding framing hides it; hiding a sibling facet does not.
  const container = new THREE.Group();
  container.add(new THREE.Object3D());
  tagTrades(container, 0, solidVisibilityKeys(solid("connector")));
  const marker = container.children[0];

  applyTradeVisibility(container, allVisibleTrades());
  assert(marker.visible, "Everything on: the marker draws");
  applyTradeVisibility(container, { ...allVisibleTrades(), "framing:sheathing": false });
  assert(marker.visible, "Dropping the sheathing leaves the connectors alone");
  applyTradeVisibility(container, { ...allVisibleTrades(), "framing:connector": false });
  assert(!marker.visible, "Its own toggle reaches it");
  applyTradeVisibility(container, onlyTrades(["concrete"]));
  assert(!marker.visible, "Hiding framing outright hides it too");
}

// `tagNew` is where the toggle was actually lost. Every assertion above passes with the bug
// still in place, because they never route through the scene builder — this is the one that
// fails without the fix.
export function runTagNewFacetTests() {
  const tradeGroups = groups();

  const tagOne = (keys: readonly string[]) => {
    const before = snapshot(tradeGroups);
    tradeGroups.framing.add(new THREE.Object3D());
    tagNew(tradeGroups, before, keys as never);
    const child = tradeGroups.framing.children[tradeGroups.framing.children.length - 1];
    return (child.userData.trades as string[]).join();
  };

  assert(tagOne(["framing:connector"]) === "framing:connector",
    "tagNew keeps a framing facet the caller already named");
  assert(tagOne(["framing:connector-embedded"]) === "framing:connector-embedded",
    "…including the cast-in one");
  // The case the force-tag is actually for: a wall or roof whose incidental framing landed in
  // the container with no framing key of its own.
  assert(tagOne(["concrete"]) === "framing",
    "A caller that named no framing facet is still force-tagged framing");
}

// The 3D level filter: a storey-tagged element hides with its storey, whatever its trades, and
// the two filters compose. Routed through the real wall builder and the scene's tagging.
export function runLevelVisibilityTests() {
  const tradeGroups = groups();
  const root = new THREE.Group();
  for (const trade of ALL_TRADES) root.add(tradeGroups[trade]);
  const before = snapshot(tradeGroups);
  buildWall(tradeGroups, wall(), [], [0, 0], "schematic", RESOLVED_NORDIC_PALETTE.light,
    [], new Map());
  tagNew(tradeGroups, before, ["siding", "insulation", "drywall", "framing"]);
  tagStorey(tradeGroups, before, "S-1");
  const earthBefore = snapshot(tradeGroups);
  tradeGroups.earth.add(new THREE.Mesh());
  tagNew(tradeGroups, earthBefore, ["earth"]);
  tagStorey(tradeGroups, earthBefore, null);
  const bands = tradeGroups.siding.children;
  const earth = tradeGroups.earth.children[0];
  assert(bands.every((b) => b.userData.storey === "S-1"), "Every band carries the wall's storey");
  assert(earth.userData.storey === undefined, "The site sheet carries no storey");

  applyVisibility(root, allVisibleTrades(), new Set(["S-1"]));
  assert(bands.every((b) => !b.visible), "A hidden storey hides every band, whatever its trades");
  assert(earth.visible, "Untagged earth is unaffected by the level filter");

  applyVisibility(root, onlyTrades(["drywall"]), new Set(["S-2"]));
  const drywall = bands.filter((b) => (b.userData.trades as string[]).includes("drywall"));
  assert(drywall.length === 1 && drywall[0].visible, "A shown level defers to the trade rule");
  assert(bands.filter((b) => !drywall.includes(b)).every((b) => !b.visible),
    "A trade-off band stays hidden when its level is shown");
  assert(!earth.visible, "Earth still answers to its own trade");

  applyVisibility(root, allVisibleTrades(), new Set());
  assert(bands.every((b) => b.visible) && earth.visible, "Showing every level restores the wall");
  runRoofLevelTests();
}

// The Roof level, through the real scene stages: the skin over a wall and a solid the engine
// lists lift with the roof; the wall they stand on answers to its storey.
function runRoofLevelTests() {
  const solid = (uid: string) => ({ uid, tag: uid, storey: "S-1", category: "ceiling", voids: [],
    outline: [[0, 0], [1, 0], [1, 1], [0, 1]], z0_m: 2, z1_m: 2.1, assembly: null, material: null,
    provenance: null, trades: ["drywall"] }) as unknown as Solid;
  const skinned = wall();
  skinned.skin = [{ key: "W-1-closure-0-cladding", parent_uid: "W", category: "cladding",
    profile: "", material: "board-batten-24", trade: "siding", p0: [0, 0], p1: [4, 0], z0_m: 3,
    z1_m: 4, z0_end_m: 3, z1_end_m: 4, length_m: 4, shape: "rect", width_m: 0.02, depth_m: 1,
    plies: 1 }] as unknown as Wall["skin"];
  const model = { storeys: [{ tag: "S-1", elevation_m: 0 }], walls: [skinned], openings: [], rooms: [],
    roofs: [{ uid: "R", tag: "RF", storey: "S-1", members: [] }],
    solids: [solid("HUNG"), solid("FLOOR")], roof_level: ["R", "HUNG"] } as unknown as Model;
  assert(!levelsOf(model).some((l) => l.key === ROOF_LEVEL_KEY)
    && levels3dOf(model).map((l) => l.key).join() === "S-1,@roof", "Roof is a 3D level only, listed last");

  const tradeGroups = groups();
  const root = new THREE.Group();
  for (const trade of ALL_TRADES) root.add(tradeGroups[trade]);
  const stages = sceneStages({ tradeGroups, model, center: [0, 0], mode: "schematic",
    palette: RESOLVED_NORDIC_PALETTE.light, registry: { picks: [], byUid: new Map() },
  } as unknown as PopulateSceneOptions);
  for (const stage of stages) {
    if (stage.name === "walls" || stage.name === "components") for (const item of stage.items) item();
  }
  const drawn = (hidden: string) => {
    applyVisibility(root, allVisibleTrades(), new Set([hidden]));
    const uids = new Set<string>();
    root.traverse((o) => {
      if (o instanceof THREE.Mesh && o.visible) uids.add(o.userData.uid as string ?? "skin");
    });
    return [...uids].sort().join();
  };
  assert(drawn("@roof") === "FLOOR,W", `Roof off keeps the wall and its storey: ${drawn("@roof")}`);
  assert(drawn("S-1") === "HUNG,skin", `Storey off keeps what the roof carries: ${drawn("S-1")}`);
}
