"""Which tests a run takes, and which worker takes them (→ AGENTS.md §3).

A run with no ``-m`` leaves out ``slow`` and ``starter``, except in a file named on the
command line: naming a file runs all of it. ``--all-tests`` runs both tiers.
"""

from __future__ import annotations

import json
from collections import defaultdict
from functools import cache
from pathlib import Path

_TESTS = Path(__file__).resolve().parent
COSTS_PATH = _TESTS / "data" / "module_costs.json"
RELEASE_TIER_MARKS = frozenset({"slow", "starter"})

#: Session fixtures dear enough that their light users share one worker, so each is built
#: once rather than once per worker. First match wins.
_SHARED_FIXTURES = (
    ("sheets", ("catlin_sheet_index", "catlin_model_report")),
    ("checks", ("catlin_check_report",)),
)
#: A module costing more than this on its own keeps its own work unit: sharing a worker
#: would save one fixture and serialise the run behind it.
_LIGHT_MODULE_CPU_S = 15.0


def selects_default_tier(config) -> bool:
    return not config.getoption("--all-tests") and not config.option.markexpr


def _named_files(config) -> frozenset[Path]:
    base = Path(config.invocation_params.dir)
    paths = ((base / str(arg).split("::", 1)[0]).resolve() for arg in config.args)
    return frozenset(path for path in paths if path.is_file())


def deselect_release_tier(config, items) -> None:
    if not selects_default_tier(config):
        return
    named = _named_files(config)
    kept, dropped = [], []
    for item in items:
        release = RELEASE_TIER_MARKS.intersection(item.keywords)
        (dropped if release and item.path not in named else kept).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = kept


@cache
def _module_costs() -> dict[str, float]:
    return json.loads(COSTS_PATH.read_text())["cpu_seconds"] if COSTS_PATH.is_file() else {}


@cache
def work_unit(filename: str) -> str:
    """The unit a module is scheduled in: itself, or the group sharing its dear fixture."""
    path = _TESTS / filename
    if not path.is_file() or _module_costs().get(filename, 0.0) > _LIGHT_MODULE_CPU_S:
        return filename
    source = path.read_text()
    return next((f"shared:{group}" for group, fixtures in _SHARED_FIXTURES
                 if any(name in source for name in fixtures)), filename)


def order_heaviest_first(items) -> None:
    """Longest units first, so none is left to start when the other workers are done."""
    unit_cost: dict[str, float] = defaultdict(float)
    for name in {item.path.name for item in items}:
        # An unrecorded module goes early: late and slow is the expensive mistake.
        unit_cost[work_unit(name)] += _module_costs().get(name, _LIGHT_MODULE_CPU_S)
    items.sort(key=lambda item: (-unit_cost[work_unit(item.path.name)],
                                 work_unit(item.path.name)))


def make_scheduler(config, log):
    """``--dist loadfile`` with the shared-fixture groups folded into one unit each."""
    if config.getvalue("dist") != "loadfile":
        return None
    from xdist.scheduler import LoadFileScheduling

    class SharedFixtureScheduling(LoadFileScheduling):
        def _split_scope(self, nodeid: str) -> str:
            return work_unit(nodeid.split("::", 1)[0].rsplit("/", 1)[-1])

    return SharedFixtureScheduling(config, log)
