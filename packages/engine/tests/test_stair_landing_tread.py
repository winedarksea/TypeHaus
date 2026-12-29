"""``ST-LEVEL``'s landing: a 3/4" + 3/4" floor stack, thicker than the 1" treads, whose
landing tread lips down to tread depth (``_stair_house``)."""

import pytest
from _stair_house import stair_house, stair_of

from typehaus.model.millwork import MillworkStandard
from typehaus.quantities import inch
from typehaus.server.model_json_fabric import framing_json
from typehaus.takeoff.hardwood_stairs import stair_rows


def _member(stair, key):
    return next(member for member in stair.members if member.child_key == key)


def test_the_landing_deck_is_the_floor_stack_and_its_framing_meets_it():
    stair = stair_of(stair_house(), "ST-LEVEL")
    for name in ("lower", "upper"):
        deck = _member(stair, f"landing-{name}")
        assert deck.z1_m - deck.z0_m == pytest.approx(inch(1.5).meters)
        framing = [m for m in stair.members
                   if m.child_key.startswith((f"landing-joist-{name}-",
                                              f"landing-rim-{name}-"))]
        assert framing and all(m.z1_m == pytest.approx(deck.z0_m) for m in framing)
    tread = _member(stair, "tread-lower-000")
    assert tread.z1_m - tread.z0_m == pytest.approx(inch(1).meters)


def test_only_an_arrival_edge_carries_a_lip_over_its_riser():
    stair = stair_of(stair_house(), "ST-LEVEL")
    lips = {part.key: part for part in stair.finish_parts if part.role == "landing-nosing"}
    assert set(lips) == {"landing-lower:nosing", "stairhead:nosing"}
    lip = lips["landing-lower:nosing"]
    assert lip.material_ref == "tread-oak"
    deck = _member(stair, "landing-lower")
    # Tread depth down from the walking face: the riser below tops out at its underside.
    assert lip.z1_m == pytest.approx(deck.z1_m)
    assert lip.z1_m - lip.z0_m == pytest.approx(inch(1).meters)
    head = next(m for m in stair.members if m.category == "riser"
                and m.z1_m == pytest.approx(lip.z0_m))
    assert head.child_key.startswith("riser-lower-")
    # 3/4" riser + the flight's 1" nosing in front of the landing edge.
    xs = [x for x, _ in lip.outline]
    ys = [y for _, y in lip.outline]
    assert min(max(xs) - min(xs), max(ys) - min(ys)) == pytest.approx(inch(1.75).meters)


def test_the_lip_reaches_the_viewer():
    stairs = framing_json(stair_house(), None)["stairs"]
    stair = next(s for s in stairs if s["tag"] == "ST-LEVEL")
    assert [part["role"] for part in stair["finish_parts"]] == ["landing-nosing"] * 2


def test_a_bought_landing_field_stays_off_the_milling_schedule():
    """A milled field is cut-list boards; a bought one leaves only the milled landing treads."""
    model = stair_house()
    standard = model.plan.standard(MillworkStandard)
    materials = {m.tag: m for m in model.plan.library.materials}
    milled = stair_rows(model, materials, standard, 18.0)
    assert {r["material"] for r in milled if r["use"] == "stair landing board"} == {"floor-oak"}
    materials["floor-oak"] = materials["floor-oak"].model_copy(
        update={"requires_custom_milling": False})
    bought = stair_rows(model, materials, standard, 18.0)
    assert not [r for r in bought if r["material"] == "floor-oak"]
    assert [r for r in bought if r["use"] == "stair landing nosing"] == [
        r for r in milled if r["use"] == "stair landing nosing"]
