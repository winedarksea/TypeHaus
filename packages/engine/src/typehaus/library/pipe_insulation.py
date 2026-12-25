"""Opt-in pipe-insulation rows: a house's ``PipeInsulationStandard`` lists the ones it uses.

``PipeRun.insulation`` names a row by its ``spec`` string. R is the product's own figure.
"""

from __future__ import annotations

from typehaus.model import PipeInsulationRow
from typehaus.quantities import inch

_OC = ("Owens Corning 722579 fiberglass pipe insulation, ASJ jacket, k 0.16 (ASTM C547); "
       "R as the run spec states it, datasheet not re-read (2026-11-27)")

PIPE_SLEEVE_FIBERGLASS_1IN = PipeInsulationRow(
    spec='1" fiberglass sleeve, ASJ jacket (R-3.5)', thickness=inch(1), r_value=3.5, source=_OC)
PIPE_SLEEVE_FIBERGLASS_HALF_IN = PipeInsulationRow(
    spec='1/2" fiberglass sleeve, ASJ jacket (R-3.1)', thickness=inch(0.5), r_value=3.1,
    source=_OC)
