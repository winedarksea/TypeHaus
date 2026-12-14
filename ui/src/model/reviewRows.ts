// The Changes panel's reading of a review payload: plain words for a row, the storey → room →
// class grouping, and the one row order Previous / Next walks. Pure.
import type { ReviewChange, ReviewChangeKind, ReviewChanges, ReviewFinding } from "../engine/reviewTypes";
import type { Model } from "./types";
import { solidCategoryLabel } from "./solidLabels";
import { storeyLabel } from "./tagIndex";

const CLASS_WORD: Record<string, string> = {
  IfcWall: "Wall", IfcDoor: "Door", IfcWindow: "Window", IfcOpeningElement: "Opening",
  IfcSpace: "Room", IfcFurniture: "Furniture", IfcSanitaryTerminal: "Plumbing fixture",
  IfcBuildingElementProxy: "Element", IfcOutlet: "Outlet", IfcAirTerminal: "Register",
  IfcSwitchingDevice: "Switch", IfcLightFixture: "Light", IfcElectricDistributionBoard: "Panel",
  IfcJunctionBox: "Box", IfcFlowMeter: "Meter", IfcProtectiveDevice: "Protective device",
  IfcController: "Controller", IfcUnitaryEquipment: "Heat pump unit", IfcAirToAirHeatRecovery: "ERV",
  IfcFan: "Fan", IfcCommunicationsAppliance: "Data device", IfcAudioVisualAppliance: "AV device",
};

/** "IfcWall" → "Wall", "run:duct" → "Duct run", "solid:grade_beam" → "Grade beam". */
export function classWord(ifcClass: string): string {
  if (CLASS_WORD[ifcClass]) return CLASS_WORD[ifcClass];
  if (ifcClass.startsWith("run:")) {
    const kind = ifcClass.slice(4);
    return `${kind[0]?.toUpperCase() ?? ""}${kind.slice(1)} run`;
  }
  if (ifcClass.startsWith("solid:")) return solidCategoryLabel(ifcClass.slice(6));
  return ifcClass.replace(/^Ifc/, "").replace(/([a-z])([A-Z])/g, "$1 $2");
}

/** A tag-index label minus its trailing tag ("Wall W-102" → "Wall"); the row prints the tag. */
export function labelWithoutTag(label: string | null | undefined, tag: string): string | null {
  if (!label) return null;
  return label.endsWith(` ${tag}`) ? label.slice(0, -tag.length - 1) : label === tag ? null : label;
}

export const KIND_LABEL: Record<ReviewChangeKind, string> = {
  added: "Added", deleted: "Deleted", replaced: "Replaced", moved: "Moved", rotated: "Rotated",
  rehosted: "Rehosted", resized: "Resized", "attr-changed": "Changed",
};

/** Focus and Previous / Next identity: survives a delta change, unlike the evidence hash. */
export const rowKey = (change: ReviewChange): string => `${change.kind}:${change.uid}:${change.tag}`;

export interface ReviewRoomGroup { room: string | null; rows: ReviewChange[] }
export interface ReviewStoreyGroup { storey: string | null; label: string; rooms: ReviewRoomGroup[] }

const byText = (a: string | null, b: string | null) =>
  a === b ? 0 : a === null ? 1 : b === null ? -1 : a.localeCompare(b, undefined, { numeric: true });

/** Storeys in the model's order (unknown and none last), rooms by name, then class and tag. */
export function groupChanges(changes: readonly ReviewChange[], model: Model | null): ReviewStoreyGroup[] {
  const order = new Map((model?.storeys ?? []).map((s, i) => [s.tag, i]));
  const rank = (storey: string | null) => (storey !== null ? order.get(storey) : undefined) ?? Number.MAX_SAFE_INTEGER;
  const storeys = [...new Set(changes.map((c) => c.storey))]
    .sort((a, b) => rank(a) - rank(b) || byText(a, b));
  return storeys.map((storey) => {
    const onStorey = changes.filter((c) => c.storey === storey);
    const rooms = [...new Set(onStorey.map((c) => c.room))].sort(byText).map((room) => ({
      room,
      rows: onStorey.filter((c) => c.room === room).sort((a, b) =>
        classWord(a.ifc_class).localeCompare(classWord(b.ifc_class)) || byText(a.tag, b.tag)),
    }));
    return { storey, label: storey ? storeyLabel(storey) : "No storey", rooms };
  });
}

/** The panel's reading order, flattened: what Previous / Next steps through. */
export function orderedChanges(groups: readonly ReviewStoreyGroup[]): ReviewChange[] {
  return groups.flatMap((g) => g.rooms.flatMap((r) => r.rows));
}

/** New findings that name this row's tag: a possible dependency, never a stated cause. */
export function findingsNaming(change: ReviewChange, findings: readonly ReviewFinding[]): ReviewFinding[] {
  return findings.filter((f) => f.element_tags.includes(change.tag)
    || (change.was_tag !== null && f.element_tags.includes(change.was_tag)));
}

/** What moved underneath the comparison, in words; empty when nothing did. */
export function movedLayers(changes: ReviewChanges): string[] {
  return [
    changes.source_changed && "plan source",
    changes.engine_changed && "engine code",
    changes.output_changed && "resolved model",
  ].filter((x): x is string => Boolean(x));
}

/** A union of plan bboxes (old and new together), for one frame that shows both. */
export function changeBounds(change: ReviewChange): [number, number, number, number] | null {
  const boxes = [change.old?.bbox, change.new?.bbox].filter((b): b is [number, number, number, number] => !!b);
  if (!boxes.length) return null;
  return [Math.min(...boxes.map((b) => b[0])), Math.min(...boxes.map((b) => b[1])),
    Math.max(...boxes.map((b) => b[2])), Math.max(...boxes.map((b) => b[3]))];
}
