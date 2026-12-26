"""Fails the test that leaves a shared read-only model changed.

It compares each top-level field of the model (the object and its length), so it sees a list
reassigned, appended to or emptied. It does NOT see a change inside an element, a same-length
item swap or a re-sort, nor a ``dataclasses.replace`` copy (which is the safe way).
"""

from __future__ import annotations

from dataclasses import fields

import pytest

#: Caches the engine itself fills on first read.
_CACHES = {"timings", "_tag_index", "_envelope_geometry"}
_WATCHED: dict[str, tuple] = {}


def _shape(model) -> dict:
    return {f.name: (value, len(value) if hasattr(value, "__len__") else None)
            for f in fields(model) if f.name not in _CACHES
            for value in (getattr(model, f.name),)}


def watch(name: str, model) -> None:
    _WATCHED[name] = (model, _shape(model))


def changes() -> list[str]:
    """``model: fields`` per watched model changed since last asked; each is reported once."""
    found = []
    for name, (model, before) in _WATCHED.items():
        now = _shape(model)
        changed = [f for f, (value, size) in before.items()
                   if now[f][0] is not value or now[f][1] != size]
        if changed:
            _WATCHED[name] = (model, now)  # blame the first test only
            found.append(f"{name}: {', '.join(changed)}")
    return found


@pytest.fixture(autouse=True)
def shared_models_left_alone(request):
    yield
    if found := changes():
        pytest.fail(f"{request.node.nodeid} changed the shared {'; '.join(found)}; "
                    "take your own copy", pytrace=False)
