"""Placed drop-in bath enclosure; dimensions are construction, not symbol decoration."""

from pydantic import model_validator

from typehaus.model.base import HausModel
from typehaus.model.registry import register_constructor
from typehaus.quantities import Length, inch


class TubEnclosureSpec(HausModel):
    """References stay on the fixture so moving it recomputes its enclosure detail.

    The support envelope approximates the basin bottom, not a manufacturer bearing pad;
    unstated, it is the drawn shell's own bottom, or the footprint where none is drawn.
    Lower returns are a proposed detail and never replace the mortar support.
    """

    knee_wall_refs: tuple[str, str]
    #: Placed panels in a knee wall, or in a room wall the deck dies into.
    access_panel_refs: tuple[str, ...]
    deck_ref: str
    insulation_material_ref: str = "mineral-wool"
    batt_thickness: Length = inch(3.5)
    lower_return_thickness: Length = inch(3.5)
    lower_return_projection: Length = inch(3.5)
    mortar_bed_thickness: Length = inch(1)
    mortar_material_ref: str = "mortar"
    support_width: Length | None = None
    support_depth: Length | None = None
    shell_clearance: Length = inch(0.125)
    service_side_clearance: Length = inch(0)
    access_panel_reveal: Length = inch(0.125)

    @model_validator(mode="after")
    def _positive_dimensions(self):
        for name in ("batt_thickness", "lower_return_thickness", "lower_return_projection",
                     "mortar_bed_thickness", "support_width", "support_depth"):
            value = getattr(self, name)
            if value is not None and value.meters <= 0:
                raise ValueError(f"{name} must be positive")
        if any(getattr(self, name).meters < 0 for name in (
                "shell_clearance", "service_side_clearance", "access_panel_reveal")):
            raise ValueError("Enclosure clearances cannot be negative")
        if not self.access_panel_refs or len(set(self.access_panel_refs)) != len(
                self.access_panel_refs):
            raise ValueError("A tub enclosure needs one or more distinct access panels")
        if len(set(self.knee_wall_refs)) != 2:
            raise ValueError("A tub enclosure needs two distinct knee walls")
        return self


register_constructor("TubEnclosureSpec", TubEnclosureSpec)
