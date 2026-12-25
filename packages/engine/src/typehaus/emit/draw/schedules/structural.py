"""The S-6xx pages: the framing bill of materials, the hardware schedule, the engineering
register. All are views of the take-off or the check report; nothing is summed here.
"""

from __future__ import annotations

from typehaus.emit.draw.schedules.engineering_schedule import engineering_register_blocks
from typehaus.emit.draw.schedules.framing_schedule import framing_bom_tables
from typehaus.emit.draw.schedules.hardware_schedule import hardware_tables
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.resolve.model import ResolvedModel


def _write_framing_bom(pdf, model: ResolvedModel, number: str, name: str, *,
                       page: int = 0) -> None:
    """S-601 (and its continuations): the framing bill of materials."""
    write_tables(pdf, model, number, name, framing_bom_tables(model), page)


def _write_hardware_schedule(pdf, model: ResolvedModel, number: str, name: str, *,
                             page: int = 0) -> None:
    """S-602 (and its continuations): connectors and fasteners by mark."""
    write_tables(pdf, model, number, name, hardware_tables(model), page)


def _write_engineering_register(pdf, model: ResolvedModel, number: str, name: str, *,
                                house_dir=None, report=None, profile=None,
                                page: int = 0) -> None:
    """S-603. Emitted only when the house has engineering items (``build_sheet_index``)."""
    write_tables(pdf, model, number, name,
                 engineering_register_blocks(model, house_dir, report, profile), page)
