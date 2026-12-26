"""A made-up house for the router: one bath, two registers and a few crude hand-drawn runs."""

from __future__ import annotations

from _box_plan import STUD_WALL, WOOD, box_library, box_project, box_storey

from typehaus.library.hvac import ALL_DUCT_PRODUCT_TYPES, ALL_REGISTER_TYPES
from typehaus.library.placeables.fixtures import LAVATORY, SHOWER, TOILET
from typehaus.model import (
    DuctRun,
    DuctSystem,
    Fixture,
    Mount,
    MountKind,
    Node,
    PipeRun,
    PipeSystem,
    PlanModel,
    Register,
    Room,
    Service,
    ServicePort,
    VentRun,
    Wall,
    deg,
    ft,
    inch,
    pt,
)
from typehaus.model.enums import Occupancy
from typehaus.resolve import resolve

#: The one type here that states its water points.
LAV = LAVATORY.model_copy(update={"ports": (*LAVATORY.ports, *(
    ServicePort(tag=s.name, service=s, position=(inch(x), inch(10), inch(22)))
    for s, x in ((Service.WATER_COLD, 4), (Service.WATER_HOT, -4))))})


def _dry(kind):
    """The library type without its water stubs, so the refusal has something to refuse."""
    return kind.model_copy(update={"ports": tuple(
        p for p in kind.ports if p.service is Service.DRAIN)})


WC, SH = _dry(TOILET), _dry(SHOWER)


def crude(kind, tag, path, z, **more):
    """Inches, from the main floor's corner; heights over the basement 9 ft down."""
    return kind(uid=tag.replace("-", "").ljust(10, "0")[:10], tag=tag,
                path=tuple(pt(inch(x), inch(y)) for x, y in path),
                elevations=tuple(inch(v + 108) for v in z), **more)


def _pipe(tag, path, z, system, size=3.0, **more):
    material = "pvc" if system in (PipeSystem.DRAIN, PipeSystem.VENT) else "pex"
    return crude(PipeRun, tag, path, z, system=system, diameter=inch(size), material=material,
                **more)


#: What a person sketches: a drain out, a stack, a collector under the bath, two water
#: trunks and a supply duct. Two points each.
SKETCH = {
    "drain": (_pipe("PR-MAIN", [(120, 150), (120, 240)], (-96, -98), PipeSystem.DRAIN),
              _pipe("PR-STACK", [(120, 150), (120, 150)], (-14, -96), PipeSystem.DRAIN),
              _pipe("PR-COL", [(120, 20), (120, 150)], (-11, -14), PipeSystem.DRAIN,
                    serves=("FX-WC", "FX-LAV"))),
    "supply": (_pipe("PR-CW", [(200, 10), (200, 160)], (-20, -20), PipeSystem.WATER_COLD, 0.75),
               _pipe("PR-HW", [(206, 10), (206, 160)], (-20, -20), PipeSystem.WATER_HOT, 0.75)),
    "duct": (crude(DuctRun, "DU-SUP", [(20, 84), (220, 84)], (-30, -30),
                  system=DuctSystem.SUPPLY, diameter=inch(8), material="galvanized"),),
}


def _fixture(tag, kind, x, y):
    return Fixture(uid=f"{tag}000000000".replace("-", "")[:10], tag=tag, type_ref=kind.tag,
                   room="RM-1", position=pt(inch(x), inch(y)), rotation=deg(-90))


def sketched_house(*trades: str, extra=(), register_on="DU-SUP", without=()):
    """The house with the named trades of :data:`SKETCH` drawn in it, resolved."""
    main = box_storey()
    base = box_storey("basement", elevation=ft(-9))
    plan = PlanModel(project=box_project(), storeys=(base, main), library=box_library(
        materials=(WOOD,), assemblies=(STUD_WALL,), fixture_types=(LAV, SH, WC),
        register_types=ALL_REGISTER_TYPES, duct_product_types=ALL_DUCT_PRODUCT_TYPES))
    floor = Mount(kind=MountKind.FLOOR)
    house = [
        *(Node(uid=f"N00000000{n}", tag=f"N-{n}", position=pt(ft(x), ft(y)))
          for n, x, y in ((1, 0, 0), (2, 10, 0), (3, 20, 0), (4, 20, 14), (5, 10, 14), (6, 0, 14))),
        *(Wall(uid=f"W00000000{i}", tag=f"W-{i}", start_node=f"N-{a}", end_node=f"N-{b}",
               assembly="EXT", top=ft(9))
          for i, (a, b) in enumerate(((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1), (2, 5)))),
        Room(uid="RM00000001", tag="RM-1", name="Bath", seed=pt(ft(5), ft(5)),
             occupancy=Occupancy.BATHROOM),
        VentRun(uid="VR00000001", tag="VR-1", systems=(PipeSystem.VENT,), diameter=inch(3),
                chase_position=pt(inch(120), inch(162)), start_elevation=ft(0),
                exit_elevation=ft(12), exit_offset=pt(ft(0), ft(0)),
                roof_termination_elevation=ft(14)),
        _fixture("FX-LAV", LAV, 107.25, 40), _fixture("FX-WC", WC, 103.25, 84),
        _fixture("FX-SH", SH, 99.25, 125),
        *(Register(uid=f"REG000000{i}", tag=f"REG-{i}", kind=DuctSystem.SUPPLY, room="RM-1",
                   position=pt(inch(x), inch(20)), type_ref="REG-T-HP-SUP", mount=floor,
                   design_cfm=80.0, duct_ref=register_on) for i, x in ((1, 40), (2, 180))),
    ]
    plan = plan.with_elements("main", tuple(e for e in house if not isinstance(e, without)))
    plan = plan.with_elements("basement", (*(r for t in trades for r in SKETCH[t]), *extra))
    model, findings = resolve(plan)
    errors = [f.message for f in findings if f.severity.value == "error"]
    assert not errors, errors
    return model
