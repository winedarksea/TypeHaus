import type { Model } from "./types";
import type { SelectionKind } from "../state/vocabulary";
import { humanizeOccupancy } from "./spaceLabels";
import { solidLabel } from "./solidLabels";

// Tag → record for every element a reader can name. The engine's derived surfaces — findings,
// conditions, transitions, panel schedules, take-off rollups — all address elements by their
// authored *tag*, while selection and zoom are keyed by *uid*. This is the one hop between them,
// built once per model and shared by every reader that wants a clickable tag.
//
// First writer wins: tags are unique per element family, and a collision across families would
// mean an authoring error the resolver already reports.

export interface TagRecord {
  uid: string;
  /** What `select` / `locateUid` call it; null for a family the locator cannot place. */
  kind: SelectionKind | null;
  storey: string | null;
  /** Human name: the type, occupancy or kind, falling back to the family and tag. */
  label: string;
}

function capitalize(text: string): string {
  return text ? text[0].toUpperCase() + text.slice(1) : text;
}

const ALARM_LABEL: Record<string, string> = {
  smoke: "Smoke alarm", co: "CO alarm", combo: "Smoke/CO alarm", heat: "Heat alarm",
  leak: "Leak sensor", freeze: "Freeze sensor", temperature: "Temperature sensor",
};

export function tagRecords(model: Model): Map<string, TagRecord> {
  const index = new Map<string, TagRecord>();
  const add = <T extends { tag: string; uid: string; storey?: string | null }>(
    records: readonly T[] | undefined, kind: SelectionKind | null, label: (record: T) => string,
  ) => {
    for (const record of records ?? []) {
      if (index.has(record.tag)) continue;
      index.set(record.tag, { uid: record.uid, kind, storey: record.storey ?? null, label: label(record) });
    }
  };
  const hostStorey = new Map((model.walls ?? []).map((wall) => [wall.tag, wall.storey]));
  const typeName = new Map((model.catalog?.canvas_object_types ?? []).map((type) => [type.tag, type.name]));

  add(model.walls, "wall", (wall) => `Wall ${wall.tag}`);
  for (const opening of model.openings ?? []) {
    if (index.has(opening.tag)) continue;
    const family = opening.kind === "rough_opening" ? "Rough opening" : opening.is_door ? "Door" : "Window";
    index.set(opening.tag, { uid: opening.uid, kind: "opening",
      storey: hostStorey.get(opening.host) ?? null, label: `${family} ${opening.tag}` });
  }
  add(model.rooms, "room", (room) => room.occupancy ? humanizeOccupancy(room.occupancy) : `Room ${room.tag}`);
  add(model.roofs, "roof", (roof) => `Roof ${roof.tag}`);
  add(model.solids, "solid", (solid) => solidLabel(solid));
  add(model.stairs, "stair", (stair) => `Stair ${stair.tag}`);
  add(model.floors, "floor", (floor) => `Floor framing ${floor.tag}`);
  // Placeables (outlets, switches, lights, equipment): what the circuits reader's device tags
  // and most MEP findings resolve against.
  add(model.canvas_objects, "canvas_object", (item) => {
    const name = item.type ? typeName.get(item.type) : undefined;
    return name ? capitalize(name) : item.kind ? capitalize(item.kind.replace(/_/g, " ")) : item.tag;
  });
  add(model.alarms, "alarm", (alarm) => ALARM_LABEL[alarm.kind] ?? `Alarm ${alarm.tag}`);
  add(model.footing_beddings, "footing_bedding", () => "Footing bedding");
  // Readers name these, but the locator has no plan geometry for them.
  add(model.solar_panels, null, (panel) => `PV module ${panel.tag}`);
  add(model.light_runs, null, (run) => `Light run ${run.tag}`);
  return index;
}

export function uidByTag(model: Model): Map<string, string> {
  return new Map([...tagRecords(model)].map(([tag, record]) => [tag, record.uid]));
}

const FLOOR_WORDS = new Set(["main", "first", "second", "third", "upper", "lower", "ground"]);

/** "main" → "Main floor", "court-upper" → "Court upper", "basement" → "Basement". */
export function storeyLabel(storey: string): string {
  const words = storey.split(/[-_\s]+/).filter(Boolean);
  const text = capitalize(words.join(" "));
  return words.length === 1 && FLOOR_WORDS.has(words[0].toLowerCase()) ? `${text} floor` : text;
}
