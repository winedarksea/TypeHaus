/** "3 min ago" for an epoch-ms sync time; "" when there has been none. */
export function syncAge(at: number): string {
  if (!at) return "";
  const minutes = Math.round((Date.now() - at) / 60_000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.round(minutes / 60);
  return hours < 48 ? `${hours} h ago` : `${Math.round(hours / 24)} days ago`;
}

/** A sync time a person can check against a clock: "Dec 13, 14:05". */
export function syncStamp(at: number): string {
  return new Date(at).toLocaleString(undefined,
    { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}
