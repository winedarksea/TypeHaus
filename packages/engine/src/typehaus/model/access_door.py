"""A purchased access door that brings its own flanged frame."""

from __future__ import annotations

from typehaus.model.base import HausModel
from typehaus.model.opening_size import OpeningSize
from typehaus.quantities import Length


class AccessDoorFrame(HausModel):
    """The frame laps the RO from the swing face: no jamb, casing, stop, lever or floor joint."""

    overall: OpeningSize  # frame outside size, as published
    flange_width: Length
