# Deploying type-haus.com

The whole site is static. One build produces one directory; a static host serves it.

```
site/
  index.html  styles.css  404.html  favicon.svg     ->  https://type-haus.com/
  install.sh  install.ps1                           ->  curl -LsSf https://type-haus.com/install.sh | sh
  assets/*.png  robots.txt  sitemap.xml  apple-touch-icon.png
  _headers  _redirects                              ->  host config, not served
  app/                                              ->  https://type-haus.com/app/
```

The app ships the houses listed in `ui/src/engine/bundledHouses.mjs`, each in its own folder;
the first is the default and `?house=<id>` opens another. A house is downloaded only when it is
opened:

```
site/app/houses/<id>/house.json                  the plan source the in-browser engine resolves
site/app/houses/<id>/model.json, model/<sha>.bin the snapshot that paints before the engine is up
site/app/houses/<id>/sheets/permit_set.{pdf,json}
```

`/catlin-house` and `/starter-house` redirect to them. A new house needs a registry row, its
print step and path filters in `deploy-site.yml`, and a redirect.

## Build

```bash
npm ci --prefix scripts/pyodide             # pinned build-time Pyodide for the model snapshot
.venv/bin/haus print houses/catlin --fmt pdf   # -> houses/catlin/out/permit_set.{pdf,json}
.venv/bin/haus print houses/starter --fmt pdf  # -> houses/starter/out/permit_set.{pdf,json}
node landing/build-site.mjs                    # -> ./site
```

The prints come first and are not optional: the app's **Documents → Drawings** tab reads a
pre-rendered permit set, because matplotlib cannot run in Pyodide and the browser therefore
cannot compose one. `build-site.mjs` copies each house's `permit_set.pdf` and `permit_set.json`
into its `sheets/` folder and fails if either is not there.

`haus print` is itself gated on the permit checklist and exits 1 when it has a failure or an
unknown. That refusal failing the deploy is the intended behaviour, not an inconvenience: a
set that does not pass should not be published.

`build-site.mjs` runs the ui build with three env vars — `VITE_PWA_STANDALONE=1` (boot a
bundled house in the in-browser engine), `VITE_PUBLIC_SITE=1` (hide the Estimate reader and
the BOM's cost columns) and `HAUS_PUBLIC=1` (keep `prices.toml`, `costs.toml` and `tasks.toml`
out of the bundled houses entirely). The last two are a pair: the first hides the pages, the
second means the numbers are not in the download at all.
The build resolves each filtered bundle under pinned Pyodide, one process per house, and writes
its `model.json`; the build fails if it cannot resolve a house.

`site/` is gitignored. The script fails loudly if `site/app/` is missing the engine tarball,
any house's bundle, snapshot or permit set, because those only break in the browser, never
at build time.

To check the result in a real browser (broken snapshots, the house menu, a picked folder,
offline): `node ui/scripts/test-first-house-fallback.mjs`. To look at it before shipping:

```bash
python3 -m http.server 8127 --directory site
open http://127.0.0.1:8127/
```

Note that a plain static server ignores `_headers` and `_redirects`; `/app/` still works because
the directory has an `index.html`.

### The editor screenshots

`assets/editor-plan-basement.png`, `assets/editor-split.png` and `assets/editor-3d.png` are
committed, not built by `build-site.mjs` — capturing them needs a running engine and a
headless browser, which is too much to ask of a deploy. They are the hero and the two feature
shots, and `editor-split.png` is also the `og:image`, so they are the first thing anyone sees.
Regenerate them whenever the editor chrome changes:

```bash
cd ui && npm run build                       # `haus serve` serves ui/dist, so build first
.venv/bin/haus serve houses/catlin           # in another shell, on 8765
cd ui && node scripts/shoot-landing.mjs      # -> landing/assets/*.png
```

`npm run shots:landing` does the build and the capture in one go, but still needs the server
already up. The shots are dark-theme at 1600x879 — the size `index.html` lays out, captured
at the viewport rather than cropped, so the app lays itself out for the frame that ships. The
filenames are the contract and are overwritten in place.

This is **not** `npm run shots`, which photographs 42 states to judge the chrome against
committed baselines and assertions. `shoot-landing.mjs` shares that harness's `lib/` so the
posing and settling logic has one implementation, but it captures three chosen frames and
judges nothing.

## Host

`_headers` and `_redirects` are the Cloudflare Pages / Netlify convention and work unmodified on
either. The CI workflow (`.github/workflows/deploy-site.yml`) is written for **Cloudflare Pages**.

### Cloudflare Pages (what CI does)

One-time, by hand in the dashboard:

1. **Pages → Create a project → Direct Upload**, name it `type-haus`. Direct Upload (rather than
   the Git integration) is deliberate: the build needs the Python engine sources and the
   houses from this repo, and CI already has them.
2. **Workers & Pages → account ID** — copy it.
3. **My Profile → API Tokens → Create Token**, template *Edit Cloudflare Workers*, or a custom
   token with `Account → Cloudflare Pages → Edit`.
4. In GitHub: **Settings → Secrets and variables → Actions**, add
   `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.
5. **Pages project → Custom domains → Set up a domain → `type-haus.com`** (and `www` if you
   want it). If the domain's nameservers are already on Cloudflare, the DNS records and the TLS
   certificate are created for you; otherwise add the CNAME Cloudflare shows you at your
   registrar and wait for issuance.

After that, every push to `main` that touches the site redeploys it. `workflow_dispatch` runs it
on demand. Pull requests get a preview URL from the same workflow.

### Netlify (drop-in alternative)

Same artifact, same two config files, no code changes:

```bash
netlify deploy --dir=site --prod
```

or point a Netlify site at the repo with build command `node landing/build-site.mjs` and publish
directory `site`. `_headers` and `_redirects` are read from the publish directory as-is.

## What you still have to do manually

- **Own the domain.** Register `type-haus.com` (or move it) and get its nameservers onto
  Cloudflare, or be ready to add the CNAME the host gives you at your current registrar.
- **Create the host account and project**, and add the two GitHub secrets above. Nothing in the
  repo can do this for you, and CI skips the deploy step with a warning when the secrets are
  absent, so an unconfigured fork still builds green.
- **Publish `typehaus` to PyPI.** `install.sh` and `install.ps1` run
  `pipx install "typehaus[server]"`. Until the package exists on PyPI the install path fails at
  that step — the browser app at `/app/` does not depend on it.

## Caching and the service worker

Worth knowing before you debug a "why am I still seeing the old build" report:

- `/app/assets/*` is content-hashed by Vite and served `immutable` for a year.
- `/app/typehaus-engine.tar.gz`, and each `/app/houses/<id>/{house,model}.json` are **not** hashed — the same URL
  gets new bytes on every deploy. They are served `max-age=0, must-revalidate`, and the service
  worker fetches them **network-first**, falling back to the cache only when the network is
  unreachable. They used to be stale-while-revalidate, which meant a returning visitor ran the
  new app JS (content-hashed, therefore always current) against the engine and house cached on
  their last visit. Any skew between the two boots to "Cannot reach engine" for exactly the
  people who have been here before, and works in a browser that has never visited — which is how
  it presented in 2026-09. The steady-state cost of going to the network first is a 304, because
  these assets are byte-deterministic.
- The engine tarball ships **gzipped**. Cloudflare does not compress `application/x-tar`, so the
  plain tar crossed the wire at its full ~8 MB on every cold boot against ~2.3 MB now. Its
  `Content-Type` is pinned to `application/octet-stream` in `_headers` so no host adds a
  `Content-Encoding: gzip` the browser would silently undo — the worker inflates it itself,
  via `unpackArchive(…, "gztar")`.
- `/app/index.html` and `/app/sw.js` are `no-cache`; navigations are network-first.

## First-load dependency

The in-browser engine downloads Pyodide from `cdn.jsdelivr.net` on first load, then caches it in
the service worker for offline use. That is the one external dependency of the deployed site —
the landing page itself has none.

### Public model snapshot

Each house's `model.json` is a versioned manifest, referencing SHA-256-named binary chunks
under `model/`, relative to the manifest. Each chunk is at most 8 MiB. The packed JSON stores identical
catalog meshes once; the loader restores the original model without rounding or
removing geometry. The live engine API and worker format are unchanged.

The manifest revalidates on each visit; hashed chunks are immutable and cached for
offline startup. A missing or corrupt chunk rejects the snapshot and lets the engine
resolve the house. Every build clears `ui/public/houses/` first.
Site assembly checks every file against Pages' 25 MiB limit and verifies every
manifest chunk's size and SHA-256 before deployment.
