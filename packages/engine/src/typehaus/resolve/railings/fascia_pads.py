"""Where a guard's brackets interrupt its fascia board and bear on a solid pad instead."""

from __future__ import annotations

from typing import Any

from shapely.geometry import LineString, Point
from shapely.ops import substring

from typehaus.resolve.railings.fascia_assembly import mounting_layout


def pad_spans(model: Any, fascia: Any) -> list[tuple[float, float, str]]:
    """``(from, to, material)`` in metres along the fascia's path, one per bracket face."""
    line = LineString([p.xy_m for p in fascia.path])
    spans: list[tuple[float, float, str]] = []
    for railing in model.plan.elements_of_kind("Railing"):
        if railing.fascia_ref != fascia.tag or railing.fascia_pad_material is None \
                or railing.fascia_face_offset is None:
            continue
        product = next((t for t in model.plan.library.railing_types
                        if t.tag == railing.type_ref), None)
        mount = getattr(product, "fascia_mount", None)
        if mount is None:
            continue
        for station in mounting_layout(model.plan.library, railing):
            if station.variant == "straight":  # the bracket's flange width, on its post
                at, half = station.faces[0].origin, mount.flange_width.meters / 2.0
            else:  # both wings, round the corner
                at, half = station.edge, mount.corner_wing_length.meters
            s = line.project(Point(at))
            spans.append((max(s - half, 0.0), min(s + half, line.length),
                          railing.fascia_pad_material))
    return sorted(spans)


def split_run(path: list[tuple[float, float]], spans: list[tuple[float, float, str]]
              ) -> list[tuple[list[tuple[float, float]], str | None]]:
    """The path cut at every span end: ``(polyline, pad material or None for board)``."""
    if not spans:
        return [(path, None)]
    line = LineString(path)
    cuts = sorted({0.0, line.length, *(s for span in spans for s in span[:2])})
    out = []
    for a, b in zip(cuts[:-1], cuts[1:], strict=True):
        if b - a < 1e-6:
            continue
        mid = (a + b) / 2.0
        material = next((m for lo, hi, m in spans if lo < mid < hi), None)
        out.append((list(substring(line, a, b).coords), material))
    return out
