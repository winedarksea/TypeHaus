"""``--record-costs``: CPU seconds per test module, for scheduling and to spot creep.

It reports and never fails a run. A shared session fixture is charged to its own row, not to
whichever module happened to reach it first.
"""

from __future__ import annotations

import json
import os
from collections import defaultdict

import pytest
from _suite_selection import COSTS_PATH

SLOW_TEST_S = 5.0


def _cpu_s() -> float:
    """This process and its finished children: several tests shell out to ``haus``."""
    return sum(os.times()[:4])


class CostRecorder:
    def __init__(self) -> None:
        self._fixture_depth = 0
        self._fixtures: dict[str, float] = {}
        self._modules: dict[str, float] = defaultdict(float)
        self._shared: dict[str, float] = {}
        self._slow: list[tuple[float, str, str]] = []

    @pytest.hookimpl(wrapper=True)
    def pytest_fixture_setup(self, fixturedef, request):
        if fixturedef.scope != "session" or self._fixture_depth:
            return (yield)
        self._fixture_depth += 1
        start = _cpu_s()
        try:
            return (yield)
        finally:
            self._fixture_depth -= 1
            self._fixtures[fixturedef.argname] = _cpu_s() - start

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_makereport(self, item, call):
        report = yield
        now = _cpu_s()
        shared, self._fixtures = self._fixtures, {}
        report.cpu_s = now - getattr(item, "_cost_mark", now) - sum(shared.values())
        report.shared_cpu_s = shared
        item._cost_mark = now
        return report

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_setup(self, item):
        item._cost_mark = _cpu_s()

    def pytest_runtest_logreport(self, report):
        self._modules[report.nodeid.split("::", 1)[0].rsplit("/", 1)[-1]] += report.cpu_s
        for name, cost in report.shared_cpu_s.items():
            self._shared[name] = max(cost, self._shared.get(name, 0.0))
        if report.cpu_s > SLOW_TEST_S:
            self._slow.append((report.cpu_s, report.when, report.nodeid))

    def pytest_terminal_summary(self, terminalreporter):
        """Merge into the record, so one tier's run keeps the other's rows."""
        recorded = (json.loads(COSTS_PATH.read_text())["cpu_seconds"]
                    if COSTS_PATH.is_file() else {})
        recorded = {name: cost for name, cost in recorded.items()
                    if (COSTS_PATH.parent.parent / name).is_file()}
        recorded.update({name: round(cost, 1) for name, cost in self._modules.items()})
        COSTS_PATH.write_text(json.dumps(
            {"cpu_seconds": dict(sorted(recorded.items()))}, indent=0) + "\n")
        say = terminalreporter.write_line
        say(f"CPU: {sum(self._modules.values()):.0f} s in tests; wrote {COSTS_PATH.name}")
        for name, cost in sorted(self._shared.items(), key=lambda row: -row[1])[:12]:
            say(f"  shared {cost:6.1f} s  {name}")
        say(f"phases over {SLOW_TEST_S:.0f} CPU-s: {len(self._slow)}")
        for cost, when, nodeid in sorted(self._slow, reverse=True):
            say(f"  {cost:6.1f} s  {when:8} {nodeid}")
