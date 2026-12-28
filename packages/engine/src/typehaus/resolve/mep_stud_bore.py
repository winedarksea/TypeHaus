"""IRC R602.6 on a hole through a stud: how big, and how near the stud's edge.

Split out of ``mep_bores.py``, which re-exports it. ``mep_stud_crossing`` measures where the
hole is; ``houses/catlin/notes/framing_bore_limits.md`` §1 and §17 are the hand-worked oracle.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from typehaus.quantities import M_PER_IN
from typehaus.resolve.mep_bore_verdict import BoreVerdict

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.mep_bore_geometry import MemberCut

#: R602.6: fractions of the stud's DEPTH (its 5 1/2" dimension on a 2x6 wall).
STUD_NOTCH_BEARING = 0.25
STUD_BORE_BEARING = 0.40
STUD_NOTCH_NONBEARING = 0.40
STUD_BORE_NONBEARING = 0.60
#: R602.6: a doubled stud may be bored to 60%, **and no more than two successive** doubled
#: studs may be so bored. The count is the caller's to track; this module states the limit.
STUD_BORE_DOUBLED = 0.60
STUD_BORE_DOUBLED_MAX_SUCCESSIVE = 2
#: R602.6: the edge of a bore or notch stays 5/8" from the edge of the stud.
STUD_EDGE_CLEAR_IN = 0.625
#: Not code: R602.6 is written about a stud running floor to plate. A member shorter than
#: twice its depth (a cripple over a header) is a block, and a bore in it is UNKNOWN.
STUD_MIN_LENGTH_DEPTHS = 2.0
#: IRC P2603.2.1: concealed pipe nearer than this to a member's edge takes a 16 ga shield plate.
SHIELD_PLATE_CLEAR_IN = 1.25

#: Section shapes no code table governs. A verdict about one of these is UNKNOWN, always.
ENGINEERED_SHAPES = frozenset({"i_joist", "floor_truss", "roof_truss"})

#: Products whose section resolves as a plain rectangle and which R502.8 still does not
#: govern. ``cross_section`` reads ``1.75x11.875 LVL`` as a ``rect``, because for framing
#: geometry it IS one — but a laminated veneer member is cut to Weyerhaeuser's chart and
#: applying a solid-sawn table to it is exactly the mistake this module refuses to make.
#: Matched on the profile string, which is where the product name lives.
ENGINEERED_MARKERS = ("lvl", "lsl", "psl", "glulam", "i-joist", "truss", "rim")


def engineered_member(section: Any, profile: str, what: str) -> BoreVerdict | None:
    if section is None:
        return BoreVerdict(None, what, 0.0, None,
                           f"{profile!r} resolves no cross-section, so nothing can be "
                           "measured against it")
    text = profile.lower()
    if (section.shape in ENGINEERED_SHAPES
            or any(marker in text for marker in ENGINEERED_MARKERS)):
        return BoreVerdict(
            None, what, 0.0, None,
            f"{profile} is an engineered member: it is cut to the fabricator's chart and "
            "no IRC table describes it. This engine does not hold that chart, and a "
            "generic 'open webs are borable' is not evidence that THIS hole is",
            remedy="get the hole's diameter and its allowable zone along the span from the "
                   "manufacturer's literature and author it")
    return None


#: A stud's narrow face.
FACE_IN = 1.5


def stud_bore(profile: str, diameter_in: float, *, bearing: bool = True,
              doubled: bool = False, length_in: float | None = None,
              offset_in: float | None = 0.0, in_band: bool = False,
              notch_in: float | None = None) -> BoreVerdict:
    """IRC R602.6 on a bored hole through a stud.

    ``bearing`` is the wall's own property and the caller must know it: the difference
    between 40% and 60% of a 2x6 is nearly an inch of pipe, which is the whole question for
    a 2" branch.

    ``length_in`` is the member's own length. Under ``STUD_MIN_LENGTH_DEPTHS`` depths it is
    UNKNOWN, never graded: the depth rules would PASS a 4" hole in a 6.56" cripple that
    leaves two 1.28" slivers, and nothing published governs a block that short.

    ``offset_in`` is how far the hole's centre stands off the stud's across its depth
    (``mep_stud_crossing``; an angled run's counts what the angle adds). 0 is centred; ``None``
    says it could not be measured, and a hole that passes everything else is then UNKNOWN.

    ``in_band``: the run stays between the wall's framing faces, so where it breaks out of this
    stud's edge (the other row of a staggered wall) the cut is a notch and R602.6's notch depth
    governs. Out of band the pipe stands proud of the framing, and that is never a pass.
    ``notch_in`` is that cut's measured depth, which an angled run makes deeper than its offset
    says; without it the run is read as square to the stud.
    """
    from typehaus.resolve.framing.profiles import cross_section

    section = cross_section(profile)
    engineered = engineered_member(section, profile, "bore")
    if engineered is not None:
        return engineered
    # A stud's DEPTH is the wall's thickness dimension — the 5 1/2" of a 2x6 — and that is
    # what R602.6's percentages are of. `cross_section` puts the larger face in depth_m.
    depth_in = max(section.depth_m, section.width_m) / M_PER_IN
    if diameter_in >= depth_in - 1e-9:
        # **Wider than the stud: this is not a bore at all.** A 6" duct does not go
        # THROUGH a 2x6, it goes through a framed opening with a header over it, and
        # R602.6 has nothing to say about that — the section is about holes drilled in
        # members that stay whole. Reporting "a 6" bore exceeds 60% of 5 1/2"" is
        # arithmetic about a hole nobody would drill. Nothing in this engine grades a
        # header over a duct penetration, so the honest answer is UNKNOWN and the reason.
        return BoreVerdict(
            None, "bore", diameter_in, None,
            f'a {diameter_in:.2f}" penetration is wider than the {depth_in:.2f}" depth of '
            f"a {profile}, so it is a framed opening with a header over it and not a bore. "
            "IRC R602.6 governs holes drilled in members that stay whole and does not "
            "reach this; where a header resolves, `mep.run_through_header` names what the "
            "run passes and why no table grades it",
            remedy="draw the opening and its header, or take the run through a floor bay "
                   "instead of across the wall")
    if length_in is not None and length_in < STUD_MIN_LENGTH_DEPTHS * depth_in - 1e-9:
        return BoreVerdict(
            None, "bore", diameter_in, None,
            f'a {diameter_in:.2f}" bore through a {length_in:.2f}" {profile} leaves '
            f'{max(0.0, length_in - diameter_in):.2f}" of wood along it: the member is '
            f'shorter than {STUD_MIN_LENGTH_DEPTHS:g} x its {depth_in:.2f}" depth = '
            f'{STUD_MIN_LENGTH_DEPTHS * depth_in:.2f}", a block rather than a stud. IRC '
            "R602.6 is written about a stud running floor to plate and publishes nothing "
            "for this",
            remedy="take the run through a full-height stud, or have the hole in this "
                   "block designed and author it")
    fraction = (STUD_BORE_DOUBLED if doubled
                else STUD_BORE_BEARING if bearing else STUD_BORE_NONBEARING)
    limit = depth_in * fraction
    edge = (depth_in - diameter_in) / 2.0 - abs(offset_in or 0.0)
    deep = min(depth_in, diameter_in + edge if notch_in is None else notch_in)
    label = ("a doubled stud" if doubled
             else "a bearing-wall stud" if bearing else "a non-bearing stud")
    extra = (f"; no more than {STUD_BORE_DOUBLED_MAX_SUCCESSIVE} successive doubled studs "
             "may be bored to this" if doubled else "")
    if edge < 0.0 and in_band and not doubled:
        share = STUD_NOTCH_BEARING if bearing else STUD_NOTCH_NONBEARING
        most = depth_in * share
        return BoreVerdict(
            deep <= most + 1e-9, "bore", deep, most,
            f'IRC R602.6: the {diameter_in:.2f}" run breaks out of the edge of {label} '
            f'({profile}) inside the wall, a {deep:.2f}" deep notch against the {share:.0%} = '
            f'{most:.2f}" a notch may take',
            remedy=None if deep <= most + 1e-9 else "move the run toward the stud's other row",
            margin_in=most - deep)
    if diameter_in > limit + 1e-9:
        return BoreVerdict(False, "bore", diameter_in, limit,
                           f"IRC R602.6: a bore in {label} ({profile}) may not exceed "
                           f'{fraction:.0%} of {depth_in:.2f}" = {limit:.2f}" and this is '
                           f'{diameter_in:.2f}"{extra}',
                           remedy=None if bearing else "none needed on a non-bearing wall "
                                                       "beyond moving the run to a clear bay",
                           margin_in=min(limit - diameter_in, edge - STUD_EDGE_CLEAR_IN))
    if edge < STUD_EDGE_CLEAR_IN - 1e-9:
        off = f', {abs(offset_in):.2f}" off the stud\'s centre,' if offset_in else ""
        left = (f"leaves {max(0.0, edge):.3f}\"" if edge > 1e-9 else
                f'breaks out of its edge, a {deep:.2f}" deep '
                "notch with the run standing out of the framing")
        return BoreVerdict(False, "bore", edge, STUD_EDGE_CLEAR_IN,
                           f'IRC R602.6: 5/8" of stud must remain either side of a bore in '
                           f'a {profile} and this {diameter_in:.2f}" one{off} {left}',
                           margin_in=edge - STUD_EDGE_CLEAR_IN)
    if offset_in is None:
        return BoreVerdict(
            None, "bore", diameter_in, limit,
            f'IRC R602.6: a {diameter_in:.2f}" bore fits {label} ({profile}) if it is centred, '
            "but which way the stud faces is not known, so the wood left at its edge is not "
            "measured", remedy="give the stud its direction in the wall")
    side = "either side" if abs(offset_in) < 0.005 else "at the nearer edge"
    plate = (f' Under {SHIELD_PLATE_CLEAR_IN:g}" there, so concealed pipe takes a steel shield '
             "plate over the hole (IRC P2603.2.1, or the plumbing code's own distance)"
             if edge < SHIELD_PLATE_CLEAR_IN - 1e-9 else "")
    return BoreVerdict(True, "bore", diameter_in, limit,
                       f'IRC R602.6: {diameter_in:.2f}" through {label} ({profile}), '
                       f'against the {fraction:.0%} = {limit:.2f}" limit, {edge:.3f}" of '
                       f"stud {side}{extra}{plate and '.' + plate}",
                       margin_in=min(limit - diameter_in, edge - STUD_EDGE_CLEAR_IN))


def stud_cut(cut: MemberCut, *, bearing: bool) -> BoreVerdict:
    """One resolved crossing of a stud, graded at where the run really passes through it.

    A run across the wall through a stud, or standing up inside one, is not a bore: the hole
    runs the length or the depth of a 1 1/2" face and no diameter of pipe leaves 5/8" beside it.
    """
    from typehaus.resolve.framing.profiles import cross_section

    crossing, height_in = cut.crossing, cut.member_height_m / M_PER_IN or None
    if crossing is not None and crossing.manner == "touch":
        return BoreVerdict(True, "bore", 0.0, None,
                           f"the run only touches the {cut.profile}'s face: within the 1/8\" "
                           "drawing tolerance, nothing is cut")
    verdict = stud_bore(cut.profile, cut.diameter_in, bearing=bearing, length_in=height_in,
                        offset_in=None if crossing is None else crossing.offset_in,
                        in_band=crossing is not None and crossing.in_band,
                        notch_in=None if crossing is None else crossing.notch_in)
    if crossing is None or crossing.manner == "bore":
        return verdict
    section = cross_section(cut.profile)
    if crossing.manner == "face" and section is not None \
            and cut.diameter_in >= section.depth_m / M_PER_IN - 1e-9:
        return verdict  # wider than the stud: an opening nobody drew, as ``stud_bore`` says
    how = ("goes through the stud's narrow face, across the wall" if crossing.manner == "face"
           else "stands inside the stud, a slot up its length")
    return BoreVerdict(
        False, "bore", cut.diameter_in, None,
        f'the {cut.diameter_in:.2f}" run {how}: IRC R602.6 bores a stud through its side with '
        f'5/8" left at each edge, and the {FACE_IN:g}" face cannot keep that',
        remedy="move the run into the stud bay beside it",
        margin_in=-cut.diameter_in)
