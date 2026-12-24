<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg" />
    <img src="docs/brand/logo-light.svg" alt="Type:Haus — a star fort in plan with a house at its centre" width="240" />
  </picture>
</p>

# Type:Haus

**Infrastructure as code, but the infrastructure is a residential house.** Author a house
plan as typed, declarative Python; compile it to an IFC4 model, DXF, permit-ready PDFs, and
a 2D/3D editing UI.

The vision here is for users to be able to use conversational coding agents and simple UIs to 'play around' with a house design until they capture most of their vision for their home, then be able to export a practical, usable home design in a format architects can easily load into the software of their choice to polish and refine, no complicated CAD skills required. This also aims to go beyond many "floor plan" apps by allowing users to get into the assemblies and building science of their home. Although it does not aim for 1:1 parity with leading architectural tools, this library does aim to export permit ready construction drawings for homes completely from the tools here.

One design goal is also to capture the home accurately enough in detail and in 3d that this can be fed into agentic AI for a smart home, to better help with monitoring and maintenance, in what is often called a 'digital twin'.

Note that we don't intend to make this "visually stunning". The idea here is users can pass an elevation/screenshot to an AI process to get a "photorealistic render" as needed. We do aim for quality, realistic portrayals of surface where feasible without great complexity.

Try it out at: [https://type-haus.com/app/](https://type-haus.com/app/). The browser version is for looking around and running the checks; editing needs a local server instance. The 3d model also takes 10 seconds or so to load in most browsers.

## How

You describe walls, rooms, openings, assemblies, and foundations as frozen typed objects.
The engine resolves topology (gap-free mitered corners), stacks walls across storeys, frames
every wall with real studs/plates/headers, derives rooms and takeoffs, and runs integrity /
code / structural checks — all from one source of truth. Two exit ramps, both first-class:
refine in place to a permit-ready set, or hand off an IFC an architect can build on directly.

**Starting your own house? Read [docs/new-house.md](docs/new-house.md) first.**

## Quickstart (source tree)

`typehaus` is installed editable into `.venv` (Python 3.11), so the console script is the
entry point — no `PYTHONPATH`, no `uv`.

```bash
pip install -e packages/engine           # once, into a 3.11+ venv (.venv here)
.venv/bin/haus new houses/maple --name "Maple Street"   # your own house, from the starter
.venv/bin/haus ls houses/starter --summary          # compact plan digest
.venv/bin/haus build houses/starter                 # -> houses/starter/out/model.json (+ IFC)
.venv/bin/haus check houses/starter                 # integrity/code/advisory/structural findings
.venv/bin/haus doctor                               # environment sanity check
.venv/bin/haus permit-check houses/catlin           # declared MN permit-submittal subset
.venv/bin/haus summary houses/catlin                # US Letter overview in out/house_summary.pdf
.venv/bin/haus print houses/catlin --handoff        # gate + permit PDF, DXFs, architect bundle
.venv/bin/haus import furniture chair.glb houses/maple --analyze        # what the file holds
.venv/bin/haus import furniture chair.glb houses/maple --confirm --tag chair --name Chair
.venv/bin/haus explain HOUSE_WALL_2X6_ISS_VINYL houses/starter --card   # assembly section card SVG
.venv/bin/haus explain transitions houses/starter   # derived boundary conditions
```

Tests and verification:

```bash
.venv/bin/python -m pytest packages/engine/tests -q   # exhaustive suite, parallel by default
scripts/verify.sh                                     # standard gate, its tests target two minutes
scripts/verify.sh --full                              # exhaustive tests, builds, benchmark, and UI build
```

## Start the app

```bash
.venv/bin/haus serve houses/starter          # the app; add --open to open a browser
.venv/bin/haus serve houses/starter --dev    # for editing ui/src: adds hot reload
```

One command, one address. It rebuilds the editor first when `ui/` changed (this needs Node 20
and one `npm ci` in `ui/`), takes the next free port if 8765 is busy, and prints
`HAUS_READY url=… house=… model=ok|error` once the page answers. A house that does not build
still opens: the page names the file and line, and recovers on the next good save.

It watches the house only. After an edit under `packages/engine/`, the page shows a
**Restart engine** button; until you press it you are seeing the old code's geometry.


## Where to look

- [docs/new-house.md](docs/new-house.md): start a new house, step by step.
- [llms.txt](llms.txt): link index for LLM agents.
- [docs/README.md](docs/README.md): index of the format specs and engineering docs.
- [houses/catlin/README.md](houses/catlin/README.md): "ask it this" map for the reference house: assemblies, nailing schedules, notes by topic, and which command gives counts, bids, order lists, millwork, countertops, schedule, inspections and the permit print.
- [CLAUDE.md](CLAUDE.md): repo guide and non-negotiables.

## Layout

- `packages/engine/` — the `typehaus` Python package (quantities, model, resolve, emit,
  checks, CLI).
- `packages/engine/src/typehaus/library/` — shared assemblies/materials/types, the community
  contribution seam. Plans import it as `library`; the loader aliases the name.
- `houses/starter/` — the template `haus new` copies; `houses/empty/` is its blank one.
- `plans/` — the living design documentation (00–50) and the decision log.

## Trust model

`haus build` **imports the plan package** — building a downloaded house executes its Python,
the same trust decision as `pip install`. `# haus: editable` files are a constrained
declarative subset with no executable surface (the linter proves it); `haus build --inspect`
previews a plan without importing `params/`. See [architecture](plans/02-architecture.md).

## License

MIT © Colin Catlin. See `LICENSE`.
