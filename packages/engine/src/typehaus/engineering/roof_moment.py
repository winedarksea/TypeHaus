"""The base moment a fixed-base cast column carrying a ROOF has to resist.

Split out of ``pier_basis`` on 2026-09-11, the day it was written, because it took that
module from 847 lines to 1,094 against ``AGENTS.md``'s 500-line rule. The deck path stays
in ``pier_basis._base_moments``: it is older, it is what ``cast_piers`` reads first, and
moving code another session has just committed buys churn rather than clarity. This half
is a self-contained concern — a ``Roof``, its headers, the concrete columns under them,
and one wind demand — and it re-enters through the single call at the end of
``_base_moments``.

**Why this is a SURROGATE and not ASCE 7-16 §27.3.2.** §27.3.2 is the provision that
literally governs a pitched free roof, and its ``C_N`` comes out of Fig. 27.3-4 — a
copyrighted grid this repository does not hold, exactly the problem ``wind_tables.py``
records for Fig. 29.3-1. So the roof's vertical projection is taken as a **solid sign** at
``MAX_VERIFIED_CASE_AB``, which bounds the real answer twice over: a thin inclined plate
open on every side is far less obstructive than a solid sign, and every published
free-roof ``C_N`` is smaller in magnitude than 1.80.

**Oracle.** ``houses/catlin/notes/north_entry_piers.md`` §8, hand-worked in a separate
pass; §8c works the §27.3.2 case beside it and records the ratio, so the size of the
conservatism is a number in the record rather than a claim.
``tests/test_pier_calcs.py`` reproduces both.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any

from typehaus.engineering.diaphragm_basis import Distribution, distribute
from typehaus.engineering.lateral_lines import (
    column_lines,
    panel_line,
    panels_under,
    receiving_lines,
)
from typehaus.engineering.memo import once
from typehaus.engineering.registry import EngineeringContext
from typehaus.engineering.torsion import column_forces_lb

_M_PER_FT = 0.3048


@dataclass(frozen=True)
class BaseCase:
    """What one fixed-base column's base has to resist, from a deck or from a roof (ASD)."""

    wind_lb_ft: float
    guard_lb_ft: float
    basis: str
    #: ``(shear lb, arm above the column base ft)`` the larger moment was built from. A moment
    #: alone cannot answer IBC 1807.3.2.1, which takes a FORCE and the height it acts at, and
    #: ``P x h`` has infinitely many factorisations: this is the demand's own.
    shear: tuple[float, float] | None = None
    #: The same pair for every wind on this column, a deck's and a roof's. A buried shaft
    #: comes off the arm, so the pair with the smaller moment may need the deeper embedment.
    wind_shears: tuple[tuple[float, float], ...] = ()
    #: The plan axis the governing moment acts ALONG, so ``column_base`` grades a rectangular
    #: pad on the dimension that resists it; ``None`` takes its least one.
    axis: str | None = None
    #: The plan axis the wind moment above was built on, a deck's or a roof's.
    wind_axis: str | None = None
    #: How many cast columns that wind was divided among in full; ``None`` where other lines
    #: share it or the case states no count.
    shear_takers: int | None = None
    #: ``pier_basis._Pier`` fields: the base demand on each axis, and a deck's wind by band.
    parts: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class _Case:
    """One column's demand on one axis, before the two axes are enveloped."""

    axis: str
    shear_lb: float
    moment_lb_ft: float
    basis: str


@dataclass(frozen=True)
class FrameCase:
    """What a roof's lateral system was asked to carry on one axis, and how it was shared.

    ``pier_basis`` asks for the base moments; the diaphragm and the panels it shared the load
    with are ``engineering/lateral_system.py``'s question.
    """

    roof_tag: str
    axis: str
    #: Shear delivered AT the diaphragm — the roof and headers, plus the head reactions of
    #: every column whose drag the diaphragm now props.
    diaphragm_shear_lb: float
    span_ft: float
    depth_ft: float
    #: The split used for the COLUMNS' own demands: gross column sections, which is the end
    #: of ACI 318-19 §6.6.3.1.1's band that hands them the most shear.
    columns_governing: Distribution
    #: The split used for the PANELS' demands: cracked columns, which sheds shear onto them.
    panels_governing: Distribution
    panel_tags: tuple[str, ...]
    column_tags: tuple[str, ...]
    #: The shear the ROOF and its headers deliver, before the columns' propped heads join it.
    top_shear_lb: float = 0.0
    #: ``column tag -> head reaction the propped shaft hands the deck``, lb. Torsion needs
    #: WHERE the deck's load is applied, and a prop is applied at its own column's station.
    head_reactions: dict[str, float] = field(default_factory=dict)
    #: ``column tag -> lb`` at the roof plane: the rigidity share PLUS the torsional increment
    #: (``torsion.column_forces_lb``). ``k/Σk`` alone is not in moment equilibrium, so this,
    #: not ``columns_governing.shares``, is what every column reader grades.
    column_forces_lb: dict[str, float] = field(default_factory=dict)
    #: Receiving walls of a neighbouring structure stationed as lines of THIS deck — the
    #: ones on its boundary that its ``delivers_to`` names (``lateral_lines.receiving_lines``).
    receiving_tags: tuple[str, ...] = ()


#: How many passes the panel share/stiffness fixed point gets, and how still it has to be.
_SHARE_PASSES = 8
_SHARE_TOLERANCE = 0.001

@dataclass(frozen=True)
class RoofFrames:
    """Everything one moment pass derives, for the one context it was run on."""

    moments: dict[str, BaseCase]
    #: ``roof tag -> one FrameCase per axis that resolved``.
    cases: dict[str, list[FrameCase]]


def roof_frames(ctx: EngineeringContext) -> RoofFrames:
    """The moment pass, once per memo scope. Callers must not mutate it."""
    return once(ctx, "roof_frames", lambda: _roof_frames(ctx))


def frame_cases_of(ctx: EngineeringContext, roof_tag: str) -> list[FrameCase]:
    """The distributions computed for one roof, or ``[]``."""
    return roof_frames(ctx).cases.get(roof_tag, [])


def roof_base_moments(ctx: EngineeringContext) -> dict[str, BaseCase]:
    """``column tag -> its base demand`` for every fixed-base column carrying a ROOF."""
    return roof_frames(ctx).moments


def _roof_frames(ctx: EngineeringContext) -> RoofFrames:
    """The same answer as the deck path for a column carrying a ROOF instead of a deck.

    ** THE WALK IS :func:`_roof_fields`'s. ** A ``Roof`` names its bearing ``Beam``s, each
    beam its posts; the concrete ones are the frame (``notes/north_entry_structure.md`` §1a).

    ** THE DEMAND IS THE §29.3 SOLID-SIGN SURROGATE ** at ``MAX_VERIFIED_CASE_AB``, for the
    reason the module docstring gives; ``notes/north_entry_piers.md`` §8 records the ratio.

    ** THE SHEAR IS SHARED BY RIGIDITY ONLY WHERE A DIAPHRAGM IS DECLARED ** (IBC 2018
    §1604.4). ``Roof.diaphragm`` plus ``Wall.shear_panel`` lines let
    ``engineering/diaphragm_basis`` run ASCE 7-16 §26.2's flexible/rigid test and split; with
    neither, the columns take everything, which is what a frame with no diaphragm does. The
    rigid split is then corrected for TORSION (``engineering/torsion``): ``k/Σk`` alone is not
    in moment equilibrium unless the load passes through the centre of rigidity.

    ** A HELD HEAD MAKES THE SHAFT A PROPPED CANTILEVER. ** Its own drag then makes a base
    moment three to four times smaller, the balance going up into the diaphragm, where it is
    distributed with everything else.

    ** NO GUARD CASE. ** A roof header is not a guard, so the guard moment is 0.0.
    """
    from typehaus.engineering.ground import column_ground_ft
    from typehaus.engineering.pier_basis import knee_braced
    from typehaus.engineering.roof_lateral import (
        bearing_beams,
        column_drag_bands,
        roof_winds,
    )
    from typehaus.model.elements import Wall
    from typehaus.model.spatial import Roof
    from typehaus.model.structure import Post
    from typehaus.resolve.assembly_material import structure_is_concrete

    posts = {e.tag: e for e in ctx.plan.all_elements() if isinstance(e, Post)}
    winds = roof_winds(ctx)

    out: dict[str, BaseCase] = {}
    distributions: dict[str, list[FrameCase]] = {}
    for roof in sorted(ctx.model.roofs, key=lambda r: r.tag):
        element = ctx.plan.by_tag(roof.tag)
        wind = winds.get(roof.tag)
        if not isinstance(element, Roof) or wind is None:
            continue
        beams = bearing_beams(ctx, element)
        # A header landing in a wall means a shear wall carries this roof — the same gate
        # the deck path applies, and for the same reason.
        if any(isinstance(ctx.plan.by_tag(t), Wall)
               for beam in beams for t in beam.bearing_refs or ()):
            continue
        # A pinned post's base drag goes down its pier as a short pole, not a moment column:
        # `pinned_pier_poles` and `structural.column_base` (decision 16, 2026-11-22).
        columns = sorted({t for beam in beams for t in beam.bearing_refs or ()
                          if t in posts
                          and structure_is_concrete(ctx.plan, posts[t].assembly)})
        if not columns:
            continue
        if knee_braced(ctx.plan, {*columns, *(b.tag for b in beams), roof.tag}):
            continue

        q_h = wind.q_h_psf
        # One ground for the frame, the lowest at any of its columns: the drag is averaged.
        drag_bands = column_drag_bands(posts, columns, roof, min(
            at[0] if (at := column_ground_ft(ctx, tag)) else wind.ground_ft
            for tag in columns))
        exposed_ft = max((b.depth_ft for b in drag_bands), default=0.0)

        # ** TWO SHEARS AT TWO LEVER ARMS, NOT ONE AT THE WORSE OF THEM. ** The roof and
        # the headers deliver their force at the roof plane; drag on the columns resolves
        # near the mid-height of the exposed shaft. Carrying the drag up to the roof plane
        # would roughly double its arm.
        #
        # ** AND THE WORST AXIS IS CHOSEN PER COLUMN, NOT ONCE FOR THE FRAME. ** Under a
        # rigidity split a stiff short column can govern on the axis with the SMALLER total.
        shafts = {tag: posts[tag].height.inches / 12.0 for tag in columns
                  if posts[tag].height is not None}
        if not shafts:
            continue
        arms = {tag: max(h - exposed_ft / 2.0, 0.0) for tag, h in shafts.items()}
        loads: dict[str, tuple[float, float]] = {}
        frames: dict[str, FrameCase] = {}
        drag_area = sum(b.area_sf for b in drag_bands)
        for axis in ("x", "y"):
            # The pinned posts' head halves join the roof plane's own shear.
            top_shear = wind.delivered_lb(axis)
            drag_shear = wind.pressure_psf * drag_area
            if top_shear + drag_shear <= 0.0:
                continue
            loads[axis] = (top_shear, drag_shear)
            frame = _split(ctx, element, roof, posts, columns, axis, top_shear,
                           drag_shear / len(columns), shafts, arms
                           ) if getattr(element, "diaphragm", None) is not None else None
            if frame is not None:
                frames[axis] = frame
        # ** TORSION NEEDS BOTH AXES' LINES IN ``J``, so it is applied once both exist. **
        # Notes/north_entry_canopy_lateral.md §8g/§8h: k/Σk alone left M_t = V e unbalanced.
        forces = column_forces_lb(ctx, roof, list(frames.values()))
        for axis, frame in frames.items():
            frames[axis] = replace(frame, column_forces_lb=forces.get(axis, {}))
            distributions.setdefault(roof.tag, []).append(frames[axis])
        per_axis = {axis: _axis_case(roof, len(columns), shafts, arms, axis, top, drag,
                                     frames.get(axis), exposed_ft, q_h,
                                     wind.height_ft, wind.basis_text)
                    for axis, (top, drag) in loads.items()}
        if not per_axis:
            continue

        for tag in columns:
            here = {axis: cases[tag] for axis, cases in per_axis.items() if tag in cases}
            if not here:
                continue
            case = max(here.values(), key=lambda c: c.moment_lb_ft)
            arm = case.moment_lb_ft / case.shear_lb if case.shear_lb > 0.0 else 0.0
            out[tag] = BaseCase(case.moment_lb_ft, 0.0, case.basis, (case.shear_lb, arm),
                                wind_shears=((case.shear_lb, arm),),
                                axis=case.axis, wind_axis=case.axis,
                                shear_takers=None if case.axis in frames else len(shafts),
                                parts={f"wind_{axis}_base": (each.moment_lb_ft, each.shear_lb)
                                       for axis, each in here.items()})
    return RoofFrames(out, distributions)


def pinned_pier_poles(ctx: EngineeringContext) -> dict[str, tuple[float, float, str]]:
    """``pier tag -> (ASD shear lb, moment about the pad top lb-ft, basis)`` for every cast
    pier under a PINNED roof post — a short pole graded prescriptively by IBC 1807.3.2.1 in
    ``structural.column_base`` (decision 16), never a moment column of the register."""
    from typehaus.engineering.roof_lateral import roof_winds
    from typehaus.model.structure import Post

    posts = {e.tag: e for e in ctx.plan.all_elements() if isinstance(e, Post)}
    out: dict[str, tuple[float, float, str]] = {}
    for wind in roof_winds(ctx).values():
        for tag, case in _pinned_piers(ctx, posts, wind).items():
            if tag not in out or case[1] > out[tag][1]:
                out[tag] = case
    return out


def _pinned_piers(ctx: EngineeringContext, posts: dict[str, Any],
                  wind: Any) -> dict[str, tuple[float, float, str]]:
    """The cast pier under each PINNED roof post: ``(shear, moment, basis)``.

    ``notes/canopy_garage_diaphragm.md`` §6. The post returns half its own drag to its base
    (``roof_lateral.PinnedPost``) and the pier adds its own drag over the length it stands
    out of grade, both as a cantilever off its pad top. No guard case.
    """
    from typehaus.engineering.ground import column_ground_ft
    from typehaus.engineering.pier_basis import _round_size
    from typehaus.model.structure import Pad
    from typehaus.resolve.assembly_material import structure_is_concrete

    out: dict[str, tuple[float, float, str]] = {}
    for post in wind.pinned:
        pier = posts.get(post.below or "")
        if pier is None or pier.height is None:
            continue
        if not structure_is_concrete(ctx.plan, pier.assembly):
            continue
        pad = ctx.plan.by_tag(pier.supported_by or "")
        size = _round_size(pier.size)
        if not isinstance(pad, Pad) or pad.bottom_elevation is None or size is None:
            continue
        height_ft = pier.height.inches / 12.0
        top_ft = (pad.bottom_elevation.inches + pad.thickness.inches) / 12.0 + height_ft
        at = column_ground_ft(ctx, pier.tag)
        exposed_ft = min(max(top_ft - (at[0] if at else wind.ground_ft), 0.0), height_ft)
        pier_drag = wind.pressure_psf * size[0] / 12.0 * exposed_ft
        shear = post.base_lb + pier_drag
        moment = post.base_lb * height_ft + pier_drag * (height_ft - exposed_ft / 2.0)
        if shear <= 0.0:
            continue
        basis = (
            f"wind on {wind.roof_tag}: q_h {wind.q_h_psf:.1f} psf ({wind.basis_text}), "
            f"{wind.pressure_psf:.3f} psf ASD on any band at the §29.3 solid-sign "
            f"surrogate. {post.tag} is PINNED at both ends, so it resists no storey shear "
            f"and returns half its own drag ({post.drag_lb:,.2f} lb on a "
            f"{post.width_ft * 12.0:.2f}\" face over {post.length_ft:.3f}') to this pier's "
            f"top: {post.base_lb:,.2f} lb. The pier adds its own drag over the "
            f"{exposed_ft:.3f}' it stands out of grade, {pier_drag:,.2f} lb at mid-height. "
            f"{shear:,.2f} lb of ASD shear at an effective {moment / shear:.3f}' above the "
            f"pad top — a SHORT POLE in the soil; the roof's own shear goes to the "
            f"structure the deck delivers to, not here")
        previous = out.get(pier.tag)
        if previous is None or moment > previous[1]:
            out[pier.tag] = (shear, moment, basis)
    return out


def _axis_case(roof: Any, column_count: int, shafts: dict[str, float],
               arms: dict[str, float], axis: str, top_shear: float, drag_shear: float,
               split: FrameCase | None, exposed_ft: float, q_h: float, height_ft: float,
               basis_text: str) -> dict[str, _Case]:
    """Every column's base demand on ONE axis, shared out if a diaphragm says it may be."""
    from typehaus.wind_tables import MAX_VERIFIED_CASE_AB

    per_drag = drag_shear / column_count if column_count else 0.0
    head = _CANTILEVER

    out: dict[str, _Case] = {}
    for tag, shaft_ft in shafts.items():
        if split is None:
            per_top = top_shear / len(shafts)
            moment = per_top * shaft_ft + per_drag * arms[tag]
            shear = per_top + per_drag
            how = (f"ALL of it is taken on the {len(shafts)} cast column(s) and NOTHING is "
                   f"claimed for a sheathed panel on any other line: no Roof.diaphragm is "
                   f"declared on {roof.tag}, so there is no horizontal member to share it "
                   f"through and the shaft is a free cantilever for its own drag")
        else:
            share = split.columns_governing.shares.get(tag, 0.0)
            direct = share * split.diaphragm_shear_lb
            per_top = split.column_forces_lb.get(tag, direct)
            drag_moment, _, drag_base = _propped(per_drag, arms[tag], shaft_ft)
            moment = per_top * shaft_ft + drag_moment
            shear = per_top + drag_base
            how = (f"{split.columns_governing.basis}. This column's rigidity share is "
                   f"{share * 100.0:.1f}% ({direct:,.0f} lb); with the torsional increment "
                   f"that split leaves unbalanced (M_t = V e by k d / J, a relief never "
                   f"credited) it takes {per_top:,.0f} lb, plus {drag_base:,.0f} lb "
                   f"of its own drag at the base — the shaft is a PROPPED cantilever now "
                   f"that the diaphragm holds its head, so {per_drag:,.0f} lb applied at "
                   f"{arms[tag]:.2f}' makes {drag_moment:,.0f} lb-ft here rather than "
                   f"{per_drag * arms[tag]:,.0f}, and the balance went up into the deck")
            head = _PROPPED
        out[tag] = _Case(axis=axis, shear_lb=shear, moment_lb_ft=moment, basis=(
            f"{'E-W' if axis == 'x' else 'N-S'} wind on {roof.tag}: q_h {q_h:.1f} psf at "
            f"{height_ft:.1f}' above the ground beneath ({basis_text}), taken as a SOLID "
            f"SIGN at C_f {MAX_VERIFIED_CASE_AB:.2f} because ASCE 7-16 Fig. 27.3-4's "
            f"free-roof C_N is not a value this repository holds — a bound, not a reading. "
            f"ASD shear "
            f"{top_shear:,.0f} lb on the roof's own vertical projection and the headers at "
            f"the roof plane, plus {drag_shear:,.0f} lb of drag on the shafts at "
            f"{arms[tag]:.2f}' (mid-height of the {exposed_ft:.2f}' exposed length). {how}. "
            f"The lever is the FULL shaft, footing top to header soffit, not the exposed "
            f"length: fixity is assumed at the base and the embedment that would deliver it "
            f"is graded by `column_base` ({head}). "
            f"GUARD: none — a roof header is not a guard"))
    return out


#: How the head of a shaft is held, for the record's own prose.
_CANTILEVER = "head free"
_PROPPED = "head held by the diaphragm"


def _propped(load_lb: float, at_ft: float, height_ft: float) -> tuple[float, float, float]:
    """``(base moment lb-ft, head reaction lb, base reaction lb)`` for a propped cantilever.

    Fixed at the base, laterally held at the head, one load ``P`` at ``a`` above the base::

        R_head = P a^2 (3H - a) / (2 H^3)          M_base = P a (H^2 - a^2) / (2 H^2)

    The standard single-redundant result — at ``a = H/2`` it gives ``5P/16`` and ``3PL/16``,
    which is the row every table prints. At ``a = H`` the load stands on the prop and the
    base takes no moment at all; at ``a = 0`` there is nothing to take.
    """
    if height_ft <= 0.0 or load_lb <= 0.0:
        return 0.0, 0.0, max(load_lb, 0.0)
    a = min(max(at_ft, 0.0), height_ft)
    head = load_lb * a ** 2 * (3.0 * height_ft - a) / (2.0 * height_ft ** 3)
    moment = load_lb * a * (height_ft ** 2 - a ** 2) / (2.0 * height_ft ** 2)
    return moment, head, load_lb - head


def _split(ctx: EngineeringContext, element: Any, roof: Any, posts: dict[str, Any],
           columns: list[str], axis: str, top_shear: float, per_drag: float,
           shafts: dict[str, float], arms: dict[str, float]) -> FrameCase | None:
    """Build the lines, run the flexible/rigid test, and share the shear — or refuse.

    Refusing returns ``None``, and the caller then keeps the whole shear on the columns.
    That is the right failure: a distribution with one line missing is not a conservative
    distribution, it is a wrong one, and the missing line's share would land on nobody.
    """
    spec = element.diaphragm
    chord_area = _chord_area(spec)
    if chord_area is None:
        return None
    slip = spec.chord_splice_slip.inches if spec.chord_splice_slip is not None else 0.0

    # Every column's drag now splits between its base and the deck, so the shear the deck
    # has to carry is larger than the roof's own — and it is the deck's number that gets
    # distributed, this column's head reaction included.
    head_reactions = {tag: _propped(per_drag, arms[tag], shafts[tag])[1] for tag in shafts}
    diaphragm_shear = top_shear + sum(head_reactions.values())
    if diaphragm_shear <= 0.0:
        return None

    panels = panels_under(ctx, roof)
    receiving = receiving_lines(ctx, element, roof, axis)
    if receiving is None:
        return None
    depth_ft = _footprint_extent(roof, axis)
    if depth_ft is None or depth_ft <= 0.0:
        return None

    cases = []
    for cracked in (False, True):
        result = None
        trial: dict[str, float] = {}
        # ** THE PANEL'S STIFFNESS AND ITS SHARE ARE EACH OTHER'S INPUT. ** SDPWS states the
        # anchorage term as a displacement AT the design shear rather than as a rate, so a
        # panel is very slightly stiffer the harder it is pushed, and the pair has to be
        # solved rather than evaluated. An equal share opens, and each pass feeds the share
        # it lands on back into the next one's stiffness until the move is under a tenth of
        # a percent — three or four passes, and stopping one short leaves a share visibly
        # wrong in its third figure.
        for _ in range(_SHARE_PASSES):
            lines = column_lines(ctx, posts, columns, axis, cracked=cracked)
            opening = _panel_trial_share(lines, panels)
            for wall in panels:
                line = panel_line(ctx, wall, axis,
                                  diaphragm_shear * trial.get(wall.tag, opening))
                if line is not None:
                    lines.append(line)
            lines.extend(receiving)
            stations = sorted({line.station_ft for line in lines})
            span_ft = (stations[-1] - stations[0]) if len(stations) > 1 else 0.0
            if span_ft <= 0.0:
                return None
            result = (lines, span_ft, distribute(
                axis, diaphragm_shear, lines, span_ft, depth_ft,
                spec.apparent_stiffness_kips_per_in, chord_area, slip))
            if result[2] is None:
                return None
            settled = {wall.tag: result[2].shares.get(wall.tag, opening) for wall in panels}
            if all(abs(settled[tag] - trial.get(tag, -1.0)) < _SHARE_TOLERANCE
                   for tag in settled):
                trial = settled
                break
            trial = settled
        cases.append(result)
    if any(case is None or case[2] is None for case in cases):
        return None

    span_ft = cases[0][1]
    frame = FrameCase(
        roof_tag=roof.tag, axis=axis, diaphragm_shear_lb=diaphragm_shear,
        span_ft=span_ft, depth_ft=depth_ft,
        columns_governing=cases[0][2], panels_governing=cases[1][2],
        panel_tags=tuple(sorted(w.tag for w in panels)),
        column_tags=tuple(sorted(shafts)),
        top_shear_lb=top_shear, head_reactions=dict(head_reactions),
        receiving_tags=tuple(sorted(line.tag for line in receiving)))
    return frame


def _panel_trial_share(lines: list[Any], panels: list[Any]) -> float:
    """A first guess at one panel's share, so its stiffness has a shear to be stated at.

    SDPWS's anchorage term is a displacement at the design shear rather than a rate, so a
    panel's stiffness is very slightly load-dependent and something has to start the fixed
    point. An equal share between every line is the least opinionated opening move, and two
    passes of :func:`diaphragm_basis.distribute` settle it whatever this returns.
    """
    count = len(lines) + len(panels)
    return 1.0 / count if count else 1.0


def _chord_area(spec: Any) -> float | None:
    from typehaus.engineering.diaphragm_basis import member_area_in2

    return member_area_in2(spec.chord_member, spec.chord_plies)


def _footprint_extent(roof: Any, axis: str) -> float | None:
    """The roof's own plan dimension ALONG the wind — the diaphragm's depth as a beam."""
    index = 0 if axis == "x" else 1
    values = [p[index] / _M_PER_FT for p in roof.footprint]
    return (max(values) - min(values)) if values else None
