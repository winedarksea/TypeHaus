"""Cyclic garbage collection held off while a model is built.

A resolve allocates millions of objects that live as long as the model, so the collector keeps
walking them (and every model already held) to find nothing: 8% of a server rebuild on the
reference house. Refcounting still frees the rest; any cycle waits for the next collection.
"""

from __future__ import annotations

import gc
import threading
from collections.abc import Iterator
from contextlib import contextmanager

_lock = threading.Lock()
_holders = 0
_resume = False


@contextmanager
def collector_paused() -> Iterator[None]:
    """Nestable across threads: the last one out turns collection back on, if it was on."""
    global _holders, _resume
    with _lock:
        if not _holders:
            _resume = gc.isenabled()
            gc.disable()
        _holders += 1
    try:
        yield
    finally:
        with _lock:
            _holders -= 1
            if not _holders and _resume:
                gc.enable()
