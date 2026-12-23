// Reads each house's permit_set.json and fills the {{house.…}} tokens in the landing page.
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { BUNDLED_HOUSES } from "../ui/src/engine/bundledHouses.mjs";

export const permitSetPath = (repoRoot, house, ext) =>
  join(repoRoot, "houses", house, "out", `permit_set.${ext}`);

export function loadPermitSet(repoRoot, house) {
  const path = permitSetPath(repoRoot, house, "json");
  if (!existsSync(path)) {
    throw new Error(`[site] ${path} is missing: run \`haus print houses/${house} --fmt pdf\``);
  }
  return JSON.parse(readFileSync(path, "utf8"));
}

/** The sheet carrying a view id; a scaled drawing wins over its unscaled schedule sheet. */
export function findView(set, id) {
  let first;
  for (const sheet of set.sheets) {
    const view = sheet.views?.find((v) => v.id === id);
    if (!view) continue;
    if (view.scale != null) return { sheet, view };
    first ??= { sheet, view };
  }
  return first;
}

const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/** Returns the filled page; a token that cannot be filled stays put and is listed in `problems`. */
export function fillTokens(html, repoRoot) {
  const sets = new Map();
  const problems = [];
  const filled = html.replace(/\{\{([^{}]*)\}\}/g, (token, body) => {
    const [, house, kind, id] = /^\s*([\w-]+)\.(sheets|number|title)(?::(.+?))?\s*$/.exec(body) ?? [];
    const fail = (why) => { problems.push(`${token}: ${why}`); return token; };
    if (!house || (kind === "sheets") !== !id) return fail("unrecognised token");
    if (!BUNDLED_HOUSES.some((h) => h.id === house)) return fail(`unknown house "${house}"`);
    if (!sets.has(house)) sets.set(house, loadPermitSet(repoRoot, house));
    const set = sets.get(house);
    if (kind === "sheets") return String(set.sheets.length);
    const hit = findView(set, id);
    if (!hit) return fail(`unknown view id "${id}" in ${house}'s permit set`);
    return escapeHtml(String(kind === "number" ? hit.sheet.number : hit.view.title ?? hit.sheet.title));
  });
  return { html: filled, problems };
}
