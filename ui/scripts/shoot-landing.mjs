// Every picture on the landing page, from the real app: one table (SHOTS), one pipeline.
//
// Separate from shoot.mjs, which photographs UI states against baselines. Serve both houses
// (`haus serve` serves ui/dist, so build first, or pass --ui-dir), then from the repo root:
//   .venv/bin/haus serve houses/catlin  --port 8791
//   .venv/bin/haus serve houses/starter --port 8792
//   node ui/scripts/shoot-landing.mjs
// Flags: --catlin-url, --starter-url, --out <dir>, --only <file>[,<file>], --software
// (swiftshader instead of the GPU). Needs `cwebp` and Pillow (.venv/bin/python).

import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { mkdir, mkdtemp, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

import {
  attachToPage, captureScreenshot, drag, evaluate, launchChromium, navigate, setViewport, waitFor, wheel,
} from "./lib/cdp.mjs";

const run = promisify(execFile);
const UI_ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const VENV_PYTHON = join(UI_ROOT, "../.venv/bin/python");
const PYTHON = existsSync(VENV_PYTHON) ? VENV_PYTHON : "python3";

const args = process.argv.slice(2);
const flag = (name, fallback) => {
  const index = args.indexOf(`--${name}`);
  return index === -1 ? fallback : (args[index + 1] ?? fallback);
};
const URLS = {
  catlin: flag("catlin-url", "http://127.0.0.1:8791"),
  starter: flag("starter-url", "http://127.0.0.1:8792"),
};
const outDir = resolve(UI_ROOT, flag("out", "../landing/assets"));
const only = flag("only", "").split(",").filter(Boolean);
const gpu = !args.includes("--software");
const SCALE = 2; // capture at 2x, downsample

const STORE = `const st = window.__haus.store; const s = st.getState();`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---- Chrome hiding ----------------------------------------------------------------------

const style = (css) => `const tag = document.createElement("style");
  tag.textContent = ${JSON.stringify(css)}; document.head.append(tag);`;

const PANEL_3D = `document.querySelector('[aria-label="Geographic orientation compass"]').parentElement`;

/** Make one element the whole page: hide every sibling up the tree. No HUD can survive it. */
const isolate = (expression) => `let el = ${expression};
  while (el !== document.body) {
    for (const other of el.parentElement.children) if (other !== el) other.style.display = "none";
    el.style.cssText += ";position:fixed;inset:0;margin:0;padding:0;width:100vw;height:100vh;max-width:none;max-height:none;transform:none";
    el = el.parentElement;
  }
  ${style(".hud,.canvas-nav-controls,.toasts{display:none!important}")}`;

// Stills: no floating controls, no animation to wait out. The counts stay: they are real.
const CLEAN_EDITOR = style(".toasts,.banner-stack,.banner,.hud,.canvas-nav-controls"
  + "{display:none!important}*{animation:none!important;transition:none!important}");

// ---- Page poses -------------------------------------------------------------------------

/** Exterior: opaque ground, so the basement is not seen through the site. */
const EXTERIOR = `${STORE} s.setEarthOpacity(1);`;

/** The sticks and the concrete that holds them up. */
const FRAMING = `${STORE} s.showOnlyTrades(["framing", "concrete"]);
  s.setTradeVisible("framing:connector-embedded", false);`;

/** Keep one wall and its window, so the header, sill and cripples are not lost in the house. */
const ONE_WALL = `${STORE} const m = s.model; const n = { ...m, revision: "one-wall" };
  for (const key of ["canvas_objects", "solids", "fixtures", "furniture", "alarms", "window_stools",
    "base_runs", "door_casings", "countertops", "roofs", "plants", "solar_panels", "light_runs",
    "stairs", "floors", "braces", "soffits", "floor_heat", "rooms", "panelings",
    "construction_returns", "footing_beddings", "wall_columns", "excavations", "underlays"]) {
    if (Array.isArray(n[key])) n[key] = [];
  }
  for (const key of ["hvac", "plumbing", "electrical"]) {
    if (n[key]) n[key] = Object.fromEntries(Object.entries(n[key])
      .map(([k, v]) => [k, Array.isArray(v) ? [] : v]));
  }
  n.walls = m.walls.filter((w) => w.tag === "W-101W");
  n.openings = m.openings.filter((o) => o.tag === "WIN-101");
  if (!n.walls.length || !n.openings.length) throw new Error("W-101W / WIN-101 not in the model");
  st.setState({ model: n });
  st.getState().showOnlyTrades(["framing"]);`;

/** Fit model-space box [x0, y0, x1, y1] (metres) into the plan, then select the wall. */
const PLAN_ON_WALL = `${STORE}
  const svg = document.querySelector(".canvas-svg").getBoundingClientRect();
  const [x0, y0, x1, y1] = [-0.7, -0.9, 6.5, 3.9];
  const scale = Math.min(svg.width / (x1 - x0), svg.height / (y1 - y0));
  s.setView({ scale, tx: svg.width / 2 - ((x0 + x1) / 2) * scale,
    ty: svg.height / 2 + ((y0 + y1) / 2) * scale });
  const wall = s.model.walls.find((w) => w.tag === "W-101W");
  if (!wall) throw new Error("W-101W not in the model");
  s.select("wall", wall.uid);
  for (const trade of ["mechanical", "plumbing", "electrical", "low_voltage"]) {
    s.setTradeVisible(trade, false);
  }
  // Thicken the selection stroke so it still reads at card size.
  await new Promise((r) => setTimeout(r, 400));
  ${style(".inspector{display:none!important}")}
  for (const edge of document.querySelectorAll('.canvas-svg [stroke-width="2.5"]')) {
    edge.setAttribute("stroke-width", "6");
  }`;

/** Split view, main floor: plan fitted to the house (not the garage), markers off. */
const HERO = `${STORE} s.select(null, null); s.setActiveStorey("main"); s.clearToasts();
  s.setEarthOpacity(1); s.setViewMode("split");
  await new Promise((r) => setTimeout(r, 1500));
  const points = st.getState().model.walls.filter((w) => w.storey === "main").flatMap((w) => w.axis);
  const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])];
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const svg = document.querySelector(".canvas-svg").getBoundingClientRect();
  // The plan runs under the nav rail, so only what is right of it counts.
  const under = Math.max(0, document.querySelector(".nav-rail").getBoundingClientRect().right - svg.left);
  const width = svg.width - under;
  const scale = Math.min((width - 50) / (x1 - x0), (svg.height - 90) / (y1 - y0));
  st.getState().setView({ scale, tx: under + width / 2 - ((x0 + x1) / 2) * scale,
    ty: svg.height / 2 + 30 + ((y0 + y1) / 2) * scale });
  await new Promise((r) => setTimeout(r, 500));
  // Warning markers are review aids, noise at this size.
  for (const title of document.querySelectorAll(".canvas-svg title")) {
    if (/click for details|tap to zoom in/.test(title.textContent)) title.parentElement.style.display = "none";
  }`;

/** One plain finding, opened in the panel, under the closet door and bench it is about. */
const FINDING = `${STORE} s.setActiveStorey("main"); s.openIssues(null);
  const find = () => [...document.querySelectorAll(".issue-row")]
    .find((row) => row.textContent.includes("D-M-MUDC"));
  for (let i = 0; i < 100 && !find(); i++) await new Promise((r) => setTimeout(r, 100));
  if (!find()) throw new Error("the closet door finding is gone; pick another in shoot-landing.mjs");
  const door = s.model.openings.find((o) => o.tag === "D-M-MUDC");
  const wall = s.model.walls.find((w) => w.tag === "W-M-MUDC-N");
  s.select("opening", door.uid);
  await new Promise((r) => setTimeout(r, 600));
  // Selected for the highlight only: the inspector would cover the plan.
  ${style(".inspector{display:none!important}")}
  delete document.documentElement.dataset.inspectorOpen;
  const [a, b] = [wall.axis[0], wall.axis[wall.axis.length - 1]];
  const scale = 88; // px per metre
  s.setView({ scale, tx: 480 - ((a[0] + b[0]) / 2) * scale, ty: 205 + ((a[1] + b[1]) / 2) * scale });
  find().querySelector("details")?.setAttribute("open", "");
  await new Promise((r) => setTimeout(r, 300));
  const body = document.querySelector(".issues-body");
  body.scrollTop += find().getBoundingClientRect().top - body.getBoundingClientRect().top - 2;`;

// ---- The table --------------------------------------------------------------------------

/**
 * camera: applied after "Reset 3D view", in order. orbit [dTheta, dPhi] radians, pan [dx, dy]
 * CSS px, zoom = dolly factor (< 1 is closer). outputs: [file, width, height, maxKB].
 */
const SHOTS = [
  ...["light", "dark"].map((theme) => ({
    name: `hero-${theme}`, house: "catlin", theme, viewport: [1440, 810], query: "?mode=split",
    pose: HERO, hide: CLEAN_EDITOR, ready3d: true,
    camera: [{ orbit: [0.35, 0.22] }, { zoom: 0.68 }, { pan: [50, -102] }],
    outputs: [[`hero-${theme}.webp`, 1440, 810, 180], [`hero-${theme}@2x.webp`, 2880, 1620, 380]],
  })),
  {
    name: "catlin-3d", house: "catlin", viewport: [1600, 1000], query: "?mode=3d",
    pose: EXTERIOR, hide: isolate(PANEL_3D), ready3d: true,
    camera: [{ orbit: [-0.05, 0.22] }, { zoom: 0.63 }, { pan: [90, -52] }],
    outputs: [["catlin-3d.webp", 1600, 1000, 220]],
  },
  {
    name: "og", house: "catlin", viewport: [1200, 630], query: "?mode=3d",
    pose: EXTERIOR, hide: isolate(PANEL_3D), ready3d: true,
    camera: [{ orbit: [-0.05, 0.22] }, { zoom: 0.63 }, { pan: [103, -41] }],
    outputs: [["og.png", 1200, 630, 900]],
  },
  {
    name: "catlin-framing", house: "catlin", viewport: [1600, 1000], query: "?preset=framer",
    pose: FRAMING, hide: isolate(PANEL_3D), ready3d: true,
    camera: [{ orbit: [0.3, 0.2] }, { zoom: 0.59 }, { pan: [174, -71] }],
    outputs: [["catlin-framing.webp", 1600, 1000, 220]],
  },
  {
    name: "starter-3d", house: "starter", viewport: [1600, 1000], query: "?mode=3d",
    pose: EXTERIOR, hide: isolate(PANEL_3D), ready3d: true,
    camera: [{ orbit: [0.28, 0.32] }, { zoom: 0.42 }, { pan: [-175, -12] }],
    outputs: [["starter-3d.webp", 1600, 1000, 220]],
  },
  {
    name: "step-editor", house: "starter", viewport: [720, 480], query: "?mode=2d&storey=main",
    hide: isolate(`document.querySelector(".canvas-svg")`), pose: PLAN_ON_WALL,
    outputs: [["step-editor.webp", 1200, 800, 220]],
  },
  {
    name: "step-framing", house: "starter", viewport: [1200, 800], query: "?mode=3d",
    pose: ONE_WALL, hide: isolate(PANEL_3D), ready3d: true,
    camera: [{ orbit: [0.45, 0.32] }, { zoom: 0.8 }],
    outputs: [["step-framing.webp", 1200, 800, 220]],
  },
  {
    name: "finding", house: "catlin", viewport: [900, 600], query: "?mode=2d&storey=main",
    pose: FINDING, hide: CLEAN_EDITOR,
    outputs: [["finding.webp", 1200, 800, 220]],
  },
];

// ---- Pipeline ---------------------------------------------------------------------------

async function awaitScene(session) {
  await sleep(500);
  await waitFor(session, "return !window.__haus.sceneBuilding;", 300_000, "3D build");
}

/** Two identical captures 900 ms apart: textures from workers have landed, tweens are done. */
async function stillFrame(session) {
  let previous = await captureScreenshot(session);
  for (let attempt = 0; attempt < 30; attempt++) {
    await sleep(900);
    const next = await captureScreenshot(session);
    if (next.equals(previous)) return next;
    previous = next;
  }
  throw new Error("the view never stopped changing");
}

async function aim(session, moves) {
  await evaluate(session, `document.querySelector('[aria-label="Reset 3D view"]').click();`);
  await sleep(700);
  const at = await evaluate(session, `const r = ${PANEL_3D}.getBoundingClientRect();
    return [r.left + r.width / 2, r.top + r.height / 2];`);
  const offset = ([dx, dy]) => [at[0] + dx, at[1] + dy];
  for (const move of moves) {
    // Panel3D turns 0.008 rad per pixel; shift makes the same drag a pan.
    if (move.orbit) await drag(session, at, offset(move.orbit.map((a) => -a / 0.008)), { steps: 10 });
    if (move.pan) await drag(session, at, offset(move.pan), { steps: 10, modifiers: ["shift"] });
    if (move.zoom) {
      // One notch is clamped to 90 px = a factor of e^0.144; at the centre it is a pure dolly.
      // Chromium divides an injected deltaY by the device scale factor.
      const log = Math.log(move.zoom);
      const notches = Math.ceil(Math.abs(log) / 0.144);
      for (let i = 0; i < notches; i++) await wheel(session, at, (log / notches / 0.0016) * SCALE);
    }
    await sleep(150);
  }
}

// Downsample the 2x capture, then walk the quality down until it fits its budget.
const RESIZE = "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB')"
  + ".resize((int(sys.argv[3]), int(sys.argv[4])), Image.LANCZOS).save(sys.argv[2], optimize=True)";

async function encode(master, scratch, [file, width, height, maxKB]) {
  const target = join(outDir, file);
  const png = file.endsWith(".png") ? target : join(scratch, `${file}.png`);
  await run(PYTHON, ["-I", "-c", RESIZE, master, png, String(width), String(height)]);
  let quality = 92;
  if (png !== target) {
    for (; ; quality -= 4) {
      await run("cwebp", ["-quiet", "-m", "6", "-sharp_yuv", "-q", String(quality), png, "-o", target]);
      if ((await stat(target)).size <= maxKB * 1000 || quality <= 60) break;
    }
  }
  const { size } = await stat(target);
  if (size > maxKB * 1000) throw new Error(`${file}: ${size} bytes is over ${maxKB} KB`);
  console.log(`  ${file.padEnd(22)} ${width}x${height}  ${size} bytes${png === target ? "" : `  q${quality}`}`);
}

async function shoot(shot, port) {
  const { port: debugPort, close } = await launchChromium({ port, gpu });
  const session = await attachToPage(debugPort);
  const scratch = await mkdtemp(join(tmpdir(), "haus-landing-"));
  try {
    const [width, height] = shot.viewport;
    const theme = shot.theme ?? "light";
    await setViewport(session, { width, height, deviceScaleFactor: SCALE });
    await session.send("Emulation.setEmulatedMedia", {
      features: [{ name: "prefers-color-scheme", value: theme }],
    });
    // Before load: theme.ts re-applies the stored preference on every mount.
    await session.send("Page.addScriptToEvaluateOnNewDocument", {
      source: `window.localStorage.setItem("typehaus.theme-preference", ${JSON.stringify(theme)});`,
    });
    await navigate(session, `${URLS[shot.house]}/${shot.query}`);
    await waitFor(session, "return !!window.__haus?.store?.getState().model;", 180_000, "model");
    await waitFor(session, "return !window.__haus.store.getState().model.checksPending;", 180_000, "checks");
    await sleep(1000);
    if (shot.ready3d) await awaitScene(session);
    if (shot.hide) await evaluate(session, shot.hide);
    await sleep(800);
    await evaluate(session, shot.pose);
    if (shot.camera) {
      await awaitScene(session);
      await aim(session, shot.camera);
    }
    const master = join(scratch, "master.png");
    await writeFile(master, await stillFrame(session));
    for (const output of shot.outputs) await encode(master, scratch, output);
  } finally {
    session.close();
    await close();
    await rm(scratch, { recursive: true, force: true });
  }
}

async function main() {
  await mkdir(outDir, { recursive: true });
  const wanted = SHOTS.filter((shot) => !only.length
    || only.some((o) => o === shot.name || shot.outputs.some(([file]) => file === o)));
  if (!wanted.length) throw new Error(`--only matched nothing: ${only.join(", ")}`);
  const probe = await launchChromium({ port: 9330, gpu });
  const page = await attachToPage(probe.port);
  console.log("renderer:", await evaluate(page, `const gl = document.createElement("canvas").getContext("webgl2");
    return gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL);`));
  page.close();
  await probe.close();

  const queue = [...wanted];
  const failed = [];
  // At most three browsers at once, each on its own debugging port.
  await Promise.all([9331, 9332, 9333].map(async (port) => {
    for (let shot = queue.shift(); shot; shot = queue.shift()) {
      try { await shoot(shot, port); } catch (error) {
        failed.push(shot.name);
        console.error(`FAILED ${shot.name}: ${error.message}`);
      }
    }
  }));
  if (failed.length) throw new Error(`failed: ${failed.join(", ")}`);
  console.log(`\n${wanted.length} landing shots -> ${outDir}`);
}

await main();
