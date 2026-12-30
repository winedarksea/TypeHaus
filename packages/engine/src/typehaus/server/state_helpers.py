"""Small pieces of ``server/state.py`` that need nothing from the state itself."""

from __future__ import annotations

import os
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from typehaus.model.plan import PlanModel


@dataclass
class EditResult:
    revision: str
    minted_uids: dict[str, str]
    undo_depth: int
    redo_depth: int
    fast: bool


class Superseded(BaseException):
    """A newer resolve is queued, so the running check job's answer would be thrown away."""


@contextmanager
def checks_held(gate: threading.Event) -> Iterator[None]:
    """Background checks wait while someone waits on a resolve: one interpreter between them."""
    gate.clear()
    try:
        yield
    finally:
        gate.set()


def checks_pause(gate: threading.Event, superseded: Callable[[], bool]) -> Callable[[], None]:
    """``run_checks``' ``pause``: wait at the gate, and drop a job nobody will read."""
    def pause() -> None:
        gate.wait()
        if superseded():
            raise Superseded
    return pause


def plan_dump(plan: PlanModel) -> tuple[dict[str, Any], dict[str, Any]]:
    """A comparable dump: ``PlanModel.model_dump`` serializes elements as the base
    ``Element`` (uid and tag only), so each element is dumped with its own fields."""
    return (plan.model_dump(exclude={"elements"}),
            {el.tag: el.model_dump() for el in plan.all_elements()})


def debug_delay() -> None:
    """``TYPEHAUS_DEBUG_DELAY_MS`` injects latency into a mutation, for the browser harness."""
    delay_ms = os.environ.get("TYPEHAUS_DEBUG_DELAY_MS")
    if delay_ms:
        time.sleep(float(delay_ms) / 1000.0)
