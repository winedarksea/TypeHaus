// Assembles the full static site for type-haus.com into ./site:
//   /            -> landing page + install scripts (this directory)
//   /app         -> the standalone PWA (ui build, VITE_PWA_STANDALONE=1)
//
// Build (does NOT deploy):  node landing/build-site.mjs
// Then serve ./site with any static server; the landing links to /app and /install.sh.
// Page only (no app build; keeps an existing site/app):  node landing/build-site.mjs --landing-only
// Deployment (host, DNS, CI) is documented in landing/DEPLOY.md.

import { fillTokens } from "./permit-sets.mjs";
import { renderSheetPreviews, requireTools } from "./sheet-previews.mjs";
import { validateLanding } from "./validate-landing.mjs";
import { validateSiteAssets } from "./validate-site-assets.mjs";
import { BUNDLED_HOUSES, houseAssetDir } from "../ui/src/engine/bundledHouses.mjs";
import { execFileSync } from "node:child_process";
import { cpSync, mkdirSync, rmSync, readdirSync, readFileSync, statSync, writeFileSync, existsSync } from "node:fs";
import { dirname, resolve, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(here, "..");
const uiDir = resolve(repoRoot, "ui");
const siteDir = resolve(repoRoot, "site");

// Canonical origin. Only used to stamp the sitemap; every in-page link is host-relative so the
// same artifact serves correctly from a preview deployment on a different hostname.
const SITE_ORIGIN = process.env.SITE_ORIGIN ?? "https://type-haus.com";

// Landing sources that are build machinery or docs, not shipped files (nor is any *.mjs).
const NOT_SHIPPED = new Set(["DEPLOY.md", "node_modules", ".DS_Store"]);
const landingOnly = process.argv.includes("--landing-only");

// The offline PWA is worthless without these: the engine sources it unpacks into Pyodide and
// the houses its menu offers. A missing one only fails in the browser, so
// assert here instead of shipping a deploy that boots to "Cannot reach engine".
const REQUIRED_APP_FILES = ["index.html", "sw.js", "manifest.webmanifest", "typehaus-engine.tar.gz",
  ...BUNDLED_HOUSES.flatMap(({ id }) => ["house.json", "model.json", "sheets/permit_set.json",
    "sheets/permit_set.pdf"].map((name) => `${houseAssetDir(id)}/${name}`))];

// The permit set each house's Drawings tab reads. Composed by `haus print` (in CI, before this
// script runs — see landing/DEPLOY.md), never here: matplotlib cannot run in Pyodide, so the
// published app ships a pre-rendered PDF rather than drawing one. Copied out of the house's
// `out/` into its `app/houses/<id>/sheets/` rather than into `ui/public/`, or every local `haus serve` build
// would carry a 24 MB drawing set too.
const SHEET_FILES = ["permit_set.pdf", "permit_set.json"];

await requireTools();

if (!landingOnly) {
  console.log("[site] building standalone PWA...");
  execFileSync("npm", ["run", "build"], {
    cwd: uiDir,
    stdio: "inherit",
    // VITE_PUBLIC_SITE gates the pages (the Estimate reader, the BOM's cost columns);
    // HAUS_PUBLIC keeps prices.toml / costs.toml / tasks.toml out of the bundled house
    // entirely, so the numbers are not merely hidden but absent (→ ui/src/state/public.ts).
    env: { ...process.env, VITE_PWA_STANDALONE: "1", VITE_PUBLIC_SITE: "1", HAUS_PUBLIC: "1" },
  });
}

console.log(`[site] assembling ${siteDir}`);
mkdirSync(siteDir, { recursive: true });
for (const name of readdirSync(siteDir)) {
  if (landingOnly && name === "app") continue;
  rmSync(join(siteDir, name), { recursive: true, force: true });
}

// Landing files at the root.
for (const name of readdirSync(here)) {
  if (NOT_SHIPPED.has(name) || name.endsWith(".mjs")) continue;
  const src = join(here, name);
  cpSync(src, join(siteDir, name), { recursive: statSync(src).isDirectory() });
}

function assembleApp() {
  // PWA under /app.
  cpSync(resolve(uiDir, "dist"), join(siteDir, "app"), { recursive: true });

  // The drawings, beside the app.
  for (const { id } of BUNDLED_HOUSES) {
    const sheetsDir = join(siteDir, "app", houseAssetDir(id), "sheets");
    mkdirSync(sheetsDir, { recursive: true });
    for (const name of SHEET_FILES) {
      const src = resolve(repoRoot, "houses", id, "out", name);
      if (!existsSync(src)) continue; // REQUIRED_APP_FILES below is what actually fails the build
      cpSync(src, join(sheetsDir, name));
    }
  }

  const missing = REQUIRED_APP_FILES.filter((f) => !existsSync(join(siteDir, "app", f)));
  if (missing.length > 0) {
    console.error(`[site] /app is missing required files: ${missing.join(", ")}`);
    for (const { id } of BUNDLED_HOUSES) {
      if (!missing.some((f) => f.startsWith(`${houseAssetDir(id)}/sheets/`))) continue;
      console.error(`[site] run \`haus print houses/${id} --fmt pdf\` first — it writes `
        + "out/permit_set.{pdf,json}, and it refuses while the permit checklist does not pass.");
    }
    process.exit(1);
  }
}

if (!landingOnly) assembleApp();

// Fill the sheet counts and numbers. A token it cannot fill stays, and validateLanding names it.
const indexPath = join(siteDir, "index.html");
writeFileSync(indexPath, fillTokens(readFileSync(indexPath, "utf8"), repoRoot).html);

await renderSheetPreviews(siteDir, repoRoot);

// Sitemap is generated rather than committed so lastmod reflects the deploy, not a stale edit.
// Only the landing page is listed — /app is a client-side SPA with nothing to crawl.
const lastModifiedIsoDate = new Date().toISOString().slice(0, 10);
writeFileSync(
  join(siteDir, "sitemap.xml"),
  `<?xml version="1.0" encoding="UTF-8"?>\n` +
    `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
    `  <url><loc>${SITE_ORIGIN}/</loc><lastmod>${lastModifiedIsoDate}</lastmod></url>\n` +
    `</urlset>\n`,
);

try {
  validateLanding(siteDir, { appBuilt: !landingOnly, origin: SITE_ORIGIN });
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
if (!landingOnly) validateSiteAssets(siteDir);

console.log(landingOnly
  ? "[site] landing only. Preview: python3 -m http.server 8127 --directory site"
  : "[site] done. Serve ./site (root = landing, /app = PWA).");
