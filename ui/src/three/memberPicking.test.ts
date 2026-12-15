import * as THREE from "three";
import type { Member, Model, RebarBar, RebarSet, Solid } from "../model/types";
import { isMemberUid, locateMember, memberUid, parseMemberUid } from "../model/memberIdentity";
import { buildMembers } from "./members";
import { buildRebarMeshes, isStraightBar, tubePath } from "./rebar";
import { RESOLVED_NORDIC_PALETTE } from "../nordic/palette";
import {
  elevationProfileVertices, rakedBoxGeometry, sectionRingVertices, seatedIJoistParts,
  seatedProfileVertices, TRIANGLES_PER_MEMBER_BOX,
} from "./memberBox";
import { packMesh } from "./mesh";
import { createSolidBodyMesh } from "./solidBodyMesh";
import { PROFILED_METAL_SKIN_POLYGON_OFFSET } from "./boardBattenMaterial";
import {
  EAVE_RAKE_POLYGON_OFFSET, PAN_END_POLYGON_OFFSET, TRIM_POLYGON_OFFSET,
} from "./materials";
import { createSolidMaterial } from "./solidMaterials";
import {
  buildMemberHighlight, carriesMemberIdentity, memberIndexForTriangle, memberUidsFor,
  resolveMemberPickUid,
} from "./memberPicking";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

function member(overrides: Partial<Member>): Member {
  return {
    key: "stud-000", parent_uid: null, category: "stud", profile: "2x6", p0: [0, 0], p1: [0, 0],
    z0_m: 0, z1_m: 2.44, length_m: 2.44, z0_end_m: null, z1_end_m: null, shape: "rect",
    width_m: 0.038, depth_m: 0.14, flange_width_m: null, flange_thickness_m: null,
    web_thickness_m: null, plies: 1, orient: [1, 0], connection: null, material: null, trade: null,
    ...overrides,
  };
}

const CENTER: [number, number] = [0, 0];

// The uid scheme. Everything downstream (pick → select → inspect → highlight) depends on this
// being reversible and on it never colliding with a minted element uid.
function checkMemberUidScheme() {
  const uid = memberUid("CAW101AAAA", "stud-007");
  const parsed = parseMemberUid(uid);
  assert(parsed?.ownerUid === "CAW101AAAA" && parsed?.memberKey === "stud-007",
    "A member uid round-trips back to its owner uid and child key");
  assert(!isMemberUid("CAW101AAAA"), "A plain minted uid is not a member uid");
  assert(!isMemberUid(""), "An empty uid is not a member uid");
  // Child keys carry hyphens and dots; the separator must survive all of them.
  const hyphenated = memberUid("RF9AAAAAAA", "W-G-E-closure-2-sheathing");
  assert(parseMemberUid(hyphenated)?.memberKey === "W-G-E-closure-2-sheathing",
    "A hyphen-heavy child key survives the join/split");
}

// A prismatic bucket is one InstancedMesh; instance i must be member i.
function checkInstancedBucketResolvesPerStud() {
  const group = new THREE.Group();
  const studs = [member({ key: "stud-000" }), member({ key: "stud-001", p0: [0.4, 0], p1: [0.4, 0] }),
    member({ key: "plate-bottom", category: "plate", p0: [0, 0], p1: [3, 0], z0_m: 0, z1_m: 0.038 })];
  buildMembers(group, studs, CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "W1");
  const bucket = group.children.find((child) => child instanceof THREE.InstancedMesh);
  assert(bucket instanceof THREE.InstancedMesh, "Prismatic members share one InstancedMesh");
  assert(carriesMemberIdentity(bucket), "The bucket declares that it owns per-member identity");
  assert(resolveMemberPickUid(bucket, 0, null) === "W1::stud-000", "Instance 0 is the first stud");
  assert(resolveMemberPickUid(bucket, 2, null) === "W1::plate-bottom",
    "Instance 2 is the bottom plate — draw order is member order");
  assert(resolveMemberPickUid(bucket, 99, null) === null,
    "An instanceId past the bucket resolves to nothing rather than to a wrong stud");
  assert(resolveMemberPickUid(bucket, null, 4) === null,
    "An instanced bucket ignores faceIndex — a missing instanceId is not a pick");
}

// A raked bucket is one merged geometry. Members are laid out in member order, but NOT with a
// fixed triangle count each: a birdsmouthed rafter's profile has six points, so its solid is
// not a 12-triangle box. Picking reads a prefix-sum table rather than dividing by a constant.
function checkMergedBucketResolvesPerBox() {
  const group = new THREE.Group();
  const rafters = [
    member({ key: "rafter-000", category: "rafter", p0: [0, 0], p1: [4, 0], z0_m: 3, z1_m: 3.24,
      z0_end_m: 5, z1_end_m: 5.24, orient: null }),
    member({ key: "rafter-001", category: "rafter", p0: [0, 0.6], p1: [4, 0.6], z0_m: 3, z1_m: 3.24,
      z0_end_m: 5, z1_end_m: 5.24, orient: null }),
  ];
  buildMembers(group, rafters, CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "RF1");
  const merged = group.children.find(
    (child) => child instanceof THREE.Mesh && carriesMemberIdentity(child)) as THREE.Mesh;
  assert(merged, "Raked members merge into one identity-carrying mesh");
  assert(resolveMemberPickUid(merged, null, 0) === "RF1::rafter-000",
    "The first triangle belongs to the first rafter");
  assert(resolveMemberPickUid(merged, null, TRIANGLES_PER_MEMBER_BOX - 1) === "RF1::rafter-000",
    "The last triangle of the first box still belongs to the first rafter");
  assert(resolveMemberPickUid(merged, null, TRIANGLES_PER_MEMBER_BOX) === "RF1::rafter-001",
    "The next box is the next rafter");
  assert(resolveMemberPickUid(merged, null, TRIANGLES_PER_MEMBER_BOX * 9) === null,
    "A faceIndex past the merge resolves to nothing");
}

// The prefix-sum table itself: a merge of members with *different* triangle counts. Dividing
// by 12 gets every one of these wrong after the first, silently, in the browser.
function checkPrefixSumHandlesMixedShapes() {
  const starts = [0, 12, 32, 44];
  assert(memberIndexForTriangle(starts, 0) === 0, "The first triangle is the first member");
  assert(memberIndexForTriangle(starts, 11) === 0, "The last of member 0 is still member 0");
  assert(memberIndexForTriangle(starts, 12) === 1, "The boundary starts the next member");
  assert(memberIndexForTriangle(starts, 31) === 1, "A 20-triangle member holds its whole span");
  assert(memberIndexForTriangle(starts, 32) === 2, "And hands over at its own end");
  assert(memberIndexForTriangle(starts, 44) === null, "One past the merge resolves to nothing");
  assert(memberIndexForTriangle(starts, -1) === null, "A negative faceIndex is not a pick");
}

// A birdsmouthed rafter draws its notch, and still resolves to itself when picked.
function checkSeatedRafterIsNotchedAndPickable() {
  const group = new THREE.Group();
  const seated = member({
    key: "rafter-000", category: "rafter", p0: [0, 0], p1: [3, 0],
    z0_m: 3, z1_m: 3.3, z0_end_m: 4, z1_end_m: 4.3, orient: null,
    seat: { plate_top_z_m: 3.2, heel: [0.3, 0], seat_run_m: 0.3 },
  });
  const plain = member({ key: "rafter-001", category: "rafter", p0: [0, 0.6], p1: [3, 0.6],
    z0_m: 3, z1_m: 3.3, z0_end_m: 4, z1_end_m: 4.3, orient: null });
  buildMembers(group, [seated, plain], CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "RF1");
  const merged = group.children.find(
    (child) => child instanceof THREE.Mesh && carriesMemberIdentity(child)) as THREE.Mesh;
  assert(merged, "Seated and plain rafters merge together");
  const starts = merged.userData.triangleStarts as number[];
  assert(starts[1] !== TRIANGLES_PER_MEMBER_BOX,
    "A notched rafter contributes a different triangle count than a box");
  assert(resolveMemberPickUid(merged, null, starts[1] - 1) === "RF1::rafter-000",
    "The notched rafter's last triangle is still its own");
  assert(resolveMemberPickUid(merged, null, starts[1]) === "RF1::rafter-001",
    "And the plain rafter starts exactly where the table says");

  // The notch itself: a heel cut 0.3 in from the tail, then a flat seat at the plate top,
  // one seat run long, ending where the underside meets the plate.
  const verts = seatedProfileVertices(seated, CENTER);
  assert(verts && verts.length === 14, "A seated tail is a seven-point profile, twice");
  const onSeat = verts!.filter(([, y]) => Math.abs(y - 3.2) < 1e-9);
  assert(onSeat.length === 4, "Two profile corners sit on the plate, on each face");
}

// A formed drip-edge leg sweeps its own ring (resolve/geometry_members.py::_ring_sweep): the
// ring at p0 in the run's (left-normal, up) frame, again at p1 risen by the run's rise.
function checkSectionRingIsSweptAndPickable() {
  const ring: [number, number][] = [[0.1, 0], [-0.1, 0], [-0.1, 0.02], [0.1, 0.05]];
  const leg = member({
    key: "rake-hi-0-drip-edge-face", category: "drip_edge", p0: [0, 0], p1: [0, 3],
    z0_m: 2, z1_m: 2.05, z0_end_m: 3.5, z1_end_m: 3.55, orient: null, section_ring: ring,
  });
  const verts = sectionRingVertices(leg, CENTER);
  assert(verts && verts.length === 8, "A four-point ring, twice");
  // The run goes +y, whose left normal is -x, so the ring's +s lands at smaller scene x.
  const near = verts!.slice(0, 4);
  assert(near.some(([x, y, z]) => Math.abs(x + 0.1) < 1e-9 && Math.abs(y - 2) < 1e-9
    && Math.abs(z) < 1e-9), "The ring's +s corner sits on the left normal at z0");
  const far = verts!.slice(4);
  assert(far.every(([, , z]) => Math.abs(z + 3) < 1e-9), "The far ring sits at p1");
  assert(Math.min(...far.map(([, y]) => y)) === 3.5, "…risen by the rake's own rise");

  const group = new THREE.Group();
  buildMembers(group, [leg], CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "RF1");
  const merged = group.children.find(
    (child) => child instanceof THREE.Mesh && carriesMemberIdentity(child)) as THREE.Mesh;
  assert(merged, "A ringed member draws in the merged sweep bucket");
  const starts = merged.userData.triangleStarts as number[];
  assert(starts[1] === 12, "Two fan caps of two triangles plus four side quads");
  assert(resolveMemberPickUid(merged, null, 11) === "RF1::rake-hi-0-drip-edge-face",
    "Every triangle of the leg picks the leg");
}

// Each lap is one fixed depth step nearer than what it laps, and the trim meshes split out of
// the raked merge still pick their own members.
function checkTrimDrawsAtItsDepthTier() {
  const tiers = [PROFILED_METAL_SKIN_POLYGON_OFFSET, TRIM_POLYGON_OFFSET, EAVE_RAKE_POLYGON_OFFSET,
    PAN_END_POLYGON_OFFSET];
  assert(tiers.every((t, i) => t.polygonOffsetFactor === 0
    && (i === 0 || t.polygonOffsetUnits <= tiers[i - 1].polygonOffsetUnits - 2)),
  "skin > trim > eave/rake > pan end, two units apart so rounding cannot tie them");
  const solid = createSolidMaterial({ category: "cladding_trim", assembly: null, material: null },
    undefined, "schematic", RESOLVED_NORDIC_PALETTE.light);
  assert(solid.polygonOffsetUnits === TRIM_POLYGON_OFFSET.polygonOffsetUnits, "Solid trim takes its tier");
  const painted = createSolidMaterial({ category: "cladding_trim", assembly: null, material: null },
    undefined, "nordic", RESOLVED_NORDIC_PALETTE.light);
  assert(painted.metalness < 0.1 && painted.polygonOffsetUnits === TRIM_POLYGON_OFFSET.polygonOffsetUnits,
    "Cladding trim is painted PVDF like its skin, at the trim tier");
  const lapped = createSolidMaterial({ category: "cladding_trim", assembly: null, material: null,
    under_skin: true }, undefined, "nordic", RESOLVED_NORDIC_PALETTE.light);
  assert(lapped.polygonOffsetUnits > PROFILED_METAL_SKIN_POLYGON_OFFSET.polygonOffsetUnits,
    "Trim the skin laps draws behind the skin");
  const raked = { p0: [0, 0] as [number, number], p1: [4, 0] as [number, number], z0_m: 3,
    z1_m: 3.05, z0_end_m: 5, z1_end_m: 5.05, orient: null };
  const group = new THREE.Group();
  buildMembers(group, [member({ key: "rafter-0", category: "rafter", ...raked }),
    member({ key: "eave-0", category: "drip_edge", ...raked }),
    member({ key: "gutter-0", category: "gutter", ...raked }),
    member({ key: "eave-1", category: "drip_edge", ...raked }),
    member({ key: "flange-0", category: "drip_edge", under_skin: true, ...raked })],
  CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "RF1");
  const meshes = group.children.filter(carriesMemberIdentity) as THREE.Mesh[];
  const unitsOf = (mesh: THREE.Mesh) => (mesh.material as THREE.Material).polygonOffsetUnits;
  const eave = meshes.find((mesh) => unitsOf(mesh) === EAVE_RAKE_POLYGON_OFFSET.polygonOffsetUnits);
  const gutter = meshes.find((mesh) => unitsOf(mesh) === TRIM_POLYGON_OFFSET.polygonOffsetUnits);
  const flange = meshes.find((mesh) => unitsOf(mesh) === lapped.polygonOffsetUnits);
  assert(meshes.length === 4 && eave && gutter && flange,
    "Lumber, eave pieces, gutter and the lapped flange draw as four meshes");
  assert(resolveMemberPickUid(flange, null, 0) === "RF1::flange-0", "The lapped flange picks itself");
  assert(resolveMemberPickUid(eave, null, 13) === "RF1::eave-1", "The second eave box picks eave-1");
  assert(resolveMemberPickUid(gutter, null, 0) === "RF1::gutter-0", "The gutter picks itself");
}

// All three i-joist plies share one instance index per member, so clicking a flange and
// clicking the web select the same joist.
function checkIJoistPliesShareOneIdentity() {
  const group = new THREE.Group();
  const joists = [
    member({ key: "joist-000", category: "joist", shape: "i_joist", p0: [0, 0], p1: [4, 0],
      z0_m: 2.4, z1_m: 2.7, flange_width_m: 0.06, flange_thickness_m: 0.03,
      web_thickness_m: 0.01, orient: null }),
    member({ key: "joist-001", category: "joist", shape: "i_joist", p0: [0, 0.4], p1: [4, 0.4],
      z0_m: 2.4, z1_m: 2.7, flange_width_m: 0.06, flange_thickness_m: 0.03,
      web_thickness_m: 0.01, orient: null }),
  ];
  buildMembers(group, joists, CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "FL1");
  const plies = group.children.filter((child) => child instanceof THREE.InstancedMesh);
  assert(plies.length === 3, "An i-joist bucket is three plies (top flange, bottom flange, web)");
  for (const ply of plies) {
    assert(resolveMemberPickUid(ply, 1, null) === "FL1::joist-001",
      "Every ply resolves instance 1 to the same joist");
  }
}

// A seated I-joist rafter takes the engine's seat cut, never straight plies through the plate,
// and still reads as an I: flanges at the flange width, a web at the web's.
function checkSeatedIJoistIsNotchedNotPlied() {
  const group = new THREE.Group();
  const rafter = member({ key: "rafter-000", category: "rafter", shape: "i_joist", p0: [0, 0],
    p1: [3, 0], z0_m: 3, z1_m: 3.3, z0_end_m: 4, z1_end_m: 4.3, orient: null,
    flange_width_m: 0.06, flange_thickness_m: 0.03, web_thickness_m: 0.01,
    seat: { plate_top_z_m: 3.2, heel: [0.3, 0], seat_run_m: 0.3 } });
  buildMembers(group, [rafter], CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "RF1");
  assert(!group.children.some((child) => child instanceof THREE.InstancedMesh),
    "A seated i-joist is not the three-ply instanced bucket");
  assert(group.children.length === 1, "It draws as one merged notched mesh");
  const widths = new Set(seatedIJoistParts(rafter, CENTER)!.map((part) => {
    const [a, b] = [part[0], part[part.length / 2]];
    return Math.round(Math.hypot(a[0] - b[0], a[2] - b[2]) * 1000);
  }));
  assert(widths.has(60) && widths.has(10) && widths.size === 2, "Flanges and a web, not a block");
  const lowest = Math.min(...seatedIJoistParts(rafter, CENTER)!.flat()
    .filter(([x]) => x > 0.3 + 1e-6 && x < 0.6 - 1e-6).map(([, y]) => y));
  assert(lowest >= 3.2 - 1e-6, "Nothing hangs below the plate top inside the seat");
}

// A member skipped at build time (no plan run, so no raked box) must not shift the identities
// of the members after it — that is exactly the off-by-one an index-based scheme invites.
function checkSkippedMemberDoesNotShiftIdentities() {
  const group = new THREE.Group();
  const degenerate = member({ key: "rafter-bad", category: "rafter", p0: [2, 2], p1: [2, 2],
    z0_m: 3, z1_m: 3.24, z0_end_m: 5, z1_end_m: 5.24, orient: null });
  const good = member({ key: "rafter-good", category: "rafter", p0: [0, 0], p1: [4, 0],
    z0_m: 3, z1_m: 3.24, z0_end_m: 5, z1_end_m: 5.24, orient: null });
  buildMembers(group, [degenerate, good], CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "RF1");
  const merged = group.children.find(
    (child) => child instanceof THREE.Mesh && carriesMemberIdentity(child)) as THREE.Mesh;
  assert(merged, "The drawable rafter still produces a merged mesh");
  assert(resolveMemberPickUid(merged, null, 0) === "RF1::rafter-good",
    "The first drawn box is the first member that actually drew, not the first in the list");
}

// The outline the panel draws over a picked member has to land on the member. Assert its
// bounds against the member's own extents for both a prism and a raked stick.
function checkHighlightOutlineMatchesTheMember() {
  const stud = member({ key: "stud-000", p0: [1, 2], p1: [1, 2], z0_m: 0.5, z1_m: 3 });
  const outline = buildMemberHighlight(stud, CENTER, 0xff0000);
  assert(outline, "A prismatic member gets an outline");
  outline!.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(outline!);
  assert(Math.abs(box.min.y - 0.5) < 1e-6 && Math.abs(box.max.y - 3) < 1e-6,
    "The stud outline spans exactly z0..z1");
  assert(Math.abs(box.getCenter(new THREE.Vector3()).x - 1) < 1e-6,
    "The stud outline is centred on the stud's plan position");

  const rafter = member({ key: "rafter-000", category: "rafter", p0: [0, 0], p1: [4, 0],
    z0_m: 3, z1_m: 3.24, z0_end_m: 5, z1_end_m: 5.24, orient: null });
  const raked = buildMemberHighlight(rafter, CENTER, 0xff0000);
  assert(raked, "A raked member gets an outline");
  raked!.updateMatrixWorld(true);
  const rakedBox = new THREE.Box3().setFromObject(raked!);
  assert(Math.abs(rakedBox.min.y - 3) < 1e-6 && Math.abs(rakedBox.max.y - 5.24) < 1e-6,
    "The rafter outline follows the rake, low end to high end");

  const degenerate = member({ key: "rafter-bad", category: "rafter", p0: [2, 2], p1: [2, 2],
    z0_end_m: 5, z1_end_m: 5.24, orient: null });
  assert(buildMemberHighlight(degenerate, CENTER, 0xff0000) === null,
    "A member with no drawable box gets no outline rather than a degenerate one");
}

// locateMember is what turns a pick back into something the inspector can render.
function checkLocateMemberAgainstTheModel() {
  const stud = member({ key: "stud-003" });
  const model = {
    walls: [{ uid: "W1", tag: "W-101", storey: "L1", members: [stud] }],
    roofs: [], floors: [], stairs: [],
  } as unknown as Model;
  const located = locateMember(model, "W1::stud-003");
  assert(located?.member === stud && located?.ownerKind === "wall" && located?.ownerTag === "W-101"
    && located?.storey === "L1", "A member uid resolves to its member and its owner");
  assert(locateMember(model, "W1::stud-999") === null,
    "A member key the rebuild dropped resolves to null, not to a neighbour");
  assert(locateMember(model, "W9::stud-003") === null, "An unknown owner resolves to null");
  assert(locateMember(model, "W1") === null, "A plain element uid is not a member");

  // A brace (and a wedge, the same record) hosts its own sticks: without the braces pool a
  // picked drainage shim parsed to a uid nothing owned and the Inspector went blank.
  const shim = member({ key: "wedge", category: "blocking" });
  const braced = {
    walls: [], roofs: [], floors: [], stairs: [],
    braces: [{ uid: "BW1", tag: "WG-BW-R1E", storey: "main", kind: "wedge", members: [shim] },
             { uid: "KB1", tag: "KB-P-1", storey: "main", members: [member({ key: "brace" })] }],
  } as unknown as Model;
  assert(locateMember(braced, "BW1::wedge")?.ownerKind === "wedge",
    "A picked wedge resolves to its wedge, not to nothing");
  assert(locateMember(braced, "KB1::brace")?.ownerKind === "brace",
    "A knee brace with no kind on the record still resolves as a brace");
}

function bar(key: string, path: [number, number, number][], closed: boolean): RebarBar {
  const zs = path.map((p) => p[2]);
  return {
    key, parent_uid: "FT1", category: "rebar", profile: "#4", shape: "bar",
    width_m: 0.0127, depth_m: 0.0127, p0: [path[0][0], path[0][1]],
    p1: [path[path.length - 1][0], path[path.length - 1][1]],
    z0_m: Math.min(...zs), z1_m: Math.max(...zs), length_m: 1, path, closed,
    rebar: { role: closed ? "ties" : "vertical", bar: 4, coating: "hdg-a767", spacing_in: 12,
      piece: 1, pieces: 1, placed_m: 1, lap_m: 0, hook_m: 0, cut_m: 1, hook_kinds: [],
      weight_lb: 0.67, note: null },
  };
}

// A hoop is one closed tube among many in a merged mesh: a ray through its side must resolve
// to THAT hoop — not its neighbour, and not the host footing.
function checkRebarHoopPickResolvesToOneHoop() {
  const square = (x0: number, z: number): [number, number, number][] =>
    [[x0, 0, z], [x0 + 0.3, 0, z], [x0 + 0.3, 0.3, z], [x0, 0.3, z]];
  const hoopA = bar("PT-1/ties/001", square(0, 0.5), true);
  const hoopB = bar("PT-1/ties/002", square(1, 0.8), true);
  const dowel = bar("PT-1/dowel/001", [[2, 0, 0], [2, 0, 1], [2.3, 0, 1]], false);
  const straight = bar("PT-1/vertical/001", [[3, 0, 0], [3, 0, 2]], false);
  assert(isStraightBar(straight) && !isStraightBar(hoopA) && !isStraightBar(dowel),
    "Two-point open bars instance; hoops and hooked bars are tubes");
  assert(tubePath(hoopA).length === 5 && tubePath(hoopA)[4].join() === hoopA.path[0].join(), "A closed loop repeats its first point");

  const sets = [{ uid: "FT1", tag: "PT-1", storey: "L1", host_kind: "Post", scope: "column",
    trades: ["concrete"], provenance: null, members: [hoopA, hoopB, dowel, straight] }] as RebarSet[];
  const meshes = buildRebarMeshes(sets, CENTER, "schematic");
  const tube = meshes.find((mesh) => !(mesh instanceof THREE.InstancedMesh));
  const instanced = meshes.find((mesh) => mesh instanceof THREE.InstancedMesh);
  assert(tube && instanced && meshes.every(carriesMemberIdentity), "Both buckets carry identity");
  assert(resolveMemberPickUid(instanced, 0, null) === "FT1::PT-1/vertical/001",
    "The straight bar is instance 0");

  const hits = (x: number) => {
    const ray = new THREE.Raycaster(new THREE.Vector3(x, 3, 0), new THREE.Vector3(0, -1, 0));
    tube.updateMatrixWorld(true);
    return ray.intersectObject(tube, false)
      .map((hit) => resolveMemberPickUid(tube, hit.instanceId, hit.faceIndex));
  };
  const throughA = hits(0.15);
  assert(throughA.length > 0 && throughA.every((uid) => uid === "FT1::PT-1/ties/001"),
    `A ray through hoop A resolves to hoop A alone: ${throughA.join()}`);
  const throughB = hits(1.15);
  assert(throughB.length > 0 && throughB.every((uid) => uid === "FT1::PT-1/ties/002"),
    `…and one through hoop B to hoop B alone: ${throughB.join()}`);

  const model = { walls: [], roofs: [], floors: [], stairs: [] } as unknown as Model;
  const located = locateMember(model, "FT1::PT-1/ties/002", sets);
  assert(located?.bar === hoopB && located.ownerKind === "rebar" && located.ownerTag === "PT-1",
    "The rebar pool resolves a bar uid to its bar and host");
  assert(locateMember(model, "FT1::PT-1/ties/002") === null,
    "Before the lazy payload lands, a bar uid resolves to nothing");
}

// Sticks of one grouped part (a drip edge's legs) share one pick uid, and locating that uid
// returns every leg so the highlight outlines the whole part.
function checkGroupedMembers() {
  const legs = ["flange", "nose", "face", "kick"].map((leg) =>
    member({ key: `E1-drip-edge-${leg}`, group: "E1-drip-edge", category: "drip_edge" }));
  const lone = member({ key: "E1-fascia", category: "fascia" });
  const uids = memberUidsFor("RF-1", [...legs, lone]);
  assert(new Set(uids.slice(0, 4)).size === 1 && uids[0] === "RF-1::E1-drip-edge",
    "Every leg of a group resolves to one pick uid");
  assert(uids[4] === "RF-1::E1-fascia", "An ungrouped member keeps its own key");
  const model = { roofs: [{ uid: "RF-1", tag: "RF-HOUSE", storey: "L1", members: [...legs, lone] }] } as unknown as Model;
  const located = locateMember(model, "RF-1::E1-drip-edge");
  assert(located?.group?.length === 4, "locateMember returns every stick of the group");
  assert(locateMember(model, "RF-1::E1-fascia")?.group === undefined,
    "An ungrouped member locates alone");
}

export function runMemberPickingTests() {
  checkGroupedMembers();
  checkSawtoothStringerCaps();
  checkCutProfileAndConnectorMesh();
  checkMemberUidScheme();
  checkInstancedBucketResolvesPerStud();
  checkMergedBucketResolvesPerBox();
  checkPrefixSumHandlesMixedShapes();
  checkSeatedRafterIsNotchedAndPickable();
  checkSectionRingIsSweptAndPickable();
  checkTrimDrawsAtItsDepthTier();
  checkIJoistPliesShareOneIdentity();
  checkSeatedIJoistIsNotchedNotPlied();
  checkSkippedMemberDoesNotShiftIdentities();
  checkHighlightOutlineMatchesTheMember();
  checkLocateMemberAgainstTheModel();
  checkRebarHoopPickResolvesToOneHoop();
}

function checkSawtoothStringerCaps() {
  const profile: [number, number][] = [[0, 0], [3, 1.5], [3, 2.5], [2, 2.5],
    [2, 2], [1, 2], [1, 1.5], [0.5, 1.5], [0, 1.5]];
  for (const reversed of [false, true]) {
    const stringer = member({
      key: "stringer-0", category: "stringer", p0: [2, 3], p1: [2, reversed ? 0 : 6],
      z0_m: 0, z1_m: 1.5, z0_end_m: 1.5, z1_end_m: 2.5,
      elevation_profile: profile, plan_width_m: 0.0381,
    });
    const geometry = rakedBoxGeometry(stringer, CENTER)!;
    const positions = geometry.getAttribute("position");
    const indices = geometry.getIndex()!;
    let capArea = 0;
    const capNormal = new THREE.Vector3();
    for (let i = 0; i < indices.count; i += 3) {
      const corners = [indices.getX(i), indices.getX(i + 1), indices.getX(i + 2)];
      if (!corners.every((index) => index < profile.length)) continue;
      const [a, b, c] = corners.map((index) => new THREE.Vector3().fromBufferAttribute(positions, index));
      const normal = new THREE.Vector3().crossVectors(b.clone().sub(a), c.clone().sub(a));
      capArea += normal.length() / 2;
      if (capNormal.lengthSq() === 0) capNormal.copy(normal);
      else assert(normal.dot(capNormal) > 0, "Every cap triangle has consistent winding");
    }
    const area = Math.abs(profile.reduce((sum, [s, z], i) => {
      const [nextS, nextZ] = profile[(i + 1) % profile.length];
      return sum + s * nextZ - nextS * z;
    }, 0)) / 2;
    assert(Math.abs(capArea - area) < 1e-6, "Cap triangles tile the seats without filling notches");
    const acrossWidth = new THREE.Vector3().fromBufferAttribute(positions, profile.length)
      .sub(new THREE.Vector3().fromBufferAttribute(positions, 0));
    assert(capNormal.dot(acrossWidth) < 0, "The near cap faces outward on either run direction");
    const group = new THREE.Group();
    buildMembers(group, [stringer, { ...stringer, key: "stringer-1" }], CENTER,
      "schematic", RESOLVED_NORDIC_PALETTE.light, "ST1");
    const mesh = group.children.find((child) => child instanceof THREE.Mesh) as THREE.Mesh;
    const lastTriangle = mesh.geometry.getIndex()!.count / 3 - 1;
    assert(resolveMemberPickUid(mesh, null, 0) === "ST1::stringer-0"
      && resolveMemberPickUid(mesh, null, lastTriangle) === "ST1::stringer-1",
    "Concave cap triangle counts preserve stringer picking");
    const highlight = buildMemberHighlight(stringer, CENTER, "#ffcc00");
    assert(highlight, "The highlight uses the cut stringer silhouette");
    geometry.dispose();
  }
}

function checkCutProfileAndConnectorMesh() {
  const slat = member({
    key: "slat-0-2", category: "brace", p0: [2, 3], p1: [2, 4],
    z0_m: 1, z1_m: 1.1, z0_end_m: 2, z1_end_m: 2,
    plan_width_m: 0.089, elevation_profile: [[0, 1], [1, 1.9], [1, 2], [0.9, 2], [0, 1.1]],
  });
  const vertices = elevationProfileVertices(slat, CENTER);
  assert(vertices?.length === 10, "The cut profile draws five corners on each face");
  assert(vertices.every(([x]) => Math.abs(Math.abs(x - 2) - 0.0445) < 1e-9),
    "Cut boards preserve their 3.5-inch depth on a rotated run");
  assert(vertices.filter(([, y]) => y === 2).length === 4,
    "Both miter long points reach the top plate on both faces");
  const group = new THREE.Group();
  buildMembers(group, [slat], CENTER, "schematic", RESOLVED_NORDIC_PALETTE.light, "SB1");
  const mesh = group.children.find((child) => child instanceof THREE.Mesh) as THREE.Mesh;
  assert(mesh && resolveMemberPickUid(mesh, null, 0) === "SB1::slat-0-2",
    "A cut slat remains individually pickable");
  const highlight = buildMemberHighlight(slat, CENTER, "#ffcc00");
  assert(highlight, "Picking outlines the cut board");
  const connector = {
    body_mesh: packMesh([[2, 3, 1], [2, 4, 1], [2, 3, 2]], [[0, 1, 2]]),
  } as Solid;
  const geometry = createSolidBodyMesh(connector, CENTER);
  assert(geometry?.getAttribute("position").count === 3,
    "The connector draws the engine mesh rather than its bounding prism");
  assert(geometry.getAttribute("position").getZ(0) === -3,
    "Connector meshes use the same project-to-scene transform as members");
  geometry.dispose();
}
