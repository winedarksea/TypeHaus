"""Designs Catlin has retired that are still the only oracle of an engine feature (→ conftest).

Each is authored here, so deleting the retired item from the house breaks no test: the two
bell footings (``spread_footing``'s only bell derivation, ``notes/sunken_garden_piers.md``)
and the Swinburne truss wall (the vertical outrigger frame).
"""

from __future__ import annotations

import pytest
from _box_plan import box_library, box_project, box_storey, resolved

from typehaus import Footing, ft, inch
from typehaus.library import GWB_LINING_HALF, STUD_BEARING
from typehaus.library.materials import ALL_MATERIALS
from typehaus.model import (
    Assembly,
    CavityFill,
    ConcreteSpec,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    Node,
    PlanModel,
    Wall,
    Window,
    WindowType,
    pt,
)
from typehaus.model.refs import centered

# The 12" plain base the bells were poured in; only f'c and cover are read off the mix.
_PIER_BASE_12 = Assembly(tag="PIER_BASE_12", layers=(
    Layer(name="concrete", material_ref="concrete", thickness=inch(12.0),
          function=LayerFunction.STRUCTURE,
          concrete=ConcreteSpec(fc_psi=5000.0, cover=inch(3.0))),
))

_FOAM = {ControlLayer.AIR, ControlLayer.WATER, ControlLayer.VAPOR, ControlLayer.THERMAL}

#: The 2026-08-23 Swinburne outrigger stack (``notes/outie_window_truss_detail.md``).
_SWINBURNE = Assembly(tag="EXT_2X6_SWINBURNE", layers=(
    Layer(name="stud", material_ref="spf", thickness=inch(5.5),
          function=LayerFunction.STRUCTURE,
          framing=FramingSpec(member="2x6", sill_gasket=inch(0.0625), layout_origin="line",
                              corner_style="4-stud"),
          cavity=CavityFill(material_ref="fiberglass")),
    Layer(name="sheathing", material_ref="cdx-plywood", thickness=inch(0.5),
          function=LayerFunction.SHEATHING),
    Layer(name="spray-foam", material_ref="closed-cell-spray-foam", thickness=inch(1.5),
          function=LayerFunction.INSULATION, control=_FOAM),
    # 2x4 on edge: the inner 2.5" is foam, the outer 1" the drained gap.
    Layer(name="outrigger", material_ref="kdat", thickness=inch(3.5),
          function=LayerFunction.FURRING,
          framing=FramingSpec(member="2x4", direction="vertical", laid="edge",
                              layout_origin="line", corner_cap="plywood-box"),
          cavity=CavityFill(material_ref="closed-cell-spray-foam", thickness=inch(2.5),
                            framing_factor=0.094, control=_FOAM)),
    Layer(name="cladding", material_ref="standing-seam-snaplock", thickness=inch(0.5),
          function=LayerFunction.CLADDING),
), interfaces=(STUD_BEARING,), default_lining=GWB_LINING_HALF)


def _retired_centre_column(tag: str, carried_dead_lb: float):
    """One of ``PT-SG-COL`` / ``PT-SG-FCOL`` as a ``_Pier``, from the note's own inputs.

    ** RETIRED FROM CATLIN 2026-09-22 ** (17'-0" court; both decks span wall to wall). The
    columns are rebuilt from ``notes/sunken_garden_piers.md`` §1-§2 so ``deck_post`` and
    ``spread_footing`` keep an oracle: 12" round, 128.1875" shaft, 119.17 ft² tributary
    (70.84 porch + 48.33 handed down by a centre pillar), the pillar's own 6x6 carried as
    dead load, (4) #5 + #3 @ 10" at 2" cover, 5,000 psi, on a 12" ``PIER_BASE_12`` pad.
    """
    from typehaus import inch
    from typehaus.engineering.pier_basis import _Pier
    from typehaus.model.rebar import BarSpec, ReinforcementSpec

    cage = ReinforcementSpec(
        bars=(BarSpec(role="vertical", bar=5, count=4),
              BarSpec(role="ties", bar=3, spacing=inch(10.0))),
        cover=inch(2.0), lap_class="B")
    return _Pier(
        head_held_by="the braced bays of note §4e",
        tag=tag, diameter_in=12.0, round_section=True, height_in=128.1875,
        tributary_ft2=70.84 + 48.33, carried_dead_lb=carried_dead_lb,
        footing_tag=None, shared_wall_footing=False, lateral_system=False,
        wind_base_moment_lb_ft=0.0, guard_base_moment_lb_ft=0.0, moment_basis="",
        footing_width_in=0.0, footing_depth_in=0.0,
        base_thickness_in=12.0, base_kind="pad",
        vertical_reinforcement=('(4) #5 vertical, #3 ties @ 10" o.c., 2" cover, '
                                'galvanized (ASTM A767 after fabrication, or A1094)'),
        reinforcement=cage, specified_fc_psi=5000.0, specified_cover_in=2.0,
        base_fc_psi=5000.0, base_cover_in=3.0)


@pytest.fixture(scope="session")
def retired_columns():
    """The two retired centre columns on their pads, keyed by tag. §2: the rear pillar's
    6x6 is 79 lb, the front one's 78 (the rear row stands 1 27/32" proud)."""
    return {"PT-SG-COL": _retired_centre_column("PT-SG-COL", 78.71),
            "PT-SG-FCOL": _retired_centre_column("PT-SG-FCOL", 77.58)}


@pytest.fixture(scope="session")
def retired_bells(retired_columns):
    """The same two columns on the 36" x 12" bells they carried until 2026-09-14
    (``notes/sunken_garden_piers.md`` §§3, 5). The footings are not resolved: the columns
    under them are gone, and only the calculation reads their mix."""
    import dataclasses

    from typehaus.engineering.registry import EngineeringContext

    bare = PlanModel(project=box_project(), storeys=(box_storey(),),
                     library=box_library(materials=ALL_MATERIALS, assemblies=(_PIER_BASE_12,)))
    footings = [
        Footing(uid=f"ZZZF19{i}AAA", tag=f"FT-{tag[3:]}", under=tag, width=inch(36.0),
                depth=inch(12.0), plan_shape="round", assembly="PIER_BASE_12",
                bottom_elevation=ft(-12.0))
        for i, tag in enumerate(sorted(retired_columns))]
    ctx = EngineeringContext(plan=bare.with_elements("main", footings), model=resolved(bare),
                             soil_class="GM")
    piers = {tag: dataclasses.replace(pier, footing_tag=f"FT-{tag[3:]}",
                                      footing_width_in=36.0, footing_depth_in=12.0,
                                      footing_round=True,
                                      base_kind="footing", base_fc_psi=None,
                                      base_cover_in=None)
             for tag, pier in retired_columns.items()}
    return ctx, piers


@pytest.fixture(scope="module")
def swinburne_model():
    """A two-wall L of ``EXT_2X6_SWINBURNE`` walls with one window: the smallest plan with every
    piece of the pack (field and jamb outriggers, head and sill blocking, bucks, an L corner).
    Two walls, not a loop, so ``outward_sign`` is +1 (hence ``open_end``)."""
    library = box_library(
        materials=ALL_MATERIALS, assemblies=(_SWINBURNE,),
        window_types=(WindowType(tag="WT-SW", width=ft(3), height=ft(4), u_factor=None,
                                 shgc=0.4),))
    nodes = (
        Node(uid="N00000005b1", tag="N-SW", position=pt(ft(0), ft(0)), open_end=True),
        Node(uid="N00000005b2", tag="N-SE", position=pt(ft(24), ft(0))),
        Node(uid="N00000005b3", tag="N-NE", position=pt(ft(24), ft(24)), open_end=True),
    )
    walls = tuple(
        Wall(uid=uid, tag=tag, start_node=a, end_node=b, assembly=_SWINBURNE.tag, top=ft(9))
        for uid, tag, a, b in (("W00000005b1", "W-S", "N-SW", "N-SE"),
                               ("W00000005b2", "W-E", "N-SE", "N-NE")))
    window = Window(uid="WN0000005b1", tag="WIN-SW", host="W-S", type_ref="WT-SW",
                    position=centered(), sill_height=ft(3))
    plan = PlanModel(project=box_project(), library=library, storeys=(box_storey(),))
    return resolved(plan.with_elements("main", (*nodes, *walls, window)))
