// Which bundled house the standalone PWA opens: the `house` query param and nothing else, so
// the address bar is always a shareable link. No param, or one we do not ship, is the default.
import { BUNDLED_HOUSES, type BundledHouse } from "../engine/bundledHouses.mjs";

/** The standalone build (type-haus.com/app): no server, so it boots a bundled house. */
export const PWA_STANDALONE = import.meta.env.VITE_PWA_STANDALONE === "1";

const PARAM = "house";
/** View params (→ viewUrl.ts) that name something inside one house. */
const HOUSE_SPECIFIC = ["storey", "hideLevels", "sheet", "note"];

export function houseFromSearch(search: string): BundledHouse {
  const id = new URLSearchParams(search).get(PARAM);
  return BUNDLED_HOUSES.find((house) => house.id === id) ?? BUNDLED_HOUSES[0];
}

/** `href` reopened on house `id` (null: no bundled house), keeping how it is being looked at. */
export function houseHref(href: string, id: string | null): string {
  const url = new URL(href);
  for (const key of HOUSE_SPECIFIC) url.searchParams.delete(key);
  if (id === null) url.searchParams.delete(PARAM);
  else url.searchParams.set(PARAM, id);
  return url.href;
}
