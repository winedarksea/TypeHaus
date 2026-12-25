# TypeHaus Agent Guidelines

This document provides guidelines for agents working on the TypeHaus codebase.

## Code Principles

### 1.1 Small Files & Single Responsibility (SRP)
- **Aim to keep files < 500 lines.** Large files are difficult to reason about and cause merge conflicts.
- **Single Responsibility per File:** Each module should have one reason to change.
- **Decompose "God Classes":** Avoid monolithic classes. Extract responsibilities into focused components.

### 1.2 Module Boundaries & Dependency Injection
- **Explicit Boundaries:** Avoid deep coupling between modules.

### 1.3 Configuration-Driven Logic
- **No Magic Numbers:** Move operational constants (thresholds, multipliers, timings) into domain-specific sub-configs.

## 2. Coding Standards

### 2.1 Hyper-Descriptive Naming
- **Favor Explicit Over Concise:** Use long, descriptive names that explain intent

### 2.3 Error Handling
- **Robustness at the Edge:** Wrap potentially unstable operations (like `np.linalg.solve`) with try/except blocks to handle `LinAlgError` or singular matrices gracefully.
- **Avoid Pointless Fallbacks** Only include fallbacks where the fallback is effective. Heuristic fallbacks can hide errors and slow debugging, so avoid them.

### 2.4 High-Signal Comments
- **Explain "Why", Not "What":** Comments should explain the reasoning behind complex algorithms or architectural decisions.
- **Be Token-Efficient in Comments:** Use concise, informative language. Focus on documenting interface contracts and capability tiers.

## 3. Testing & Benchmarking
- **Shared Fixtures:** Place reusable fixtures into a shared helper module if reused across 3+ files.
- **Avoid Test Duplication:** If the same setup appears in multiple test files, factor it into a fixture or a helper module.
- **The catlin fixture ladder** (`packages/engine/tests/conftest.py`), cheapest first:
  `catlin_plan` (session, frozen) → `catlin_model_ro` (session, **read-only**) →
  `catlin_ifc_path` (session, the emitted framed IFC, **read-only**) → `catlin_model`
  (module, the mutable copy). Take the highest one you can. Mutating a session fixture
  corrupts whatever module runs next, which is a failure that lands nowhere near its cause —
  if a test edits the model, it takes `catlin_model`. A test that emits a *mutated* model,
  another house, or a non-default LOD calls `emit_ifc` itself.
- **The composed ones**, for what costs ~20 s rather than ~4: `catlin_ctx` (session, the
  `build_context`, **read-only**), `catlin_check_report` (session, a `report(tier)` factory),
  `catlin_model_report` (session, the registry with **no** `house_dir`), `catlin_sheet_index`
  (session, an `index(sets, details, paper)` factory returning tuples), `catlin_details`
  (session, all ~76 derived details — genuinely immutable), `catlin_permit_set` (module).
  **`tests/test_catlin_fixture_discipline.py` enforces this**: a module that loads the real
  catlin by name needs an entry in its budget table, with the reason on the same line.
  Three things are NOT these fixtures and must build their own, because they are different
  answers rather than more expensive ones: a call with an explicit `profile=`, a call with
  **no** `house_dir` (empty `Preferences`, so a different suppression set), and anything
  that mutates the context or the model.
- **Tiers:** a run with no `-m` leaves out `slow`, `starter` and `catlin`; `--all-tests` (what
  `scripts/verify.sh --full` passes) runs them, before a release. Naming a file runs all of
  it, so a targeted run never skips silently (`tests/_suite_selection.py`).
- **The `slow` marker** goes on any test with a phase over 5 CPU-seconds: on the test when
  the rest of its module is fast, on the module (`pytestmark = pytest.mark.slow`) when its
  shared fixture is the cost. Because `slow` waits for a release, first make the test cheap,
  and keep a focused test of the same rule in the default tier. `test_export_canary.py` is
  the default tier's one whole-house export. Un-mark what stops being slow.
- **`--record-costs`** lists every phase over 5 CPU-seconds and writes CPU per module to
  `tests/data/module_costs.json`, which schedules heavy modules first and puts the light
  users of a dear session fixture on one worker. It never fails a run. Re-record on a quiet
  machine after adding or removing heavy tests.
- **The `starter` marker:** the starter is a full two-storey template, so a test that builds,
  checks or edits it is left out like `slow`. `conftest.py` marks any test whose fixtures
  reach `starter_dir`; take that fixture rather than `_helpers.STARTER`, or mark by hand
  (`pytest.param(..., marks=pytest.mark.starter)`). A test needing a red or empty house
  builds one from `houses/empty` in a `tmp_path`.
- **The `catlin` marker:** for a test whose subject is Catlin's own design (tags, counts,
  products, positions, "Catlin is clean"), so redesigning the house leaves the default run
  green. An engine rule stays unmarked even on Catlin fixtures. `--catlin` adds the tier;
  `verify.sh` and CI add it when `houses/catlin/` changed.
- **Refactor When Useful:** Code base is not deployed in production. Breaking changes are fine when they add clear value.

## 4. House Design Guidelines
- We generally want exact products specified (or standard/commodity sizes) so we can verify everything works together correctly.
- Our general goals are good longevity and quality at a reasonable price, avoiding premium items unless clearly a major improvement for our needs.
- Note that many of the pinned decisions in the code base here aren't as fixed as they sometimes claim, the "fixed" decisions were usually fixed in a narrower context, and can be changed for sufficiently good reasons.
