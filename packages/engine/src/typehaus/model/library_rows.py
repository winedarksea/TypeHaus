"""Rows of ``Library`` an element is given by name: ``NamedLining`` and ``OpeningData``.

A plan file written in the editable dialect cannot import another plan module, so it names the
row here. ``source/library_refs.py`` writes what the row holds onto the element at load.
"""

from __future__ import annotations

from pydantic import Field, model_validator

from typehaus.model.assembly import Layer
from typehaus.model.base import HausModel
from typehaus.model.doorway import ExteriorDoorInstallation
from typehaus.model.refs import PublishedHole
from typehaus.model.registry import register_constructor


class NamedLining(HausModel):
    """A lining more than one room or wall takes, room side first: ``Room.wall_lining_ref``,
    ``Room.ceiling_lining_ref`` and ``WallLiningException.lining_ref`` name its tag."""

    tag: str
    layers: tuple[Layer, ...] = Field(min_length=1)


class OpeningData(HausModel):
    """Catalog facts about one opening, by its tag. Each field is the opening's own field of
    that name; a fact true of every opening of a type belongs on the type."""

    opening_ref: str
    published_hole: PublishedHole | None = None
    exterior_installation: ExteriorDoorInstallation | None = None

    @model_validator(mode="after")
    def _states_something(self) -> OpeningData:
        if self.published_hole is None and self.exterior_installation is None:
            raise ValueError(f"OpeningData for {self.opening_ref!r} states nothing")
        return self


register_constructor("NamedLining", NamedLining)
register_constructor("OpeningData", OpeningData)
