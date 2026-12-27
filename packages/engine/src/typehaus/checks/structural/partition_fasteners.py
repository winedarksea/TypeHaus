"""The partition top plate's SDPW spacing, graded against the row Simpson publish.

``takeoff/partition_fasteners.py`` bills the screw that spans an interior partition's 3/4"
deflection gap and says so out loud: *a schedule, not a design*. Simpson do publish a
maximum-SPACING table for this fastener (IAPMO UES ER-192 Table 37; Fastening Systems
Technical Guide C-F-2025TECHSUP pp. 100–101) and reading it is a PRESCRIPTIVE act — a
reviewer opens the document, finds the row, and the question is closed. So this grades the
schedule's own pitch against a ``PublishedSpan`` authored on a wall, through
``checks/structural/published.py``, exactly as ``structural.slab_published_span`` does.

**One group item per screw, top plate and gap column**, keyed by the lowest partition tag in the
group: the row is authored once on that wall, states all three (``PublishedSpan.fastener``,
``top_plate``, ``gap_in``), and is graded against the group's WORST joint. Joints past the design
gap are their own group, since Simpson tabulate them in a separate column.

**The guards the row cannot hold are held here, and every one is answered from the model.**
``PublishedSpan`` carries the two the machinery compares — the maximum spacing itself and
the wall height the row is indexed by — plus the load basis. The rest come out of
``houses/catlin/notes/partition_top_deflection.md`` §7.4, which is the joist maker's half
of the document, and each is answered off the resolved section rather than asserted:

* the **supporting flange** is at least 1-1/8" thick (ER-192's own gate) and the screw's
  minimum penetration lands inside it;
* the **edge distance** from a screw on the member centreline clears 5/8" (TB-206 fn [3]);
* the **end distance** and the **on-centre spacing** clear 6" (TB-206 Table 1's nearest
  published row, 16d common into the wide face of a TJI 110/210/230 flange — a conservative
  stand-in, not a citation);
* the supporting member is a **TJI flange or a floor-truss chord**, never a SIP, a web or a
  plate connector — a wall standing under one is refused by the take-off and never reaches
  a row here;
* and **no Weyerhaeuser spacing row may be cited for this fastener.** TB-206 fn [1] extends
  its nail spacings to screws only within the listed nails' length and root diameter (16d
  common: 3-1/2" x 0.162"), which no SDPW billed here is. So fn [12] hands the question back
  to the fastener maker, and a row quoting Weyerhaeuser is a drift UNKNOWN, not a PASS.

A measured shortfall — a flange too thin, an edge or end distance too short — is a FAIL: it
is a fact about the building. A guard the model cannot answer, or a row citing the wrong
document, is UNKNOWN: the row has stopped describing the building rather than damning it.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.checks.structural.published import graded_against_published
from typehaus.findings import Finding, Result, not_applicable
from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
from typehaus.model.elements import Wall
from typehaus.resolve.partition_fasteners import (
    PartitionTopJoint,
    joint_screw,
    partition_top_joints,
)

_CHECK_ID = "structural.partition_deflection_spacing"

#: ASCE 7-22 §4.3.2 / IBC 1607.16: the minimum lateral load an interior partition is
#: designed for, and the load Simpson's own maximum-spacing table is published at. The two
#: agreeing is why this check can answer the row's load-basis guard at all; a house that
#: ever designs a partition for more than this drifts the row, which is the point.
_PARTITION_LATERAL_PSF = 5.0

#: ER-192's gate on the member a SDPW may be driven into, in inches.
_MIN_FLANGE_IN = 1.125
#: TB-206 fn [3], recommended edge distance on a TJI 230 flange.
_MIN_EDGE_IN = 0.625
#: TB-206 Table 1, 16d common into the wide face of a TJI 110/210/230 flange: the nearest
#: published row, quoted as a conservative stand-in and never as a citation (fn [1] puts
#: this screw outside the table, fn [12] hands it back to Simpson).
_MIN_END_IN = 6.0
_MIN_PITCH_IN = 6.0

_GAP_EPS_IN = 0.01

#: The screw's minimum penetration into the supporting member, past the sleeve
#: (C-F-2025TECHSUP p. 100; the larger of 1/2" and 3/4"). The gate on a SOLID member, where
#: ER-192's flange rule has nothing to say.
_MIN_PENETRATION_IN = 0.75

#: Documents whose spacing rows may NOT be cited for this fastener — guard 11.
_REFUSED_SOURCES = ("weyerhaeuser", "tb-206", "tb206", "tj-4000")


@check(Tier.STRUCTURAL, _CHECK_ID)
def partition_deflection_spacing(ctx: CheckContext) -> list[Finding]:
    """The house's partition-top screw schedule, against its published spacing rows."""
    rules = DEFAULT_HARDWARE_TAKEOFF_CONFIG.partition_deflection
    joints, _refusals = partition_top_joints(ctx.model, rules)
    if not joints:
        return [not_applicable(
            _CHECK_ID,
            "no wall in this building is an interior partition running the full storey "
            "height with framing over it, so no top plate here stands clear of a deck on "
            "deflection screws and there is no spacing for a table to answer")]

    fail, unanswered = _hard_guards(joints)
    if fail is not None or unanswered is not None:
        tags = (min(joint.wall_tag for joint in joints),)
        if fail is not None:
            return [_finding(fail, tags, Result.FAIL,
                             "the members over these partitions cannot take this fastener as "
                             "detailed — retype the deck, move the joint, or have it designed")]
        return [_finding(unanswered, tags, Result.UNKNOWN,
                         "give the member a profile this engine can parse, or have the "
                         "joint designed")]

    groups: dict[tuple[str, str, bool], list[PartitionTopJoint]] = {}
    for joint in joints:
        item, length_in, _required = joint_screw(ctx.plan, joint, rules)
        if length_in is None:
            continue  # the take-off refuses it by name
        screw = item.part_number_by_length_in[length_in]
        wide = joint.gap_in > rules.design_gap_in + _GAP_EPS_IN
        groups.setdefault((screw, joint.plate_condition, wide), []).append(joint)
    return [_grade_group(ctx, screw, plate, group)
            for (screw, plate, _wide), group in sorted(groups.items())]


def _grade_group(ctx: CheckContext, screw: str, plate: str,
                 joints: list[PartitionTopJoint]) -> Finding:
    """One authored row against every joint of one screw, top plate and gap column."""
    key = min(joint.wall_tag for joint in joints)
    authored = ctx.plan.by_tag(key)
    row = getattr(authored, "published_span", None) if isinstance(authored, Wall) else None
    tags = (key,)
    gap_in = max(joint.gap_in for joint in joints)
    subject = (f"the {screw} schedule at {len(joints)} partition tops on a {plate}, gap to "
               f"{gap_in:.3g} in (group item, keyed on {key})")

    if row is not None and _cites_a_refused_source(row.source):
        return _finding(
            f"{subject}: the authored row cites {row.source!r}, and no Weyerhaeuser "
            "spacing row may be quoted for this fastener — TB-206 fn [1] extends its nail "
            "spacings to screws only within the listed nails' length and root diameter, "
            "so fn [12] hands the question back to the fastener maker",
            tags, Result.UNKNOWN,
            "re-author the PublishedSpan against Simpson's own ER-192 Table 37 / "
            "C-F-2025TECHSUP maximum-spacing table")

    if row is not None and None in (row.fastener, row.top_plate, row.gap_in):
        return _finding(
            f"{subject}: the authored row does not state the screw, top plate and gap "
            "column it was read at, so it may be a row for another joint",
            tags, Result.UNKNOWN, "set PublishedSpan.fastener, top_plate and gap_in")

    worst = max(joints, key=lambda joint: joint.pitch_in)
    return graded_against_published(
        _CHECK_ID,
        f"{subject}, at its widest pitch — {worst.wall_tag}, {worst.scope}",
        tags, worst.pitch_in / 12.0, row, _model_member(joints),
        carried_span_ft=max(joint.height_in for joint in joints) / 12.0,
        demand_psf=_PARTITION_LATERAL_PSF, fastener=screw, top_plate=plate, gap_in=gap_in,
        fix=f"author Wall.published_span on {key} with Simpson's maximum-spacing row for "
            f"the {screw} on a {plate} — span = the row's maximum o.c. spacing, "
            "carried_span = the wall height it is indexed by, fastener, top_plate and "
            "gap_in = the column read")


def _finding(message: str, tags: tuple[str, ...], result: Result, hint: str) -> Finding:
    from typehaus.checks._authoring import structural_advisory

    return structural_advisory(_CHECK_ID, message, tags, result, fix_hint=hint)


def _cites_a_refused_source(source: str) -> bool:
    lowered = (source or "").lower()
    return any(name in lowered for name in _REFUSED_SOURCES)


def _model_member(joints: list[PartitionTopJoint]) -> str | None:
    """Every distinct supporting member these screws land in, as the model spells them.

    One string rather than one row per deck, because one table row governs the whole
    schedule: retype any deck over any partition and this string moves, which is exactly
    the drift the row's ``member`` guard is for. ``None`` where no profile parses, which
    makes ``published.py`` skip the comparison rather than invent a mismatch.
    """
    profiles = sorted({section.profile for joint in joints for section in joint.supports})
    return "; ".join(profiles) if profiles else None


def _hard_guards(joints: list[PartitionTopJoint]) -> tuple[str | None, str | None]:
    """``(fail, unknown)`` — the measured shortfalls, and the guards nothing answered.

    A shortfall is a FAIL: it is a fact about the building. A member whose profile parses
    to nothing is UNKNOWN: the guard was not checked, which is not the same as met.

    The screw goes in through the WIDE face of the flange by construction: a joist or
    rafter stands on edge, so its flange's wide face IS the soffit and a screw driven up
    through the plate can meet nothing else. That is guard 9, answered by the orientation
    rather than by a field.

    A ``rect`` section — a solid rim board, a sawn blocking course — takes the screw in the
    full depth of solid wood and has no flange to gate. It gets the edge-distance guard off
    half its plan width and nothing else; ER-192's 1-1/8" is a rule about an engineered
    flange, and reading it onto a solid member would refuse a joint nobody doubts.
    """
    for joint in joints:
        for section in joint.supports:
            if section.shape is None:
                return None, (
                    f"{joint.wall_tag}: the member over it, {section.profile!r}, resolves "
                    "no section, so its thickness, its edge distance and the screw's "
                    "penetration are all unanswered")
            if section.shape in ("i_joist", "floor_truss", "roof_truss"):
                thickness_in = section.flange_thickness_in
                edge_in = (None if section.flange_width_in is None
                           else section.flange_width_in / 2.0)
                gate_in, what = _MIN_FLANGE_IN, "flange"
            elif section.shape == "rect":
                thickness_in = section.depth_in
                edge_in = None if section.width_in is None else section.width_in / 2.0
                gate_in, what = _MIN_PENETRATION_IN, "solid section"
            else:
                return (f"{joint.wall_tag}: the member over it is {section.profile!r}, a "
                        f"{section.shape} — an SDPW is published into an I-joist flange, a "
                        "truss chord or solid wood, never a SIP, a web or a plate "
                        "connector"), None
            if thickness_in is None or edge_in is None:
                return None, (
                    f"{joint.wall_tag}: {section.profile!r} resolves no {what} thickness "
                    "or width, so the screw's penetration and its edge distance are "
                    "unanswered")
            if thickness_in + 1e-9 < gate_in:
                return (f"{joint.wall_tag}: the {section.profile} {what} is "
                        f"{thickness_in:.3g} in thick, under the {gate_in:g} in the "
                        "screw's minimum penetration needs inside it"), None
            if edge_in + 1e-9 < _MIN_EDGE_IN:
                return (f"{joint.wall_tag}: a screw on the {section.profile} centreline "
                        f"has {edge_in:.3g} in of edge distance, under TB-206 fn [3]'s "
                        f"{_MIN_EDGE_IN:g} in"), None
        if joint.pitch_in + 1e-9 < _MIN_PITCH_IN:
            return (f"{joint.wall_tag}: the schedule puts screws {joint.pitch_in:.3g} in "
                    f"apart, under the {_MIN_PITCH_IN:g} in minimum on-centre spacing of "
                    "the nearest published row"), None
        if joint.end_distance_in is not None and joint.end_distance_in + 1e-9 < _MIN_END_IN:
            return (f"{joint.wall_tag}: a screw lands {joint.end_distance_in:.3g} in from a "
                    f"member end, under the {_MIN_END_IN:g} in minimum end distance of the "
                    "nearest published row"), None
    return None, None
