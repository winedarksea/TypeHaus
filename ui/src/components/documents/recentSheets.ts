// Recently opened sheets, per house and per viewer, for the phone sheet picker.
const KEY_PREFIX = "typehaus.recentSheets.";
const RECENT_LIMIT = 5;

// Storage may be absent or throw (private window, previews); the picker then shows no recents.
export function readRecentSheets(houseKey: string): string[] {
  try {
    const raw = globalThis.localStorage?.getItem(KEY_PREFIX + houseKey);
    const parsed: unknown = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed.filter((n): n is string => typeof n === "string") : [];
  } catch {
    return [];
  }
}

export function rememberSheet(houseKey: string, number: string): string[] {
  const next = [number, ...readRecentSheets(houseKey).filter((n) => n !== number)]
    .slice(0, RECENT_LIMIT);
  try {
    globalThis.localStorage?.setItem(KEY_PREFIX + houseKey, JSON.stringify(next));
  } catch {
    // Not remembered; this session still has it.
  }
  return next;
}
