// Find: the palette's index of real destinations — rooms, element tags, products, sheets and
// notes — and the one ranking that puts them ahead of commands. Pure, so the ranking is tested
// without a model or a store (findIndex.test.ts).
import type { Model } from "./types";
import type { NoteEntry, SheetEntry } from "../engine/EngineClient";
import { humanizeOccupancy } from "./spaceLabels";

export type FindTarget =
  | { kind: "element"; uid: string }
  | { kind: "sheet"; number: string }
  | { kind: "note"; path: string }
  | { kind: "command"; id: string };

export interface FindEntry {
  /** Stable across reloads, so recents survive one: `el:<uid>`, `sheet:<n>`, `note:<path>`, `cmd:<id>`. */
  id: string;
  title: string;
  /** What it is, shown beside the title ("Room", "Light · Pendant", "Sheet"). */
  group: string;
  /** Identifiers matched whole or by prefix: tags, type tags, sheet numbers, product numbers. */
  keys: string[];
  /** Everything else worth a word match: names, room, brand. */
  text: string;
  target: FindTarget;
  disabled?: boolean;
}

/** Ranking tiers, best first. Commands drop a tier below destinations only when fuzzy. */
export const FIND_TIER = { exactKey: 0, prefix: 1, words: 2, fuzzy: 3, fuzzyCommand: 4 } as const;
const MAX_RESULTS = 60;
// Commands keep a few rows even when a broad query matches hundreds of elements.
const COMMAND_SLOTS = 6;

const words = (text: string) => text.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);

// Subsequence match; returns the gap total (lower = tighter) or null. `t` is lowercase.
export function fuzzyScore(query: string, t: string): number | null {
  let from = 0;
  let last = -1;
  let gaps = 0;
  for (const ch of query.toLowerCase()) {
    if (ch === " ") continue;
    const at = t.indexOf(ch, from);
    if (at === -1) return null;
    if (last >= 0) gaps += at - last - 1;
    last = at;
    from = at + 1;
  }
  return gaps;
}

// Lowercased once per entry, not per keystroke: entry lists are memoised per model.
interface Prepared { keys: string[]; title: string; hay: string[]; fuzzy: string }
const prepared = new WeakMap<FindEntry, Prepared>();
function prepare(entry: FindEntry): Prepared {
  let p = prepared.get(entry);
  if (!p) {
    p = {
      keys: entry.keys.map((k) => k.toLowerCase()),
      title: entry.title.toLowerCase(),
      hay: words(`${entry.title} ${entry.group} ${entry.keys.join(" ")} ${entry.text}`),
      fuzzy: `${entry.group} ${entry.title}`.toLowerCase(),
    };
    prepared.set(entry, p);
  }
  return p;
}

function tierOf(entry: FindEntry, q: string, qWords: string[]): { tier: number; score: number } | null {
  const { keys, title, hay, fuzzy } = prepare(entry);
  if (keys.includes(q)) return { tier: FIND_TIER.exactKey, score: 0 };
  if (title.startsWith(q) || keys.some((k) => k.startsWith(q))) return { tier: FIND_TIER.prefix, score: 0 };
  if (qWords.length && qWords.every((w) => hay.some((h) => h.startsWith(w)))) {
    return { tier: FIND_TIER.words, score: 0 };
  }
  const score = fuzzyScore(q, fuzzy);
  if (score === null) return null;
  // A subsequence spread over the whole string matches almost anything; past this it is noise.
  if (score > q.length * 3) return null;
  return { tier: entry.target.kind === "command" ? FIND_TIER.fuzzyCommand : FIND_TIER.fuzzy, score };
}

/**
 * Exact tag / sheet number, then name or tag prefix, then every word, then fuzzy; within a
 * tier a destination outranks a command, then the tighter match, then the shorter title.
 */
export function rankFind(query: string, entries: readonly FindEntry[]): FindEntry[] {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const qWords = words(q);
  const scored: { entry: FindEntry; tier: number; score: number }[] = [];
  for (const entry of entries) {
    const hit = tierOf(entry, q, qWords);
    if (hit) scored.push({ entry, ...hit });
  }
  scored.sort((a, b) => a.tier - b.tier
    || Number(a.entry.target.kind === "command") - Number(b.entry.target.kind === "command")
    || a.score - b.score
    || a.entry.title.length - b.entry.title.length
    || a.entry.title.localeCompare(b.entry.title));
  // Cap the list, but never let destinations crowd out every matching command.
  const isCommand = (x: (typeof scored)[number]) => x.entry.target.kind === "command";
  const commands = scored.filter(isCommand);
  const destinations = scored.filter((x) => !isCommand(x));
  const keptDestinations = new Set(destinations.slice(0, MAX_RESULTS - Math.min(COMMAND_SLOTS, commands.length)));
  const keptCommands = new Set(commands.slice(0, MAX_RESULTS - keptDestinations.size));
  return scored.filter((x) => keptDestinations.has(x) || keptCommands.has(x)).map((x) => x.entry);
}

/** Rooms and authored elements: what a reader names a thing by, and the uid zoom wants. */
export function modelFindEntries(model: Model): FindEntry[] {
  const catalog = model.catalog;
  const types = new Map((catalog?.canvas_object_types ?? []).map((t) => [t.tag, t]));
  const products = new Map((catalog?.products ?? []).map((p) => [p.tag, p]));
  const doorTypes = new Map((catalog?.door_types ?? []).map((t) => [t.tag, t]));
  const windowTypes = new Map((catalog?.window_types ?? []).map((t) => [t.tag, t]));
  const productKeys = (ref: string | null | undefined) => {
    const p = ref ? products.get(ref) : undefined;
    return p ? { keys: [p.tag, p.model, p.sku].filter(Boolean), text: `${p.brand} ${p.name}` } : { keys: [], text: "" };
  };
  const out: FindEntry[] = [];
  const element = (uid: string, title: string, group: string, keys: string[], text = "") =>
    out.push({ id: `el:${uid}`, title, group, keys, text, target: { kind: "element", uid } });

  for (const room of model.rooms) {
    const name = room.occupancy ? humanizeOccupancy(room.occupancy) : room.tag;
    element(room.uid, `${name} · ${room.tag}`, "Room", [room.tag], `${room.storey}`);
  }
  for (const item of model.canvas_objects ?? []) {
    if (item.domain === "opening") continue; // the Opening record below is the one to find
    const type = item.type ? types.get(item.type) : undefined;
    const product = productKeys(type?.product_ref);
    element(item.uid, `${type?.name ?? item.kind} · ${item.tag}`, humanizeOccupancy(item.domain || item.kind),
      [item.tag, ...(item.type ? [item.type] : []), ...product.keys],
      `${item.kind} ${item.room ?? ""} ${product.text}`);
  }
  for (const o of model.openings) {
    const type = !o.type_ref ? undefined : o.is_door ? doorTypes.get(o.type_ref) : windowTypes.get(o.type_ref);
    const product = productKeys((type as { product_ref?: string | null } | undefined)?.product_ref);
    element(o.uid, o.tag, o.is_door ? "Door" : "Window", [o.tag, o.type_ref ?? "", ...product.keys].filter(Boolean),
      `${o.host} ${product.text}`);
  }
  for (const w of model.walls) element(w.uid, w.tag, "Wall", [w.tag], w.assembly);
  for (const s of model.stairs ?? []) element(s.uid, s.tag, "Stair", [s.tag]);
  return out;
}

export function sheetFindEntries(sheets: readonly SheetEntry[]): FindEntry[] {
  return sheets.map((s) => ({
    id: `sheet:${s.number}`, title: `${s.number} · ${s.title}`, group: "Sheet",
    keys: [s.number], text: s.title, target: { kind: "sheet", number: s.number },
  }));
}

export function noteFindEntries(notes: readonly NoteEntry[]): FindEntry[] {
  return notes.map((n) => ({
    id: `note:${n.path}`, title: n.title, group: "Note",
    keys: [n.path.replace(/^.*\//, "").replace(/\.md$/, "")],
    text: `${n.path} ${n.on_sheets.join(" ")}`, target: { kind: "note", path: n.path },
  }));
}
