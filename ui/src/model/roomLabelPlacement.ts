// Which room names the plan prints in its default ("auto") label mode: a few at overview
// scale, more as the user zooms, never two overlapping. Hover never fires on touch, so this is
// the only way a phone user gets an orientation cue without tapping every room.
//
// Greedy by priority (largest room on screen first): a label is placed when it fits inside its
// own room and its box overlaps no label already placed.

export interface LabelBox { left: number; top: number; right: number; bottom: number }

export interface LabelCandidate {
  key: string;
  /** Higher places first; the projected room area, or Infinity for the hovered room. */
  priority: number;
  box: LabelBox;
}

/** Rough advance of the 12px bold label face, so text width needs no DOM measure. */
const CHAR_WIDTH_PX = 7;
const LABEL_HEIGHT_PX = 16;
/** Breathing room around a label, so two names never touch. */
const LABEL_GAP_PX = 4;

/** The box a one-line name occupies, centred on (x, y). */
export function nameLabelBox(name: string, x: number, y: number): LabelBox {
  const halfW = (name.length * CHAR_WIDTH_PX) / 2 + LABEL_GAP_PX;
  const halfH = LABEL_HEIGHT_PX / 2 + LABEL_GAP_PX / 2;
  return { left: x - halfW, top: y - halfH, right: x + halfW, bottom: y + halfH };
}

/** Whether a name fits inside a room of this on-screen size. */
export function nameFitsRoom(name: string, roomWidthPx: number, roomHeightPx: number): boolean {
  return roomWidthPx >= name.length * CHAR_WIDTH_PX + LABEL_GAP_PX && roomHeightPx >= LABEL_HEIGHT_PX + LABEL_GAP_PX;
}

const overlaps = (a: LabelBox, b: LabelBox) =>
  a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;

/** The keys whose labels are drawn. */
export function placeLabels(candidates: readonly LabelCandidate[]): Set<string> {
  const placed: LabelBox[] = [];
  const keys = new Set<string>();
  for (const candidate of [...candidates].sort((a, b) => b.priority - a.priority)) {
    if (placed.some((box) => overlaps(box, candidate.box))) continue;
    placed.push(candidate.box);
    keys.add(candidate.key);
  }
  return keys;
}
