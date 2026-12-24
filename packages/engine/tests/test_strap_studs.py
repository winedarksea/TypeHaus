"""A cast-in strap must have its double stud behind it, and the sheet says where it has not."""

from __future__ import annotations

from dataclasses import replace

import pytest

from typehaus.emit.draw.braced_wall_strap_studs import backed_m
from typehaus.quantities import M_PER_IN


def test_a_strap_beside_its_studs_is_not_backed(catlin_model_ro) -> None:
    model = catlin_model_ro
    backed = {strap.tag: backed_m(model, strap) / M_PER_IN for strap in model.embedded_straps}
    full = [strap for strap in model.embedded_straps if backed[strap.tag] > 2.99]
    assert full and max(backed.values()) == pytest.approx(3.0)
    wall = model.wall(full[0].framed_tag)
    (x0, y0), (x1, y1) = wall.axis
    run = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    off = 5.25 * M_PER_IN   # clear of a four-stud pack centred on it, in the bay beside it
    x, y = full[0].leaf_xy
    aside = replace(full[0], leaf_xy=(x + off * (x1 - x0) / run, y + off * (y1 - y0) / run))
    assert backed_m(model, aside) < 1.0 * M_PER_IN
