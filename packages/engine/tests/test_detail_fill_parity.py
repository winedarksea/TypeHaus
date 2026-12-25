"""The app draws a detail's colours off the served nodes: every cut layer the fill table
knows arrives with its ``fill``, so the canvas carries no copy of the table."""

from __future__ import annotations

from typehaus.emit.draw.detail_derive import derive_detail_slices
from typehaus.emit.draw.details import detail_payload
from typehaus.emit.draw.palette import DETAIL_FILL


def test_a_served_hatch_carries_the_engines_fill(catlin_model_ro) -> None:
    key = next(d.key for d in derive_detail_slices(catlin_model_ro))
    nodes = detail_payload(catlin_model_ro, key)["scene"]["nodes"]
    known = [n for n in nodes if n["node"] == "hatch" and n.get("material") in DETAIL_FILL]
    assert known
    assert all(n.get("fill") for n in known)
