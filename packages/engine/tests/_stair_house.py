"""A box round the two U turns and one short exterior flight, resolved once.

Storeys ``lower`` (0'), ``main`` (10') and ``upper`` (20') on one ring of walls. ``ST-SPLIT``
climbs ``lower`` to ``main`` with a split landing and carpet; ``ST-LEVEL`` climbs ``main`` to
``upper`` over it with a level landing and oak; ``ST-EXT`` is four 11" treads outside.
"""

from __future__ import annotations

from functools import cache

from _box_plan import box_library, box_project, box_shell, box_storey, resolved
from _winder_house import _in

import typehaus.library as catalog
from typehaus.model import (
    DeckLayer,
    FloorOpening,
    FloorOpeningPurpose,
    FloorSystem,
    JoistSpec,
    Layer,
    LayerFunction,
    Material,
    MillworkStandard,
    Occupancy,
    PlanModel,
    Room,
    Stair,
    StairLandingMillwork,
    ft,
    inch,
    pt,
)

#: The well's finish outline, inches: two 42" lanes and the 4.5" partition between them.
X0, X1, Y0, Y1 = 24.0, 113.625, 42.0, 155.0


def _materials() -> tuple:
    return (*catalog.ALL_MATERIALS,
            Material(tag="tread-oak", name="Oak tread", species="oak",
                     requires_custom_milling=True, nominal_quarters=5,
                     milling_profile="bullnose"),
            Material(tag="riser-oak", name="Oak riser", species="oak",
                     requires_custom_milling=True, nominal_quarters=4, milling_profile="S4S"),
            Material(tag="floor-oak", name="Oak strip floor", species="oak",
                     requires_custom_milling=True, nominal_quarters=4,
                     milling_profile="T&G", finish_thickness_in=0.75),
            Material(tag="carpet", name="Stair carpet"))


def _floor(uid: str, tag: str, opening: str, below: str) -> FloorSystem:
    return FloorSystem(
        uid=uid, tag=tag, openings=(opening,),
        subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=inch(0.75)),
        ceiling_below=(Layer(name="ceil", material_ref="gwb", thickness=inch(0.625),
                             function=LayerFunction.FINISH),),
        joists=JoistSpec(member="11.875 I-joist", spacing=inch(16), direction="x",
                         bearing_refs=(f"W-{below}W", f"W-{below}E")))


def _opening(uid: str, tag: str) -> FloorOpening:
    return FloorOpening(uid=uid, tag=tag, purpose=FloorOpeningPurpose.STAIR,
                        cuts_ceiling_below=True,
                        outline=_in((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)))


def _room(uid: str, tag: str) -> Room:
    return Room(uid=uid, tag=tag, seed=pt(ft(14), ft(3)), occupancy=Occupancy.OFFICE,
                floor_finish="oak")


def _u_stair(uid: str, tag: str, layout: str, opening: str, lower: str, upper: str,
             **fields) -> Stair:
    return Stair(uid=uid, tag=tag, floor_opening=opening, from_storey=lower, to_storey=upper,
                 width=ft(3, 6), layout=layout, run_direction="y", turn_direction="left",
                 start=pt(inch(X0), inch(Y0)), tread_thickness=inch(1),
                 stringer_spacing=inch(22), riser_thickness=inch(0.75), **fields)


SPLIT = _u_stair("STSPLIT001", "ST-SPLIT", "u_split_landing", "FO-MAIN", "lower", "main",
                 landing_depth=ft(3, 6), finish_material="carpet", head_nosing_material="carpet",
                 riser_material="plywood-subfloor", underside_material="gwb-x",
                 underside_unpainted=True)
LEVEL = _u_stair("STLEVEL001", "ST-LEVEL", "u_level_landing", "FO-UPPER", "main", "upper",
                 landing_depth=ft(3, 6), underside_material="gwb")
EXTERIOR = Stair(uid="STEXT00001", tag="ST-EXT", from_storey="main", to_storey="main",
                 base_elevation=inch(-32), top_elevation=inch(0), width=ft(3),
                 start=pt(ft(20), ft(2)), run_direction="y", tread_depth=inch(11),
                 nosing_depth=inch(0), tread_thickness=inch(1), riser_thickness=inch(0.75),
                 material="kdat")


def stair_plan(*extra) -> PlanModel:
    """The house plus ``extra`` elements on ``upper``."""
    storeys = tuple(box_storey(tag, elevation=ft(z))
                    for tag, z in (("lower", 0), ("main", 10), ("upper", 20)))
    library = box_library(materials=_materials(), assemblies=(catalog.INT_2X6_BRG_HALF,))
    plan = PlanModel(project=box_project(), library=library, storeys=storeys)
    for key, storey in (("L", "lower"), ("M", "main"), ("U", "upper")):
        nodes, walls = box_shell(key=key, prefix=key, compass=True, width=ft(16),
                                 depth=ft(14), assembly="INT_2X6_BRG_HALF")
        plan = plan.with_elements(storey, (*nodes, *walls))
    plan = plan.with_elements("main", (
        *plan.storey_elements("main"), _room("RMLIVING01", "RM-LIVING"),
        _opening("FOMAIN0001", "FO-MAIN"),
        _floor("FSMAIN0001", "FS-MAIN", "FO-MAIN", "L"), SPLIT, EXTERIOR))
    return plan.with_elements("upper", (
        *plan.storey_elements("upper"), _opening("FOUPPER001", "FO-UPPER"),
        _floor("FSUPPER001", "FS-UPPER", "FO-UPPER", "M"), LEVEL,
        _room("RMHALL0001", "RM-HALL"),
        MillworkStandard(uid="MWSTAIR001", tag="MW-1", stool_material_ref="riser-oak",
                         stool_thickness=inch(1), stool_overhang=inch(0.75),
                         stool_horn=inch(1), max_board_width=inch(18),
                         tread_material_ref="tread-oak", tread_stairs=("ST-LEVEL",),
                         riser_material_ref="riser-oak",
                         landing_deck=StairLandingMillwork(
                             stair_refs=("ST-LEVEL",), field_material_ref="floor-oak",
                             field_thickness=inch(0.75), subfloor_thickness=inch(0.75),
                             board_face_width=inch(2.25), board_coverage_width=inch(2.25),
                             nosing_material_ref="tread-oak", nosing_depth=inch(3.5))),
        *extra))


@cache
def stair_house():
    return resolved(stair_plan())


def stair_of(model, tag: str):
    return next(stair for stair in model.stairs if stair.tag == tag)
