"""Winding is per structure, not per storey (→ resolve/orientation).

A storey key names a floor level, not a building. Catlin's ``basement`` carries the house
basement, the garage foundation, the retaining garden and the sunken garden — four
independent wall loops, each free to be authored with its own winding. Deriving one scalar
from the largest loop forced the other three to inherit its answer, which built them
inside-out; ``advisory.cladding_side_mismatch`` could only detect that after the fact.
"""

from __future__ import annotations

import pytest

from typehaus.model import (
    Building,
    FoundationWall,
    Library,
    Node,
    PlanModel,
    Project,
    Site,
    Storey,
    Wall,
    m,
    pt,
)
from typehaus.resolve.orientation import (UNRECOVERABLE_WINDING_OUTWARD_SIGN,
                                          resolve_storey_windings, storey_outward_sign)

_ASSEMBLY_REF = "A-WALL"


def _square_loop(prefix: str, x0: float, y0: float, side: float, *, counter_clockwise: bool):
    """Four nodes and four walls closing a square, authored in the requested direction."""
    corners = [(x0, y0), (x0 + side, y0), (x0 + side, y0 + side), (x0, y0 + side)]
    if not counter_clockwise:
        corners.reverse()
    nodes = tuple(
        Node(uid=f"{prefix}-node-{index}", tag=f"{prefix}-N{index}", position=pt(m(x), m(y)))
        for index, (x, y) in enumerate(corners)
    )
    walls = tuple(
        Wall(uid=f"{prefix}-wall-{index}", tag=f"{prefix}-W{index}",
             start_node=nodes[index].tag, end_node=nodes[(index + 1) % len(nodes)].tag,
             assembly=_ASSEMBLY_REF)
        for index in range(len(nodes))
    )
    return nodes + walls


def _plan(*elements) -> PlanModel:
    return PlanModel(
        project=Project(name="test", project_uuid="00000000-0000-0000-0000-000000000099",
                        building=Building(name="test"),
                        site=Site(lat=0, lon=0, elevation=m(0))),
        storeys=(Storey(tag="ground", elevation=m(0), default_ceiling_height=m(3)),),
        library=Library(),
        elements={"ground": elements},
    )


def test_two_disjoint_loops_on_one_storey_resolve_opposite_windings() -> None:
    """The bug class: a smaller structure used to inherit the largest loop's sign."""
    plan = _plan(
        # The larger structure, authored counter-clockwise.
        *_square_loop("BIG", 0.0, 0.0, 10.0, counter_clockwise=True),
        # A separate structure well clear of it, authored the other way round.
        *_square_loop("SMALL", 40.0, 40.0, 4.0, counter_clockwise=False),
    )

    windings = resolve_storey_windings(plan, "ground")
    assert len(windings.sign_by_component_key) == 2
    big_sign = windings.sign_for_wall(next(e for e in plan.storey_elements("ground")
                                           if e.tag == "BIG-W0"))
    small_sign = windings.sign_for_wall(next(e for e in plan.storey_elements("ground")
                                             if e.tag == "SMALL-W0"))
    assert big_sign == -1.0
    assert small_sign == 1.0
    # The legacy whole-storey answer is the largest structure's, which is exactly what the
    # smaller one must no longer inherit.
    assert storey_outward_sign(plan, "ground") == big_sign


def test_both_loops_agree_when_both_are_authored_the_same_way() -> None:
    plan = _plan(
        *_square_loop("BIG", 0.0, 0.0, 10.0, counter_clockwise=True),
        *_square_loop("SMALL", 40.0, 40.0, 4.0, counter_clockwise=True),
    )

    windings = resolve_storey_windings(plan, "ground")
    assert set(windings.sign_by_component_key.values()) == {-1.0}


def test_a_component_with_no_closed_loop_keeps_its_authored_geometry() -> None:
    """A freestanding run has no inside to point away from, so nothing may flip it."""
    plan = _plan(
        *_square_loop("BIG", 0.0, 0.0, 10.0, counter_clockwise=True),
        Node(uid="free-a", tag="FREE-NA", position=pt(m(40), m(40))),
        Node(uid="free-b", tag="FREE-NB", position=pt(m(46), m(40))),
        Wall(uid="free-w", tag="FREE-W", start_node="FREE-NA", end_node="FREE-NB",
             assembly=_ASSEMBLY_REF),
    )

    windings = resolve_storey_windings(plan, "ground")
    free_wall = next(e for e in plan.storey_elements("ground") if e.tag == "FREE-W")
    assert windings.sign_for_wall(free_wall) == UNRECOVERABLE_WINDING_OUTWARD_SIGN
    assert windings.sign_for_wall(next(e for e in plan.storey_elements("ground")
                                       if e.tag == "BIG-W0")) == -1.0


@pytest.mark.parametrize("shift", [0.0, 1e-10, 0.3048, 7.3152, -11.1])
@pytest.mark.parametrize(("kind", "reverse", "sign"), [
    ("FoundationWall", False, -1.0), ("FoundationWall", True, 1.0),  # outside the U either way
    ("Wall", False, 1.0), ("Wall", True, 1.0),                       # the authored left
])
def test_an_open_chain_takes_its_side_from_a_rule_not_from_round_off(
        shift: float, kind: str, reverse: bool, sign: float) -> None:
    """Walking an open U out and back encloses about 1e-15 m2, of either sign."""
    corners = [(0.0, 0.0), (7.3152, 0.0), (7.3152, 6.096), (0.0, 6.096)]
    nodes = [Node(uid=f"u-n{i}", tag=f"U-N{i}", position=pt(m(x + shift), m(y + shift)))
             for i, (x, y) in enumerate(corners)]
    pairs = [(1, 0), (2, 1), (3, 2)] if reverse else [(0, 1), (1, 2), (2, 3)]
    wall_type = FoundationWall if kind == "FoundationWall" else Wall
    walls = [wall_type(uid=f"u-w{i}", tag=f"U-W{i}", start_node=f"U-N{a}", end_node=f"U-N{b}",
                       assembly=_ASSEMBLY_REF) for i, (a, b) in enumerate(pairs)]

    windings = resolve_storey_windings(_plan(*nodes, *walls), "ground")

    assert windings.sign_for_wall(walls[0]) == sign
    # Still not a closed loop: the retaining calculations refuse a heel side on 0 area.
    assert set(windings.outer_loop_area_by_component_key.values()) == {0.0}


@pytest.mark.parametrize("last_x", [9.9, 10.1])
@pytest.mark.parametrize("reverse", [False, True])
def test_a_foundation_run_bending_both_ways_keeps_its_authored_side(
        last_x: float, reverse: bool) -> None:
    """Joining a Z's ends crosses it: the net area flips sign with the longer leg."""
    corners = [(0.0, 0.0), (5.0, 0.0), (5.0, 1.0), (last_x, 1.0)]
    nodes = [Node(uid=f"z-n{i}", tag=f"Z-N{i}", position=pt(m(x), m(y)))
             for i, (x, y) in enumerate(corners)]
    pairs = [(1, 0), (2, 1), (3, 2)] if reverse else [(0, 1), (1, 2), (2, 3)]
    walls = [FoundationWall(uid=f"z-w{i}", tag=f"Z-W{i}", start_node=f"Z-N{a}",
                            end_node=f"Z-N{b}", assembly=_ASSEMBLY_REF)
             for i, (a, b) in enumerate(pairs)]

    windings = resolve_storey_windings(_plan(*nodes, *walls), "ground")

    assert windings.sign_for_wall(walls[0]) == UNRECOVERABLE_WINDING_OUTWARD_SIGN


def test_catlin_basement_structures_resolve_independently(catlin_model) -> None:
    """Several structures share the ``basement`` key; each must answer for itself."""
    windings = resolve_storey_windings(catlin_model.plan, "basement")

    # Seven components: the house basement, garage foundation, retaining garden, sunken
    # garden, the brick veneer over the exposed south wall (a two-node open run standing off
    # the house, its own component), W-SG-BRKBM (the veneer's grade beam, added 2026-09-05 —
    # it dies INTO W-SG-W1/E1 six inches past their inside faces rather than meeting them at
    # a shared node, so both its ends are `open_end` and it traces as its own component on
    # N-SG-BME), and the sunken garden's framed walkout
    # (W-B-S2-FR/W-B-S3-FR). The walkout stands ON the south wall's two curbs, and two wall
    # edges between one pair of nodes is a junction with no answer, so it has its own nodes
    # at the same three x stations with `open_end` at each end (the same device W-B-BRICK
    # uses) and traces as its own component keyed on N-B-S1F. Like the veneer it winds at
    # +1 rather than the perimeter's -1, which is why both framed walls author
    # `interior_room` explicitly.
    # ** AND ON 2026-09-13 THEY STOPPED SHARING THE KEY. ** Those seven were four structures
    # crowded onto one storey tag, and the building axis gave each its own: the seven
    # components are now 3 + 2 + 1 + 1 across four storeys at the same datum. Nothing about
    # the tracing changed — the same components, keyed on the same nodes — but "each must
    # answer for itself" is now structural rather than something the tracer has to recover
    # from a graph that mixes four buildings.
    # ** FIVE SINCE 2026-11-24 **: the LP court face drops W-B-BRICK (N-B-BRICK-E, basement)
    # and W-SG-BRKBM (N-SG-BME, court-low); court-face-brick still traces all seven.
    assert len(windings.sign_by_component_key) == 2
    per_storey = {tag: len(resolve_storey_windings(catlin_model.plan,
                                                  tag).sign_by_component_key)
                  for tag in ("basement", "g-foundation", "court-low", "yard-low")}
    assert per_storey == {"basement": 2, "g-foundation": 1, "court-low": 1, "yard-low": 1}
    assert sum(per_storey.values()) == 5

    basement_walls = [e for e in catlin_model.plan.storey_elements("basement")
                      if e.element_kind in ("Wall", "FoundationWall")]
    court = resolve_storey_windings(catlin_model.plan, "court-low")
    court_walls = [e for e in catlin_model.plan.storey_elements("court-low")
                   if e.element_kind in ("Wall", "FoundationWall")]
    sunken_garden = next(w for w in court_walls if w.start_node.startswith("N-SG-"))
    house = next(w for w in basement_walls if w.start_node.startswith("N-B-"))
    # Different storeys now, so the components cannot collide even by accident; the house's
    # own tracing must still not reach into the court's.
    assert (court.component_key_for_wall(sunken_garden)
            != windings.component_key_for_wall(house))
    # The house is a closed loop, authored clockwise-in-plan, and traces to -1 on its own
    # outer ring rather than borrowing anyone's scalar.
    assert windings.sign_for_wall(house) == -1.0
    # The sunken garden traces a real winding, and it is -1: ``W-SG-ARCH`` closes
    # MW→SW→SE→ME→MW, giving an outer ring that traces to -1, the same sense as the house.
    # Without a closing wall the five walls form one open chain (NW→MW→SW→SE→ME→NE) whose
    # signed area is zero, so ``sign_for_component`` falls back to
    # ``UNRECOVERABLE_WINDING_OUTWARD_SIGN`` (+1) — latent, since every SUNKEN_GARDEN_WALL is
    # one centred concrete layer, so the sign only reverses two layer polygons' vertex order
    # and moves no face; it would stop being latent the moment one of these walls took a
    # second layer.
    #
    # It matters beyond tidiness: ``engineering/retaining_basis._heelward_offset`` reads
    # this sign to decide which side of an off-centre footing is the HEEL, and refuses
    # (INCOMPLETE) rather than guess when the winding is unrecoverable — so the three
    # retaining walls' eccentricity depends on this assertion holding.
    assert court.sign_for_wall(sunken_garden) == -1.0
    assert UNRECOVERABLE_WINDING_OUTWARD_SIGN == 1.0  # the fallback taken when unrecoverable
