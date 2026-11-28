"""``structural.connector_substrate``: a scheduled connector's nails land in what it touches.

Synthetic bodies pin the rule (wood host clear, concrete host FAIL, anchors rated, cast-in
leg pardoned); catlin must read clear (notes/connector_substrate.md)."""

from __future__ import annotations

from types import SimpleNamespace

from shapely import STRtree
from shapely.geometry import box

from typehaus.checks.structural.connector_substrate import connector_substrate, grade_one
from typehaus.findings import Result
from typehaus.hardware.connector_fastening import CONCRETE, ConnectorFastening, connector_fastening

_STRAP = SimpleNamespace(tag="CN-T", category="connector", z0_m=1.0, z1_m=1.1,
                         outline=[(0.0, 0.0), (0.04, 0.0), (0.04, 0.08), (0.0, 0.08)])


def _grade(schedule, *, wood=(), mineral=()):
    wood = [("W", box(*b), 0.9, 1.2) for b in wood]
    mineral = [("C", CONCRETE, box(*b), 0.9, 1.2) for b in mineral]
    trees = (STRtree([w[1] for w in wood]), STRtree([m[2] for m in mineral]))
    return grade_one(_STRAP, "X", schedule, mineral, wood, trees)


def test_wood_nails_clear_on_wood_and_fail_on_concrete():
    a35 = connector_fastening("A35Z")
    assert _grade(a35, wood=[(0.0, 0.0, 0.04, 0.1)]) is None
    hit = _grade(a35, wood=[(0.0, 0.0, 0.04, 0.1)], mineral=[(0.04, 0.0, 0.2, 0.1)])
    assert hit is not None and hit.result is Result.FAIL and "concrete" in hit.message
    assert _grade(a35).result is Result.UNKNOWN


def test_anchors_and_cast_in_legs_grade_against_concrete():
    on_concrete = [(0.0, 0.0, 0.04, 0.1)]
    titen = ConnectorFastening("hdg", ((4, "THD50600H6SS", "wall"),), "test")
    assert _grade(titen, mineral=on_concrete) is None
    cast = ConnectorFastening("zmax", ((6, "10d common 0.148x3", "beam"),), "test", cast_in=True)
    assert _grade(cast, wood=[(0.0, 0.0, 0.04, 0.1)], mineral=on_concrete) is None


def test_catlin_fasteners_land_in_rated_substrates(catlin_ctx):
    (finding,) = connector_substrate(catlin_ctx)
    assert finding.result is Result.PASS, finding.message
