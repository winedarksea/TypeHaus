"""A house on a slab with frost walls: where the walls are filed must not change a verdict."""

from __future__ import annotations

import pytest
from _box_plan import WOOD, box_floor, box_library, box_project, box_shell, box_storey
from _helpers import check_context

from typehaus.checks.building_science.energy_load import estimate_block_load
from typehaus.checks.code.mn_residential.alarms import alarm_on_every_storey
from typehaus.checks.code.mn_residential.radon import radon_control_system
from typehaus.checks.structural.footing_size import footing_size
from typehaus.checks.structural.uplift_path import _stack_and_sill_links
from typehaus.findings import Result
from typehaus.library.assemblies import FOOTING_STRIP, SLAB_4_XPS2_POLY10_STONE4
from typehaus.library.assemblies.garage import GARAGE_FROST_WALL_8
from typehaus.library.materials import ALL_MATERIALS
from typehaus.model import (
    FloorHeat,
    Footing,
    FoundationWall,
    JoistSpec,
    Occupancy,
    PlanModel,
    Room,
    Slab,
    VentRun,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import PipeSystem
from typehaus.preferences import Preferences
from typehaus.resolve.envelope_geometry import envelope_geometry
from typehaus.resolve.foundation_storeys import foundation_only_storeys

_SITE = {"grade": inch(-8), "ground_snow_load_psf": 50.0, "soil_class": "ML"}


def slab_house(*extra, own_storey: bool = True, floors: int = 1, wall_ft: float = 4.0,
               slab: dict | None = None, site: dict | None = None) -> PlanModel:
    """A 20' x 14' box on frost walls and strips, the strips' storey its own or ``main``."""
    library = box_library(
        materials=(WOOD, *ALL_MATERIALS), assemblies=(
            *box_library().assemblies, FOOTING_STRIP, GARAGE_FROST_WALL_8,
            SLAB_4_XPS2_POLY10_STONE4))
    storeys = [box_storey(elevation=ft(10) * i, tag=tag)
               for i, tag in enumerate(("main", "upper")[:floors])]
    low = "footing" if own_storey else "main"
    if own_storey:
        storeys.insert(0, box_storey("footing", elevation=-ft(wall_ft)))
    plan = PlanModel(project=box_project(**_SITE, **(site or {})), library=library,
                     storeys=tuple(storeys))
    nodes, walls = box_shell(key="F", prefix="F", wall_type=FoundationWall,
                             assembly="GARAGE_FROST_WALL_8", top_elevation=ft(0),
                             bottom_elevation=-ft(wall_ft), unbalanced_fill=inch(8))
    strips = [Footing(uid=f"FT0000000{i}", tag=f"FT-{i}", under=wall.tag, width=inch(16),
                      depth=inch(8), center_on="wall", assembly="FOOTING_STRIP")
              for i, wall in enumerate(walls, 1)]
    outline = (pt(ft(0), ft(0)), pt(ft(20), ft(0)), pt(ft(20), ft(14)), pt(ft(0), ft(14)))
    floor = Slab(**{"uid": "SL00000001", "tag": "SL-1", "kind": "pour", "outline": outline,
                    "thickness": inch(4), "top_elevation": ft(0),
                    "assembly": "SLAB_4_XPS2_POLY10_STONE4", **(slab or {})})
    on: dict[str, list] = {storey.tag: [] for storey in storeys}
    on["main"] += [floor, *extra]
    on[low] += [*nodes, *walls, *strips]
    for key, storey in enumerate(("main", "upper")[:floors]):
        shell_nodes, shell_walls = box_shell(key=str(key), prefix=f"{storey}-")
        on[storey] += [
            *shell_nodes, *shell_walls,
            Room(uid=f"RM0000000{key}", tag=f"RM-{storey}", name=storey, seed=pt(ft(5), ft(5)),
                 occupancy=Occupancy.LIVING)]
    for storey, elements in on.items():
        plan = plan.with_elements(storey, tuple(elements))
    return plan


@pytest.mark.parametrize("own_storey", [True, False])
def test_frost_walls_read_the_same_on_their_own_storey(own_storey):
    """One and two storeys over a slab read the slab rows, whichever storey holds the walls."""
    for floors, read in ((1, "1 story, slab"), (2, "2 story, slab")):
        ctx = check_context(slab_house(own_storey=own_storey, floors=floors))
        strips = footing_size(ctx)
        assert len(strips) == 4
        assert all(read in f.message for f in strips), strips[0].message
        bands = [link for link in _stack_and_sill_links(ctx) if "floor bands" in link.name]
        assert len(bands) == floors - 1  # the sill on the frost wall is not one
    if own_storey:
        assert foundation_only_storeys(ctx.model) == {"footing"}
        assert [f.result for f in alarm_on_every_storey(ctx)][0] is Result.PASS


def crawl_house(**fields) -> PlanModel:
    """The same box over a crawl space: joists on the south and north walls, and the pour an
    attached garage's against the east wall."""
    beside = tuple(pt(ft(x), ft(y)) for x, y in ((20, 0), (40, 0), (40, 14), (20, 14)))
    joists = JoistSpec(direction="y", bearing_refs=("W-F1", "W-F3"))
    return slab_house(box_floor(joists=joists), slab={"outline": beside}, **fields)


def test_a_floor_over_a_crawl_space_is_a_band_the_walls_must_be_strapped_across():
    (band,) = [link for link in _stack_and_sill_links(check_context(crawl_house()))
               if "floor bands" in link.name]
    assert band.name.startswith("the 4 ") and band.hardware is None  # a break: it FAILs


@pytest.mark.parametrize("own_storey", [True, False])
def test_a_garage_slab_against_a_crawl_space_wall_does_not_fill_the_crawl_space(own_storey):
    ctx = check_context(crawl_house(own_storey=own_storey))
    assert all("plus basement" in f.message for f in footing_size(ctx))
    if not own_storey:  # filed with the room over it, the wall is still envelope
        bounds = envelope_geometry(ctx.model).bounds_conditioned_space
        assert all(bounds(ctx.model.wall(f"W-F{i}")) for i in range(1, 5))


def test_a_wall_tall_enough_for_a_basement_is_read_as_one():
    """Nothing is drawn behind it, but an 8' wall may be a basement nobody finished drawing."""
    ctx = check_context(slab_house(wall_ft=8.0))
    assert not foundation_only_storeys(ctx.model)
    assert all("plus basement" in f.message for f in footing_size(ctx))


def test_the_slab_states_its_edge_insulation_and_gets_an_edge_loss():
    """90.1 Table A6.3's two rows: F-0.73 bare, F-0.54 at R-10, per foot of the 68' edge."""
    def report(*extra, **slab):
        return estimate_block_load(check_context(slab_house(*extra, slab=slab)).model,
                                   Preferences())

    bare, insulated, unstated = (report(edge_insulation_r=0.0), report(edge_insulation_r=10.0),
                                 report())
    assert bare.heating_load_btu_per_hour - insulated.heating_load_btu_per_hour == \
        pytest.approx(68 * (0.73 - 0.54) * (Preferences().interior_setpoint_f + 15))
    for told in (bare, insulated):
        assert "slab_on_grade_edge" in {c.kind for c in told.components}
        assert not any("SL-1" in gap for gap in told.unknown_inputs)
    assert any("Slab.edge_insulation_r" in gap for gap in unstated.unknown_inputs)
    # A heated slab loses more than either row, so it takes neither.
    heated = report(FloorHeat(uid="FH00000001", tag="FH-1", room_ref="RM-main"),
                    edge_insulation_r=10.0)
    assert "slab_on_grade_edge" not in {c.kind for c in heated.components}
    assert any("SL-1" in gap and "FH-1" in gap for gap in heated.unknown_inputs)


@pytest.mark.parametrize(("riser", "expected"), [
    ({}, Result.PASS),
    ({"tee_under_slab": None}, Result.UNKNOWN),            # no collection point is named
    ({"start_elevation": ft(1)}, Result.FAIL),             # starts over the floor
    ({"chase_position": pt(ft(30), ft(5))}, Result.FAIL),  # and beside the house
    ({"tee_under_slab": "FT-1"}, Result.FAIL),
])
def test_a_radon_riser_may_start_at_a_tee_under_the_slab(riser, expected):
    """MN 1303.2402 subp. 3: a house on a slab needs no sump."""
    vent = VentRun(**{"uid": "VR00000001", "tag": "VR-1", "systems": (PipeSystem.RADON,),
                      "diameter": inch(3), "chase_position": pt(ft(10), ft(7)),
                      "start_elevation": inch(-8), "exit_elevation": ft(20),
                      "exit_offset": pt(ft(0), ft(0)), "tee_under_slab": "SL-1", **riser})
    found = radon_control_system(check_context(slab_house(vent)))
    assert found[0].result is expected, found[0].message
    assert "slab" in found[0].message or "SL-1" in found[0].message
