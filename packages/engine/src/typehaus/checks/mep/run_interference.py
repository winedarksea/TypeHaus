"""``mep.run_interference`` — two runs may not occupy the same space.

**The largest hole in the MEP set, and it was known.** ``plans/TODO.md`` has carried "37 MEP
interpenetrations remain in the NW column" since 2026-09-15, measured by hand, because
nothing in the engine could report them: ``mep.duct_soffit_occupancy`` grades what shares a
modelled ``Soffit``, ``mep.duct_joist_bay_occupancy`` what shares a bay, and outside those
two rooms a duct and a drain drawn through each other draw exactly like a duct and a drain
that miss.

The predicate is envelope against envelope — the real outside diameter plus insulation, one
prism per segment over that segment's own z range, all of it
:mod:`typehaus.resolve.mep_envelopes`' derivation and the same one the router avoids. A
check that measured a different solid from the one the router plans against would make the
loop impossible to close.

**The prism is the COARSE FILTER, not the verdict** (2026-09-19). A prism bands a sloping
leg over its whole fall, which is the right solid for a router choosing a lane and the
wrong one for a reading: twenty-five of the 146 clashes this check reported on catlin were
that band, not a contact. The STRtree over footprints still finds the candidates — it is
what makes the pair loop affordable — and :func:`typehaus.resolve.mep_clearance.segment_clearance`
then measures what actually happens at the station where the two are closest, which is also
what lets a finding say WHERE and at what two elevations.

**Contact is not always a clash.** Three things legitimately put two runs in one place and
all three are earned from the model rather than from a naming convention:

* **a fitting** — either run *ending on* the other, which is a wye, a tee, an elbow or a
  riser into a trunk (``mep_envelopes.run_joints``, the generalisation of the rule
  ``mep.duct_connectivity`` already uses). **Only between runs that can join**
  (``mep_envelopes.systems_join``): a vent ending on the radon riser beside its stack, or a
  conduit ending against a duct, is two things in one hole however close the end is. The
  exemption is **local to the joint**: a pair jointed at one end is not thereby free to
  interpenetrate at the other, which is what a single bool for the pair used to allow — on
  catlin it hid a 3" drain 2.21" inside another 3" drain two feet from the stack head they
  share;
* **a sleeve** — a rough opening or a deck ``FloorOpening`` whose ``penetration_for``
  names both, and **only inside that hole's own prism**: a shared chase hole pardons the
  crossing in the deck and nothing a foot above it;
* **a run against itself**, which is not a pair — and, for the same reason, two bundled
  risers of one ``VentRun``, which are one authored element. ``riser_polylines`` spreads
  them across every leg, so they no longer coincide; the pardon stays because the bundle's
  pitch is the author's, not a clearance this check should second-guess.

Everything else is two things in one hole.

``Tier.STRUCTURAL`` and **no ``PermitItemSpec``**, the same footing as
``mep.run_member_crossing`` and ``mep.run_over_void``: no IRC section says "do not draw a
duct through a drain", and a CODE tier would trip the coverage test and the ``code_ref``
requirement dishonestly. ``CheckReport.counts()`` counts any ``Result.FAIL`` regardless of
severity, so the weight is the same where it matters.
"""

from __future__ import annotations

from typehaus.checks._authoring import failed as _fail
from typehaus.checks._authoring import passed as _pass
from typehaus.checks._authoring import unknown as _unknown
from typehaus.checks.mep._format import plan_inches, plan_point
from typehaus.checks.mep.port_service import undimensioned_ports_hint
from typehaus.checks.mep.run_contacts import (  # noqa: F401 - re-exported for the tests
    JOINT_REACH_FACTOR,
    TOUCH_TOLERANCE_M,
    RunField,
    run_field,
)
from typehaus.checks.mep.run_moves import (
    Track,
    clear_by,
    elevation,
    leg_name,
    moves_text,
    with_moves,
)
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding

_CID = "mep.run_interference"


@check(Tier.STRUCTURAL, _CID)
def run_interference(ctx: CheckContext) -> list[Finding]:
    """Every pair of runs, envelope against envelope, in plan and in elevation.

    One finding per interfering pair, naming the **deepest** interpenetration and where it
    is. A builder with a finding needs to know which two and by how much; "the basement is
    congested" is not an instruction.

    A pair whose envelopes merely touch within :data:`TOUCH_TOLERANCE_M` is not reported —
    two runs drawn to touch are drawn to touch — and a run the model does not place in z at
    all is named as a coverage gap rather than graded against a drawing convention.
    """
    # **A schematic raceway is not graded, it is disclosed.** Two end elevations say where
    # a run starts and ends and nothing about the six feet between; grading that against the
    # "rises at its last point" convention reports clashes with a drawing rather than with a
    # building, and on catlin it is 100-odd of them. The tags come back as a coverage gap
    # below, which is the honest half of the same sentence.
    field = run_field(ctx)
    gaps, shells = field.gaps, field.shells
    if len(shells) < 2:
        return [_unknown(_CID, "fewer than two runs resolve an envelope in this model, so "
                               "no two of them can occupy one place")]

    out: list[Finding] = []
    for (a, b), (_score, c, sa, sb) in sorted(field.worst().items()):
        out.append(_fail(
            _CID,
            f"{a} and {b} interpenetrate: at {plan_point(c.point)} {leg_name(ctx, a, sa)} runs at "
            f"{elevation(ctx, a, c.near_z_m)} and {leg_name(ctx, b, sb)} at "
            f"{elevation(ctx, b, c.far_z_m)} — {plan_inches(c.plan_depth_m)} inside each "
            f"other in plan and {plan_inches(c.z_depth_m)} in elevation. "
            + _why_not_a_fitting(field, (a, b))
            + " and no hole naming them both contains it (so it is not a sleeve)",
            (a, b),
            fix=(undimensioned_ports_hint(ctx, c.point)
                 if field.kinds[a] == field.kinds[b] == "duct" else None)
            or _clearing(ctx, field, (a, b), (sa, sb))))

    if not out:
        out.append(_pass(_CID, f"{len(shells)} runs resolve an envelope and no two of them "
                               "share a place they are not jointed or sleeved at", ()))
    out.extend(_envelope_gaps(field.every, gaps))
    if gaps:
        out.append(_unknown(
            _CID, f"{len(gaps)} raceway(s) hold two end elevations and a drawing convention "
                  f"rather than a per-vertex profile, so what they clear between those ends "
                  f"is not graded: {', '.join(gaps[:6])}"
                  + (f" (+{len(gaps) - 6} more)" if len(gaps) > 6 else "")
                  + ". Author ConduitRun.elevations to place them in z",
            gaps))
    return out


def _clearing(ctx: CheckContext, field: RunField, pair: tuple[str, str],
              legs: tuple[int, int]) -> str:
    """The smallest move of either run that parts this pair, and what else there is to do."""
    tracks = [Track(field.kinds[tag], tag, *map(tuple, field.tracks[tag])) for tag in pair]
    moves = []
    for track, other, leg in zip(tracks, pair[::-1], legs, strict=True):
        moves += clear_by(ctx, track, leg,
                          lambda t, other=other: not field.met_by(t.tag, t.path, t.z, only=other),
                          field=field)
    return with_moves(
        moves_text(ctx, moves, "part them", tracks),
        "give them a shared penetration if what is drawn is really one hole; "
        "`haus route --run <tag> --avoid <the other>` proposes a whole new lane")


def _why_not_a_fitting(field: RunField, pair: tuple[str, str]) -> str:
    if field.may_join(pair):
        return ("This contact is not within a fitting's reach of any joint between them (so "
                "it is not a fitting)")
    first, second = (" ".join(v for v in field.systems[tag][::-1] if v) for tag in pair)

    def article(word: str) -> str:
        return "an" if word[:1] in "aeiou" else "a"

    return (f"No fitting joins {article(first)} {first} to {article(second)} {second}, so an "
            "end touching the other is not a joint")


def _envelope_gaps(every, schematic) -> list[Finding]:
    """One UNKNOWN per run whose envelope could not be measured whole.

    ``run_envelope`` has always written these sentences and this check used to drop them,
    so a riser wrapped in "R-8" was graded bare — an inch a side too small — in silence.
    """
    out: list[Finding] = []
    for shell in every:
        if shell.tag in schematic:
            continue
        if not shell.prisms and not shell.gaps:
            out.append(_unknown(_CID, f"{shell.tag}: placed, but it resolves no occupied "
                                      "volume, so nothing is graded against it",
                                (shell.tag,)))
        for gap in shell.gaps:
            out.append(_unknown(_CID, f"{gap}. Its contacts are graded on what could be "
                                      "measured, so a clash may be missing", (shell.tag,)))
    return out
