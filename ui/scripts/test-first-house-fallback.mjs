// Browser scenarios for the public site's bundled houses. Run after `node landing/build-site.mjs`.
//   snapshot  a broken snapshot falls back to the engine
//   visitor   an engine failure and its retry; the returning, then offline, visitor
//   houses    links, switching from the menu, the edit warning, both houses offline
//   folder    a picked folder: its own model, no bundled drawings, retry, back to Catlin
// All run at once, each with its own server and browser; name one to run it alone.
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { resolve, extname } from "node:path";
import { fileURLToPath } from "node:url";
import { attachToPage, evaluate, launchChromium, navigate } from "./lib/cdp.mjs";
import { BUNDLED_HOUSES, houseAssetDir } from "../src/engine/bundledHouses.mjs";

const root = resolve(fileURLToPath(new URL("../../site/", import.meta.url)));
const mime = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css",
  ".json": "application/json", ".wasm": "application/wasm", ".gz": "application/octet-stream",
  ".tar": "application/octet-stream", ".bin": "text/plain", ".svg": "image/svg+xml", ".pdf": "application/pdf" };
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** The site on its own port, and a page on it. `ctx.mode` breaks one asset at a time. */
async function withSite(httpPort, cdpPort, run) {
  const ctx = { mode: "normal" };
  const server = createServer(async (request, response) => {
    const path = new URL(request.url, "http://localhost").pathname;
    const isManifest = path.endsWith("/model.json");
    const isChunk = /\/houses\/[^/]+\/model\//.test(path);
    const fail = (status, body) => { response.writeHead(status); response.end(body); };
    if (ctx.mode === "down") { request.socket.destroy(); return; }
    if (isManifest && ctx.mode === "missing") return fail(404, "missing");
    if (isManifest && ctx.mode === "corrupt") {
      response.writeHead(200, { "Content-Type": "application/json" }); response.end("{broken"); return;
    }
    if (isChunk && ctx.mode === "missing-chunk") return fail(404, "missing chunk");
    if (isChunk && ctx.mode === "corrupt-chunk") {
      const bytes = await readFile(resolve(root, "." + path));
      bytes[0] ^= 1;
      response.writeHead(200, { "Content-Type": "application/octet-stream" });
      response.end(bytes); return;
    }
    if (path.endsWith("/typehaus-engine.tar.gz") && ctx.mode === "engine-failure") {
      return fail(503, "engine unavailable");
    }
    const file = resolve(root, "." + path.replace(/\/$/, "/index.html"));
    if (!file.startsWith(root)) return fail(403, "");
    try {
      const body = await readFile(file);
      response.writeHead(200, { "Content-Type": mime[extname(file)] ?? "application/octet-stream",
        "Cache-Control": isChunk ? "public, max-age=31536000, immutable"
          : path.endsWith(".json") || path.endsWith(".gz") ? "public, max-age=0, must-revalidate" : "no-cache" });
      response.end(body);
    } catch { fail(404, "missing"); }
  });
  await new Promise((resolve) => server.listen(httpPort, "127.0.0.1", resolve));
  const browser = await launchChromium({ port: cdpPort });
  const page = await attachToPage(browser.port);
  ctx.page = page;
  ctx.app = `http://127.0.0.1:${httpPort}/app/`;
  ctx.state = () => evaluate(page, `const s = window.__haus?.store?.getState(); return {
    preview: !!s?.model && !s.engineReady, ready: !!s?.engineReady,
    visible: !!document.querySelector('.canvas-svg .wall-fills'),
    house: s?.bundledHouse ?? null, label: s?.offlineHouse ?? null, project: s?.model?.project.name ?? null,
    trigger: document.querySelector('.house-menu-trigger')?.textContent ?? null,
    search: location.search, error: s?.error ?? null,
    retry: [...document.querySelectorAll('button')].some(b => b.textContent?.includes('Retry engine')),
  };`);
  ctx.until = async (test, timeout = 120_000) => {
    const end = Date.now() + timeout;
    let last = null;
    while (Date.now() < end) {
      // A switch is a navigation, which can take the page out from under an evaluation.
      last = await ctx.state().catch(() => null);
      if (last && test(last)) return last;
      await sleep(100);
    }
    throw new Error(`timeout in ${ctx.mode}: ${JSON.stringify(last)}`);
  };
  ctx.returningVisitor = async () => {
    await page.send("Network.setBypassServiceWorker", { bypass: false });
    await page.send("Network.setCacheDisabled", { cacheDisabled: false });
  };
  try {
    await run(ctx);
  } finally {
    page.close();
    await browser.close();
    server.closeAllConnections();
    server.close();
  }
}

function check(condition, message, outcome) {
  if (!condition) throw new Error(`${message}: ${JSON.stringify(outcome)}`);
}

async function snapshotScenarios(ctx) {
  const { page, until } = ctx;
  for (const scenario of ["missing", "corrupt", "missing-chunk", "corrupt-chunk"]) {
    ctx.mode = scenario;
    await navigate(page, `${ctx.app}?scenario=${scenario}`);
    const outcome = await until((s) => s.ready);
    check(outcome.visible && !outcome.error, scenario, outcome);
    console.log(`${scenario} snapshot: engine fallback rendered the house`);
  }
}

async function visitorScenarios(ctx) {
  const { page, until } = ctx;
  ctx.mode = "engine-failure";
  await navigate(page, `${ctx.app}?scenario=engine-failure`);
  const failed = await until((s) => !!s.error && s.visible);
  check(failed.retry && failed.trigger, "engine failure", failed);
  ctx.mode = "normal";
  await evaluate(page, "await window.__haus.store.getState().retryEngine(); return true;");
  const recovered = await until((s) => s.ready);
  check(recovered.visible && !recovered.error, "retry", recovered);
  console.log("engine failure: preview and house menu stayed up, and retry recovered");

  await ctx.returningVisitor();
  await navigate(page, `${ctx.app}?scenario=populate-cache`);
  await until((s) => s.ready);
  const cached = await evaluate(page, `
    const dir = ${JSON.stringify(houseAssetDir(BUNDLED_HOUSES[0].id))};
    const keys = await caches.keys();
    const urls = (await Promise.all(keys.map(async key =>
      (await (await caches.open(key)).keys()).map(request => request.url)))).flat();
    const manifest = await (await fetch(dir + '/model.json')).json();
    return [dir + '/model.json', dir + '/house.json', 'typehaus-engine.tar.gz',
      ...manifest.chunks.map(chunk => dir + '/' + chunk.file)]
      .every(name => urls.some(url => url.endsWith('/' + name)));
  `);
  check(cached, "returning visitor assets were not cached", cached);
  await navigate(page, `${ctx.app}?scenario=returning`);
  const returning = await until((s) => s.ready);
  check(returning.visible && !returning.error, "returning", returning);
  console.log("returning visitor: house and engine rendered with cache enabled");
  ctx.mode = "down";
  await navigate(page, `${ctx.app}?scenario=offline`);
  const offline = await until((s) => s.preview && s.visible);
  check(!offline.error, "offline", offline);
  console.log("offline visitor: cached manifest and chunks rendered the house");
}

const ready = (ctx, id) => ctx.until((s) => s.ready && s.house === id && s.visible);
const sheets = (ctx) => evaluate(ctx.page, `return await window.__haus.store.getState().client.getSheets()
  .then(m => JSON.stringify(m), e => 'none: ' + e.message);`);
const choose = (ctx, label) => evaluate(ctx.page, `
  document.querySelector('.house-menu-trigger').click();
  await new Promise(r => setTimeout(r, 100));
  const items = [...document.querySelectorAll('.breadcrumb [role=menuitem]')];
  const item = items.find(i => i.querySelector('.menu-item-label').textContent === ${JSON.stringify(label)});
  if (!item) throw new Error('no menu item in ' + items.map(i => i.textContent));
  setTimeout(() => item.click(), 0); return true;`);

async function houseScenarios(ctx) {
  const { page } = ctx;
  const confirmWith = (answer) => evaluate(page, `window.__asked = 0;
    window.confirm = () => { window.__asked++; return ${answer}; }; return true;`);
  const asked = () => evaluate(page, "return window.__asked;");
  const edit = () => evaluate(page, `const store = window.__haus.store;
    store.setState({ sessionEdits: { ...store.getState().sessionEdits, changed: ['W-1'] } }); return true;`);

  await ctx.returningVisitor();
  await navigate(page, `${ctx.app}?house=nope`);
  const catlin = await ready(ctx, "catlin");
  const catlinSheets = await sheets(ctx);
  await navigate(page, `${ctx.app}?house=starter`);
  const starter = await ready(ctx, "starter");
  const starterSheets = await sheets(ctx);
  check(starter.project !== catlin.project && starter.trigger === starter.project, "starter link", starter);
  check(starterSheets.startsWith("{") && starterSheets !== catlinSheets, "each house has its drawings", starterSheets.slice(0, 200));
  console.log("links: an unknown id opened Catlin, ?house=starter opened the starter and its drawings");

  await confirmWith(false);
  await edit();
  await choose(ctx, "Catlin house");
  await sleep(500);
  const stayed = await ctx.state();
  check(await asked() === 1 && stayed.house === "starter", "a refused switch stays put", stayed);
  await confirmWith(true);
  await choose(ctx, "Catlin house");
  const switched = await ready(ctx, "catlin");
  check(switched.project === catlin.project && switched.search.includes("house=catlin"), "menu switch", switched);
  console.log("menu: unsaved edits were asked about, then the switch opened Catlin");

  ctx.mode = "down";
  for (const { id } of BUNDLED_HOUSES) {
    await navigate(page, `${ctx.app}?house=${id}`);
    await ready(ctx, id);
  }
  console.log("offline: both visited houses opened, engine included");
}

async function folderScenarios(ctx) {
  const { page, until } = ctx;
  await navigate(page, `${ctx.app}?house=catlin`);
  const catlin = await ready(ctx, "catlin");
  // A picked folder, from fake handles over the starter's own bundle.
  await evaluate(page, `
    const files = await (await fetch('${houseAssetDir("starter")}/house.json')).json();
    const dir = (name, prefix) => ({ name, kind: 'directory', async *entries() {
      const seen = new Set();
      for (const [path, text] of Object.entries(files)) {
        if (!path.startsWith(prefix)) continue;
        const [head, ...rest] = path.slice(prefix.length).split('/');
        if (seen.has(head)) continue;
        seen.add(head);
        yield [head, rest.length ? dir(head, prefix + head + '/')
          : { name: head, kind: 'file', getFile: async () => ({ text: async () => text }) }];
      }
    } });
    window.showDirectoryPicker = async () => dir('my-folder', '');
    const s = window.__haus.store.getState();
    s.setActiveStorey('attic'); s.setHiddenLevels(['basement']); return true;`);
  await choose(ctx, "Open house folder…");
  const picked = await until((s) => s.ready && s.label === "my-folder" && s.visible);
  check(picked.house === null && picked.project !== catlin.project
    && !picked.search.includes("house=") && !picked.search.includes("hideLevels"), "picked folder", picked);
  check((await sheets(ctx)).startsWith("none:"), "a picked folder shows no bundled drawings", await sheets(ctx));
  await evaluate(page, "await window.__haus.store.getState().retryEngine(); return true;");
  const retried = await until((s) => s.ready && !s.error);
  check(retried.label === "my-folder" && retried.project === picked.project, "retry reopens the folder", retried);
  console.log("folder: opened its own model with no drawings, and retry reopened it");
  await choose(ctx, "Catlin house");
  await ready(ctx, "catlin");
  console.log("folder: the menu went back to Catlin");
}

const suites = {
  snapshot: () => withSite(8878, 9334, snapshotScenarios),
  visitor: () => withSite(8879, 9335, visitorScenarios),
  houses: () => withSite(8880, 9336, houseScenarios),
  folder: () => withSite(8881, 9337, folderScenarios),
};
const chosen = process.argv[2] ? [process.argv[2]] : Object.keys(suites);
const outcomes = await Promise.allSettled(chosen.map(async (name) => {
  if (!suites[name]) throw new Error(`no suite ${name}: ${Object.keys(suites).join(", ")}`);
  await suites[name]();
}));
for (const [index, outcome] of outcomes.entries()) {
  if (outcome.status === "rejected") console.error(`FAILED ${chosen[index]}:`, outcome.reason);
}
process.exit(outcomes.some((outcome) => outcome.status === "rejected") ? 1 : 0);
