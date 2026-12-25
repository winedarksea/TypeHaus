"""The FORTIFIED Roof checklist checks (checks/structural/fortified_roof.py).

Three sub-checks, each advisory (`[advisory, not engineering]`, never a hard block) and
each scoped to the conditioned envelope — a garage's unconditioned roof is not part of
what a FORTIFIED Roof designation on the house covers, and must never be graded.

The rules run on a heated box beside an unheated garage box. The tests in the ``catlin``
tier pin the Image II pieces and Catlin's own roofs.
"""

from __future__ import annotations

from dataclasses import replace
from functools import cache

import pytest
from _box_plan import STUD_WALL, box_library, box_plan, box_roof, box_shell, box_storey
from _helpers import check_context

from typehaus.checks.registry import Tier, registered
from typehaus.checks.structural.fortified_roof import (
    fortified_roof_drip_edge,
    fortified_roof_load_path,
    fortified_roof_sealed_deck,
)
from typehaus.findings import Result
from typehaus.model import (
    Assembly,
    FramingSpec,
    Layer,
    LayerFunction,
    Occupancy,
    Room,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import ControlLayer, TrimKind
from typehaus.model.trim import EaveDripEdge, EaveTrim, Flashing
from typehaus.preferences import HouseStandards, Preferences
from typehaus.quantities import Pitch

_ASKS = Preferences(standards=HouseStandards(fortified_roof=True))


def _layer(name, function, **fields):
    return Layer(name=name, material_ref="wood", thickness=inch(1), function=function, **fields)


def _roof_assembly(tag, *, underlayment=True):
    membrane = (_layer("underlay", LayerFunction.MEMBRANE, control={ControlLayer.WATER}),)
    return Assembly(tag=tag, layers=(
        _layer("rafter", LayerFunction.STRUCTURE, control={ControlLayer.THERMAL},
               framing=FramingSpec(member="2x10")),
        *(membrane if underlayment else ()), _layer("shingle", LayerFunction.CLADDING)))


@cache
def _house(flange_in: float | None = 3.0, underlayment: bool = True, pitch: int = 6,
           sides: str = "") -> object:
    """``check_context`` of a heated box (roof ``RF``) and a garage box (``RF-G``). ``sides``
    authors a ``Flashing`` on those footprint edges instead of the derived drip edge."""
    trim = None if flange_in is None else EaveTrim(
        drip_edge=EaveDripEdge(flange=inch(flange_in)))
    pitch_ = Pitch(pitch, 12)
    roof = box_roof(assembly="ROOF", pitch=pitch_, eave_trim=trim)
    edges = {"S": ((-1, -1), (21, -1)), "N": ((-1, 15), (21, 15)),
             "W": ((-1, -1), (-1, 15)), "E": ((21, -1), (21, 15))}
    flashings = [Flashing(uid=f"FL{side:0>8}"[:10], tag=f"FL-{side}",
                          kind=TrimKind.DRIP_FLASHING, host_ref="RF",
                          path=tuple(pt(ft(x), ft(y)) for x, y in edges[side]),
                          top_elevation=ft(10), depth=inch(3), thickness=inch(0.03))
                 for side in sides]
    # The garage's own assembly: the envelope is found by assembly, so it must not share one.
    library = box_library(assemblies=(
        STUD_WALL, _roof_assembly("ROOF", underlayment=underlayment),
        _roof_assembly("GARAGE-ROOF", underlayment=underlayment)))
    heated = Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)),
                  occupancy=Occupancy.LIVING)
    plan = box_plan(heated, roof, *flashings, library=library)
    nodes, walls = box_shell(x=ft(40), key="G", prefix="G")
    garage_roof = box_roof(uid="RF00000002", tag="RF-G", assembly="GARAGE-ROOF",
                           bearing_refs=("W-G1", "W-G3"), eave_trim=trim, pitch=pitch_)
    garage = Room(uid="RM00000002", tag="RM-G", seed=pt(ft(50), ft(7)),
                  occupancy=Occupancy.GARAGE, conditioned=False)
    plan = plan.model_copy(update={"storeys": (*plan.storeys, box_storey("garage"))})
    plan = plan.with_elements("garage", (*nodes, *walls, garage_roof, garage))
    return check_context(plan, preferences=_ASKS, profile=None)


def _sides(findings):
    return {f.message.split("'s ")[1].split(" edge")[0]: f.result for f in findings}


def test_a_sealed_deck_passes_and_a_bare_one_fails() -> None:
    [sealed] = fortified_roof_sealed_deck(_house())
    assert sealed.result is Result.PASS and sealed.element_tags == ("RF",)
    assert "presence only" in sealed.message
    [bare] = fortified_roof_sealed_deck(_house(underlayment=False))
    assert bare.result is Result.FAIL and "no sealed underlayment" in bare.message


def test_a_roof_under_2_in_12_needs_no_sealed_deck() -> None:
    assert fortified_roof_sealed_deck(_house(underlayment=False, pitch=1)) == []


def test_a_derived_drip_edge_of_2_in_or_more_passes_every_edge() -> None:
    found = fortified_roof_drip_edge(_house())
    assert _sides(found) == {s: Result.PASS for s in ("N eave", "S eave", "E rake", "W rake")}
    assert all('3.00" on the deck' in f.message for f in found)


def test_a_short_derived_flange_fails_on_geometry_not_presence() -> None:
    found = fortified_roof_drip_edge(_house(flange_in=1.0))
    assert set(_sides(found).values()) == {Result.FAIL}
    assert all('1.00" on the deck' in f.message for f in found)


def test_an_authored_flashing_missing_on_one_edge_fails_that_edge_only() -> None:
    found = _sides(fortified_roof_drip_edge(_house(flange_in=None, sides="SNW")))
    assert found == {"S eave": Result.PASS, "N eave": Result.PASS, "W rake": Result.PASS,
                     "E rake": Result.FAIL}


def test_the_garage_roof_is_out_of_scope() -> None:
    """Grading it would fail a structure nobody is submitting for certification."""
    for check in (fortified_roof_sealed_deck, fortified_roof_drip_edge):
        assert {f.element_tags for f in check(_house(underlayment=False))} == {("RF",)}


def test_a_house_that_does_not_opt_in_is_not_graded() -> None:
    silent = replace(_house(), preferences=Preferences())
    for rule in (fortified_roof_sealed_deck, fortified_roof_drip_edge, fortified_roof_load_path):
        assert [f.result for f in rule(silent)] == [Result.NOT_APPLICABLE]


def test_the_load_path_check_re_presents_uplift_paths_roof_findings() -> None:
    """A thin re-labeling wrapper: every finding names a roof (never a wall or floor link)
    and carries the FORTIFIED framing on top of ``uplift_path``'s own message."""
    findings = fortified_roof_load_path(_house())
    assert findings and all(f.element_tags[0] in ("RF", "RF-G") for f in findings)
    assert all("[advisory, not engineering] FORTIFIED roof-to-wall/foundation continuous "
               "load path" in f.message for f in findings)


def test_every_finding_is_advisory_and_a_pass_says_what_it_did_not_grade() -> None:
    """A PASS claims presence or flange length, never FORTIFIED compliance."""
    houses = (_house(), _house(underlayment=False), _house(flange_in=1.0),
              _house(flange_in=None, sides="SNW"))
    rules = (fortified_roof_sealed_deck, fortified_roof_drip_edge, fortified_roof_load_path)
    found = [f for house in houses for rule in rules for f in rule(house)]
    assert all("[advisory, not engineering]" in f.message for f in found)
    passed = [f for house in houses for rule in rules[:2] for f in rule(house)
              if f.result is Result.PASS]
    assert any("flange length graded" in f.message for f in passed)
    assert any("presence only" in f.message for f in passed)
    for f in passed:
        assert "documentation facts this model does not carry" in " ".join(f.message.split())


def test_all_three_checks_are_registered_in_the_structural_tier() -> None:
    ids = {cid for cid, _ in registered(Tier.STRUCTURAL)}
    assert {"structural.fortified_roof_sealed_deck_present",
            "structural.fortified_roof_drip_edge_present",
            "structural.fortified_roof_load_path"} <= ids


# --- Catlin's roofs ----------------------------------------------------------------------


@pytest.fixture(scope="module")
def ctx(catlin_model, catlin_resolve_findings):
    return check_context(model=catlin_model, profile=None, preferences=Preferences(
        standards=HouseStandards(fortified_roof=True)),
                         resolve_findings=catlin_resolve_findings)


@pytest.fixture(scope="module")
def sealed_deck(ctx):
    return fortified_roof_sealed_deck(ctx)


@pytest.fixture(scope="module")
def drip_edge(ctx):
    return fortified_roof_drip_edge(ctx)


@pytest.fixture(scope="module")
def load_path(ctx):
    return fortified_roof_load_path(ctx)


@pytest.mark.catlin
def test_the_house_roof_deck_is_sealed(sealed_deck) -> None:
    finding = next(f for f in sealed_deck if f.element_tags[:1] == ("RF-HOUSE",))
    assert finding.result is Result.PASS
    assert "carries a sealed underlayment layer" in finding.message
    assert "presence only" in finding.message


@pytest.mark.catlin
def test_the_house_roof_has_a_drip_edge_on_every_footprint_edge(drip_edge) -> None:
    """Eaves (W/E) and rakes (N/S) both need one — §4.5 wants both."""
    house = [f for f in drip_edge if f.element_tags[:1] == ("RF-HOUSE",)]
    assert len(house) == 4
    assert all(f.result is Result.PASS for f in house)
    eave_msgs = [f.message for f in house if "eave edge" in f.message]
    rake_msgs = [f.message for f in house if "rake edge" in f.message]
    assert len(eave_msgs) == 2, "the west/east eaves"
    assert len(rake_msgs) == 2, "the north/south rakes"


def _with_house_drip(ctx, keep):
    """``ctx`` with RF-HOUSE's derived drip-edge members filtered/edited by ``keep``."""
    import dataclasses

    roofs = [dataclasses.replace(roof, members=tuple(
        m for m in (keep(m) if m.category == "drip_edge" else m for m in roof.members)
        if m is not None)) if roof.tag == "RF-HOUSE" else roof for roof in ctx.model.roofs]

    class _Model:
        def __getattr__(self, name):
            return roofs if name == "roofs" else getattr(ctx.model, name)

    stripped = type(ctx)(plan=ctx.plan, model=_Model(), preferences=ctx.preferences,
                         profile=ctx.profile, resolve_findings=ctx.resolve_findings)
    return [f for f in fortified_roof_drip_edge(stripped)
            if f.element_tags[:1] == ("RF-HOUSE",)]


@pytest.mark.catlin
def test_the_house_drip_edge_is_the_image_ii_catalog_piece(drip_edge) -> None:
    """The eaves are graded on the Extended Eave's resolved bearing (its placed leg's plan
    overlap of the deck, test_image_ii_roof_pieces), the rakes on the Rake Cleat's 2-7/8 in
    catalog leg; every edge clears FORTIFIED's 2 in."""
    house = {f.message.split("'s ")[1].split(" edge")[0]: f.message
             for f in drip_edge if f.element_tags[:1] == ("RF-HOUSE",)}
    assert len(house) == 4
    assert all("formed drip edge (resolved bearing)" in house[side] and '2.04" on the deck'
               in house[side] for side in ("E eave", "W eave"))
    assert all("formed drip edge (catalog)" in house[side] and '2.88" on the deck'
               in house[side] for side in ("N rake", "S rake"))


@pytest.mark.catlin
def test_removing_a_rake_drip_edge_fails_that_edge_only(ctx) -> None:
    """The branch must still bite: strip the south rake's derived piece (``rake-lo-*``; the
    ridge runs N-S, so the low rake is the south one) and exactly that edge FAILs."""
    house = _with_house_drip(
        ctx, lambda m: None if m.child_key.startswith("rake-lo-") else m)
    broken = [f for f in house if f.result is Result.FAIL]
    assert len(broken) == 1
    assert "S rake edge" in broken[0].message
    assert len([f for f in house if f.result is Result.PASS]) == 3


@pytest.mark.catlin
def test_a_short_flange_fails_on_geometry_not_presence(ctx, monkeypatch) -> None:
    """A catalog eave whose resolved bearing is under 2 in is not §4.5's drip edge.

    The bearing is read off the placed eave, so the test shortens that answer.
    """
    from typehaus.checks.structural import fortified_roof

    monkeypatch.setattr(fortified_roof, "eave_bearing_m", lambda *_: inch(1).meters)
    house = _with_house_drip(ctx, lambda m: m)
    broken = [f for f in house if f.result is Result.FAIL]
    assert len(broken) == 2
    assert all('1.00" on the deck' in f.message for f in broken)
    assert {"E eave edge", "W eave edge"} == {f.message.split("'s ")[1].split(" edge")[0] + " edge"
                                               for f in broken}


