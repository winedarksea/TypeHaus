"""Model-wide framing interference check.

A regression guard, not an engineering calc: two wood members that share plan area
*and* interpenetrate vertically are almost always an elevation-arithmetic bug (a beam
topped at the joist datum, a post left too tall), not an intended joint. A proper
bearing/stacking joint has ~zero z-overlap; a side/face abutment has ~zero shared
area. Requiring *both* a real z-overlap and a real shared area is the core
false-positive defense.

WARN, not ERROR: it is a new geometric heuristic, matches the STRUCTURAL-tier
"advisory, not engineering" convention, and must not break ``haus build``/CI on a
tight-but-legal joint. Suppress per-check via ``Preferences.suppressed``.
"""

from __future__ import annotations

import math

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural._interference_geom import (
    _TOL_AREA,
    _Candidate,
    _point_on_segment,
    bevel_cut_stud,
    framing_candidates,
)
from typehaus.checks.structural._rafter_seat import (
    grade_seat,
    record_failed_seat,
    roof_and_wall_top,
    seat_findings,
    wall_readings,
)
from typehaus.findings import Finding, Result, Severity, not_applicable, passed
from typehaus.model.layer_functions import values_where
from typehaus.quantities import inch
from typehaus.resolve.framing.truss_wall import TRUSS_CATEGORIES

# Horizontal plate categories: a wall's bottom/top/raked top plates.
_PLATE_KINDS = frozenset({"plate", "raked_plate"})
# Vertical wall members a piece of blocking legitimately nails into.
_STUD_KINDS = frozenset({"stud", "corner", "king", "jack", "cripple"})
# Stair carriage/infill categories, and the members a stair frame bears on or butts.
_STAIR_HOUSED = frozenset({"tread", "winder", "riser"})
# ``partition`` (the U-stair well wall between the up/down runs), ``newel`` (the winder
# newel every winder's narrow end converges on) and ``hanger`` (the ledger let into a
# concrete foundation wall that carries a basement stringer) are stair carriage members:
# they share volume with the treads/stringers/landing by design.
# Stud kinds and wall plates stay cleared: stair members are laid out to the host wall's
# axis, inside its stud cavity (defect D3 in plans/TODO.md), which must be fixed first.
# ``sill`` joins them for the same D3 offset: a rough opening's sill is wall framing on the
# same centreline (test_stair_past_a_rough_opening_sill_is_not_a_clash).
# ``column`` is here for the same reason ``newel`` is: a post authored under a landing
# corner carries it, and the landing rims/joists it carries are laid out to the corner
# point, so the post's 3 1/2" section and the rim that lands on it necessarily share plan.
_STAIR_SUPPORT = frozenset({"stringer", "landing", "landing_framing", "plate",
                            "raked_plate", "joist", "blocking", "trimmer", "header", "sill",
                            "partition", "newel", "hanger", "column"}) | _STUD_KINDS
# The stair members that are *carried* rather than carrying. Kept as its own set (instead
# of a literal beside the rule) so ``{"newel", "header"}`` — the newel/header lap at the
# turn corners, which overlap in z by design — resolves here rather than falling through
# to the floor-opening header rule below and firing.
_STAIR_BORNE = frozenset({"stringer", "landing", "landing_framing", "newel"})
# Wall/roof framing that legitimately interpenetrates where two walls meet at a junction
# (studs, plates, headers, T-backing blocking, and the rafters/ridge landing on a gable).
_JUNCTION_FRAMING = (_STUD_KINDS | _PLATE_KINDS
                     | frozenset({"header", "blocking", "rafter", "ridge_beam"}))
# A shop-fabricated roof truss. It is now ONE member per truss
# (``resolve/framing/roof_gable.truss_member``), so this set no longer names the chords,
# webs and heel it used to: those were the *inside* of the truss, and the pairs they made
# with each other at the panel points do not exist any more.
#
# What the single member brings instead is an ENVELOPE — bearing to bearing, plate top to
# ridge — and everything the fabricator builds inside it (chords, webs, and the gable end's
# plated verticals) is now *inside* that one member rather than beside it, so there is
# nothing left here to excuse against it but the wall top it bears on.
_TRUSS_KINDS = frozenset({"roof_truss"})
# Non-structural envelope skin and trim emitted at the roof edge (resolve/roof_edge.py +
# resolve/roof_trim.py): the sheathing/rainscreen/cladding band carrying a wall past its
# plate to the roof underside, and the fascia/soffit/gutter/ridge-cap/corner-trim hung off
# the roof edge. These are sheet goods and trim boards *fastened over* framing — shared
# volume with the member they nail to, or with each other where an eave and a rake miter,
# is the fastening. None of them carries load, so none of them can be the
# elevation-arithmetic bug this check exists to catch.
# "insulation"/"membrane"/"airgap" appear only as closure-band layers (a wall stack like the
# catlin siding carries foam, a vent gap and a WRB outboard of its sheathing), never as
# framing members. "airgap" belongs here because a wall stack can author the vent cavity as
# a layer of its own rather than as the unused outer inch of a furring band: the 1/2" gap
# band mitres at an outside corner like every other skin layer, and at a corner where two
# such bands meet they can share a fraction of a square inch of plan — an air gap
# overlapping an air gap, which is not a bug about wood.
# "ridge_cap", "ridge_closure" (Z-closure, Profile Vent, end closure), "corner_trim", "drip_edge"
# (the formed piece over the deck edge) and "gutter" (the three-band channel) are pure trim.
# "strapping" is the member category ``resolve/framing/furring.py`` actually mints for a
# FURRING layer's batten grid ("furring" beside it is the layer *function*, and was the
# category before that module existed). It belongs here for the reason the paragraph above
# gives and no other: a batten is a nailer fastened over whatever it lands on — including,
# at a junction, the top plate of the wall the lined wall tees into — and it carries no
# load, so it cannot be the elevation-arithmetic bug this check exists to catch. Without it
# a liner strapping run against neighbouring plates reads as a clash of a fraction of a
# square inch in plan, at every crossing.
# The truss-wall pieces (``resolve/framing/truss_wall.py``) join them for the identical
# reason, one detail further out. A block, a tab, the head/sill ladder and the window buck
# all live OUTBOARD of the sheathing, in the same band a rainscreen's strapping occupies:
# the block is screwed to the sheathing over a stud, the tab is a plywood offcut
# lapping two of them, the ladder is fitted between outriggers to carry a window flange, and
# the buck is 3/8" ply lining a rough opening. None of them carries structural load. What
# they do share plan with is a floor truss or an eave web stiffener laid out to the host
# wall's *axis* rather than its finished face — defect D3 in plans/TODO.md, the same offset
# that already clears every stud and plate below — so a contact there reports that datum, not
# the elevation-arithmetic bug this check exists to catch.
_ENVELOPE_SKIN_KINDS = values_where(interference_skin=True) | frozenset({
    "strapping", "fascia", "soffit", "gutter", "ridge_cap", "ridge_closure", "corner_trim",
    "drip_edge", "stair_soffit"}) \
    | TRUSS_CATEGORIES
# Rake framing (roof_gable.py): outlookers run over the dropped gable truss to the barge.
_RAKE_KINDS = frozenset({"outlooker", "barge_rafter"})
_WALL_TOP_KINDS = _PLATE_KINDS | _STUD_KINDS
# A rough opening's jamb pack and header: never part of a corner or tee pack.
_OPENING_PACK = frozenset({"king", "jack", "header"})


def _intended_framing_joint(a: _Candidate, b: _Candidate) -> bool:
    """Intended wood joinery the lightweight member IR cannot express as clean geometry.

    The interference check exists to catch *elevation-arithmetic* bugs — a post left too
    tall, a beam topped at the joist datum. These joints are correct-by-design but still
    read as shared-volume because the IR carries no birdsmouth notch, no half-lap, and no
    glue line:

    * **eave web stiffener bonded to its own rafter** — the ``bearing_stiffener`` is glued
      to the I-joist rafter's web (same ``parent_uid``); shared volume is the point.
    * **top/bottom plates lapping at a corner or tee** — plates of *different* walls lap
      by convention (one runs through, the neighbour laps over). A same-wall plate overlap
      is a genuine stacking bug and is deliberately *not* cleared here.
    * **blocking nailed into its own wall's studs** — solid/ladder/fire blocking (incl. the
      T-backing ladder and in-line stud blocking) is fastened face-to-face into the studs of
      the *same* element; the box IR renders that nailing as a small shared volume.
    * **stair treads bearing on their stringers** — a tread is housed in / cleated to the
      stringers it spans between; the notch/bearing is intended joinery, not a clash.
    * **a stair's wall ledger at the head of its flight** — the flight lands on the floor
      opening's edge, so the hanger let into the shaft wall and the trimmer closing that
      edge occupy the same corner.
    """
    kinds = {a.kind, b.kind}
    same_parent = a.parent == b.parent
    # Envelope skin/trim fastened over framing (see _ENVELOPE_SKIN_KINDS) — never load-bearing.
    if kinds & _ENVELOPE_SKIN_KINDS:
        return True
    # Rake framing meeting the truss it drops for, the barge rafter it lands on, or the
    # gable studs beneath it.
    if kinds & _RAKE_KINDS and kinds <= (_RAKE_KINDS | _TRUSS_KINDS | _STUD_KINDS):
        return True
    # A rafter roof's ladder over its dropped end rafter (``roof_rakes``).
    if kinds & _RAKE_KINDS and kinds <= (_RAKE_KINDS | {"rafter"}) and same_parent:
        return True
    # A rafter/ridge against a wall top is NOT cleared here: ``_rafter_seat.grade_seat``
    # grades it in the caller (a birdsmouth only where the seat geometry holds).
    wall_top_kinds = _WALL_TOP_KINDS
    # A fabricated truss bearing on its wall top plate: the box IR carries no heel seat.
    if kinds & _TRUSS_KINDS and kinds & wall_top_kinds:
        return True
    # eave web stiffener bonded to its own rafter.
    if "bearing_stiffener" in kinds and "rafter" in kinds and same_parent:
        return True
    # The same stiffener standing on the wall top its rafter seats on (APA D710 beveled
    # bearing stiffener): with the tails plumb-cut at the stud face, the end rafters'
    # stiffeners stand against the raked gable plates they run beside — the same bearing
    # joint the rafter clause above clears, transferred through the web.
    if "bearing_stiffener" in kinds and kinds & wall_top_kinds:
        return True
    # cross-wall plate lap at an L corner or T junction.
    if a.kind in _PLATE_KINDS and b.kind in _PLATE_KINDS and not same_parent:
        return True
    # blocking fastened into studs/plates (its own wall, or the intersecting wall a T-backing
    # ladder backs), or a backer wholly inside its own I-joist's flanges, in the web recess.
    if "blocking" in kinds and (kinds - {"blocking"}) <= (_STUD_KINDS | _PLATE_KINDS):
        return True
    block, host = (a, b) if a.kind == "blocking" else (b, a)
    if kinds == {"blocking", "joist"} and same_parent and host.poly.buffer(1e-6).contains(
            block.poly):
        return True
    # Stair joinery: treads/winders are housed in / land on the stair frame, and a stringer
    # (or landing) bears on the plates, joists, and studs that carry the flight. All are
    # intended notch/bearing joints, not clashes.
    if kinds & _STAIR_HOUSED and (kinds - _STAIR_HOUSED) <= _STAIR_SUPPORT:
        return True
    if kinds & _STAIR_BORNE and (kinds - _STAIR_BORNE) <= _STAIR_SUPPORT:
        return True
    # Two ledger/hanger bands of the same stair lapping at a landing-platform corner.
    if kinds == {"hanger"} and same_parent:
        return True
    # A strongback through its own truss field's web openings (resolve/floor_strongbacks.py).
    if "strongback" in kinds and kinds <= {"strongback", "joist", "sister_joist"} and same_parent:
        return True
    # A stair's wall ledger meeting the floor-opening framing at the head of its flight.
    # The flight arrives *at* the opening edge, so the ledger let into the shaft wall and
    # the trimmer/header closing that edge share the corner by construction — they are one
    # fastened joint, and the box IR carries neither the let-in nor the hanger's flange.
    # Only ``hanger`` triggers it, and only against opening/deck framing: a stringer or a
    # landing left too tall against a trimmer is still reported, by the rules above.
    if "hanger" in kinds and (kinds - {"hanger"}) <= {"trimmer", "header", "joist", "rim"}:
        return True
    # A beam passing THROUGH a deck's rim: the rim is built in pieces butted either side of
    # it (the north entry's garage-landing carriers through a door's RO), but the IR emits
    # one rim member, so it reads as a crossing.
    # Scoped so it cannot mask an elevation bug: only these two kinds, only across different
    # parents, and only where the beam genuinely passes through rather than dying into the
    # rim (a beam ENDING on a rim is already ``_butt_joint``'s clause, and a beam left too
    # long so that its tip buries in a rim is still reported, because its endpoint is then
    # inside the rim's footprint).
    if kinds == {"rim", "beam"} and not same_parent:
        from shapely.geometry import Point

        beam, rim = (a, b) if a.kind == "beam" else (b, a)
        if not any(rim.poly.covers(Point(pt)) for pt in beam.seg):
            return True
    # Cut joists / trimmers bearing on a floor-opening header (the header carries them). A
    # wall header in its OWN raked plate is a head through the rake, not that joint.
    return ("header" in kinds
            and (kinds - {"header"}) <= {"joist", "trimmer", "plate", "raked_plate"}
            and not ("raked_plate" in kinds and same_parent)) or bevel_cut_stud(a, b)


def _within_wall_pairs(plan) -> set[tuple[str, str]]:
    """``(post tag, wall uid)`` pairs the author declared with ``Post.within_wall``.

    A timber standing in a wall's stud line (the suite's tudor posts) has the
    plates and studs cut around it — joinery the box IR cannot express, so the post reads
    as sharing volume with that wall's framing for its whole height. The clearance is
    authored, never guessed: only the named wall's members are cleared, so the same post
    left too tall against a beam, or crashing a wall it never named, is still reported.
    """
    from typehaus.model.elements import Wall
    from typehaus.resolve.framing.posts import posts_by_wall

    if plan is None:
        return set()
    wall_uid = {el.tag: el.uid for el in plan.all_elements() if isinstance(el, Wall)}
    return {(post.tag, wall_uid[tag]) for tag, posts in posts_by_wall(plan).items()
            if tag in wall_uid for post in posts}


def _hung_pairs(plan) -> set[frozenset[str]]:
    """Tag pairs an author declared joined by a hanger, from ``Connector.connects``.

    A hanger has no geometry. The part is a steel saddle whose flange stands on the face of
    the carrying member, so the carried member's END stops at that face — but the model
    carries the beam to the joint it was authored at, and a hanger cannot push it back. The
    two therefore read as sharing volume however correct the connection is, and re-pointing
    ``bearing_refs`` does nothing about it: ``bearing_refs`` is a statement about load path,
    not about where the wood stops.

    Same shape as :func:`_within_wall_pairs` and :func:`_flush_framed_pairs`, and the
    module's rule holds — **the clearance is authored, never guessed**. Only the two tags a
    ``Connector`` actually names are cleared against each other, so the same beam left too
    long against a column it never named is still reported.
    """
    from typehaus.model.enums import ConnectorKind
    from typehaus.model.structure import Connector

    if plan is None:
        return set()
    hung = {ConnectorKind.JOIST_HANGER, ConnectorKind.POST_CAP}
    out: set[frozenset[str]] = set()
    for element in plan.all_elements():
        if not isinstance(element, Connector) or element.kind not in hung:
            continue
        tags = [tag for tag in (element.connects or ()) if tag]
        for index, first in enumerate(tags):
            for second in tags[index + 1:]:
                out.add(frozenset((first, second)))
    return out


def _hung_from(a: _Candidate, b: _Candidate, hung: set[frozenset[str]]) -> bool:
    """True where a Connector names both of these members as the joint it makes."""
    return frozenset((a.label, b.label)) in hung


def _column_within_wall(a: _Candidate, b: _Candidate,
                        within_pairs: set[tuple[str, str]]) -> bool:
    """True for a column standing inside the one wall its author placed it within."""
    for column, member in ((a, b), (b, a)):
        if column.kind == "column" and (column.label, member.parent) in within_pairs:
            return True
    return False


#: Deck stock that hangs IN a beam rather than on top of it, where the author has pinned
#: the beam flush. A joist and its sister run the field; a trimmer and a header frame an
#: opening in that same field, out of the same stock and into the same hangers.
_FLUSH_HUNG_KINDS = ("joist", "sister_joist", "trimmer", "header")


def _flush_framed_pairs(plan) -> set[tuple[str, str]]:
    """``(floor uid, beam tag)`` pairs the author declared as flush-framed.

    A joist normally *sits on* its beam and the two share no volume, which is why
    ``_butt_joint`` refuses to clear a joist against a beam: a beam topped at the joist datum
    is the elevation bug this check exists to catch. But a low deck cannot afford to stack —
    a beam under its joists doubles the framing depth, and at grade that puts the beam in a
    trench. There the joists hang flush in the beam, in hangers, exactly as they hang in a
    floor-opening header (which this check already clears by kind).

    The distinction is authored, never guessed: the resolver only ever produces a flush beam
    from an explicit ``Beam.top_elevation``. So the pair is cleared only where the deck names
    the beam as bearing *and* the beam's top is pinned by hand. A beam left to the derived
    datum arithmetic is still policed exactly as before.

    A ``FloorOpening``'s ``bearing_refs`` count for the same reason its header does. A joist
    cut at an opening edge, and the doubled trimmer that runs along it, land in hangers on
    whatever carries that edge — a wall plate, or a beam. Reading only ``joists.bearing_refs``
    here meant the beam under an opening edge had to be added THERE to clear the check, and
    that field is global to the deck: ``resolve/floors.py`` cuts every joist line on the
    storey at every one of its axes. Naming a beam to silence a clash would splice thirty
    joists over rooms that have nothing under them. The opening already declares the beam;
    this reads that declaration instead.
    """
    from typehaus.model.floors import FloorOpening, FloorSystem
    from typehaus.model.structure import Beam

    if plan is None:  # geometry-only fixtures pass a bare model, with no authored plan
        return set()
    pinned = {el.tag for el in plan.all_elements()
              if isinstance(el, Beam) and el.top_elevation is not None}
    openings = {el.tag: el for el in plan.all_elements()
                if isinstance(el, FloorOpening)}
    pairs: set[tuple[str, str]] = set()
    for el in plan.all_elements():
        if not isinstance(el, FloorSystem):
            continue
        refs = list(el.joists.bearing_refs)
        for tag in el.openings:
            opening = openings.get(tag)
            if opening is not None:
                refs.extend(opening.bearing_refs)
        pairs.update((el.uid, ref) for ref in refs if ref in pinned)
    return pairs


def _flush_framed_into_beam(a: _Candidate, b: _Candidate,
                            flush_pairs: set[tuple[str, str]]) -> bool:
    """True for a joist of a deck hung flush into one of that deck's own pinned beams.

    ``sister_joist`` counts as a joist here: a reinforcing ply is the same stock in the same
    hanger as the line it doubles, so it hangs flush wherever that line does. So do
    ``trimmer`` and ``header``: both are the deck's own stock framing an opening, and both
    die into whatever carries that opening's edge — which is the beam this pair names.
    """
    for joist, beam in ((a, b), (b, a)):
        if joist.kind in _FLUSH_HUNG_KINDS and beam.kind == "beam" \
                and (joist.parent, beam.label) in flush_pairs:
            return True
    return False


def _butt_joint(a: _Candidate, b: _Candidate, tol: float) -> bool:
    """Intended joinery: an endpoint of one member lands on the other's axis.

    Gated by kind so it clears *intended* coplanar/bearing joints without masking the
    bug this check exists for. A joist bearing on a beam is *also* geometrically an
    endpoint-on-axis, but its elevation is what we police — so a beam is never a valid
    partner here. Cleared cases: a joist end butting a rim board (coplanar by design),
    and two wall plates lapping where their walls meet at an L/T (the bottom/top plates of
    a branch wall run to the through wall they tee into — the single most common intended
    framing joint, resolved as a lap in real framing).

    **The column clause is GONE, and what replaced it is in the model — 2026-09-15.** A
    column degenerates to a POINT in this test (``_solid_segment`` returns its centroid
    twice), so "an endpoint lands on its axis" was satisfied by any member whose end reached
    the column's CENTRE — which is to say by a member driven halfway into it. A true bearing
    joint has near-zero z-overlap and the ``tol_z`` gate above already clears it without
    help, so what the clause actually cleared was interpenetration, the one bug class this
    module exists for.

    It hid exactly four pairs, all at catlin's north entry: the two seat beams 2 3/4" into
    their 6x6 columns over 6 1/16" of shared height, and ``BM-BW-SCSILL`` 2 3/4" into each
    of the same two over its full 7 1/4". Each is now answered where the answer belongs —
    all four joints hang on an authored HU28-2Z that ``_hung_pairs`` clears BY NAME, and the
    sill was additionally shortened to the column faces, so it no longer overlaps anything.
    A member left too long against a column it never named is reported again."""
    if not (a.kind == "rim" or b.kind == "rim"
            or (a.kind == "plate" and b.kind == "plate")):
        return False
    return (any(_point_on_segment(pt, b.seg[0], b.seg[1], tol) for pt in a.seg)
            or any(_point_on_segment(pt, a.seg[0], a.seg[1], tol) for pt in b.seg))


@check(Tier.STRUCTURAL, "structural.member_interference")
def member_interference(ctx: CheckContext) -> list[Finding]:
    """No two wood framing members should occupy the same volume (advisory)."""
    from shapely.strtree import STRtree

    tol_z = inch(ctx.preferences.framing.interference_tolerance_in).meters
    # Plan points where walls meet. Two studs from *different* walls that share volume this
    # close to a junction are an intended corner/tee stud pack (the perpendicular walls' end
    # studs butt together); the same two studs sharing volume far from any junction would be
    # a genuine wall-overlap bug, which this proximity gate deliberately still reports.
    junction_pts = [j.point for j in getattr(ctx.model, "junctions", ())]
    junction_tol = inch(10.0).meters
    flush_pairs = _flush_framed_pairs(getattr(ctx, "plan", None))
    within_pairs = _within_wall_pairs(getattr(ctx, "plan", None))
    hung_pairs = _hung_pairs(getattr(ctx, "plan", None))

    candidates = framing_candidates(ctx.model)
    walls = wall_readings(ctx.model)
    seats: dict = {}  # failed roof seats, worst per (roof, wall) — see _rafter_seat

    if len(candidates) < 2:
        return [not_applicable("structural.member_interference", "fewer than two wood members")]

    polys = [c.poly for c in candidates]
    tree = STRtree(polys)

    out: list[Finding] = []
    reported: set[frozenset[str]] = set()
    for i, a in enumerate(candidates):
        for j in tree.query(a.poly):
            if j <= i:
                continue
            b = candidates[j]
            key = frozenset({a.label, b.label})
            if key in reported:
                continue
            # Cheap bounding-box reject first; then the precise, slope-aware test below.
            if min(a.z_hi, b.z_hi) - max(a.z_lo, b.z_lo) <= tol_z:
                continue  # bearing/stacking joint — cleared
            inter = a.poly.intersection(b.poly)
            if inter.area <= _TOL_AREA:
                continue  # side/face abutment — cleared
            # Slope-aware vertical overlap, measured at the shared plan region: a raked
            # plate/rafter/ridge whose bounding box spans the whole slope must be compared
            # by its z-band *where the two members actually meet*, not end to end.
            centroid = inter.representative_point()
            pt = (centroid.x, centroid.y)
            a_lo, a_hi = a.zband_at(pt)
            b_lo, b_hi = b.zband_at(pt)
            z_overlap = min(a_hi, b_hi) - max(a_lo, b_lo)
            if z_overlap <= tol_z:
                continue  # bearing/stacking joint at the shared region — cleared
            # Near-equal footprints: laminated plies / doubled trimmers-headers.
            if a.poly.symmetric_difference(b.poly).area < _TOL_AREA:
                continue
            # An endpoint landing on the other's axis: intended butt/T joinery.
            if _butt_joint(a, b, tol_z):
                continue
            # A rafter/ridge on a wall top: graded on its seat geometry, and that is the
            # whole verdict — no later clause may clear it (see _rafter_seat.py).
            roof_pair = roof_and_wall_top(a, b, _WALL_TOP_KINDS)
            if roof_pair is not None:
                verdict = grade_seat(*roof_pair, inter, walls, tol_z)
                record_failed_seat(seats, verdict)
                continue
            # Correct-by-design bearings/laps the box IR cannot express as clean geometry
            # (bonded web stiffener, cross-wall plate lap).
            if _intended_framing_joint(a, b):
                continue
            # A joist hung *flush* into a beam it is authored to bear on — the same joint
            # the floor-opening-header clause above clears, just against a beam.
            if _flush_framed_into_beam(a, b, flush_pairs):
                continue
            # A member an author hung off another with a real, named Connector. A hanger has
            # no geometry, so the carried member still reads as sharing volume with what
            # carries it; only the two tags the Connector names are cleared.
            if _hung_from(a, b, hung_pairs):
                continue
            # A column its author stood *inside* a wall's stud line (Post.within_wall):
            # the plates/studs are cut around it, so shared volume with that one wall's
            # framing is the cut, not an elevation bug.
            if _column_within_wall(a, b, within_pairs):
                continue
            # Cross-wall framing butting together at an L corner or T junction: perpendicular
            # walls' studs/plates lap, and a gable's rake plate/rafters/ridge meet there. A
            # same-wall overlap, one far from any junction, or a rough opening's pack
            # running into the other wall's studs (never part of a corner) is still reported.
            if (a.parent != b.parent
                    and a.kind in _JUNCTION_FRAMING and b.kind in _JUNCTION_FRAMING
                    and not any(x.kind in _OPENING_PACK and y.kind in _STUD_KINDS
                                for x, y in ((a, b), (b, a)))
                    and any(math.hypot(pt[0] - jx, pt[1] - jy) <= junction_tol
                            for jx, jy in junction_pts)):
                continue
            reported.add(key)
            out.append(Finding(
                severity=Severity.WARN,
                check_id="structural.member_interference",
                message=(f"[advisory, not engineering] framing members {a.label} and "
                         f"{b.label} interpenetrate: {inter.area:.4f} m² shared in plan, "
                         f"{z_overlap:.3f} m vertical overlap"),
                element_tags=(a.label, b.label),
                fix_hint=("wood should stack post → beam → joist, not overlap; same-wall "
                          "stud clashes come from the exclusion bands in "
                          "resolve/framing/openings.py, station layout from "
                          "resolve/framing/solver.py"),
                result=Result.FAIL,
            ))
    out.extend(seat_findings(ctx, seats, "structural.member_interference"))
    return out or [passed("structural.member_interference", f"{len(candidates)} members clear")]

