"""Which tests a run takes, and which worker takes them (→ AGENTS.md §3).

A run with no ``-m`` leaves out ``slow``, ``starter`` and ``catlin``, except in a file named on
the command line: naming a file runs all of it. ``--catlin`` adds that tier; ``--all-tests``
runs all three.
"""

from __future__ import annotations

import json
from collections import defaultdict
from functools import cache
from pathlib import Path

_TESTS = Path(__file__).resolve().parent
COSTS_PATH = _TESTS / "data" / "module_costs.json"
RELEASE_TIER_MARKS = frozenset({"slow", "starter", "catlin"})

#: Session fixtures dear enough that their users share one worker, so each is built once
#: rather than once per worker. First match wins. The number is the most CPU seconds a module
#: may cost and still join: a factory fixture's build is charged to its first caller, so the
#: sheet and check limits sit above one build.
_SHARED_FIXTURES = (
    ("sheets", ("catlin_sheet_index", "catlin_model_report"), 50.0),
    ("checks", ("catlin_check_report",), 50.0),
    ("brick", ("catlin_brick",), 50.0),
    ("solar", ("catlin_solar",), 50.0),
    ("posts", ("catlin_cast_ctx",), 50.0),
    ("ridge", ("catlin_hung_model",), 50.0),
    ("ifc", ("catlin_ifc",), 20.0),
    ("analytical", ("catlin_engineering_load",), 50.0),
)
_UNRECORDED_CPU_S = 15.0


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
    left_out = RELEASE_TIER_MARKS - ({"catlin"} if config.getoption("--catlin") else set())
    kept, dropped = [], []
    for item in items:
        # keywords, so a "starter" param id counts; catlin needs the marker itself.
        release = (left_out - {"catlin"}).intersection(item.keywords) or (
            "catlin" in left_out and item.get_closest_marker("catlin"))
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
    if not path.is_file():
        return filename
    source, cost = path.read_text(), _module_costs().get(filename, 0.0)
    return next((f"shared:{group}" for group, fixtures, limit in _SHARED_FIXTURES
                 if cost <= limit and any(name in source for name in fixtures)), filename)


def order_heaviest_first(items) -> None:
    """Longest units first, so none is left to start when the other workers are done."""
    unit_cost: dict[str, float] = defaultdict(float)
    for name in {item.path.name for item in items}:
        # An unrecorded module goes early: late and slow is the expensive mistake.
        unit_cost[work_unit(name)] += _module_costs().get(name, _UNRECORDED_CPU_S)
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
