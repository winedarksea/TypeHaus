"""A box whose walls carry one block-standoff girt tier and the crossing screw's authored read.

4" of foam and a 1/2" gap make the block, 24" courses on 16" studs make a 32" x 24" crossing.
``girt_house(stud=, **framing)`` edits the girt band's ``FramingSpec``.
"""

from __future__ import annotations

from _box_plan import STUD_WALL, box_library, box_plan, box_project, box_roof, resolved

from typehaus.library.materials import framing, insulation, membranes, sheathing
from typehaus.model import Assembly, FramingSpec, Layer, LayerFunction, Material, inch

_TAGS = ("spf", "lsl", "kdat", "cdx-plywood", "closed-cell-spray-foam", "air-barrier")
MATERIALS = tuple(
    m for module in (framing, sheathing, insulation, membranes) for m in module.MATERIALS
    if m.tag in _TAGS) + (Material(tag="wood", name="Wood", r_per_inch=1.25),)

SCREW = {
    "standoff_fastener": "TimberLOK",
    "standoff_fastener_part": "TLOK08",
    "standoff_fastener_diameter_in": 0.189,
    "standoff_fastener_thread_diameter_in": 0.260,
    "standoff_fastener_length_in": 8.0,
    "standoff_fastener_thread_in": 2.0,
    "standoff_fastener_withdrawal_lb_per_in": 170.0,
    "standoff_fastener_pull_through_lb": 200.0,
    "standoff_fastener_source": "ICC-ES ESR-1078",
}


def girt_assembly(stud: str = "spf", girt: str = "kdat", **fields) -> Assembly:
    spec = FramingSpec(**{"member": "2x4", "direction": "horizontal", "laid": "flat",
                          "standoff": "block", "spacing": inch(24), "layout_origin": "line",
                          **SCREW, **fields})
    return Assembly(tag="GIRT", layers=(
        Layer(name="stud", material_ref=stud, thickness=inch(5.5),
              function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
        Layer(name="sheathing", material_ref="cdx-plywood", thickness=inch(0.5),
              function=LayerFunction.SHEATHING),
        Layer(name="foam", material_ref="closed-cell-spray-foam", thickness=inch(4),
              function=LayerFunction.INSULATION),
        Layer(name="vent", material_ref="air-barrier", thickness=inch(0.5),
              function=LayerFunction.AIRGAP),
        Layer(name="girt", material_ref=girt, thickness=inch(1.5),
              function=LayerFunction.FURRING, framing=spec),
        Layer(name="panel", material_ref="wood", thickness=inch(1.25),
              function=LayerFunction.CLADDING),
    ))


def girt_house(stud: str = "spf", girt: str = "kdat", **fields):
    """``(plan, model)``: the box, walled in :func:`girt_assembly`, under a gable."""
    library = box_library(materials=MATERIALS,
                          assemblies=(STUD_WALL, girt_assembly(stud, girt, **fields)))
    plan = box_plan(box_roof(), library=library,
                    project=box_project(design_wind_speed_mph=115, wind_exposure="B",
                                        risk_category="II"),
                    assembly="GIRT")
    return plan, resolved(plan)
