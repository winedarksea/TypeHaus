"""One 20' cast yard wall running east beside the box house, for the retaining calculations."""

from __future__ import annotations

from _box_plan import box_library, box_plan, box_project, resolved

from typehaus.engineering import EngineeringContext
from typehaus.model import (
    Assembly,
    Footing,
    FoundationWall,
    Layer,
    LayerFunction,
    Material,
    Node,
    ft,
    inch,
    pt,
)


def yard_context(*extra, soil_class="GM", width=None, offset=None, footing=None, site=None,
                 **fields):
    """``(ctx, wall)``: an 8" x 6' wall holding 5' on a 4' x 1' footing, centred unless
    ``offset``. ``**fields`` edit the wall, ``footing`` / ``site`` theirs, ``extra`` elements."""
    pour = Assembly(tag="RW", layers=(Layer(name="wall", material_ref="concrete",
                                            thickness=inch(8), function=LayerFunction.STRUCTURE),))
    base = box_library()
    library = base.model_copy(update={
        "materials": (*base.materials, Material(tag="concrete", name="Concrete", r_per_inch=0.1)),
        "assemblies": (*base.assemblies, pour)})
    wall = FoundationWall(**{
        "uid": "WRW0000001", "tag": "W-RW", "start_node": "N-RW1", "end_node": "N-RW2",
        "assembly": "RW", "top": ft(0), "top_elevation": ft(0), "bottom_elevation": ft(-6),
        "unbalanced_fill": ft(5), "lateral_support": "unsupported", **fields})
    plan = box_plan(
        Node(uid="NRW0000001", tag="N-RW1", position=pt(ft(30), ft(0)), open_end=True),
        Node(uid="NRW0000002", tag="N-RW2", position=pt(ft(50), ft(0)), open_end=True),
        wall, Footing(uid="FRW0000001", tag="FT-RW", under="W-RW", width=width or ft(4),
                      depth=ft(1), offset=offset, **(footing or {})),
        *extra, library=library, project=box_project(**(site or {})))
    return EngineeringContext(plan=plan, model=resolved(plan), soil_class=soil_class), wall
