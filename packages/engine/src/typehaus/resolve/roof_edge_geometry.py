"""Plan geometry shared by the two roof-edge resolvers (→ B2).

:mod:`typehaus.resolve.roof_edge` carries the wall weather skin up to the roof it dies
into; :mod:`typehaus.resolve.roof_trim` hangs the derived fascia / soffit / gutter and the
roof-edge cladding band off the roof plane. Both need the same primitives — the roof's four
edge runs, the wall stack's mating faces, the plane's slope — so they live here rather than
in whichever module happened to need them first.
"""

from __future__ import annotations

import math
from typing import NamedTuple

from shapely.geometry import Point, Polygon

from typehaus.model.enums import LayerFunction
from typehaus.quantities import inch
from typehaus.resolve.model import ResolvedModel, ResolvedRoof, ResolvedWall
from typehaus.resolve.roof_geometry import roof_height_at
from typehaus.resolve.roof_layer_setbacks import above_structure_layers

# Under this the wall already meets the roof — a sliver band is a rounding artifact, not
# construction. Also the tolerance for "this wall sits under this roof".
CLOSURE_TOLERANCE_M = inch(0.25).meters
FOOTPRINT_TOLERANCE_M = inch(1.0).meters

# Which `layer_edge_setbacks` key an edge run's outward normal names.
EDGE_NAMES = {(-1.0, 0.0): "west", (1.0, 0.0): "east",
              (0.0, -1.0): "south", (0.0, 1.0): "north"}


def bbox(ring) -> tuple[float, float, float, float]:
    xs = [point[0] for point in ring]
    ys = [point[1] for point in ring]
    return min(xs), min(ys), max(xs), max(ys)


def skin_layers(wall: ResolvedWall):
    """The weather skin: the first SHEATHING layer and everything outboard of it."""
    layers = wall.depth_layers()
    start = next((index for index, layer in enumerate(layers)
                  if layer.function == LayerFunction.SHEATHING.value), None)
    return () if start is None else layers[start:]


def skin_stand_ins(model: ResolvedModel, wall: ResolvedWall,
                   inside_footprint) -> tuple[ResolvedWall, ...]:
    """The walls whose weather skin closes against the roof, when ``wall`` has none.

    A bearing element with no skin is a real thing: in a story-and-a-half the roof lands on
    a 2x plate laid flat on the deck, and that plate has no sheathing, no foam and no
    cladding. The skin the roof edge actually laps and closes against belongs to the wall
    the plate STANDS ON — which is authored, as ``Wall.stacks_on``, so no elevation band or
    collinearity search has to guess at it.

    The substitution is by STOREY rather than one-for-one down the ``stacks_on`` link, and
    that is deliberate: a bearing ref names one segment of an eave line that is authored as
    several (catlin's west eave is five walls, and its roof names one of them), so following
    single links leaves the closure band gapped between segments. Taking the storey gets the
    whole line at once.

    Walls on that storey that something skinned already stacks on are excluded — their skin
    is superseded by the wall standing on them, which is in the list in its own right. That
    is what keeps a gable's wall below out: the attic gable stands on the second-storey
    gable wall and carries the skin up itself, so only the eave lines, where nothing but a
    bare plate stands above, come back. ``stacks_on`` names one wall, so a segment of the
    line below that the stacked wall also spans (catlin's W-S-N3B under W-A-N2) is
    superseded by that span (a wall standing on its storey), not only by the link.
    """
    authored = model.plan.by_tag(wall.tag)
    below_tag = getattr(authored, "stacks_on", None) if authored is not None else None
    below = model.wall(below_tag) if below_tag else None
    if below is None:
        return ()
    stacked_walls = [
        other for other in model.walls if skin_layers(other)
        and (element := model.plan.by_tag(other.tag)) is not None
        and getattr(element, "stacks_on", None) is not None
    ]
    superseded = {model.plan.by_tag(other.tag).stacks_on for other in stacked_walls}
    return tuple(candidate for candidate in model.walls
                 if candidate.storey == below.storey
                 and skin_layers(candidate)
                 and candidate.tag not in superseded
                 and not any(_spans(other, candidate) for other in stacked_walls
                             if (on := model.wall(model.plan.by_tag(other.tag).stacks_on))
                             is not None and on.storey == candidate.storey)
                 and inside_footprint(candidate))


def _spans(upper: ResolvedWall, lower: ResolvedWall) -> bool:
    """Does ``upper``'s axis run along ``lower``'s whole axis, in plan?"""
    (ax, ay), (bx, by) = upper.axis
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return False
    tol = CLOSURE_TOLERANCE_M
    for px, py in lower.axis:
        along = ((px - ax) * dx + (py - ay) * dy) / length
        across = ((px - ax) * dy - (py - ay) * dx) / length
        if abs(across) > tol or not -tol <= along <= length + tol:
            return False
    return True


def footprint_test(roof: ResolvedRoof):
    """A predicate: does this wall's plan axis lie inside the roof's footprint?"""
    minx, miny, maxx, maxy = bbox(roof.footprint)
    tol = FOOTPRINT_TOLERANCE_M

    def inside(wall: ResolvedWall) -> bool:
        return all(minx - tol <= x <= maxx + tol and miny - tol <= y <= maxy + tol
                   for x, y in wall.axis)

    return inside


def roof_slope(roof: ResolvedRoof) -> float:
    """Rise over run of the roof plane, derived from the resolved envelope.

    ``ResolvedRoof`` carries no pitch — the plane it was solved into is the authority, and a
    gable's run is half its span.
    """
    minx, miny, maxx, maxy = bbox(roof.footprint)
    span = (maxy - miny) if roof.ridge_direction == "x" else (maxx - minx)
    run = span if roof.form == "shed" else span / 2.0
    return 0.0 if run <= 1e-9 else (roof.ridge_z_m - roof.eave_z_m) / run


def wall_face_inset(
    normal: tuple[float, float], edge_point: tuple[float, float],
    walls: tuple[ResolvedWall, ...],
) -> float:
    """How far inboard of the roof edge the wall's outermost face is, along ``normal``.

    Measured from the resolved cladding polygons, so a rainscreen or a thicker cladding
    moves the soffit's inner edge with it instead of being assumed away.
    """
    projections = [
        (point[0] - edge_point[0]) * normal[0] + (point[1] - edge_point[1]) * normal[1]
        for wall in walls for layer in skin_layers(wall) for point in layer.polygon
    ]
    return max(projections) if projections else 0.0


class MatingFaces(NamedTuple):
    """Perpendicular offsets above the roof plane of the faces a wall's skin dies into.

    Straight off the golden eave detail
    (``tests/fixtures/catlin_reference/scripts/roof_wall_eave_detail_ifc.py``): the roof is
    not one face a wall stops under, it is a stack, and each wall layer runs up to *its own*
    counterpart in that stack —

    * wall sheathing + its membrane → the roof plane itself, which the roof deck then laps
      ("roof sheathing extends to overlap wall sheathing/membrane for continuity");
    * wall foam → the underside of the roof foam;
    * wall furring → the underside of the roof furring, which is what makes the vent channel
      continuous wall → eave → ridge;
    * wall cladding → the roof foam underside, with the gutter and drip edge closing the band
      above it;
    * no roof foam or vent cavity (``deck_spans``): the deck oversails the wall, so foam, vent
      gap and furring run to the deck underside, the roof plane.
    """

    foam_under: float
    furring_under: float
    cladding_under: float
    deck_spans: bool = False

    def for_layer(self, function: str, continuous_cladding: bool = False) -> float:
        if function in (LayerFunction.SHEATHING.value, LayerFunction.MEMBRANE.value):
            return 0.0
        if self.deck_spans and function in (LayerFunction.INSULATION.value,
                                            LayerFunction.AIRGAP.value,
                                            LayerFunction.FURRING.value):
            return 0.0
        if function == LayerFunction.FURRING.value:
            return self.furring_under
        # A wrapped edge (see :func:`continuous_skin_cladding`) has no drip-edge band for the
        # wall cladding to die under: the wall's run of metal continues up the stack edge to
        # the roofing's own underside, so the two skins read as one surface.
        if continuous_cladding and function == LayerFunction.CLADDING.value:
            return self.cladding_under
        return self.foam_under  # insulation and cladding


def mating_faces(layers) -> MatingFaces:
    total = 0.0
    foam_under = furring_under = None
    cladding_under = 0.0
    layers = tuple(layers)
    for layer in layers:
        if layer.function is LayerFunction.INSULATION and foam_under is None:
            foam_under = total
        elif (layer.function in (LayerFunction.AIRGAP, LayerFunction.FURRING)
              and furring_under is None):
            furring_under = total
        elif layer.function is LayerFunction.CLADDING:
            cladding_under = total
        total += layer.thickness.meters
    # A roof with no foam and no vent cavity — the garage's deck-and-metal — presents only its
    # cladding underside, so everything below dies there.
    return MatingFaces(foam_under if foam_under is not None else cladding_under,
                       furring_under if furring_under is not None else cladding_under,
                       cladding_under,
                       deck_spans=foam_under is None and furring_under is None)


class EdgeRun(NamedTuple):
    """One straight roof-edge run at the plane's elevation, plus its corner bookkeeping.

    ``is_eave`` distinguishes the two level eaves from the rake halves; the ``corner_*``
    flags mark the ends that land on one of the four rake corners, where the eave and rake
    trim of the same piece would otherwise claim the same square (see :func:`mitred_span`).
    """

    key: str
    p0: tuple[float, float]
    z0_m: float
    p1: tuple[float, float]
    z1_m: float
    normal: tuple[float, float]  # outward, in plan
    is_eave: bool
    corner_at_p0: bool
    corner_at_p1: bool

    @property
    def edge_name(self) -> str:
        return EDGE_NAMES[self.normal]


def roof_edge_runs(roof: ResolvedRoof) -> tuple[EdgeRun, ...]:
    """The four roof edges as runs at the plane's elevation.

    The two eaves are level; each rake climbs eave→ridge→eave, so it is split at the ridge
    into two straight runs (the same reason the gable closure splits). Only a rake's
    *outboard* end is a corner — its other end is the ridge.
    """
    minx, miny, maxx, maxy = bbox(roof.footprint)
    along_lo, along_hi = (minx, maxx) if roof.ridge_direction == "x" else (miny, maxy)
    span_lo, span_hi = (miny, maxy) if roof.ridge_direction == "x" else (minx, maxx)
    span_mid = (span_lo + span_hi) / 2.0

    def point(along: float, span: float) -> tuple[float, float]:
        return (along, span) if roof.ridge_direction == "x" else (span, along)

    def height(span: float) -> float:
        return roof_height_at(roof, point(along_lo, span))

    runs: list[EdgeRun] = []
    for name, span, sign in (("eave-lo", span_lo, -1.0), ("eave-hi", span_hi, 1.0)):
        runs.append(EdgeRun(name, point(along_lo, span), height(span),
                            point(along_hi, span), height(span), point(0.0, sign),
                            is_eave=True, corner_at_p0=True, corner_at_p1=True))
    for name, along, sign in (("rake-lo", along_lo, -1.0), ("rake-hi", along_hi, 1.0)):
        for half, (a, b) in enumerate(((span_lo, span_mid), (span_mid, span_hi))):
            runs.append(EdgeRun(f"{name}-{half}", point(along, a), height(a),
                                point(along, b), height(b), point(sign, 0.0),
                                is_eave=False, corner_at_p0=(half == 0),
                                corner_at_p1=(half == 1)))
    return tuple(_clipped(run, roof.clip_planes) for run in runs
                 if _clipped(run, roof.clip_planes) is not None)


def _clipped(run: EdgeRun, planes) -> EdgeRun | None:
    """A dormer's edge run kept where it stands above its host's deck (decision #160)."""
    t0, t1 = 0.0, 1.0
    for a, b, c in planes:
        f0 = run.z0_m - (a * run.p0[0] + b * run.p0[1] + c)
        f1 = run.z1_m - (a * run.p1[0] + b * run.p1[1] + c)
        if f0 < 0 and f1 < 0:
            return None
        if f0 < 0 or f1 < 0:
            t = f0 / (f0 - f1)
            t0, t1 = (max(t0, t), t1) if f0 < 0 else (t0, min(t1, t))
    if t1 - t0 < 1e-3:
        return None
    if t0 == 0.0 and t1 == 1.0:
        return run

    def at(t):
        return (run.p0[0] + (run.p1[0] - run.p0[0]) * t, run.p0[1] + (run.p1[1] - run.p0[1]) * t)
    return run._replace(p0=at(t0), p1=at(t1), z0_m=run.z0_m + (run.z1_m - run.z0_m) * t0,
                        z1_m=run.z0_m + (run.z1_m - run.z0_m) * t1,
                        corner_at_p0=run.corner_at_p0 and t0 == 0.0,
                        corner_at_p1=run.corner_at_p1 and t1 == 1.0)


#: The stations along a run at which abutment is tested: interior points, clear of the corners.
_ABUTMENT_STATIONS = (0.25, 0.5, 0.75)


def abutted_run_keys(model: ResolvedModel, roof: ResolvedRoof) -> frozenset[str]:
    """Runs another roof continues across in its own plane: interior seams, not edges.

    At every station a neighbour must reach within ``CLOSURE_TOLERANCE_M`` of the run and stand
    level with this roof there. A neighbour at another height is a step, and the higher roof's
    edge is exposed to the air above the lower one, so that run stays an edge.
    """
    neighbours = [other for other in model.roofs if other.tag != roof.tag]
    if not neighbours:
        return frozenset()
    keys = set()
    for run in roof_edge_runs(roof):
        stations = [(run.p0[0] + (run.p1[0] - run.p0[0]) * t,
                     run.p0[1] + (run.p1[1] - run.p0[1]) * t) for t in _ABUTMENT_STATIONS]
        if all(any(roof_continues_at(roof, other, point) for other in neighbours)
               for point in stations):
            keys.add(run.key)
    return frozenset(keys)


def roof_continues_at(roof: ResolvedRoof, other: ResolvedRoof,
                       point: tuple[float, float]) -> bool:
    if Point(point).distance(Polygon(other.footprint)) > CLOSURE_TOLERANCE_M:
        return False
    return abs(roof_height_at(other, point) - roof_height_at(roof, point)) <= CLOSURE_TOLERANCE_M


def seam_register_roofs(model: ResolvedModel, roof: ResolvedRoof) -> tuple[ResolvedRoof, ...]:
    """``roof`` and every coplanar roof reached across an abutted rake: one panel register.

    Panels run eave to ridge, so a plane continued along the ridge (a rake that is a seam,
    not an edge) carries the same seam lines straight across the joint.
    """
    group, queue = {roof.tag: roof}, [roof]
    while queue:
        current = queue.pop()
        for run in roof_edge_runs(current):
            if run.is_eave or run.key not in abutted_run_keys(model, current):
                continue
            mid = ((run.p0[0] + run.p1[0]) / 2, (run.p0[1] + run.p1[1]) / 2)
            for other in model.roofs:
                if (other.tag not in group and other.ridge_direction == current.ridge_direction
                        and roof_continues_at(current, other, mid)):
                    group[other.tag] = other
                    queue.append(other)
    return tuple(sorted(group.values(), key=lambda r: r.tag))


class RidgeRun(NamedTuple):
    """The level ridge line of a gable roof, in plan, at the ridge elevation.

    Distinct from the four :class:`EdgeRun` records: a ridge is interior to the footprint,
    has no outward normal and no corner bookkeeping — it is simply the line the two roof
    planes meet on, which is what a ridge cap or a ridge vent registers against.
    """

    p0: tuple[float, float]
    p1: tuple[float, float]
    z_m: float


def roof_ridge_run(roof: ResolvedRoof) -> RidgeRun | None:
    """The ridge line spanning the footprint's full ridge-axis extent, or ``None``.

    Only a gable has a ridge both planes drain toward; a shed's high edge is an eave/rake
    condition and is already covered by :func:`roof_edge_runs`. The run spans the whole
    footprint — rake overhangs included — because a cap stopping at the gable wall would
    leave the overhung ridge open.
    """
    if roof.form != "gable":
        return None
    minx, miny, maxx, maxy = bbox(roof.footprint)
    if roof.ridge_direction == "x":
        mid = (miny + maxy) / 2.0
        return RidgeRun((minx, mid), (maxx, mid), roof.ridge_z_m)
    mid = (minx + maxx) / 2.0
    return RidgeRun((mid, miny), (mid, maxy), roof.ridge_z_m)


def continuous_skin_cladding(
    model: ResolvedModel, roof: ResolvedRoof, walls: tuple[ResolvedWall, ...]
) -> bool:
    """Whether the walls' cladding and the roofing are one continuous skin over a flush edge.

    The catlin house is the motivating case: standing-seam siding, zero overhang, and
    standing-seam roofing — in the real build the panels run essentially unbroken from grade
    up the wall, over the edge, and across the roof, with only a corner trim piece over the
    joint. That reading holds when *every* wall under the roof finishes in the roofing's own
    cladding material and the roof has no overhang for a fascia/soffit assembly to occupy.
    A mixed-material or overhung edge keeps the conventional fascia + edge-band detail.
    """
    element = model.plan.by_tag(roof.tag)
    overhang = getattr(element, "overhang", None)
    if overhang is not None and overhang.meters > CLOSURE_TOLERANCE_M:
        return False
    assembly = model.plan.library.resolve_assembly(roof.assembly) if roof.assembly else None
    layers = above_structure_layers(assembly)
    roofing = next((layer for layer in reversed(layers)
                    if layer.function is LayerFunction.CLADDING), None)
    if roofing is None:
        return False
    materials = set()
    for wall in walls:
        cladding = next((layer for layer in reversed(skin_layers(wall))
                         if layer.function == LayerFunction.CLADDING.value), None)
        if cladding is not None:
            materials.add(_skin_key(model, cladding.material_ref))
    return bool(materials) and materials == {_skin_key(model, roofing.material_ref)}


def _skin_key(model: ResolvedModel, material_ref: str | None) -> str | None:
    """What a cladding material counts AS when asking whether a skin is continuous.

    A material may declare a ``skin_family`` when a building wears one skin in more than one
    specification — the catlin house runs the same white steel as a mechanically-seamed roof,
    snap-lock walls and nail-strip garage, four tags so the estimate can bill four labour
    rates. Those are one skin to a roofer and must stay one skin here. Without the field this
    is the tag comparison it has always been.
    """
    if material_ref is None:
        return None
    material = model.plan.library.material(material_ref)
    return (material.skin_family if material is not None and material.skin_family
            else material_ref)


class MitredSpan(NamedTuple):
    """A trim piece's run after the rake corners are resolved."""

    p0: tuple[float, float]
    z0_m: float
    p1: tuple[float, float]
    z1_m: float


def mitred_span(
    run: EdgeRun, outer_inboard_m: float, inner_inboard_m: float
) -> MitredSpan | None:
    """Cut a trim piece's run back so the eave and rake runs tile the corner exactly once.

    ``outer_inboard_m`` / ``inner_inboard_m`` are the piece's own faces as distances *inboard*
    of the footprint edge (a board hung outboard of the edge has negative values). At each of
    the four corners the eave piece and the rake piece cross in a square: left alone both
    solids claim it, which is the doubled trim at every rake corner.

    A true compound miter is a 45° end cut, and the lightweight member IR is a box with
    square ends — it cannot carry one. So the corner is resolved as the lap the miter would
    otherwise hide: the eave run is cut back to *its own outer face* and the rake run stops at
    the eave piece's *inner face*, which tiles the square once, with no overlap and no gap.
    Returns ``None`` when the cuts consume the whole run.
    """
    shift = outer_inboard_m if run.is_eave else inner_inboard_m
    return cut_span(run, shift if run.corner_at_p0 else 0.0,
                    shift if run.corner_at_p1 else 0.0)


def cut_span(run: EdgeRun, start: float, end: float) -> MitredSpan | None:
    """``run`` cut back ``start`` from ``p0`` and ``end`` from ``p1``; ``None`` if consumed."""
    dx, dy = run.p1[0] - run.p0[0], run.p1[1] - run.p0[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return None
    if start + end >= length - CLOSURE_TOLERANCE_M:
        return None
    t0, t1 = start / length, 1.0 - end / length

    def at(fraction: float) -> tuple[tuple[float, float], float]:
        return ((run.p0[0] + dx * fraction, run.p0[1] + dy * fraction),
                run.z0_m + (run.z1_m - run.z0_m) * fraction)

    (p0, z0), (p1, z1) = at(t0), at(t1)
    return MitredSpan(p0, z0, p1, z1)
