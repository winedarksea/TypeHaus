"""A roof bearing ref that resolves to a wall **or** to a standalone ``Beam``.

``Roof.bearing_refs`` used to mean "wall tags", and every consumer said so by calling
``model.wall(tag)`` and dropping whatever did not come back. That is right for a roof
over a room and wrong for a canopy: the north entry passage is three trusses spanning
between two headers on columns, and there is no wall under it to name.

**What a bearing actually has to supply is small**, and a Beam supplies all of it:

* ``axis`` — the plan centreline, ``(p0, p1)`` in metres. Every footprint, truss station
  and rake extent is built from these and nothing else.
* ``z1_m`` — the top, which is the plate top for a wall and the beam top for a beam.
* ``assembly`` — read only to cut the birdsmouth, and only on a rafter-framed roof.
* ``support_offsets_m`` — the two faces of what the roof actually sits on, off the axis: a
  wall's top plate, a beam's own width. A truss heel is measured at the OUTER face and its
  bottom chord runs across the whole support (SBCA; decision #108).

The precedent is ``resolve/floors.py::_bearing_axis``, which already falls back from a
wall to a Beam for a joist bearing; this is the same move one element up.

**Read off the AUTHORED beam, never off a resolved solid.** Standalone beams become
``ResolvedSolid``s in ``resolve_columns_and_beams``, which runs *after* the envelope
stage that resolves roofs (``resolve/pipeline.py``) — and ``index_by_tag`` runs later
still. A beam's geometry therefore has to come from the ``Beam`` element and its per-storey
``Node``s, exactly as the floors precedent does it.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot

from typehaus.model.structure import Beam
from typehaus.resolve.framing.profiles import cross_section
from typehaus.resolve.model import ResolvedModel, ResolvedWall

Axis = tuple[tuple[float, float], tuple[float, float]]


@dataclass(frozen=True)
class RoofBearing:
    """One resolved entry of ``Roof.bearing_refs``."""

    tag: str
    axis: Axis
    z1_m: float
    assembly: str | None
    #: The resolved wall, where the bearing IS one. ``None`` for a beam — and the one
    #: consumer that needs a wall's *polygons* rather than its axis (the cladding lap in
    #: ``_resolve_roof``, and ``_eave_plumb_cuts``' stud face) must branch on this rather
    #: than assume. A beam has no cladding to lap and no stud face to cut to.
    wall: ResolvedWall | None = None
    #: ``(lo, hi)`` signed offsets of the support's two faces from ``axis``, along the
    #: axis's left normal. ``(0, 0)`` only where the support has no measurable width.
    support_offsets_m: tuple[float, float] = (0.0, 0.0)

    def support_span(self, span_axis: int) -> tuple[float, float]:
        """The support's extent on the roof's span axis, ``(lo, hi)``.

        Bearings run parallel to the ridge, so their left normal lies on the span axis.
        """
        (x0, y0), (x1, y1) = self.axis
        length = hypot(x1 - x0, y1 - y0) or 1.0
        normal = (-(y1 - y0) / length, (x1 - x0) / length)[span_axis]
        base = self.axis[0][span_axis]
        a, b = (base + normal * offset for offset in self.support_offsets_m)
        return (min(a, b), max(a, b))


def _wall_support_offsets(wall: ResolvedWall) -> tuple[float, float]:
    """The STRUCTURE layer's two faces off the wall axis: the plate the roof sits on."""
    (x0, y0), (x1, y1) = wall.axis
    length = hypot(x1 - x0, y1 - y0)
    points = [point for layer in wall.depth_layers() if layer.function == "structure"
              for point in layer.polygon]
    if length <= 0.0 or not points:
        return (0.0, 0.0)
    nx, ny = -(y1 - y0) / length, (x1 - x0) / length
    offsets = [(px - x0) * nx + (py - y0) * ny for px, py in points]
    return (min(offsets), max(offsets))


def _beam_axis(model: ResolvedModel, beam: Beam) -> Axis | None:
    for storey in model.plan.storeys:
        nodes = {e.tag: e.position.xy_m for e in model.plan.storey_elements(storey.tag)
                 if e.element_kind == "Node"}
        p0, p1 = nodes.get(beam.start_node), nodes.get(beam.end_node)
        if p0 is not None and p1 is not None:
            return (p0, p1)
    return None


def roof_bearing(model: ResolvedModel, tag: str) -> RoofBearing | None:
    """One bearing ref, or ``None`` where it resolves to neither a wall nor a beam."""
    wall = model.wall(tag)
    if wall is not None:
        return RoofBearing(tag, wall.axis, wall.z1_m, wall.assembly, wall,
                           _wall_support_offsets(wall))
    beam = model.plan.by_tag(tag)
    if not isinstance(beam, Beam):
        return None
    axis = _beam_axis(model, beam)
    if axis is None:
        return None
    if beam.roof_bearing_insets is not None:
        start_inset, end_inset = (value.meters for value in beam.roof_bearing_insets)
        (x0, y0), (x1, y1) = axis
        length = hypot(x1 - x0, y1 - y0)
        if min(start_inset, end_inset) < 0 or start_inset + end_inset >= length:
            return None
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        axis = ((x0 + ux * start_inset, y0 + uy * start_inset),
                (x1 - ux * end_inset, y1 - uy * end_inset))
    # ``Beam.top_elevation`` is ABSOLUTE, not storey-relative — ``_resolve_beam`` reads it
    # against the storey datum, not added to it. A beam carrying a roof has no joist field
    # to derive a drop from, so an unauthored top is not defaultable: say so instead.
    if beam.top_elevation is None:
        return None
    half_width = cross_section(beam.size).width_m / 2.0
    return RoofBearing(tag, axis, beam.top_elevation.meters, beam.assembly, None,
                       (-half_width, half_width))


def bearing_gap(model: ResolvedModel, tag: str) -> str:
    """Why :func:`roof_bearing` gave ``None`` for ``tag``, naming the field to author."""
    beam = model.plan.by_tag(tag)
    if beam is None:
        return f"{tag} names no wall or beam in the plan"
    if not isinstance(beam, Beam):
        return f"{tag} is a {beam.element_kind}, and a roof bears on a wall or a Beam"
    if _beam_axis(model, beam) is None:
        return (f"beam {tag}'s start_node {beam.start_node} and end_node {beam.end_node} are not "
                "two nodes of one storey")
    if beam.top_elevation is None:
        return (f"beam {tag} states no top_elevation (absolute, not storey-relative), so the "
                "roof has no height to sit at")
    return f"beam {tag}'s roof_bearing_insets are negative or leave no length to bear on"


def roof_bearings(model: ResolvedModel, refs: tuple[str, ...]) -> list[RoofBearing | None]:
    """Every ref in order, ``None`` where one does not resolve — so a caller can name it."""
    return [roof_bearing(model, tag) for tag in refs]


def resolved_bearings(model: ResolvedModel, refs: tuple[str, ...]) -> tuple[RoofBearing, ...]:
    """Only the refs that resolved. The shape every downstream consumer wants."""
    return tuple(b for b in roof_bearings(model, refs) if b is not None)
