"""Where a post standing *inside* a wall interrupts that wall's plates and studs.

``Post.within_wall`` has promised this since it was written — *"the framer cuts the plates
and studs around such a post"* — and no geometry code honoured it. A 6x6 canopy column
standing in the breezeway screen panel had all three of that panel's plate courses running
straight through it. In the building the 2x4 panel infills against the column faces; here
the plates and the column simply occupied the same cubic foot.

Two things come out of a post, and they are the two halves of this leaf, exactly as
``framing/carriers.py`` splits a carrier bay:

* **A band.** The post's plan outline, projected onto the wall axis, *unwidened* — the
  plate is cut flush at the post face, which is where the framer cuts it.
* **A keepout.** The same band widened by half a stud face, because ``in_exclusion`` tests
  a stud's *centreline* and an unwidened band would leave a module stud half-buried in the
  column. Same reasoning, and the same allowance, as ``carrier_keepouts``.

**There is deliberately no z-overlap gate.** ``frame_model`` runs before
``resolve_columns_and_beams``, so a post's resolved z extent does not exist yet, and
re-deriving ``_resolve_post``'s bearing chain here would be a second copy of that
arithmetic. The authored ``height`` is read instead, and a within-wall post reaches one of
two tops: the top of the framing (every plate course is cut, the breezeway screen's 6x6s)
or the underside of the top plates (only the sole plate is cut and the double top plate
runs over it continuous, catlin's tudor timbers in a bearing wall) — ``cuts_top_plates``.
Anything shorter is a named gap (``short_post_findings``), not a silent cut. A post whose
``supported_by`` is the wall it stands in is studs added to that wall: it stands on the sole
plate, which runs on uncut (``stands_on_sole``).

A leaf: it imports ``model``/``quantities``/``resolve`` primitives and is imported by
``framing/solver.py``, never the other way round.
"""

from __future__ import annotations

import math

from typehaus.findings import Finding, Result, Severity
from typehaus.model.plan import PlanModel
from typehaus.model.structure import Post
from typehaus.planmath import distance_point_to_segment
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.profiles import cross_section, post_outline
from typehaus.resolve.geometry import sub, unit

__all__ = ["cuts_top_plates", "post_bands", "post_cut_bands", "post_keepouts",
           "post_extent_m", "posts_by_wall", "short_post_findings", "sole_top_m", "stands_on_sole"]

# How far past the post face a module stud's *centreline* has to stay: half a stud face,
# so the stud's near edge lands on the column face rather than inside it. ``in_exclusion``
# compares a centreline against the band, which is why the widening happens against the
# stud's own thickness at the call site and not against a constant here.
_CENTRELINE_ALLOWANCE = 0.5

# How far a stud-height post may fall short of the underside of the top plates: it stands
# on the subfloor through the cut sole plate, so its base sits up to a sheet above the
# framing base.
_SEAT_TOLERANCE_M = 1.0 * M_PER_IN
_SOLE_M = 1.5 * M_PER_IN


def stands_on_sole(post: Post) -> bool:
    """Whether ``post`` is studs added to its wall, standing on the sole plate with the rest."""
    return post.within_wall is not None and post.supported_by == post.within_wall


def sole_top_m(members) -> float | None:
    """The top of a framed wall's sole plate, or None where it has none."""
    return max((m.z1_m for m in members if m.category == "plate"
                and m.child_key.startswith("plate-bottom")), default=None)


def posts_by_wall(plan: PlanModel) -> dict[str, tuple[Post, ...]]:
    """``{wall_tag: (post, ...)}`` for every post that names a wall it stands inside.

    A plan-only read: no resolved model, no geometry beyond the post's own position and
    section. A post naming a wall tag that does not resolve stays in this dict **unread**,
    the way ``backing_bands`` leaves a band on a typo, so the reference is reported by the
    check that grades it rather than deleted here.

    A within-wall post at a node also stands in every other wall of its storey whose axis
    runs through it (a gable split at the ridge post, a tee at a partition post): each of
    those is cut around it too.
    """
    by_wall: dict[str, list[Post]] = {}
    for storey in plan.storeys:
        elements = plan.storey_elements(storey.tag)
        nodes = {e.tag: e.position.xy_m for e in elements if e.element_kind == "Node"}
        walls = [e for e in elements if e.element_kind == "Wall"]
        for element in elements:
            if not (isinstance(element, Post) and element.within_wall):
                continue
            by_wall.setdefault(element.within_wall, []).append(element)
            reach = cross_section(element.size).width_m / 2.0 + 1e-6
            for wall in walls:
                ends = (nodes.get(wall.start_node), nodes.get(wall.end_node))
                if (wall.tag != element.within_wall and None not in ends
                        and distance_point_to_segment(element.position.xy_m, *ends) <= reach):
                    by_wall.setdefault(wall.tag, []).append(element)
    return {tag: tuple(posts) for tag, posts in by_wall.items()}


def post_bands(posts: tuple[Post, ...], axis_start: tuple[float, float],
               direction: tuple[float, float]) -> tuple[tuple[float, float], ...]:
    """``((centre_m, half_m), ...)`` — each post's footprint projected onto the wall axis.

    **Unwidened.** The band is the post's own face-to-face extent along the wall, because
    that is where the plate is cut: flush to the column. Widening belongs to
    ``post_keepouts``, which serves a different consumer (a stud centreline) with a
    different allowance.

    Projecting the whole plan outline rather than the section's nominal width means a
    rotated post and a round one fall out for free — the outline is the same one
    ``resolve/envelope.py`` extrudes into the column solid.

    The projection is onto ``rw.axis``, not the framing axis. ``band_axis`` translates the
    axis only *perpendicular* to its own direction, so the station along ``direction`` is
    identical either way, and taking the wall axis keeps this module a true leaf with no
    reach into the solver's privates.
    """
    bands: list[tuple[float, float]] = []
    for post in posts:
        stations = [
            (x - axis_start[0]) * direction[0] + (y - axis_start[1]) * direction[1]
            for x, y in post_outline(post.position.xy_m, cross_section(post.size))
        ]
        if not stations:
            continue
        low, high = min(stations), max(stations)
        bands.append(((low + high) / 2.0, (high - low) / 2.0))
    return tuple(sorted(bands))


def post_keepouts(bands: tuple[tuple[float, float], ...],
                  stud_thickness_m: float) -> list[tuple[float, float]]:
    """``bands`` widened by half a stud face, for the module-stud exclusion seam.

    ``in_exclusion`` tests a *centreline*, so a stud whose centre clears the post face by
    less than half its own thickness still lands partly inside the column. The stud face
    dimension is known in ``frame_wall`` and nowhere above it, which is why the widening
    happens there rather than where the bands are computed.
    """
    return [(centre, half + stud_thickness_m * _CENTRELINE_ALLOWANCE)
            for centre, half in bands]


def _reach_m(post: Post) -> float:
    """How far above the wall's framing base the post tops out."""
    return post.height.meters + (_SOLE_M if stands_on_sole(post) else 0.0)


def post_extent_m(post: Post, base_z_m: float) -> tuple[float, float]:
    """The elevations ``post`` stands between, over a wall framed from ``base_z_m``."""
    low = base_z_m + (_SOLE_M if stands_on_sole(post) else 0.0)
    return low, math.inf if post.height is None else base_z_m + _reach_m(post)


def cuts_top_plates(post: Post, framing_height_m: float, top_plates_m: float) -> bool:
    """Whether ``post`` rises through the top plates, so every course is cut around it.

    ``False`` for a post that stops at or under the top plates' underside (``height`` no
    more than the framing height less the top courses, plus a seat's tolerance): only the
    sole plate is cut and the top plate runs over it continuous. A post with no authored
    ``height`` is read as full height, as ``within_wall`` has always promised.
    """
    if post.height is None:
        return True
    return _reach_m(post) > framing_height_m - top_plates_m + _SEAT_TOLERANCE_M


def post_cut_bands(posts: tuple[Post, ...], axis, framing_height_m: float,
                   top_plates_m: float) -> dict[str, tuple[tuple[float, float], ...]]:
    """``frame_wall``'s three post keywords: every post, those that cut the sole plate, and
    those that cut the top courses. Projected on the wall's own axis (→ ``post_bands``)."""
    direction = unit(sub(axis[1], axis[0]))

    def bands(cuts) -> tuple[tuple[float, float], ...]:
        return post_bands(tuple(p for p in posts if cuts(p)), axis[0], direction)

    return {
        "post_bands": bands(lambda p: True),
        "post_sole_bands": bands(lambda p: not stands_on_sole(p)),
        "post_top_bands": bands(lambda p: cuts_top_plates(p, framing_height_m, top_plates_m)),
    }


def short_post_findings(posts: tuple[Post, ...], wall_tag: str,
                        framing_height_m: float, top_plates_m: float = 0.0) -> list[Finding]:
    """WARN for a post that reaches neither the framing top nor the top plates' underside.

    The framing stage cannot yet see a post's resolved z extent (see the module
    docstring), so a partial-height pedestal standing in a stud line is a named gap rather
    than a silent wrong answer: its plates would be cut for a post that only reaches part
    way up. A stud-height post (``cuts_top_plates`` False, within the seat tolerance) is
    one of the two tops and does not warn.

    A post with no authored ``height`` says nothing to contradict, and passes.
    """
    stud_height_m = framing_height_m - top_plates_m - _SEAT_TOLERANCE_M
    findings: list[Finding] = []
    for post in posts:
        if post.height is None:
            continue
        if _reach_m(post) >= framing_height_m - 1e-6:
            continue
        if (top_plates_m and _reach_m(post) >= stud_height_m - 1e-6
                and not cuts_top_plates(post, framing_height_m, top_plates_m)):
            continue
        findings.append(Finding(
            severity=Severity.WARN, check_id="integrity.post_within_wall_short",
            message=(f"post {post.tag} stands inside {wall_tag} but is "
                     f"{post.height.meters / M_PER_IN:.4g}\" tall against "
                     f"{framing_height_m / M_PER_IN:.4g}\" of wall framing"),
            element_tags=(post.tag, wall_tag), result=Result.UNKNOWN,
            fix_hint=("within_wall reads a post as reaching the framing top or the "
                      "underside of the top plates. A partial-height pedestal wants "
                      "framing down onto its cap, which this stage cannot derive: leave "
                      "within_wall unset and report the clash instead")))
    return findings
