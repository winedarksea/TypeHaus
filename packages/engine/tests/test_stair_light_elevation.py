"""A luminaire over a stair has to be over it in THREE dimensions.

``_lights_near`` was a 4 ft plan buffer with no z filter at all, and a plan ring has no
opinion about height: ED-S-STUDY2-STAIR-SC1 sat 2'-11 1/2" *below* the tread it was drawn
to light and ``code.R303_7_stairway_illumination`` counted it, the pantry light one storey
under ST-M2S counted, and a handrail tape that did not climb with its flight counted.
This module pins the window that fixes that, in both directions: the buried fixture is
discounted, and the step light set into the riser beside the flight is not.
"""

from __future__ import annotations

import dataclasses

import pytest

INCH = 0.0254

PORCH_STAIR = "ST-SG-PORCH"
PORCH_STEP_LIGHT = "ED-M-STAIR-LT"


@pytest.fixture(scope="module")
def ctx(catlin_model, catlin_resolve_findings):
    from typehaus.checks.run import build_context_from_model

    return build_context_from_model(catlin_model, list(catlin_resolve_findings))


def _set_light_z(ctx, tag: str, z_m: float) -> None:
    """Move one resolved luminaire in z, leaving the authored plan untouched."""
    index = next(i for i, obj in enumerate(ctx.model.canvas_objects) if obj.tag == tag)
    moved = dataclasses.replace(ctx.model.canvas_objects[index], z_m=z_m)
    ctx.model.canvas_objects[index] = moved


def _porch_nosing_z(ctx) -> float:
    """The nosing elevation ST-SG-PORCH's rule measures ED-M-STAIR-LT against."""
    from typehaus.checks.code.mn_residential.illumination import _NOSING_LATERAL_REACH_M
    from typehaus.resolve.stairs.walkline import flight_walklines, walkline_z_at

    stair = next(s for s in ctx.model.stairs if s.tag == PORCH_STAIR)
    light = next(o for o in ctx.model.canvas_objects if o.tag == PORCH_STEP_LIGHT)
    lines = flight_walklines(stair, include_arrival=False)
    z = walkline_z_at(lines, tuple(light.position), _NOSING_LATERAL_REACH_M)
    assert z is not None, "the fitting projects onto no flight; the band pin needs one"
    return z


def _porch_message(ctx) -> str:
    from typehaus.checks.code.mn_residential.illumination import (
        exterior_stairway_illumination,
    )

    return next(f for f in exterior_stairway_illumination(ctx)
                if PORCH_STAIR in f.message).message


def test_a_fitting_inside_the_riser_band_still_counts(ctx):
    """A step light is BELOW the tread it washes, and that is what a step light is.

    ED-M-STAIR-LT used to BE that specimen: it hung 8" under the top of W-SG-E1, because
    that face had no 7'-0" to mount at. It is a 7'-0" sconce on W-M-S2 again since
    2026-09-20 (``plan/porch_lighting.py`` — R303.8 grades the landing, so the fitting no longer
    has to crowd the flight), which leaves the band with no natural specimen in the house.
    So it is driven to the edge of the band instead of found there: one riser under the
    nosing line is inside it, and a fixture inside it is over its stair.
    """
    original = next(o for o in ctx.model.canvas_objects if o.tag == PORCH_STEP_LIGHT).z_m
    stair = next(s for s in ctx.model.stairs if s.tag == PORCH_STAIR)
    try:
        _set_light_z(ctx, PORCH_STEP_LIGHT, _porch_nosing_z(ctx) - stair.riser_height_m)
        message = _porch_message(ctx)
    finally:
        _set_light_z(ctx, PORCH_STEP_LIGHT, original)
    assert "is lit at" in message, message
    assert PORCH_STEP_LIGHT not in message, message


def test_a_fitting_below_the_whole_flight_is_still_discounted(ctx):
    """...and the band is one riser, not an amnesty: an inch past it and it is buried.

    One inch rather than the two feet this asked for while the fitting sat 8" down: the
    number was never the point, the EDGE is, and driving to the edge says so in a way a
    round number tied to one authored elevation did not.
    """
    original = next(o for o in ctx.model.canvas_objects if o.tag == PORCH_STEP_LIGHT).z_m
    stair = next(s for s in ctx.model.stairs if s.tag == PORCH_STAIR)
    try:
        _set_light_z(ctx, PORCH_STEP_LIGHT,
                     _porch_nosing_z(ctx) - stair.riser_height_m - INCH)
        message = _porch_message(ctx)
    finally:
        _set_light_z(ctx, PORCH_STEP_LIGHT, original)
    assert f"{PORCH_STEP_LIGHT} sits" in message, message
