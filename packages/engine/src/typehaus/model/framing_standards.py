"""Framing standards, declared once per house: the ``TrimStandard`` / ``BoxStandard`` idiom.

``resolve`` never reads ``preferences.toml``, so a house's framing upgrades beyond code are
authored here and the solver reads them (decision #116).
"""

from __future__ import annotations

import re

from pydantic import field_validator

from typehaus.model.base import Element, positive
from typehaus.model.registry import register_constructor, register_element
from typehaus.quantities import Length, inch

_RE_SAWN = re.compile(r"^\d+x\d+(:[\w-]+)?$")
_RE_ENGINEERED = re.compile(r"^\d+(\.\d+)?x\d+(\.\d+)?\s+(LSL|LVL)$")
_RE_BUILT_UP = re.compile(r"^\s*(?P<plies>[1-4])\s*-\s*2x(?P<depth>4|6|8|10|12)\s*$")


def built_up_size(spec: str | None) -> str | None:
    """``"2-2x8"`` (plies-and-nominal, the spelling the ladder emits) normalised, or None."""
    match = _RE_BUILT_UP.match(spec or "")
    return f"{match['plies']}-2x{match['depth']}" if match else None


def stock_size(value: str) -> str:
    sides = re.findall(r"[\d.]+", value.split(":")[0])
    if (_RE_SAWN.match(value) or _RE_ENGINEERED.match(value)) and min(map(float, sides)) > 0:
        return value
    raise ValueError(f"{value!r} is not a stock size, e.g. '2x6' or '1.5x14 LSL'")


@register_element
class HeaderStandard(Element):
    """How the house sizes wall headers past the code minimum.

    ``min_bearing_header`` (``"2-2x8"``) drops every R602.7 candidate smaller than itself in a
    BEARING wall. ``None`` is code minimum. ``structural.header_span`` still grades whatever
    is framed against R602.7, so the minimum never hides a shortfall.
    """

    min_bearing_header: str | None = None

    @field_validator("min_bearing_header")
    @classmethod
    def _built_up(cls, value: str | None) -> str | None:
        if value is None:
            return None
        size = built_up_size(value)
        if size is None:
            raise ValueError(f"min_bearing_header {value!r} is not a built-up size, e.g. "
                             "'2-2x8'")
        return size


register_constructor("HeaderStandard", HeaderStandard)


@register_element
class RoofFramingStandard(Element):
    """The stock a roof's derived framing is cut from, where no roof or layer states it.

    A house that authors none takes these defaults. Outlookers and barge rafters are the rake
    ladder; the valley plate and ties belong to a dormer; the closure and the stiffeners to an
    I-joist roof. The closure is ripped to the joist's plumb cut, so its stock must be deeper.
    """

    outlooker_member: str = "2x4"  # on edge; the gable truss or end rafter drops by its depth
    outlooker_spacing: Length = inch(24)
    barge_member: str = "2x6"
    valley_plate_member: str = "2x6"  # laid flat on the host deck
    dormer_tie_member: str = "2x6"
    #: TJ-4000 p.30's blocking list.
    ridge_closure_member: str = "1.5x14 LSL"
    #: One ply each side of the web. 7/8" is TJ-4000 (Jul 2025) p.29's minimum for a TJI 230/360
    #: (7/8" x 2 5/16"); 6 1/2" is NW-D217's 1" past a 5 1/2" plate, for the tie's nails.
    stiffener_ply: Length = inch(0.875)
    stiffener_width: Length = inch(6.5)

    @field_validator("outlooker_member", "barge_member", "valley_plate_member",
                     "dormer_tie_member", "ridge_closure_member")
    @classmethod
    def _stock(cls, value: str) -> str:
        return stock_size(value)

    _positive = field_validator("outlooker_spacing", "stiffener_ply", "stiffener_width")(positive)


register_constructor("RoofFramingStandard", RoofFramingStandard)
DEFAULT_ROOF_FRAMING = RoofFramingStandard(tag="ROOF-FRAMING-STANDARD")


@register_element
class StairFramingStandard(Element):
    """The stock under a stair's landings and in a U-stair's well partition.

    A house that authors none takes these defaults. The partition stands between the two
    flights, so its stud and boards are part of the width the well must have.
    """

    landing_member: str = "2x8"  # joists and rims of a landing and of a box tier
    spacing: Length = inch(16)  # landing joists and partition studs
    partition_stud: str = "2x4"
    partition_face: Length = inch(0.5)  # the board on each side

    @field_validator("landing_member", "partition_stud")
    @classmethod
    def _stock(cls, value: str) -> str:
        return stock_size(value)

    _positive = field_validator("spacing", "partition_face")(positive)


register_constructor("StairFramingStandard", StairFramingStandard)
DEFAULT_STAIR_FRAMING = StairFramingStandard(tag="STAIR-FRAMING-STANDARD")
