# Architecture

How the engine is put together, and the rules that hold across it. Decisions are cited as `#N`
([01-decisions.md](01-decisions.md)). The original design plans (numbered 00 to 50) were removed in
December 2026; git keeps them. A decision that says "→ 20 §Diff" is pointing at one of those.

## Pipeline

```
plan source ──load────► PlanModel      (Pydantic, frozen; authored units kept)
            ──resolve─► ResolvedModel  (wall polygons, framing, rooms, stairs, roofs, services,
            │                           boundary conditions; SI metres)
            ──check───► findings       (PASS / FAIL / UNKNOWN / NOT_APPLICABLE)
            ──emit────► model.json │ glTF │ IFC │ DXF │ PDF sheets │ takeoff
```

- **`ResolvedModel` is the whole building.** Storeys resolve in one shared plan frame and then stand
  at derived elevations. Sections, stacking and load paths cross storeys, so nothing downstream may
  assume a storey stands alone.
- **The stages are ordered** in `resolve/pipeline.py`. A late stage may read what an early one wrote.
- **Same source, same bytes.** GUIDs are derived from uids, iteration is sorted, and no timestamp
  reaches an output. Tests build twice and compare.
- **Framing always resolves.** One pure solve feeds the plans, the 3D view, IFC and the takeoff, so
  they cannot disagree. `--lod` only chooses what the IFC file carries: `framed`, or `core` with one
  `IfcWall` per wall for an architect. Parent GUIDs are the same in both.
- **Project north.** Everything is authored in an orthogonal frame. `Site.true_north` turns it, and
  only `resolve/compass.py` reads that (#153). A survey is rotated into the plan; the house never is.

## Packages

`quantities` → `model` → `source` → `resolve` → `checks` / `takeoff` / `emit` → `server` / `cli`.
A package imports only what stands to its left.

`analytical`, `engineering`, `hardware`, `joints`, `routing` and `schedule` are **leaves**: each may
reach a short list of packages, held by `tests/test_package_leaves.py`. Where the code still breaks
the order, [library-cleanup.md](library-cleanup.md) section 3 lists it.

## Houses, library and trust

- **A house is any folder with a `plan/manifest.py`.** The engine never assumes that it sits in this
  repository. `houses/catlin` is here because every change then builds a real house.
- **Houses are personal; the library is shared.** A type moves from a house into `library/` by
  [CONTRIBUTING.md](../CONTRIBUTING.md).
- **Plan code is code.** `haus build` imports the plan, so building a house from someone else runs
  their Python, the same trust as `pip install`. Files marked `# haus: editable` have no executable
  surface, and the linter proves it ([plan-source.md](../docs/plan-source.md)). `haus build --inspect`
  reads a plan without importing `params/`. There is no sandbox.

## Walls and junctions

- **A wall is an edge between two shared nodes.** Corners close by construction. A node with one wall
  that is not marked `open_end` is an error, so a gap cannot be silent.
- **`alignment` names the assembly face that lies on the node line.** Dimensions are to faces.
- **At a corner both walls miter. At a tee the through wall's structure runs on**, and
  `JunctionPolicy` says whether finishes wrap or butt. Ties break by tag.
- **An assembly is a core plus a `default_lining`.** A room can replace the lining on its own faces,
  so a sauna's liner is written once and the other side of each wall keeps its drywall.
- **A variant assembly substitutes one span of layers** and follows its base for the rest.

## Storeys and layout lines

- **Stacking is derived.** Two walls on adjacent storeys stack when their datum faces are collinear
  and overlap. `Wall.stacks_on` settles an ambiguous case and always wins.
- **A layout line** (`resolve/layout_lines.py`) chains collinear walls along and up the building. It
  is not a braced wall line: R602.10 allows an offset there, and none here.
- **`FramingSpec.layout_origin="line"`** puts every wall on a line on one stud grid. One wall owns the
  stud at a shared seam. Turning it on usually moves some rough openings.

## Boundary conditions and transitions

- **Conditions are derived**: wall to roof, foundation or slab, opening perimeters, storey stacks,
  width changes, assembly changes and ridges (`ConditionKind`). Each has a key.
- **A `Transition` binds a wildcard pattern over keys. The first match in authored order wins**
  (`model/patterns.first_match`), so put a narrow pattern before a wide one.
- **It documents and never changes geometry.** It carries notes, layer terminations and the control
  layers it continues. A condition with no transition is a finding, and that is how an assembly swap
  tells you which details it broke.

## Checks

- A check is a function from a `CheckContext` to findings, registered once. `haus check`, the server
  and pytest run the same registry.
- **UNKNOWN is a real answer.** A rule that cannot evaluate says why. It is never counted as a pass.
- **NOT_APPLICABLE needs evidence** that the condition does not exist.
- Output never says "code compliant". A profile states which rules it covers.
- Prescriptive and engineered findings are separate things (#65).

## Drawings

- **One drawing IR** (`emit/draw/scene.py`), and DXF, PDF and SVG writers. Placement happens in the
  IR, once. A writer computes no geometry, so the files agree.
- Every 2D view is a cut of the resolved model. Nothing is redrawn from scalar specs.
- The IR is in inches. Layers use AIA names, and a DXF entity carries its uid and tag as XDATA.

## Editing

- **The files are the state.** The server owns all geometry; the UI sends patch operations and draws
  `model.json`. It never measures again. All engine access goes through `EngineClient`.
- **A patch is one project transaction** (`source/coordinator.py`): refuse it on a stale revision
  (409), stage every operation in memory, lint the whole project, then replace each file atomically
  after checking its hash again. Never merge over an outside edit.
- **Undo replays inverse operations** through the same path and restores the same uids. An outside
  edit seals the journal: nobody can undo through someone else's change.
- **A mutation says what it moved.** Split, join and delete return a `ReferenceRemap`. On a split the
  uid stays with the first node's side. Each element that holds a reference registers a remap handler,
  and a test fails when a field has none (`model/remap.py`).
- **A typed dimension moves whole node sets.** An `anchored` node never moves as a side effect.
- **An underlay is reference only**: recorded in `preferences.toml`, never on a permit sheet.

## Coming back from an architect

`haus diff <file.ifc>` rebuilds the baseline and matches by GlobalId first. What is left is matched by
class, storey, position and size (Hungarian), which also finds an element that a tool replaced with a
new GUID. Changes are reported in feet and inches and written to `out/diff.json`.
