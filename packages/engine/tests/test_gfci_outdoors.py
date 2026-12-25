"""210.8(A)(4): a receptacle on an exterior wall's outer face is outdoors.

Regression: a 0.5 m room tolerance put 13" exterior walls' outer-face devices indoors, so none
of them was graded for outdoor GFCI.
"""

from __future__ import annotations

from _box_plan import box_library, box_plan, resolved
from _nec_box import dtype, room, wall_device

from typehaus.checks import run_from_model
from typehaus.model import Assembly, DeviceKind, FramingSpec, Layer, LayerFunction, inch

_THICK = Assembly(tag="EXT", layers=(
    Layer(name="stud", material_ref="wood", thickness=inch(13),
          function=LayerFunction.STRUCTURE, framing=FramingSpec(member="2x6")),
))


def test_exterior_face_receptacles_grade_as_outdoors():
    receptacle = wall_device("RC-OUT", "W-1", 5, face="right", type_ref="T-RC",
                             kind=DeviceKind.RECEPTACLE_GFCI)
    model = resolved(box_plan(room("RM-1", 10, 7), receptacle, library=box_library(
        assemblies=(_THICK,), electrical_device_types=(dtype("T-RC"),))))
    findings = run_from_model(model, [], only="code.E3902_gfci_locations").findings
    hits = [f for f in findings if f.message.startswith("RC-OUT ")]
    assert hits and all("(outdoors)" in f.message and f.result.value == "pass"
                        for f in hits), [f.message for f in findings]
