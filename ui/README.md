# Type:Haus UI (M2)

React + TypeScript + Vite editor — the local web app half of M2 ([architecture](../plans/02-architecture.md)).
An SVG 2D floorplan editor + a three.js 3D panel, both pure views over
the engine's `model.json`. **The server owns all geometry math**; the UI is a view + patch
emitter.

## Architecture

- **`src/engine/EngineClient.ts`** — the single typed boundary for all engine access
  (`getModel/getChecks/patchPlan/build/undo/redo/getArtifact/events`, #15). The M2
  implementation is `HttpEngineClient` (fetch + WebSocket). `PyodideEngineClient` slots in for
  the offline PWA (M4) without touching editor code.
- **`src/engine/pyodide/`** — the offline engine host (M4 WP4.2, gate outcome b). `worker.ts`
  loads pyodide + pydantic + shapely, unpacks the bundled engine tarball
  (`public/typehaus-engine.tar.gz`, built by `scripts/build-pwa-assets.mjs`), and runs
  `bootstrap.py`, which stubs the three wasm-hostile deps (libcst/ifcopenshell/pyproj) and
  serves resolve → checks → model.json → `.glb`. Editing (libcst writeback) and IFC export are
  refused offline with a clear "requires local install" — the local `haus serve` stays the
  primary editing path (#15).
- **`src/pwa/register.ts`** — service-worker registration, online/offline tracking, and the
  `beforeinstallprompt` install flow. The SW (`public/sw.js`) precaches the app shell and
  cache-firsts the pyodide CDN so the app boots and resolves fully offline after first load.
- **`src/model/`** — `types.ts` mirrors the `model.json` contract; `geometry.ts` holds
  presentation-only helpers (SI→px, ft-in formatting/parsing, node/extents derivation).
- **`src/nordic/palette.ts`** — the Nordic preset mirror of `emit/draw/palette.py` (#24),
  shared by the 2D fills, 3D materials, and the section card.
- **`src/state/store.ts`** — the zustand store; the editing loop (render → edit → patch →
  rebuild → WebSocket push → re-render).
- **`src/components/`** — `Canvas2D` (SVG editor: framed studs + layer hatching, tap-select,
  pinch/drag pan-zoom, open-end markers, ft-in keypad dimension edits), `Panel3D`
  (three.js scene built from `model.json` with the Nordic passes; click → 2D cross-highlight
  + `file:line` provenance), `Inspector` (assembly inspector + section card + findings),
  `ExtentsHUD`, `ConflictBanner` (#30), `FtInKeypad`.

## Develop

```bash
npm ci                                             # once, here in ui/
../.venv/bin/haus serve ../houses/starter --dev    # engine + Vite; open the address it prints
```

`--dev` starts Vite with `HAUS_ENGINE` set, so `/model`, `/plan`, `/events` and the rest proxy to
the engine it started, and stops Vite when it stops. `npm run dev` alone proxies to `:8765`.
Without `--dev`, `haus serve` rebuilds `dist/` first when anything here is newer.

`npm run build` emits `dist/`, distributed pre-built inside the wheel so
`pip install typehaus && haus serve` works without node. `npm run typecheck` is the CI
gate (`tsc -b --noEmit`, strict).

## Deep links

The query string names the design view, and the address bar keeps it current, so any URL
is a shareable link (Views panel → **Copy link**). The hash stays the surface (`#/site/board`).
Unknown values are ignored; defaults are omitted. Code: `src/state/viewUrl.ts`.

```
/app/?preset=framer                        # 3D, fabrication, structure sticks
/app/?mode=3d&show=framing,concrete&storey=basement
/app/?group=mep&reader=bom
```

| param | values |
|---|---|
| `preset` | `framer`, `architecture`, `structure`, `mep`, `site` (explicit params override it) |
| `mode` | `2d`, `split`, `3d` |
| `rep` | `conceptual`, `schematic`, `detailed`, `fabrication` |
| `three` | `nordic`, `schematic` |
| `show` | comma-separated trades or framing facets (`framing:connector`), exactly those on |
| `group` | trade group ids (`concrete_masonry`) or role names (`mep`), added to `show` |
| `storey` | a storey tag or level key |
| `labels` | `all`, `hover`, `off` |
| `lens` | `air`, `water`, `thermal`, `vapor` |
| `ws` | `design`, `analyze`, `document` |
| `reader` | `bom`, `estimate`, `documents`, `circuits`, `lighting`, `hvac`, `plumbing`, `data`, `assembly`, `engineering`, `building-science`, `space` |
| `house` | standalone PWA only: a bundled house id (`catlin`, `starter`); anything else is the default |

The 3D camera and 2D pan/zoom are not in the link.

## Offline PWA (M4)

The standalone build (type-haus.com/app) ships the houses in `src/engine/bundledHouses.mjs`. The
menu at the top left (`components/shell/HouseMenu.tsx`) switches between them by navigating to
`?house=<id>`, so nothing of the old house survives and the URL is the only state
(`state/houseUrl.ts`). It also opens a house folder in place. Edits there live only in the tab,
so leaving a house with edits asks first. `haus serve` keeps the plain house name.

The built app is an installable PWA. When the engine is unreachable, on a File System
Access-capable browser the engine-error screen offers **Open house folder (offline)**: pick any
Type:Haus house directory and the pyodide worker resolves it in-browser — view, checks, and 3D,
no server. Editing routes back to `haus serve`. `scripts/build-pwa-assets.mjs` (run by
`prebuild`) bundles the `typehaus` + `library` sources into `public/typehaus-engine.tar.gz`.

Three dependencies have no pyodide wheel, and each is reached by one seam, which is what makes the
offline path possible. The worker stubs them:

| Missing | Blocks |
|---|---|
| `libcst` | writing to plan source |
| `ifcopenshell`, `pyproj` | IFC export |

CI loads `houses/starter` in real pyodide and checks the model, the findings and the `.glb`
(`scripts/pyodide/smoke.mjs`).

### Client-side IFC export

IFC export is the one offline feature still gated on an external artifact: an ifcopenshell wheel
built for pyodide/wasm, which is not bundled here. The runtime path is fully wired — drop a wheel
at `ui/vendor/` (the build copies it to `public/`) and/or set `VITE_IFC_WASM_URL`, and it
activates automatically; without it the export cleanly degrades. Sourcing/building the wheel is
out of scope. See [docs/ifc-wasm.md](docs/ifc-wasm.md).
