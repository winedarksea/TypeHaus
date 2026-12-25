"""Stair undersides: derived gypsum boards, drawn, exported, billed and overhead
(``_stair_house``)."""

import math

import pytest
from _stair_house import stair_house, stair_of
from shapely.geometry import Polygon

from typehaus.emit.ifc.emitter import emit_ifc
from typehaus.quantities import inch
from typehaus.resolve.framing.footprint import member_footprint
from typehaus.resolve.geometry_build import build_geometry
from typehaus.resolve.overhead import OverheadIndex
from typehaus.resolve.stair_underside_boards import flights

_T = inch(5 / 8).meters


def _boards(stair):
    return {m.child_key: m for m in stair.members if m.category == "stair_soffit"}


def test_boards_sit_on_the_stringers_landings_and_steps():
    level = stair_of(stair_house(), "ST-LEVEL")
    boards = _boards(level)
    assert {"soffit-lower", "soffit-upper", "soffit-landing-lower+upper"} <= set(boards)
    # The flight board hangs under the stringers' rake, from the ledger at their foot to a
    # level scribe under the LVL at their head.
    flight = next(f for f in flights(level.members) if f.name == "lower")
    (s0, z0), (s1, z1) = flight.rake
    slope = (z1 - z0) / (s1 - s0)
    assert boards["soffit-lower"].z0_m == pytest.approx(
        z0 - _T * math.hypot(1.0, slope))
    assert boards["soffit-lower"].z1_m == pytest.approx(flight.rim[2])
    landing_z = min(m.z0_m for m in level.members if m.child_key.startswith("landing-joist-")
                    and m.connection is None)
    assert boards["soffit-landing-lower+upper"].z1_m == pytest.approx(landing_z)

    split = stair_of(stair_house(), "ST-SPLIT")
    steps = _boards(split)
    lower, upper = steps["soffit-landing-lower"], steps["soffit-landing-upper"]
    assert upper.z1_m - lower.z1_m == pytest.approx(split.riser_height_m,
                                                    abs=inch(0.25).meters)
    step = steps["soffit-step-lower-upper"]
    assert (step.z0_m, step.z1_m) == pytest.approx((lower.z0_m, upper.z1_m))
    # They stop at the posts and studs on the partition line.
    for stair in (split, level):
        frame = [(Polygon(member_footprint(m)[0]), m) for m in stair.members
                 if m.category == "landing_framing" or m.p0 == m.p1]
        for key, board in _boards(stair).items():
            if not key.startswith(("soffit-landing", "soffit-step")):
                continue
            plan = Polygon(member_footprint(board)[0])
            for footprint, m in frame:
                if m.z0_m < board.z1_m - 1e-6 and m.z1_m > board.z0_m + 1e-6:
                    assert plan.intersection(footprint).area < 1e-6, (key, m.child_key)


def test_finish_per_stair():
    house = stair_house()
    split = stair_of(house, "ST-SPLIT").undersides
    assert split and all(u.material_ref == "gwb-x" and u.coating is None for u in split)
    level = stair_of(house, "ST-LEVEL").undersides
    coat = next(c for c in house.ceilings if c.room_ref == "RM-LIVING").layers[0]
    assert level and all(u.material_ref == "gwb" and u.coating == coat.material_ref
                         for u in level)
    assert all(u.thickness_m == pytest.approx(_T) for u in (*split, *level))


def test_boards_reach_geometry_and_ifc_ceiling_covering(tmp_path):
    import ifcopenshell

    house = stair_house()
    stair = stair_of(house, "ST-SPLIT")
    [element] = [e for e in build_geometry(house).elements
                 if e.uid == f"{stair.uid}::framing"]
    drawn = [p for p in element.parts if p.catalog.role == "stair_soffit"]
    assert len(drawn) == len(_boards(stair)) == len(stair.undersides)
    assert all(p.catalog.material_ref == "gwb-x" for p in drawn)

    emit_ifc(house, tmp_path / "stairs.ifc")
    model = ifcopenshell.open(str(tmp_path / "stairs.ifc"))
    [ifc_stair] = [item for item in model.by_type("IfcStair") if item.Name == "ST-SPLIT"]
    children = [item for rel in ifc_stair.IsDecomposedBy for item in rel.RelatedObjects]
    ceilings = [item for item in children
                if item.is_a("IfcCovering") and item.PredefinedType == "CEILING"]
    assert len(ceilings) == len(stair.undersides)
    assert all(item.Representation is not None for item in ceilings)


def test_the_upper_stair_underside_is_overhead_of_the_lower_stair():
    house = stair_house()
    split = stair_of(house, "ST-SPLIT")
    treads = [m for m in split.members if m.category == "tread"
              and m.child_key.startswith("tread-lower-")]
    tread = max(treads, key=lambda m: m.z1_m)  # the lower lane's top tread
    x, y = ((a + b) / 2.0 for a, b in zip(tread.p0, tread.p1, strict=True))
    over = OverheadIndex(house).lowest_above(x, y, tread.z1_m)
    assert over is not None and over.tag == "ST-LEVEL"


@pytest.mark.catlin
def test_catlins_landing_boards_stop_at_the_well_wall(catlin_model_ro):
    """An authored well wall on the partition line, which the fixture does not have."""
    from typehaus.resolve.soffits import wall_footprint

    well = wall_footprint(catlin_model_ro.wall("W-B-WELL"))
    boards = [(k, m) for k, m in _boards(stair_of(catlin_model_ro, "ST-B2M")).items()
              if k.startswith(("soffit-landing", "soffit-step"))]
    assert boards
    for key, board in boards:
        assert Polygon(member_footprint(board)[0]).intersection(well).area < 1e-6, key
