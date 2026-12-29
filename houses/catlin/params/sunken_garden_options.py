"""Variant-controlled sunken-garden choices, kept separate from its large geometry module."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.source.parameter_overrides import parameter


@dataclass(frozen=True)
class SunkenGardenOption:
    planting_layout: str
    cladding: str
    stem_thickness_in: float
    footing_width_in: float
    footing_toe_in: float
    # Heel growth outboard, toe and the others' outboard reach unchanged (court sliding study,
    # notes/court_sliding_levers_study.md). Drawn: FT-SG-S +6" with a #5 @ 9" heel top bar
    # (free body §15n); a grown heel's top-x takes heel_top_bar @ heel_top_spacing_in.
    south_heel_extension_in: float = 6.0
    side_heel_extension_in: float = 0.0
    heel_top_bar: int = 5
    heel_top_spacing_in: float = 9.0

    @property
    def is_reference(self) -> bool:
        return self.planting_layout == "reference"

    @property
    def has_brick_face(self) -> bool:
        """The court's house face is a masonry wythe on W-SG-BRKBM (params/court_face.py);
        else LP panel on the framed walkout (notes/court_face_lp_panel.md)."""
        return self.cladding == "brick"


def _option() -> SunkenGardenOption:
    option = SunkenGardenOption(
        planting_layout=parameter("sunken_garden.planting_layout", "reference"),
        cladding=parameter("sunken_garden.cladding", "lp-panel"),
        stem_thickness_in=parameter("sunken_garden.stem_thickness_in", 12.0),
        footing_width_in=parameter("sunken_garden.footing_width_in", 84.0),
        footing_toe_in=parameter("sunken_garden.footing_toe_in", 36.0),
        south_heel_extension_in=parameter("sunken_garden.south_heel_extension_in", 6.0),
        side_heel_extension_in=parameter("sunken_garden.side_heel_extension_in", 0.0),
        heel_top_bar=parameter("sunken_garden.heel_top_bar", 5),
        heel_top_spacing_in=parameter("sunken_garden.heel_top_spacing_in", 9.0),
    )
    if option.planting_layout not in {"reference", "yard-grade"}:
        raise ValueError("sunken_garden.planting_layout must be reference or yard-grade")
    if option.cladding not in {"brick", "lp-panel"}:
        raise ValueError("sunken_garden.cladding must be brick or lp-panel")
    if option.stem_thickness_in not in {10.0, 12.0}:
        raise ValueError("sunken-garden stems must be 10 or 12 inches in the sizing study")
    if not 48.0 <= option.footing_width_in <= 84.0 or option.footing_width_in % 6:
        raise ValueError("sunken-garden footing width must be 48..84 inches in 6-inch steps")
    if min(option.south_heel_extension_in, option.side_heel_extension_in) < 0.0:
        raise ValueError("sunken-garden heel extensions grow the heel; they cannot cut it")
    heel = option.footing_width_in - option.stem_thickness_in - option.footing_toe_in
    if option.footing_toe_in < 12.0 or heel < 12.0:
        raise ValueError("sunken-garden footing toe and heel must each be at least 12 inches")
    return option


OPTION = _option()

