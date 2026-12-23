/// <reference types="vite/client" />

// Python source imported as a string for the pyodide worker (→ 40 WP4.2).
declare module "*.py?raw" {
  const src: string;
  export default src;
}

// Build-script source imported as a string so a test can assert that two lists which must
// agree (the bundled-house and folder-pick plan-source filters) actually do.
declare module "*.mjs?raw" {
  const src: string;
  export default src;
}

interface ImportMetaEnv {
  // "1" in the standalone PWA build (type-haus.com/app): boot a bundled house (→ state/houseUrl.ts) in
  // the offline pyodide engine. Unset for local `haus serve` builds.
  readonly VITE_PWA_STANDALONE?: string;
  // URL of an ifcopenshell wheel built for pyodide/wasm. When set (or when the build vendors a
  // wheel into public/, served same-origin), the client-side IFC export path activates via
  // ensureIfc → micropip.install → enable_ifc. Unset by default: IFC export cleanly degrades
  // with the RequiresLocalInstall message. See docs/ifc-wasm.md.
  readonly VITE_IFC_WASM_URL?: string;
  // "1" in the published type-haus.com/app build: hide the Estimate reader and the BOM's
  // cost columns (→ state/public.ts). Unset locally, where the prices are your own.
  readonly VITE_PUBLIC_SITE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
