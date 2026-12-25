"""The linings rooms and walls take by name (`Room.ceiling_lining_ref`, `Room.wall_lining_ref`,
`WallLiningException.lining_ref`), room side first. A lining one room alone takes stays there."""

from library import PAINT_FINISH
from typehaus import Layer, LayerFunction, NamedLining, inch

from plan.assemblies.interior import ACCENT_GWB_LINING
from plan.assemblies.interior_wet import _HUMID_LINER


def _painted(board):
    return (PAINT_FINISH, Layer(name="gwb-int", material_ref=board, thickness=inch(0.5),
                                function=LayerFunction.FINISH))


LININGS = (
    NamedLining(tag="LIN-HUMID", layers=_HUMID_LINER),
    NamedLining(tag="LIN-GWB-ACCENT", layers=ACCENT_GWB_LINING),
    # The Wall board policy's mold-resistant and abuse-resistant boards.
    NamedLining(tag="LIN-GWB-MR", layers=_painted("gwb-mr")),
    NamedLining(tag="LIN-GWB-AR", layers=_painted("gwb-ar")),
    NamedLining(tag="LIN-CEIL-MR", layers=(
        Layer(name="gwb-ceil", material_ref="gwb-mr", thickness=inch(0.625),
              function=LayerFunction.FINISH),)),
)
