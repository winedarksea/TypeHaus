// Checks the assembled landing pages and reports every problem at once.
//   node landing/validate-landing.mjs <siteDir> [--no-app] [--repo <root>]
import { existsSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { BUNDLED_HOUSES } from "../ui/src/engine/bundledHouses.mjs";
import { fillTokens, loadPermitSet } from "./permit-sets.mjs";

const PAGES = ["index.html", "404.html"];
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", hellip: "…" };

const decode = (text) => text.replace(/&(#x?[\da-f]+|\w+);/gi, (all, name) => {
  if (name[0] !== "#") return ENTITIES[name] ?? all;
  return String.fromCodePoint(Number(name[1].toLowerCase() === "x" ? `0${name.slice(1)}` : name.slice(1)));
});

const TAG = /<([a-zA-Z][\w-]*)((?:\s+[^\s"'<>/=]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'<>]+))?|\s*\/)*)\s*>/g;
const ATTR = /([^\s"'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'<>]+)))?/g;

function scan(html) {
  const bare = html.replace(/<!--[\s\S]*?-->/g, "")
    .replace(/(<(script|style)\b[^>]*>)[\s\S]*?(<\/\2>)/gi, "$1$3");
  const tags = [...bare.matchAll(TAG)].map(([, name, rest]) => ({
    name: name.toLowerCase(),
    attrs: Object.fromEntries([...rest.matchAll(ATTR)]
      .map(([, key, a, b, c]) => [key.toLowerCase(), decode(a ?? b ?? c ?? "")])),
  }));
  return { bare, tags };
}

const collapse = (text) => text.replace(/\s+/g, " ").trim();

function checkExcerpts(bare, repoRoot, report) {
  for (const [, open, body] of bare.matchAll(/<pre\b([^>]*)>([\s\S]*?)<\/pre>/gi)) {
    const source = /\bdata-source\s*=\s*["']([^"']+)["']/.exec(open)?.[1];
    if (!source) continue;
    const path = resolve(repoRoot, source);
    if (relative(repoRoot, path).startsWith("..") || !existsSync(path)) {
      report(`excerpt source does not exist: ${source}`);
      continue;
    }
    const file = collapse(readFileSync(path, "utf8"));
    const chunks = decode(body.replace(/<[^>]*>/g, "")).split(/^[ \t]*…[ \t\r]*$/m)
      .map(collapse).filter(Boolean);
    if (!chunks.length) report(`empty excerpt for ${source}`);
    for (const chunk of chunks) {
      if (!file.includes(chunk)) report(`excerpt no longer matches ${source}: "${chunk.slice(0, 70)}"`);
    }
  }
}

function redirects(siteDir) {
  const path = join(siteDir, "_redirects");
  if (!existsSync(path)) return new Map();
  return new Map(readFileSync(path, "utf8").split("\n")
    .filter((line) => line.trim() && !line.startsWith("#"))
    .map((line) => line.trim().split(/\s+/).slice(0, 2)));
}

export function validateLanding(siteDir, { repoRoot = REPO_ROOT, appBuilt, origin = "https://type-haus.com" } = {}) {
  appBuilt ??= existsSync(join(siteDir, "app", "index.html"));
  const problems = [];
  const routes = redirects(siteDir);
  const scanned = new Map();
  const pageAt = (path) => {
    if (!scanned.has(path)) scanned.set(path, scan(readFileSync(path, "utf8")));
    return scanned.get(path);
  };
  const fileAt = (pathname) => {
    let path = join(siteDir, pathname);
    if (existsSync(path) && statSync(path).isDirectory()) path = join(path, "index.html");
    return existsSync(path) ? path : null;
  };
  const sheetNumbers = new Map();
  const hasSheet = (house, number) => {
    if (!sheetNumbers.has(house)) {
      sheetNumbers.set(house, new Set(loadPermitSet(repoRoot, house).sheets.map((s) => s.number)));
    }
    return sheetNumbers.get(house).has(number);
  };

  function checkLink(page, value, report) {
    if (value === "" || value === "#") return report(`dead link "${value}"`);
    let url;
    const base = `${origin}/${page === "index.html" ? "" : page}`;
    try { url = new URL(value, base); } catch { return report(`bad URL "${value}"`); }
    if (url.origin !== origin) return;
    const target = routes.get(url.pathname);
    if (target) url = new URL(target, origin);
    const pathname = decodeURIComponent(url.pathname);

    if (pathname === "/app" || pathname.startsWith("/app/")) {
      const fromPath = /^\/app\/houses\/([^/]+)\//.exec(pathname)?.[1];
      const house = url.searchParams.get("house") ?? fromPath ?? BUNDLED_HOUSES[0].id;
      if (!BUNDLED_HOUSES.some((h) => h.id === house)) return report(`unknown house "${house}" in ${value}`);
      const sheet = url.searchParams.get("sheet");
      if (sheet !== null && !hasSheet(house, sheet)) report(`no sheet ${sheet} in ${house}'s permit set: ${value}`);
      if (appBuilt && !fileAt(pathname)) report(`missing file ${value}`);
      return;
    }
    const file = fileAt(pathname);
    if (!file) return report(`missing file ${value}`);
    const fragment = decodeURIComponent(url.hash.slice(1));
    if (fragment && file.endsWith(".html") && !pageAt(file).tags.some((t) => t.attrs.id === fragment)) {
      report(`dead link "${value}": no element with id "${fragment}"`);
    }
  }

  for (const page of PAGES) {
    const report = (text) => problems.push(`${page}: ${text}`);
    const path = join(siteDir, page);
    if (!existsSync(path)) { report("page is missing"); continue; }
    const { bare, tags } = pageAt(path);

    const tokens = fillTokens(bare, repoRoot);
    tokens.problems.forEach(report);
    if (bare.includes("{{")) report(`leftover "{{": ${bare.slice(bare.indexOf("{{")).split("\n")[0].slice(0, 60)}`);

    const ids = new Set();
    for (const { name, attrs } of tags) {
      if (attrs.id !== undefined) {
        if (ids.has(attrs.id)) report(`duplicate id "${attrs.id}"`);
        ids.add(attrs.id);
      }
      if (name === "img") {
        const absent = ["alt", "width", "height"].filter((a) => attrs[a] === undefined);
        if (absent.length) report(`img ${attrs.src ?? "(no src)"} lacks ${absent.join(", ")}`);
        if (!attrs.src) report("img without src");
      }
      const links = [attrs.href, attrs.src, attrs.poster];
      for (const candidate of (attrs.srcset ?? "").split(",")) {
        if (candidate.trim()) links.push(candidate.trim().split(/\s+/)[0]);
      }
      if (name === "meta" && /^(og|twitter):image$/.test(attrs.property ?? attrs.name ?? "")) {
        links.push(attrs.content);
      }
      // A token left in a URL is already reported above.
      for (const value of links) if (value !== undefined && !value.includes("{{")) checkLink(page, value, report);
    }
    checkExcerpts(bare, repoRoot, report);
  }

  if (problems.length) {
    throw new Error(`[site] ${problems.length} landing page problem(s):\n  ${problems.join("\n  ")}`);
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const repoAt = args.indexOf("--repo");
  const repoRoot = repoAt < 0 ? undefined : resolve(args.splice(repoAt, 2)[1]);
  const siteDir = args.find((a) => !a.startsWith("--"));
  try {
    validateLanding(resolve(siteDir ?? "site"), { repoRoot, appBuilt: args.includes("--no-app") ? false : undefined });
    console.log("[site] landing pages OK");
  } catch (error) {
    console.error(error.message);
    process.exit(1);
  }
}
