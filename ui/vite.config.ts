import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";

// The dev server proxies engine calls to `haus serve`, which sets HAUS_ENGINE under --dev, so the
// EngineClient can use same-origin relative paths (→ 21 §EngineClient boundary).
declare const process: { env: Record<string, string | undefined> };
const ENGINE = process.env.HAUS_ENGINE ?? "http://127.0.0.1:8765";

// Marks what kind of bundle ui/dist holds. landing/build-site.mjs builds the website's
// in-browser app into the same folder, and `haus serve` must not serve that one
// (packages/engine/src/typehaus/cli/ui_build.py reads this file).
const buildInfo: Plugin = {
  name: "haus-build-info",
  apply: "build",
  generateBundle() {
    this.emitFile({
      type: "asset",
      fileName: "build-info.json",
      source: `${JSON.stringify({ standalone: process.env.VITE_PWA_STANDALONE === "1" })}\n`,
    });
  },
};

export default defineConfig({
  plugins: [react(), buildInfo],
  // Built assets ship inside the wheel and are served by `haus serve`, so use a
  // relative base for portability.
  base: "./",
  server: {
    // Keep this list in sync with the routes registered in `create_app`
    // (packages/engine/src/typehaus/server/app.py): a POST to an un-proxied
    // path hits Vite itself and 404s, surfacing as a "Not found" toast. Vite
    // matches by path prefix, so `/macro` covers `/macro/preview`, `/model`
    // covers `/model.glb`, and `/underlay` covers `/underlays/calibrate`.
    proxy: {
      "/model": ENGINE,
      "/checks": ENGINE,
      "/details": ENGINE,
      "/detail": ENGINE,
      "/plan": ENGINE,
      "/build": ENGINE,
      "/undo": ENGINE,
      "/redo": ENGINE,
      "/model.ifc": ENGINE,
      "/macro": ENGINE,
      // The three takeoff reads. Omitted until 2026-08-20, which meant the BOM and
      // Estimate readers fetched the SPA fallback under `npm run dev` — index.html with
      // status 200, dying in res.json() as "Unexpected token '<'".
      "/bom": ENGINE,
      "/costs": ENGINE,
      "/tasks": ENGINE,
      "/schedule": ENGINE,
      "/inspections": ENGINE,
      "/preview": ENGINE,
      // The Documents hub's reads (server/documents_api.py).
      "/sheets": ENGINE,
      "/notes": ENGINE,
      "/renders": ENGINE,
      "/packets": ENGINE,
      "/reports": ENGINE,
      // Review baseline and changes since it (server/review_api.py).
      "/review": ENGINE,
      "/project": ENGINE,
      "/restart": ENGINE,
      "/storeys": ENGINE,
      "/asset": ENGINE,
      "/underlay": ENGINE,
      "/events": { target: ENGINE, ws: true },
    },
  },
  build: {
    outDir: "dist",
    // Off by default: landing/build-site.mjs copies ui/dist wholesale to the public site, so
    // `sourcemap: true` was publishing a 3.79 MB .js.map — bigger than everything else the
    // site ships put together — to every visitor. Set HAUS_SOURCEMAP=1 for a build you intend
    // to debug.
    sourcemap: process.env.HAUS_SOURCEMAP === "1",
    // three.js alone is ~540 kB and already isolated below as a lazy vendor chunk; the
    // 500 kB default warned about a split that cannot get smaller. App chunks stay far under.
    chunkSizeWarningLimit: 600,
    rollupOptions: {
      output: {
        // three.js is the one dependency big enough to be worth its own chunk, and it is
        // reached only through the lazily-imported 3D panel (components/Panel3DLazy.tsx), so
        // naming it here keeps it out of the entry chunk *and* lets it stay cached across
        // deploys that only touch app code.
        // three.js and pdf.js are the two dependencies big enough to be worth their own
        // chunk, and both are reached only through a lazily-imported surface (the 3D panel;
        // the Documents hub's Drawings tab) — so naming them here keeps them out of the
        // entry chunk *and* lets them stay cached across deploys that only touch app code.
        manualChunks: { three: ["three"], pdfjs: ["pdfjs-dist"] },
      },
    },
  },
});
