import {
  BIFOLD_LEADING_EDGE_FRACTION,
  bifoldDoorStrokes,
  bifoldFoldOffset,
  doorStrokeGlyph,
  hostWallThicknessM,
  overheadDoorStrokes,
  passageStrokes,
  pocketDoorStrokes,
  slidingDoorStrokes,
  windowStrokeGlyph,
  WINDOW_SASH_PROJECTION_FRACTION,
  WINDOW_TRACK_OFFSET_FRACTION,
} from "./doorSymbols";
import { WINDOW_OPERATION_LABELS } from "../components/WindowSettingsPopover";
import { doorTypeLabel } from "../components/DoorSettingsPopover";
import { OpeningHandButtons } from "../components/OpeningHandButtons";
import type { DoorOperation, SlidingDoorDimensions, Vec2, WindowOperation } from "./types";

const CENTER: Vec2 = [100, 50];
const TOLERANCE = 1e-9;

function distance(a: Vec2, b: Vec2): number {
  return Math.hypot(a[0] - b[0], a[1] - b[1]);
}

// The bolted-side button shows the stated side and writes the word the engine serves.
function checkBoltedSideButton() {
  let written: unknown;
  const hand = { passive_leaf: null, passive_leaf_next: "east" };
  const tree = OpeningHandButtons({ opening: { is_door: true, hand } as never,
    operation: "double_swing", update: (fields) => { written = fields; } });
  const button = [tree?.props.children].flat(2).find(
    (child) => child && child.props["data-testid"] === "flip-passive-leaf");
  button?.props.onClick();
  if (!button?.props.children.join("").includes("not stated")
    || JSON.stringify(written) !== '{"passive_leaf":"east"}') {
    throw new Error("A French pair must offer its bolted side, stated or not");
  }
}

export function runDoorSymbolTests() {
  checkBoltedSideButton();
  // A wall running left→right on screen, door operating toward the bottom of the screen.
  const width = 80;
  const overhead = overheadDoorStrokes(CENTER, 0, 1, width, 60);
  const [panel, leftTrack, rightTrack, parked] = overhead;
  if (overhead.length !== 4 || panel.dashed) {
    throw new Error("An overhead door draws a solid closed panel plus three dashed track lines");
  }
  if (!leftTrack.dashed || !rightTrack.dashed || !parked.dashed) {
    throw new Error("Overhead track and the parked panel are above the cut plane and must be dashed");
  }
  if (Math.abs(distance(panel.points[0], panel.points[1]) - width) > TOLERANCE) {
    throw new Error("The closed overhead panel must span the full rough opening");
  }
  if (overhead.some((stroke) => stroke.points.some(([, y]) => y > CENTER[1] + TOLERANCE))) {
    throw new Error("Overhead track must project to the handed operating side only");
  }

  // Handing flips the whole glyph to the other side of the wall, as the swing arc does.
  const flipped = overheadDoorStrokes(CENTER, 0, -1, width, 60);
  if (flipped.some((stroke) => stroke.points.some(([, y]) => y < CENTER[1] - TOLERANCE))) {
    throw new Error("A flipped overhead door must project its track to the opposite side");
  }

  // Rigid leaves: both segments of a folded half are exactly a quarter of the opening.
  const [leftHalf] = bifoldDoorStrokes(CENTER, 0, 1, width);
  const leafLength = width / 4;
  const [jamb, knuckle, leadingEdge] = leftHalf.points;
  if (Math.abs(distance(jamb, knuckle) - leafLength) > 1e-9
    || Math.abs(distance(knuckle, leadingEdge) - leafLength) > 1e-9) {
    throw new Error("Bifold leaves must be drawn at their real quarter-opening length");
  }
  if (knuckle[1] >= jamb[1]) {
    throw new Error("The bifold knuckle must fold toward the handed operating side");
  }
  const expectedRun = (width / 2) * BIFOLD_LEADING_EDGE_FRACTION;
  if (Math.abs(bifoldFoldOffset(width, expectedRun) - (CENTER[1] - knuckle[1])) > 1e-9) {
    throw new Error("The drawn fold offset must match the published isoceles solution");
  }
  if (bifoldDoorStrokes(CENTER, 0, 1, width).length !== 2) {
    throw new Error("A bifold pair draws one folded run per half of the opening");
  }

  checkBypassLeavesRunInsideTheFrame();
  checkPocketPanelRecedesIntoTheWall(width);
  checkPassageDrawsItsJambsOnly(width);
  checkStrokeGlyphDispatch();
  checkHostWallThickness();
}

// A 60" set in a 4 3/4" wall whose centre stands off the axis, as the engine serves it.
const SLIDING: SlidingDoorDimensions = {
  finished_width_m: 1.4986, leaf_width_m: 0.762, leaf_thickness_m: 0.034925,
  lane_pitch_m: 0.0428625, overlap_m: 0.0254, jamb_thickness_m: 0.0254,
  centre_normal_m: 0.01, frame_normal_low_m: -0.0503, frame_normal_high_m: 0.0703,
};

/** Two lapping leaves inside the wall depth, the operating side's at the -along jamb. */
function checkBypassLeavesRunInsideTheFrame() {
  const scale = 100;
  const spans = (operatingSign: number) =>
    slidingDoorStrokes([0, 0], 0, operatingSign, SLIDING, scale).map(({ points }) => {
      const xs = points.map(([x]) => x / scale);
      const normals = points.map(([, y]) => -y / scale); // screen y is inverted
      return { x0: Math.min(...xs), x1: Math.max(...xs), n0: Math.min(...normals), n1: Math.max(...normals) };
    });
  const [room, back, ...jambs] = spans(1);
  const close = (a: number, b: number) => Math.abs(a - b) < TOLERANCE;
  if (jambs.length !== 2) throw new Error("A bypass pair draws its two jambs");
  if (!close(room.x0, -SLIDING.finished_width_m / 2) || !close(back.x1, SLIDING.finished_width_m / 2)
    || !close(room.x1 - back.x0, SLIDING.overlap_m)) {
    throw new Error("Each leaf runs from its own jamb and laps the other by the served overlap");
  }
  if (!close(room.n0 - back.n0, SLIDING.lane_pitch_m)
    || !close((room.n0 + back.n1) / 2, SLIDING.centre_normal_m)) {
    throw new Error("The leaves ride lanes either side of the served track centre");
  }
  if (room.n1 > SLIDING.frame_normal_high_m || back.n0 < SLIDING.frame_normal_low_m) {
    throw new Error("Neither leaf may leave the wall depth");
  }
  const [flipped] = spans(-1);
  if (!close(flipped.x0, room.x0) || !close(flipped.n0, back.n0)) {
    throw new Error("Flipping the side swaps the lanes, not the jambs");
  }
}

/** A pocket panel stays on the wall axis and disappears one leaf width past the jamb. */
function checkPocketPanelRecedesIntoTheWall(width: number) {
  const stopHalf = 4;
  const strokes = pocketDoorStrokes(CENTER, 0, 1, 1, width, stopHalf);
  const [panel, receded, stop] = strokes;
  if (strokes.length !== 3 || panel.dashed) {
    throw new Error("A pocket door draws a solid closed panel, a dashed run and a dashed stop");
  }
  if (!receded.dashed || !stop.dashed) {
    throw new Error("Everything inside the pocket is concealed and must be dashed");
  }
  if (panel.points.concat(receded.points).some(([, y]) => Math.abs(y - CENTER[1]) > TOLERANCE)) {
    throw new Error("A pocket panel runs along the wall axis, with no standoff");
  }
  if (Math.abs(distance(receded.points[0], receded.points[1]) - width) > TOLERANCE) {
    throw new Error("The concealed run is the panel itself: one leaf width");
  }
  const pocketEnd = CENTER[0] + width / 2 + width;
  if (Math.abs(stop.points[0][0] - pocketEnd) > TOLERANCE
    || Math.abs(distance(stop.points[0], stop.points[1]) - 2 * stopHalf) > TOLERANCE) {
    throw new Error("The pocket stop must close the far end of the cavity, across the wall");
  }
}

/** A leafless passage draws two solid jambs across the wall at the opening edges. */
function checkPassageDrawsItsJambsOnly(width: number) {
  const strokes = passageStrokes(CENTER, 0, width, 3);
  const xs = strokes.map((stroke) => stroke.points[0][0]).sort((a, b) => a - b);
  if (strokes.length !== 2 || strokes.some((stroke) => stroke.dashed)
    || Math.abs(xs[1] - xs[0] - width) > TOLERANCE
    || strokes.some((stroke) => Math.abs(distance(stroke.points[0], stroke.points[1]) - 6) > TOLERANCE)) {
    throw new Error("A passage draws one solid jamb across the wall at each opening edge");
  }
}

/**
 * The dispatcher is what keeps the canvas from re-deriving a glyph per operation: the
 * hinged operations opt out (they draw a leaf plus an arc), and the absolute dimensions
 * scale from metres so a wider door does not get a deeper standoff.
 */
function checkStrokeGlyphDispatch() {
  const hostWallThicknessM = 0.1651; // 2x6 studs with 1/2" board each side
  const pixelsPerMeter = 40;
  const glyph = (operation: DoorOperation) => doorStrokeGlyph({
    operation, center: CENTER, angleRadians: 0, operatingSign: 1, parkJambSign: 1,
    widthM: 1.5, heightM: 2.03, hostWallThicknessM, sliding: SLIDING, pixelsPerMeter,
  });
  if (glyph("swing") !== null || glyph("double_swing") !== null) {
    throw new Error("Hinged operations draw a leaf and an arc, not a stroke glyph");
  }
  const counts: [DoorOperation, number][] =
    [["overhead", 4], ["bifold", 2], ["slide", 4], ["pocket", 3]];
  for (const [operation, expected] of counts) {
    if (glyph(operation)?.length !== expected) {
      throw new Error(`${operation} must resolve to ${expected} strokes`);
    }
  }
  // The pocket stop's length comes from the wall, not the opening: it spans the cavity.
  const halfWallPx = (hostWallThicknessM / 2) * pixelsPerMeter;
  const stop = glyph("pocket")![2];
  if (Math.abs(distance(stop.points[0], stop.points[1]) - 2 * halfWallPx) > TOLERANCE) {
    throw new Error("The pocket stop must span the wall the panel hides in");
  }
}

/** Both mirrors of the engine must agree that a bare wall list sums to the wall depth. */
function checkHostWallThickness() {
  const layers = [
    { thickness_m: 0.0127 },
    { thickness_m: 0.14, is_cavity: false },
    { thickness_m: 0.14, is_cavity: true }, // batt in the stud bays: adds no depth
  ];
  if (Math.abs(hostWallThicknessM(layers) - 0.1527) > 1e-9) {
    throw new Error("Cavity layers share their host's slice and must not add wall depth");
  }
}

/**
 * Window sash glyphs and the two picker label maps. Grouped with the door symbols because
 * they are the same construction and the same claim: the plan symbol and the picker label
 * must both make a fixed (picture) unit distinguishable from an operable one of equal size,
 * which is the only thing separating them once they are cut into the same rough opening.
 */
export function runWindowSymbolTests() {
  // Same wall as above: running left→right on screen, sash operating toward the bottom.
  const input = {
    center: CENTER, angleRadians: 0, operatingSign: 1, parkJambSign: 1,
    widthM: 1, pixelsPerMeter: 80,
  };
  const widthPx = 80;
  const glyph = (operation: WindowOperation | undefined) =>
    windowStrokeGlyph({ ...input, operation });

  if (glyph("fixed").length !== 0) {
    throw new Error("A fixed picture window has no sash and must draw no hardware");
  }
  if (glyph(undefined).length !== 0) {
    throw new Error("An unknown operation must draw nothing rather than invent hardware");
  }

  const [casement] = glyph("casement");
  if (glyph("casement").length !== 1 || casement.dashed) {
    throw new Error("A casement is one solid tick from its hinge jamb");
  }
  const [hinge, freeStile] = casement.points;
  if (Math.abs(hinge[0] - (CENTER[0] + widthPx / 2)) > TOLERANCE || Math.abs(hinge[1] - CENTER[1]) > TOLERANCE) {
    throw new Error("The casement tick must start on the wall line at the handed hinge jamb");
  }
  if (freeStile[1] >= CENTER[1]) {
    throw new Error("The casement sash must project to the handed operating side");
  }
  const flippedHinge = windowStrokeGlyph({ ...input, operation: "casement", parkJambSign: -1 })[0].points[0];
  if (Math.abs(flippedHinge[0] - (CENTER[0] - widthPx / 2)) > TOLERANCE) {
    throw new Error("Flipping the handed jamb must move the casement hinge to the other jamb");
  }
  const flippedSide = windowStrokeGlyph({ ...input, operation: "casement", operatingSign: -1 })[0].points[1];
  if (flippedSide[1] <= CENTER[1]) {
    throw new Error("Flipping the operating side must swing the casement tick across the wall");
  }

  if (JSON.stringify(glyph("tilt_turn")) !== JSON.stringify(glyph("casement"))) {
    throw new Error("A tilt-turn hangs on a jamb and must draw the casement's tick");
  }

  const [awning] = glyph("awning");
  const [left, apex, right] = awning.points;
  if (Math.abs(left[0] - (CENTER[0] - widthPx / 2)) > TOLERANCE
    || Math.abs(right[0] - (CENTER[0] + widthPx / 2)) > TOLERANCE) {
    throw new Error("The awning chevron must span jamb to jamb");
  }
  if (Math.abs(apex[0] - CENTER[0]) > TOLERANCE || apex[1] >= CENTER[1]) {
    throw new Error("A top-hinged awning apexes at the centre, on the operating side");
  }
  if (Math.abs(CENTER[1] - apex[1] - widthPx * WINDOW_SASH_PROJECTION_FRACTION) > TOLERANCE) {
    throw new Error("The sash projection must be the published width fraction");
  }

  // The two non-projecting operations ride in the frame: their glyph is track, offset off
  // the wall line by less than a sash projects, so they never read as an opening leaf.
  const hung = glyph("double_hung");
  if (hung.length !== 1 || !hung[0].dashed) {
    throw new Error("A double-hung check rail is concealed track and must be dashed");
  }
  const trackOffset = CENTER[1] - hung[0].points[0][1];
  if (Math.abs(trackOffset - widthPx * WINDOW_TRACK_OFFSET_FRACTION) > TOLERANCE) {
    throw new Error("The track offset must be the published width fraction");
  }
  if (trackOffset >= widthPx * WINDOW_SASH_PROJECTION_FRACTION) {
    throw new Error("Track must sit closer to the wall than a projecting sash does");
  }
  const slider = glyph("slider");
  if (slider.length !== 2 || slider[0].dashed || !slider[1].dashed) {
    throw new Error("A slider draws its moving leaf solid and the half it crosses dashed");
  }
  if (slider[0].points[0][0] >= slider[1].points[1][0]) {
    throw new Error("The slider leaf must travel toward the handed park jamb");
  }

  // Every member of each vocabulary is labelled: a picker that falls through to a raw enum
  // value is the failure this map exists to prevent.
  const operations: WindowOperation[] = ["fixed", "casement", "double_hung", "slider", "awning",
                                        "tilt_turn"];
  for (const operation of operations) {
    if (!WINDOW_OPERATION_LABELS[operation]) {
      throw new Error(`Window operation ${operation} has no trade label`);
    }
  }
  if (!WINDOW_OPERATION_LABELS.fixed.includes("picture")) {
    throw new Error("The fixed label must say 'picture' — it is the one a client mis-picks");
  }

  // Every picker label carries leaf makeup; exterior French pairs and sliders must be
  // distinguishable without relying on their tags.
  const interior = { operation: "swing" as DoorOperation, exterior: false, glazed: false };
  if (doorTypeLabel(interior) !== "swing · solid") {
    throw new Error("An interior door label must state its leaf makeup");
  }
  if (doorTypeLabel({ ...interior, glazed: true }) !== "swing · glazed") {
    throw new Error("A glazed interior leaf must be labelled as such");
  }
  if (doorTypeLabel({ operation: "slide", exterior: true, glazed: true }) !== "sliding · glazed") {
    throw new Error("An exterior door label must state its glazing");
  }
}
