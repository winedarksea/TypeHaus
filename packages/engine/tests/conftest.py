"""Shared test fixtures (→ AGENTS.md §3 shared fixtures)."""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

import pytest
from _helpers import (
    CATLIN,
    HOUSE_IGNORE,
    HOUSES,
    REPO_ROOT,
    STARTER,
    copy_house,
    court_face_brick_plan,
    one_worker_at_a_time,
    serve,
    solar_battery_plan,
)
from _resolved_copy import ResolvedCopies
from _retired_fixtures import retired_bells, retired_columns, swinburne_model  # noqa: F401
from _shared_guard import shared_models_left_alone, watch  # noqa: F401
from _suite_costs import CostRecorder
from _suite_selection import (
    deselect_release_tier,
    make_scheduler,
    order_heaviest_first,
    selects_default_tier,
)

__all__ = ["CATLIN", "HOUSE_IGNORE", "HOUSES", "REPO_ROOT", "STARTER", "copy_house"]

# The repo root, for tests that reach for a sibling tree (scripts/, houses/) by import.
# The shared catalog is NOT one of them any more: it ships inside the package as
# ``typehaus.library`` and resolves like any other engine module.
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


# A crashed check is a finding for an author and a crash for this suite.
os.environ.setdefault("TYPEHAUS_RAISE_CHECK_CRASHES", "1")


def pytest_addoption(parser) -> None:
    """``--bless`` rewrites stored goldens instead of asserting against them.

    Only ``test_section_goldens.py`` reads it. Deliberately a flag rather than an env var
    so it shows up in ``pytest --help`` next to the other options a contributor sees.
    ``--autorouter`` opts into the ``autorouter``-marked modules: real catlin searches.
    """
    parser.addoption("--bless", action="store_true", default=False,
                     help="rewrite stored goldens from the current build")
    parser.addoption("--autorouter", action="store_true", default=False,
                     help="run the autorouter-marked real searches "
                          "(after changing typehaus/routing/)")
    parser.addoption("--all-tests", action="store_true", default=False,
                     help="run the slow, starter and catlin tiers too (the release gate)")
    parser.addoption("--catlin", action="store_true", default=False,
                     help="run the catlin design tier too (houses/catlin changed)")
    parser.addoption("--record-costs", action="store_true", default=False,
                     help="write CPU seconds per module to tests/data/module_costs.json "
                          "and list the slow tests")


def pytest_configure(config) -> None:
    if config.getoption("--record-costs"):
        config.pluginmanager.register(CostRecorder(), "typehaus-suite-costs")


def pytest_report_header(config) -> str | None:
    if selects_default_tier(config):
        return ("tier: default; slow, starter and catlin tests run only in a file named here, "
                "or with --all-tests (--catlin adds catlin)")
    return None


def pytest_xdist_make_scheduler(config, log):
    return make_scheduler(config, log)


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items) -> None:
    """Mark ``starter`` on every item whose fixtures reach ``starter_dir``, and skip
    ``autorouter`` items unless ``--autorouter``: they run real searches by hand.

    ``tryfirst`` so the mark lands before ``-m`` deselects. A test reading
    ``_helpers.STARTER`` directly is outside the closure and carries its own mark.
    """
    starter = pytest.mark.starter
    for item in items:
        if "starter_dir" in getattr(item, "fixturenames", ()):
            item.add_marker(starter)
    deselect_release_tier(config, items)
    if hasattr(config, "workerinput"):
        order_heaviest_first(items)
    if config.getoption("--autorouter"):
        return
    skip = pytest.mark.skip(reason="run with --autorouter after changing typehaus/routing/")
    for item in items:
        if "autorouter" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def starter_dir() -> Path:
    return STARTER


@pytest.fixture(scope="session")
def _starter_resolved(starter_dir) -> ResolvedCopies:
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    plan = load_plan(starter_dir).plan
    model, findings = resolve(plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return ResolvedCopies(plan, model, findings)


@pytest.fixture(scope="module")
def starter_model(_starter_resolved):
    """The resolved starter, a mutable per-module copy of one session resolve."""
    return _starter_resolved.copy()


@pytest.fixture
def starter_copy(tmp_path, starter_dir) -> Path:
    """An editable sandbox of the starter."""
    return copy_house(starter_dir, tmp_path / "starter")


@pytest.fixture
def catlin_house(tmp_path) -> Path:
    """An editable sandbox of catlin."""
    return copy_house(CATLIN, tmp_path / "catlin")


@pytest.fixture
def uneditable_house(starter_copy) -> Path:
    """Starter with ``mep_equipment.py`` (EQ-B-WH, a UI-movable placeable) unmarked."""
    mep = starter_copy / "plan" / "mep_equipment.py"
    mep.write_text(mep.read_text().replace("# haus: editable\n", "", 1))
    return starter_copy


@pytest.fixture
def catlin_client(catlin_house):
    with serve(catlin_house) as client:
        yield client


@pytest.fixture(scope="session")
def catlin_plan():
    """The loaded catlin plan, once for the whole suite (``PlanModel`` is frozen).

    Tests that *mutate* house source copy the house (→ ``copy_house``) instead.
    """
    from typehaus.source import load_plan

    # A cold source scan is ~80 CPU-s against 1 s warm, and an engine edit can make it cold:
    # one worker scans and writes the cache, the others wait and read it.
    with one_worker_at_a_time("catlin-source-scan"):
        result = load_plan(CATLIN)
    assert result.plan is not None, [f.message for f in result.findings]
    errors = [f for f in result.findings if f.severity.value == "error"]
    assert not errors, [f.message for f in errors]
    return result.plan


@pytest.fixture(scope="session")
def _catlin_resolved(catlin_plan) -> ResolvedCopies:
    from typehaus.resolve import resolve

    model, findings = resolve(catlin_plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return ResolvedCopies(catlin_plan, model, findings)


@pytest.fixture(scope="session")
def catlin_hung_model(tmp_path_factory):
    """Catlin with the documented swap-back applied: joists hung on a 16" LVL ridge.

    The house bears on a beveled plate; the hung branch stays live for other houses and for
    ``notes/ridge_beam_detail.md``'s revert. Read-only.
    """
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    house = copy_house(CATLIN, tmp_path_factory.mktemp("hung-ridge") / "catlin")
    attic = house / "plan/storeys/attic.py"
    text = attic.read_text()
    for bearing, hung in (('ridge_seat="bearing"', 'ridge_seat="hung"'),
                          ('high_end="bearing"', 'high_end="hung"'),
                          ('size="5.5x3.5 LSL"', 'size="2-1.75x16 LVL"')):
        assert bearing in text
        text = text.replace(bearing, hung)
    attic.write_text(text)
    loaded = load_plan(house)
    assert loaded.plan is not None, [f.message for f in loaded.findings]
    model, _findings = resolve(loaded.plan)
    watch("catlin_hung_model", model)
    return model


@pytest.fixture(scope="session")
def catlin_brick_plan():
    """The ``court-face-brick`` variant's plan: the court's house face as the brick wythe.

    The default court face is LP panel; brick is a declared switch (``variants.toml``). Tests
    of the veneer, its grade beam and its anchors take this and its siblings below.
    """
    return court_face_brick_plan()


@pytest.fixture(scope="session")
def _catlin_brick_resolved(catlin_brick_plan) -> ResolvedCopies:
    from typehaus.resolve import resolve

    model, findings = resolve(catlin_brick_plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return ResolvedCopies(catlin_brick_plan, model, findings)


@pytest.fixture(scope="session")
def catlin_brick_model_ro(_catlin_brick_resolved):
    """The brick variant's resolved model, once per worker, **read-only**."""
    model = _catlin_brick_resolved.copy()
    watch("catlin_brick_model_ro", model)
    return model


@pytest.fixture(scope="module")
def catlin_brick_model(_catlin_brick_resolved):
    """The brick variant's resolved model, a mutable per-module copy (→ ``catlin_model``)."""
    return _catlin_brick_resolved.copy()


@pytest.fixture(scope="session")
def catlin_brick_ctx(_catlin_brick_resolved):
    """``build_context`` on the brick variant, once per worker, **read-only**."""
    from typehaus.checks.run import build_context_from_model

    ctx = build_context_from_model(
        _catlin_brick_resolved.copy(), _catlin_brick_resolved.findings, CATLIN)
    watch("catlin_brick_ctx.model", ctx.model)
    return ctx


@pytest.fixture(scope="session")
def catlin_solar_plan():
    """The ``solar-battery`` variant's plan: PV, battery, inverter and the closet.

    The base house has none of them (``variants.toml``); tests of that equipment take this
    and its siblings below.
    """
    return solar_battery_plan()


@pytest.fixture(scope="session")
def _catlin_solar_resolved(catlin_solar_plan) -> ResolvedCopies:
    from typehaus.resolve import resolve

    model, findings = resolve(catlin_solar_plan)
    errors = [f for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return ResolvedCopies(catlin_solar_plan, model, findings)


@pytest.fixture(scope="session")
def catlin_solar_model_ro(_catlin_solar_resolved):
    """The solar variant's resolved model, once per worker, **read-only**."""
    model = _catlin_solar_resolved.copy()
    watch("catlin_solar_model_ro", model)
    return model


@pytest.fixture(scope="module")
def catlin_solar_model(_catlin_solar_resolved):
    """The solar variant's resolved model, a mutable per-module copy (→ ``catlin_model``)."""
    return _catlin_solar_resolved.copy()


@pytest.fixture(scope="session")
def catlin_model_ro(_catlin_resolved):
    """The resolved catlin model, once for the whole suite — for **read-only** use.

    Take this one when the test does not mutate the model (emitting, taking off, asserting on
    geometry); take ``catlin_model`` below the moment it might (→ ``_shared_guard``).
    """
    model = _catlin_resolved.copy()
    watch("catlin_model_ro", model)
    return model


@pytest.fixture(scope="session")
def catlin_ifc_path(catlin_model_ro, tmp_path_factory) -> Path:
    """The framed-LOD catlin IFC, emitted once per xdist worker — **read-only**.

    IFC emission was the single largest cost in this suite: ~25 modules each emitted the
    *unmodified* catlin model at the default LOD, and ``--durations`` was a wall of them.
    Under ``-n 6 --dist loadfile`` a session fixture is per worker, so this collapses those
    to six emissions.

    Open it, never write to it — every test that takes this shares one file on disk. A test
    that emits a *mutated* model, another house, or a non-default LOD must call ``emit_ifc``
    itself; so must ``test_ifc_openings.py``'s self-diff, which emits twice on purpose.
    """
    from typehaus.emit.ifc import emit_ifc

    out = tmp_path_factory.mktemp("catlin-ifc") / "catlin.ifc"
    return emit_ifc(catlin_model_ro, out)


@pytest.fixture(scope="session")
def catlin_resolve_findings(_catlin_resolved) -> tuple:
    """What resolving the unmodified catlin reported, for a test that reads the findings."""
    return tuple(_catlin_resolved.findings)


@pytest.fixture(scope="module")
def catlin_solid_categories(catlin_model_ro) -> set[str]:
    return {solid.category.lower() for solid in catlin_model_ro.solids}


@pytest.fixture(scope="module")
def catlin_model(_catlin_resolved):
    """The resolved catlin model, per test module: an independent, mutable copy.

    Module-scoped rather than session-scoped on purpose: ``ResolvedModel`` is a *mutable*
    dataclass with list fields, so a session-wide instance would let one module's test
    leak into another's. Each module unpickles its own from the one session resolve.
    """
    return _catlin_resolved.copy()


@pytest.fixture(scope="session")
def catlin_floorplan(catlin_model_ro):
    """``build_floorplan(catlin, storey)``, built once per storey for the session.

    ``Scene`` is frozen, so sharing it is safe; a module that mutates its model must build
    its own plan from that model instead.
    """
    from functools import cache

    from typehaus.emit.draw import build_floorplan

    return cache(lambda storey: build_floorplan(catlin_model_ro, storey))


@pytest.fixture(scope="session")
def catlin_areas(catlin_model_ro):
    """The $/sf denominators, and what a ``space_summary.*`` allowance driver reads.

    Every production caller of ``estimate_costs`` passes these (see
    ``takeoff/space_summary.estimate_areas``), because catlin drives two allowances off
    gross and conditioned area. A test that prices catlin's real ``prices.toml`` without
    them is testing a call shape nothing makes any more — and gets a ValueError saying so,
    which is the intended failure: a driven quantity must never quietly become zero.
    """
    from typehaus.takeoff.space_summary import estimate_areas

    return estimate_areas(catlin_model_ro)


@pytest.fixture
def project():
    from typehaus.model import Building, Project, Site, degF, ft

    return Project(
        name="test", project_uuid=uuid.UUID("00000000-0000-4000-8000-000000000abc"),
        site=Site(lat=44.9, lon=-93.2, elevation=ft(830), design_temp_heating=degF(-15)),
        building=Building(name="T"),
    )


@pytest.fixture
def wall_assembly():
    from typehaus.model import (
        Assembly,
        FramingSpec,
        Layer,
        LayerFunction,
        Material,
        inch,
    )

    materials = (
        Material(tag="spf", name="SPF", r_per_inch=1.25),
        Material(tag="gwb", name="GWB", r_per_inch=0.9),
    )
    asm = Assembly(
        tag="EXT", layers=(
            Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                  function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
        ),
        default_lining=(Layer(name="gwb", material_ref="gwb", thickness=inch(0.625),
                              function=LayerFunction.FINISH),),
    )
    return materials, asm


# --------------------------------------------------------------------------------------
# The expensive compositions, shared.
#
# A full ``run()`` on catlin is ~20 s and does not get cheaper on a repeat; composing the
# sheet index was ~19 s of hidden check run until ``build_sheet_index`` learned to take a
# report. Both were being paid dozens of times over for the same bytes (→ AGENTS.md §3:
# take the highest-scoped fixture you can).
#
# **Scoping rule.** Under ``-n 6 --dist loadfile`` a session fixture is built once *per
# worker*, and loadfile keeps a whole module on one worker. So a session fixture used by
# two modules or fewer saves nothing over module scope and only widens the window for a
# cross-module leak. Prefer module scope there.
# --------------------------------------------------------------------------------------


@pytest.fixture(scope="session")
def catlin_ctx(_catlin_resolved):
    """``build_context(catlin_plan, CATLIN)[0]`` — once per worker, **read-only**: build your
    own context the moment a test might mutate the model. ``run_checks`` does not.

    ``ctx.engineering`` memoises each record on first read, which is *why* sharing pays.

    These must NOT take this and build their own, for correctness and not speed:

    * a test that edits ``ctx.model`` (``test_member_interference.py`` has one);
    * a test that asserts the results map is still lazy (``ctx.engineering._records == {}``)
      — this fixture has been read by then, so the map is populated;
    * any call with an explicit ``profile=``, or with no ``house_dir`` at all. Neither is
      this context: the first resolves a different jurisdiction, the second an empty
      ``Preferences`` and so a different suppression set.
    """
    from typehaus.checks.run import build_context_from_model

    ctx = build_context_from_model(_catlin_resolved.copy(), _catlin_resolved.findings, CATLIN)
    watch("catlin_ctx.model", ctx.model)
    return ctx


@pytest.fixture(scope="session")
def catlin_cast_ctx(tmp_path_factory):
    """Catlin with ``EAST_POST_SYSTEM = "cast"``, **read-only**: the fixed-base canopy columns'
    oracles (``entry_column_base_fixity.md``, ``north_entry_piers.md`` §8/§9,
    ``north_entry_canopy_lateral.md`` §8) grade it; the active design pins KDAT posts."""
    from _helpers import east_variant_house

    from typehaus.checks.run import build_context
    from typehaus.source import load_plan

    house = east_variant_house(tmp_path_factory.mktemp("catlin-cast") / "house", "cast")
    loaded = load_plan(house)
    assert loaded.plan is not None, [f.message for f in loaded.findings]
    ctx, _ = build_context(loaded.plan, house)
    watch("catlin_cast_ctx.model", ctx.model)
    return ctx


@pytest.fixture(scope="session")
def catlin_steel_ctx(tmp_path_factory):
    """The steel east-post variant for its section and saddle oracles; read-only."""
    from _helpers import east_variant_house

    from typehaus.checks.run import build_context
    from typehaus.source import load_plan

    house = east_variant_house(tmp_path_factory.mktemp("catlin-steel") / "house", "steel")
    loaded = load_plan(house)
    assert loaded.plan is not None, [f.message for f in loaded.findings]
    ctx, _ = build_context(loaded.plan, house)
    watch("catlin_steel_ctx.model", ctx.model)
    return ctx


@pytest.fixture(scope="session")
def catlin_check_report(catlin_ctx):
    """A ``report(tier=None)`` **factory**, memoised per tier — once per worker.

    A factory because ``tier`` varies across the suite and a re-run costs the full ~20 s.

    ``run(plan, house_dir, tier=t)`` *is* ``build_context(plan, house_dir)`` +
    ``run_checks(ctx, t)`` (``checks/run.py``), so what comes back is value-identical to
    what an un-fixtured call site computed for itself.

    ``CheckReport.findings`` is a plain list and this one is shared: read it, never sort or
    append to it. Do not take this for a call carrying an explicit ``profile=`` or no
    ``house_dir`` — see ``catlin_ctx`` for why those are different reports, not cheaper ones.
    """
    from typehaus.checks.registry import run_checks

    cache: dict[object, object] = {}

    def report(tier=None):
        if tier not in cache:
            cache[tier] = run_checks(catlin_ctx, tier)
        return cache[tier]

    return report


@pytest.fixture(scope="session")
def catlin_model_report(catlin_model_ro):
    """``run_from_model(catlin_model_ro, [], None)`` — the registry with **no house_dir**.

    Not the same report as ``catlin_check_report()``: with no directory there are no loaded
    ``Preferences``, so a different suppression set and a different jurisdiction. This is
    the one a bare ``build_sheet_index(model)`` computes for itself, and it exists so the
    composition can be handed it instead (→ ``catlin_sheet_index``).

    Shared and read-only, like every report here.
    """
    from typehaus.checks import run_from_model

    return run_from_model(catlin_model_ro, [], None)


@pytest.fixture(scope="session")
def catlin_sheet_index(catlin_model_ro, catlin_model_report):
    """An ``index(sets="full", details=None, paper=LEDGER)`` factory — tuples, read-only.

    Composed against ``catlin_model_ro``, which is why a module converting to this fixture
    converts to that model in the same change: the derived-detail specs close over slices
    built from the model they were composed against, and rendering a spec against a
    *different* model quietly mixes two.

    Returns a ``tuple``, not the list ``build_sheet_index`` returns. ``SheetSpec`` is frozen
    but the list was not, and one ``.sort()`` in one test would poison every later module on
    that worker. Every call site is tuple-compatible.

    The registry runs once, in ``catlin_model_report``, and is handed to every variant as
    ``report=`` — that is the same answer each call would have computed for itself (same
    model, same absent ``house_dir``), and it saves that run. The composition itself is tens
    of seconds a variant, so ask for one another test already uses.

    A call passing ``preferences=`` or ``house_dir=`` is not this fixture: both change what
    is composed, and a ``Preferences`` memo key would be a fragile one. Call the function.
    """
    from typehaus.emit.draw.sheet_writer import LEDGER
    from typehaus.emit.draw.sheets import build_sheet_index

    cache: dict[object, tuple] = {}

    def index(sets: str = "full", details: str | None = None, paper=LEDGER) -> tuple:
        key = (sets, details, tuple(paper))
        if key not in cache:
            cache[key] = tuple(build_sheet_index(catlin_model_ro, details=details,
                                                 paper=paper, sets=sets,
                                                 report=catlin_model_report))
        return cache[key]

    return index


@pytest.fixture(scope="session")
def catlin_details(catlin_model_ro):
    """``{key: (derived, scene, findings)}`` for every derived detail — once per worker.

    Genuinely immutable, unlike the fixtures above: ``DerivedDetail`` is a frozen dataclass
    and ``Scene``/IR are frozen pydantic. Share freely.

    Five modules were each sweeping all ~76 details, and one of them swept them five times
    over because its helper was uncached.
    """
    from typehaus.emit.draw.detail_derive import derive_detail_slices
    from typehaus.emit.draw.details import build_detail

    out = {}
    for derived in derive_detail_slices(catlin_model_ro):
        scene, findings = build_detail(catlin_model_ro, derived)
        out[derived.key] = (derived, scene, findings)
    return out


@pytest.fixture(scope="module")
def catlin_permit_set(catlin_model_ro, catlin_model_report, tmp_path_factory):
    """``(path, composed)`` from one ``write_permit_set`` — **module** scope, read-only.

    Module rather than session on purpose: only two modules consume it, and under
    ``--dist loadfile`` that makes session scope pure downside (see the scoping rule above).

    A real multi-page PDF on disk. Open it, never write to it.
    """
    from typehaus.emit.draw import write_permit_set

    out = tmp_path_factory.mktemp("catlin-permit-set") / "permit_set.pdf"
    return write_permit_set(catlin_model_ro, out, report=catlin_model_report)
