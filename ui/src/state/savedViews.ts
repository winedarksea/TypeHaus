// Saved view recipes, kept per house: a recipe names storeys and trades of one plan, and a
// list shared across every house served on this origin offered one house's views in another.
// The bare key is the pre-scoping global list. It is copied once into the first house whose
// storeys it provably fits, and left in place, so nothing is lost if that guess is wrong.
const KEY = "typehaus.saved-views";
const MIGRATED_KEY = `${KEY}.migrated-to`;

function storage(): Storage | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

function parseList<T>(raw: string | null): T[] | null {
  if (!raw) return null;
  try {
    const list = JSON.parse(raw);
    return Array.isArray(list) ? (list as T[]) : null;
  } catch {
    return null;
  }
}

export function loadSavedViews<T extends { activeStorey: string | null }>(
  houseId: string | null, storeys: string[],
): T[] {
  const store = storage();
  if (!store || !houseId) return [];
  try {
    const own = parseList<T>(store.getItem(`${KEY}:${houseId}`));
    if (own) return own;
    if (store.getItem(MIGRATED_KEY)) return [];
    const legacy = parseList<T>(store.getItem(KEY)) ?? [];
    // Tradeoff: migrate only on positive evidence (some view names a storey, and every named
    // storey exists here); a list that proves nothing stays global, unmigrated, rather than
    // going to whichever house opens first.
    const named = legacy.filter((v) => v.activeStorey !== null);
    if (named.length === 0 || !named.every((v) => storeys.includes(v.activeStorey!))) return [];
    store.setItem(`${KEY}:${houseId}`, JSON.stringify(legacy));
    store.setItem(MIGRATED_KEY, houseId);
    return legacy;
  } catch {
    return []; // storage blocked: no views this session
  }
}

export function persistSavedViews(houseId: string | null, views: unknown[]): void {
  const store = storage();
  if (!store || !houseId) return;
  try {
    store.setItem(`${KEY}:${houseId}`, JSON.stringify(views));
  } catch {
    /* private browsing */
  }
}
