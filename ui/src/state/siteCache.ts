// Which house a cached site board belongs to, and where it is kept.
//
// One origin can serve many houses over time (`haus serve houses/catlin`, later
// `haus serve houses/starter` on the same port). A snapshot is therefore keyed by the
// house's stable identity, never by the origin alone, and a cold offline launch that cannot
// name its house lists the snapshots instead of guessing one.

import type { InspectionsPayload, SchedulePayload } from "../model/scheduleTypes";
import type { ProjectInfo } from "../engine/projectTypes";

export interface HouseIdentity {
  /** The plan's project uuid; `name|house_dir` only for a model.json that predates it. */
  id: string;
  name: string;
}

export interface SiteSnapshot {
  house: HouseIdentity;
  schedule: SchedulePayload | null;
  inspections: InspectionsPayload | null;
  /** When this device last heard from the engine for this house. */
  at: number;
}

export interface SnapshotSummary {
  house: HouseIdentity;
  at: number;
}

/** The slice of `Storage` this module uses, so tests can pass a Map-backed one. */
export interface KeyStore {
  readonly length: number;
  key(index: number): string | null;
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

const PREFIX = "typehaus.site-cache.v2";
// The v1 key ended in the literal "house": it cannot say which house it held, so it is
// never read, and it is dropped the first time a properly keyed snapshot is written.
const LEGACY_PREFIX = "typehaus.site-cache";

/**
 * The identity of the house the engine is serving, or null while it cannot be known.
 * Only a loaded model answers: ProjectInfo alone has no uuid, and keying by it first would
 * file one house under two keys depending on which fetch landed first.
 */
export function houseIdentity(
  model: { project: { name: string; uuid?: string } } | null,
  project: ProjectInfo | null,
): HouseIdentity | null {
  if (!model) return null;
  const { name, uuid } = model.project;
  if (uuid) return { id: uuid, name };
  return { id: `${project?.name ?? name}|${project?.house_dir ?? ""}`, name: project?.name ?? name };
}

export function cacheKey(houseId: string, origin: string): string {
  return `${PREFIX}:${origin}:${houseId}`;
}

export function legacyCacheKey(origin: string): string {
  return `${LEGACY_PREFIX}:${origin}:house`;
}

function parse(raw: string | null): SiteSnapshot | null {
  if (!raw) return null;
  try {
    const snap = JSON.parse(raw) as SiteSnapshot;
    return snap?.house?.id ? snap : null;
  } catch {
    return null;
  }
}

/** This house's snapshot on this origin — and only if the entry itself names that house. */
export function readSnapshot(store: KeyStore | null, origin: string, houseId: string)
: SiteSnapshot | null {
  if (!store) return null;
  try {
    const snap = parse(store.getItem(cacheKey(houseId, origin)));
    return snap && snap.house.id === houseId ? snap : null;
  } catch {
    return null;
  }
}

export function writeSnapshot(store: KeyStore | null, origin: string, snap: SiteSnapshot): void {
  if (!store) return;
  try {
    store.setItem(cacheKey(snap.house.id, origin), JSON.stringify(snap));
    store.removeItem(legacyCacheKey(origin));
  } catch {
    /* storage full or blocked — the cache is a convenience, never a requirement */
  }
}

/** Every snapshot kept for this origin, newest first. The v1 key is never among them. */
export function listSnapshots(store: KeyStore | null, origin: string): SnapshotSummary[] {
  if (!store) return [];
  const prefix = `${PREFIX}:${origin}:`;
  const out: SnapshotSummary[] = [];
  try {
    for (let i = 0; i < store.length; i++) {
      const key = store.key(i);
      if (!key?.startsWith(prefix)) continue;
      const snap = parse(store.getItem(key));
      if (snap && key === cacheKey(snap.house.id, origin)) out.push({ house: snap.house, at: snap.at });
    }
  } catch {
    return out;
  }
  return out.sort((a, b) => b.at - a.at);
}

export function browserStore(): KeyStore | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

export function currentOrigin(): string {
  return typeof location === "undefined" ? "local" : location.origin;
}
