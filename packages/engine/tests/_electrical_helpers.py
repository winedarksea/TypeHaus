"""Small room fixture for electrical wall-spacing regressions."""

from _box_plan import box_shell, box_storey

from typehaus.model import Library, PlanModel, pt


def room_plan(project, devices=()):
    """A 20'x14' LIVING room with four walls — the receptacle-spacing fixture."""
    from typehaus.model import (
        Assembly,
        FramingSpec,
        Layer,
        LayerFunction,
        Material,
        Occupancy,
        Room,
        ft,
        inch,
    )

    lib = Library(
        materials=(Material(tag="spf", name="SPF", r_per_inch=1.25),
                   Material(tag="gwb", name="GWB", r_per_inch=0.9)),
        assemblies=(Assembly(tag="EXT", layers=(
            Layer(name="stud", material_ref="spf", thickness=inch(5.5),
                  function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),),
            default_lining=(Layer(name="gwb", material_ref="gwb", thickness=inch(0.625),
                                  function=LayerFunction.FINISH),)),),
    )
    nodes, walls = box_shell(depth=ft(14))
    room = Room(uid="RM00000001", tag="RM-1", seed=pt(ft(10), ft(7)),
                occupancy=Occupancy.LIVING)
    return (PlanModel(project=project, library=lib, storeys=(box_storey("s1"),))
            .with_elements("s1", [*nodes, *walls, room, *devices]))
