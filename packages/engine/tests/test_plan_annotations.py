"""An ``Annotation`` prints on its storey's plan only where it opts in."""

from __future__ import annotations

import copy

import pytest

from typehaus import Annotation, pt
from typehaus.emit.draw.floorplan import build_floorplan
from typehaus.emit.draw.plan_annotations import plan_notes
from typehaus.quantities import ft


def _words(model, storey):
    return [n.content for n in build_floorplan(model, storey).nodes if hasattr(n, "content")]


def test_a_note_prints_only_where_it_opts_in(catlin_model_ro):
    plan = catlin_model_ro.plan
    storey = catlin_model_ro.rooms[0].storey
    notes = tuple(Annotation(uid=f"NOTE{i:06d}", tag=f"AN-T-{i}", position=pt(ft(2), ft(2)),
                             text=f"note {i}", on_plan=bool(i)) for i in (0, 1))
    model = copy.copy(catlin_model_ro)
    model.plan = plan.with_elements(storey, (*plan.elements[storey], *notes))
    said = _words(model, storey)
    assert "note 1" in said and "note 0" not in said
    assert "note 1" not in _words(catlin_model_ro, storey)


def test_a_note_prints_neither_a_private_remark_nor_a_model_tag(catlin_model_ro):
    plan = catlin_model_ro.plan
    room = catlin_model_ro.rooms[0]
    note = Annotation(uid="NOTE000009", tag="AN-T-9", position=pt(ft(2), ft(2)), on_plan=True,
                      text=f"see {room.tag} ((ask the owner))")
    model = copy.copy(catlin_model_ro)
    model.plan = plan.with_elements(room.storey, (*plan.elements[room.storey], note))
    said = " ".join(_words(model, room.storey))
    assert "see " in said
    assert room.tag not in said and "ask the owner" not in said


@pytest.mark.catlin
def test_three_court_notes_print(catlin_model_ro):
    """The owner's limit (2026-12-26): two for the basement crew, one for the porch crew."""
    printed = {storey: [note[0] for note in plan_notes(catlin_model_ro, storey)]
               for storey in ("basement", "main")}
    assert printed == {"basement": ["AN-SG-COVERS", "AN-SG-TOP-BAR"],
                       "main": ["AN-SG-LEDGER-DOWELS"]}
