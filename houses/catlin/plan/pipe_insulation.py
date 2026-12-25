# haus: editable
# Pipe-insulation specs, declared once (decision #154): each hot-water run's `insulation`
# string names a row here, and `mep.pipe_insulation` grades its R against R-3 (2012 IECC
# R403.4.2 as Minn. R. 1322.0010 adopts it). The R is the product's own figure for the wall,
# not thickness x R/in: Owens Corning 722579 fiberglass pipe insulation, k 0.16 by ASTM C547
# (the figures the runs' specs already state; the datasheet is not re-read here).

from typehaus import PipeInsulationStandard
from typehaus.library import PIPE_SLEEVE_FIBERGLASS_1IN, PIPE_SLEEVE_FIBERGLASS_HALF_IN

PIPE_INSULATION_STANDARD = [
    PipeInsulationStandard(
        uid="1S808ACS2G", tag="PIPE-INSULATION-STANDARD",
        insulations=(PIPE_SLEEVE_FIBERGLASS_1IN, PIPE_SLEEVE_FIBERGLASS_HALF_IN)),
]
