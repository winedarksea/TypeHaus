"""The formed-metal trim record shared by the manufacturer modules in this package."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TrimProfile:
    name: str
    part_numbers: tuple[tuple[int, str, float, str], ...] = ()
    stock_lengths_in: tuple[float, ...] = (122.0,)
    section_in: tuple[tuple[float, float], ...] = ()
    receiver_throat_in: float | None = None
    #: Section height of the flange a soffit receiver stands out under the soffit, where an LED
    #: run may sit; None on every other profile. Its throat takes the panel.
    soffit_flange_y_in: float | None = None
    min_lap_in: float = 2.0
    hem_notch_in: float = 0.0
    #: A ``SUPPLIES`` part billed by the LF of this profile (a panel closure, a lineal's starter).
    closure: str | None = None
    #: Face width in the wall plane where it is wider than the first outboard leg (a lineal);
    #: a head run reaches this far past each jamb.
    face_in: float | None = None
    #: A ``SUPPLIES`` part held in the channel where this profile runs under a sill.
    sill_insert: str | None = None
    #: A horizontal joint's trim: how far the lower panel stops under the seat (the cavity's
    #: outlet slot) and the upper panel hangs over it. None where the maker's detail is unread.
    panel_gap_below_in: float | None = None
    panel_gap_above_in: float | None = None
    fastener_role: str = "trim_stitch_screw"
    fastener_spacing_in: float = 12.0
    fastener_rows: int = 1
    #: Extra fasteners through each lap (PBR corner laps are riveted 2 in o.c.; BBD75 takes none).
    lap_fasteners: int = 0
    #: A sealant bead in each lap (metal); vinyl laps are left dry to slide (CTS205).
    lap_sealant: bool = True
    source: str = ""
    custom: bool = False
    maker: str = "Metal Sales"


def pvdf(number: str, length: float = 122.0) -> tuple[tuple[int, str, float, str], ...]:
    return ((24, "PVDF", length, number),)
