// Renders the landing page's drawing previews from each house's printed permit set.
// Pages are chosen by view id, never by sheet or page number. Needs poppler-utils and webp.
import { execFile } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import { findView, loadPermitSet, permitSetPath } from "./permit-sets.mjs";

const run = promisify(execFile);

export const PREVIEWS = {
  catlin: ["section.center", "plan.main", "elevation.north", "detail.SL-D-RIDGE", "framing.second"],
  starter: ["elevation.south", "plan.main", "roof_framing.RF-MAIN"],
};
const LEAD = { house: "catlin", view: "section.center" };
export const previewName = (house, view) =>
  `${house}-${view.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.webp`;

const TOOLS = { pdftoppm: "poppler-utils", pdftotext: "poppler-utils", cwebp: "webp" };

async function tool(name, args) {
  try {
    return (await run(name, args, { maxBuffer: 32 * 1024 * 1024 })).stdout;
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
    throw new Error(`[site] \`${name}\` not found: install the "${TOOLS[name]}" package `
      + "(apt-get install / brew install).");
  }
}

/** Fails fast, before the slow app build. */
export const requireTools = () => Promise.all(Object.keys(TOOLS).map((name) =>
  tool(name, [name === "cwebp" ? "-version" : "-v"])));

function locate(repoRoot, house, set, id) {
  const hit = findView(set, id);
  if (!hit) throw new Error(`[site] ${house}: no view "${id}" in its permit set`);
  return { pdf: permitSetPath(repoRoot, house, "pdf"), page: String(hit.sheet.page) };
}

async function raster({ pdf, page }, args, scratch, out, quality) {
  const stem = join(scratch, out.replace(/.*\//, ""));
  await tool("pdftoppm", ["-f", page, "-l", page, "-singlefile", "-png", ...args, pdf, stem]);
  await tool("cwebp", ["-quiet", "-q", quality, "-sharp_yuv", `${stem}.png`, "-o", out]);
}

// step-drawing.webp: WIN-101, the left-most window in the bottom (south) wall. Sheets print
// marks ("W4"), so the anchor is the left-most W-mark on the lowest row of marks in the plan.
const CROP = { dpi: 216, width: 1200, height: 800, left: 92, above: 98 }; // left/above in pt

export async function windowAnchor(pdf, page) {
  const xml = await tool("pdftotext", ["-f", page, "-l", page, "-bbox", pdf, "-"]);
  const [, pageW, pageH] = /<page width="([\d.]+)" height="([\d.]+)"/.exec(xml) ?? [];
  const marks = [...xml.matchAll(
    /<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">W\d+<\/word>/g)]
    .map((m) => ({ x: (+m[1] + +m[3]) / 2, y: (+m[2] + +m[4]) / 2 }))
    // Drop the key (right margin) and the schedules (bottom strip).
    .filter((m) => m.x < pageW * 0.7 && m.y < pageH * 0.8);
  const bottom = Math.max(...marks.map((m) => m.y));
  const anchor = marks.filter((m) => bottom - m.y < 3).sort((a, b) => a.x - b.x)[0];
  if (!anchor || anchor.y < pageH / 2) {
    throw new Error("[site] step-drawing: no window mark found below the south wall of plan.main");
  }
  return anchor;
}

async function stepDrawing(source, scratch, out) {
  const anchor = await windowAnchor(source.pdf, source.page);
  const px = (pt) => String(Math.round((pt * CROP.dpi) / 72));
  await raster(source, ["-r", String(CROP.dpi), "-x", px(anchor.x - CROP.left),
    "-y", px(anchor.y - CROP.above), "-W", String(CROP.width), "-H", String(CROP.height)],
    scratch, out, "90");
}

export async function renderSheetPreviews(siteDir, repoRoot) {
  const outDir = join(siteDir, "assets", "sheets");
  mkdirSync(outDir, { recursive: true });
  const scratch = mkdtempSync(join(tmpdir(), "haus-sheets-"));
  try {
    const jobs = [];
    for (const [house, views] of Object.entries(PREVIEWS)) {
      const set = loadPermitSet(repoRoot, house);
      for (const id of views) {
        // Rendered at final size: crisper linework than downsampling a 2x render.
        jobs.push(raster(locate(repoRoot, house, set, id),
          ["-scale-to-x", "1400", "-scale-to-y", "906"],
          scratch, join(outDir, previewName(house, id)), "82"));
      }
      if (house !== LEAD.house) continue;
      // The lead sheet runs nearly full width, so it also ships at 2x.
      jobs.push(raster(locate(repoRoot, house, set, LEAD.view),
        ["-scale-to-x", "2800", "-scale-to-y", "1812"], scratch,
        join(outDir, previewName(house, LEAD.view).replace(".webp", "@2x.webp")), "80"));
    }
    const starter = loadPermitSet(repoRoot, "starter");
    jobs.push(stepDrawing(locate(repoRoot, "starter", starter, "plan.main"), scratch,
      join(outDir, "step-drawing.webp")));
    const failed = (await Promise.allSettled(jobs)).filter((r) => r.status === "rejected");
    if (failed.length) throw failed[0].reason;
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

// `node landing/sheet-previews.mjs [siteDir]` renders the previews alone.
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const repoRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
  await renderSheetPreviews(resolve(process.argv[2] ?? join(repoRoot, "site")), repoRoot);
}
