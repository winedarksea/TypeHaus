"""Floor-framing hard prisms: truss webs and chords, I-joist blocking flanges."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.routing.obstacles import HardPrism, _polygon

if TYPE_CHECKING:  # pragma: no cover - typing only
    from typehaus.resolve.model import ResolvedModel


def web_prisms(model: ResolvedModel, inflate: float, zi: float) -> list[HardPrism]:
    """Open-web truss WEBS, where the deck quotes the maker's openings: each truss's
    ``OpenWebShape`` (``resolve/open_web.py``) gives the solid bands (TrimEnds, chase posts,
    diagonals at mid-depth). An open-web member hands a service its 8 7/8" chord-to-chord
    space and nothing narrowed it ALONG the span, so the router read a floor truss as a
    continuous chase and would lane a duct straight through a web. These are ``fixed``, so
    a search threads the openings by construction rather than being told off by a check.

    Unquoted is silence here too: no shape, no prisms. ``mep.open_web_panel`` says so.
    """
    from typehaus.resolve.mep_crossings import member_window
    from typehaus.resolve.open_web import station_of

    out: list[HardPrism] = []
    for floor in model.floors:
        window = member_window(floor) if floor.web_openings is not None else None
        if window is None or window.kind != "open_web":
            continue
        along_x = floor.direction == "x"
        for member in floor.members:
            if member.web is None or member.z0_m is None:
                continue
            breadth = _member_breadth(member)
            across = member.p0[1] if along_x else member.p0[0]
            for run0, run1 in member.web.solid_bands():
                start, end = sorted((station_of(member, run0, along_x),
                                     station_of(member, run1, along_x)))
                corners = ([(start, across - breadth), (end, across - breadth),
                            (end, across + breadth), (start, across + breadth)]
                           if along_x else
                           [(across - breadth, start), (across + breadth, start),
                            (across + breadth, end), (across - breadth, end)])
                poly = _polygon(corners)
                if poly is None:
                    continue
                out.append(HardPrism(tag=floor.tag, kind="member",
                                     footprint=poly.buffer(inflate),
                                     z0_m=window.z0_m - zi,
                                     z1_m=window.z1_m + zi))
    return out


def chord_prisms(model: ResolvedModel, radius_m: float, inflate: float) -> list[HardPrism]:
    """Open-web CHORDS, along each whole truss. The web prisms above leave the chord bands
    open, so a run travelling along a truss could ride "over" the webs inside its top
    chord (catlin's kitchen sink drain did, at -0.05"). A run crosses a truss through its
    web window only: across, the band is grown by the radius alone, so it is exactly
    ``member_window``'s and the crossing check's; along it, or rising beside it, by
    radius and clearance, like every other neighbour. ``kind="flange"``: a chord, like a
    flange, nominates no lattice lines (the web prisms do), or the lattice passes its cap.
    """
    from typehaus.resolve.mep_crossings import is_member_line, member_window

    out: list[HardPrism] = []
    for floor in model.floors:
        window = member_window(floor)
        if window is None or window.kind != "open_web":
            continue
        along = "x" if floor.direction == "x" else "y"
        across = "y" if along == "x" else "x"
        for member in floor.members:
            if (member.z0_m is None or member.category != "joist"
                    or not is_member_line(member)):
                continue
            half = _member_breadth(member)
            (ax, ay), (bx, by) = member.p0, member.p1
            body = _polygon([(min(ax, bx) - half * (along == "y"),
                              min(ay, by) - half * (along == "x")),
                             (max(ax, bx) + half * (along == "y"),
                              min(ay, by) - half * (along == "x")),
                             (max(ax, bx) + half * (along == "y"),
                              max(ay, by) + half * (along == "x")),
                             (min(ax, bx) - half * (along == "y"),
                              max(ay, by) + half * (along == "x"))])
            if body is None:
                continue
            top = getattr(member, "z1_m", None) or floor.deck_z0_m
            footprint = body.buffer(inflate)
            for grow, axes in ((radius_m, frozenset({across})),
                               (inflate, frozenset({along, "z"}))):
                for z0, z1 in ((window.z1_m, top), (member.z0_m, window.z0_m)):
                    out.append(HardPrism(tag=f"{floor.tag} chord", kind="flange",
                                         footprint=footprint, z0_m=z0 - grow,
                                         z1_m=z1 + grow, applies=axes))
    return out


def flange_prisms(model: ResolvedModel, inflate: float, zi: float) -> list[HardPrism]:
    """I-joist BLOCKING flanges. A leg across a joist is graded by ``routing/members``; one
    across the blocking between joists (it runs the other way) was not, and the maker
    forbids any cut in a flange (``mep.run_in_joist_flange``). The web between is open.
    """
    from typehaus.resolve.framing.profiles import cross_section

    out: list[HardPrism] = []
    for floor in model.floors:
        for member in floor.members:
            if member.category not in ("blocking", "sister_joist") or member.z0_m is None:
                continue
            section = cross_section(member.profile)
            (ax, ay), (bx, by) = member.p0, member.p1
            if (section is None or section.shape != "i_joist"
                    or not section.flange_thickness_m
                    or (abs(ax - bx) > 1e-6 and abs(ay - by) > 1e-6)):
                continue
            half = section.width_m / 2.0
            poly = _polygon([(min(ax, bx) - half * (ay != by), min(ay, by) - half * (ax != bx)),
                             (max(ax, bx) + half * (ay != by), min(ay, by) - half * (ax != bx)),
                             (max(ax, bx) + half * (ay != by), max(ay, by) + half * (ax != bx)),
                             (min(ax, bx) - half * (ay != by), max(ay, by) + half * (ax != bx))])
            if poly is None:
                continue
            across = frozenset({"x" if abs(ax - bx) < 1e-6 else "y"})
            z1 = member.z1_m if member.z1_m is not None else member.z0_m + section.depth_m
            t = section.flange_thickness_m
            for z0, z1_band in ((member.z0_m, member.z0_m + t), (z1 - t, z1)):
                out.append(HardPrism(tag=f"{floor.tag} flange@{ax:.3f},{ay:.3f}",
                                     kind="flange",
                                     footprint=poly.buffer(inflate), z0_m=z0 - zi,
                                     z1_m=z1_band + zi, applies=across))
    return out


def _member_breadth(member) -> float:
    """Half a member's plan width, for the web and chord rectangles.

    Same reading and same fallback as ``mep_queries._JOIST_BREADTH_FALLBACK_M``: an
    unparsed profile errs toward a NARROWER obstacle, so a router is never blocked by a
    guess.
    """
    from typehaus.resolve.framing.profiles import cross_section

    section = cross_section(member.profile)
    return (getattr(section, "width_m", None) or 0.0381) / 2.0
