// Recent Find destinations, per house and per viewer. Stored as small snapshots rather than
// ids so a recent sheet or note lists before the lazily fetched manifest arrives.
import type { FindEntry } from "../model/findIndex";

const KEY_PREFIX = "typehaus.findRecents.";
const MAX_RECENTS = 8;

export type FindRecent = Pick<FindEntry, "id" | "title" | "group" | "target">;

const keyFor = (house: string) => `${KEY_PREFIX}${house}`;

export function loadFindRecents(house: string): FindRecent[] {
  try {
    const raw = globalThis.localStorage?.getItem(keyFor(house));
    const parsed: unknown = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? (parsed as FindRecent[]).filter((r) => r && r.id && r.target) : [];
  } catch {
    return []; // storage absent or corrupt: no recents, Find still works
  }
}

export function pushFindRecent(house: string, entry: FindEntry): FindRecent[] {
  const recent: FindRecent = { id: entry.id, title: entry.title, group: entry.group, target: entry.target };
  const next = [recent, ...loadFindRecents(house).filter((r) => r.id !== entry.id)].slice(0, MAX_RECENTS);
  try {
    globalThis.localStorage?.setItem(keyFor(house), JSON.stringify(next));
  } catch {
    // Not remembered; the jump itself already happened.
  }
  return next;
}
