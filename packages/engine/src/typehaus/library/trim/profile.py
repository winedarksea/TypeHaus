"""What the manufacturer modules in this package share beside ``model/trim_profile``."""

from dataclasses import dataclass
from functools import partial

from typehaus.model.trim_profile import TrimProfile

metal_sales_profile = partial(TrimProfile, maker="Metal Sales")


@dataclass(frozen=True)
class RibClosure:
    """A ``SUPPLIES`` closure cut to the panel's ribs at a wall top."""

    #: Between the ribs on the weather face; else in the rib voids behind the sheet.
    outside: bool = False
    #: The ``SUPPLIES`` part that beds it, by the same LF.
    bed: str | None = None


def pvdf(number: str, length: float = 122.0) -> tuple[tuple[int, str, float, str], ...]:
    return ((24, "PVDF", length, number),)
