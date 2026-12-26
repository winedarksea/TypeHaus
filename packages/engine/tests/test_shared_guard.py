"""The shared-model guard fires (``_shared_guard``)."""

from dataclasses import dataclass, field

import _shared_guard


def test_a_changed_field_is_reported_once(monkeypatch):
    @dataclass
    class Model:
        walls: list = field(default_factory=list)
        openings: list = field(default_factory=list)

    monkeypatch.setattr(_shared_guard, "_WATCHED", {})
    model = Model()
    _shared_guard.watch("m", model)
    assert _shared_guard.changes() == []
    model.walls.append(1)
    model.openings = []
    assert _shared_guard.changes() == ["m: walls, openings"]
    assert _shared_guard.changes() == []
