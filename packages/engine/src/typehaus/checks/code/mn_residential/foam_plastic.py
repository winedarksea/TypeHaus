"""R316.4 — the thermal barrier over foam plastic.

Foam plastic burns fast and gives off a lot of smoke doing it, so the code does not let it
face an occupied room: R316.4 asks for 1/2" gypsum wallboard, 23/32" wood structural panel,
or a material meeting the NFPA 275 acceptance criteria, between the foam and the interior.
R316.6 lets a product's own listing waive that (``Material.thermal_barrier_listing``).

Nothing enforced it here, and catlin has 8" of EPS deck form over its dining end whose only
protection is a single 5/8" gypsum layer at the bottom of ``DECK_EPS_INT``. Deleting
that layer — a plausible edit; it is the last line of a four-line stack and it changes no
R-value the energy check grades — would have been silent.

WHAT THIS DOES NOT DO. It reads authored assemblies, so it grades the *specification*, not
the built thing: a penetration cut through the barrier, a service chase left open, an attic
hatch, R316.5's long list of exceptions (attics and crawl spaces with limited access, sill
plates, foam under a slab, siding backer board) are all outside it. Nothing here claims a
code result; it claims that the drawn stack does or does not put an approved barrier between
the foam and the room.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from typing import NamedTuple

from typehaus.checks.code.mn_residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.model.assembly import Assembly, Layer
from typehaus.model.enums import LayerFunction
from typehaus.model.materials import Material
from typehaus.quantities import Length, inch

_CID = "code.R316_4"
_CODE = "R316.4"

#: R316.4 verbatim: "not less than 1/2-inch gypsum wallboard".
_MIN_GYPSUM = inch(0.5)
#: R316.4's second named alternative, "23/32-inch (18.2 mm) wood structural panel" (IRC 2018,
#: the base of MN 2020; 5/8" is R302.13's floor membrane, not this). The model has no
#: field that identifies a wood structural panel — ``struct-1-plywood``, ``osb`` and
#: ``plywood-subfloor`` all are, and nothing on ``Material`` says so — so a sheathing layer
#: inboard of foam produces an UNKNOWN naming it rather than a pass or a failure. Adding the
#: datum is a smaller change than guessing at it, and guessing is how a fire rule quietly
#: stops applying (see ``garage_separation.gypsum_grade`` on the same temptation).
_MIN_WOOD_PANEL = inch(23.0 / 32.0)
#: Concrete and masonry pass R316.4 through its NFPA 275 clause without argument — the test
#: is a 250°F rise over the barrier in 15 minutes plus integrity, and an inch of concrete is
#: not close to the line. Recognised by DENSITY rather than by tag, which is the only
#: property of the substance the model actually records: 1600 kg/m3 sits below every
#: concrete, brick and grouted-CMU entry in the catalog (1900-2240) and well above every
#: wood, foam and board one (32-720).
_MASS_BARRIER_DENSITY = 1600.0
_MIN_MASS_BARRIER = inch(1.0)

#: Layers that interpose no protection at all: a furring strip stands the finish off, an air
#: gap is air, a membrane is a film. Foam behind only these is foam facing the room.
_TRANSPARENT_TO_FIRE = frozenset({
    LayerFunction.FURRING, LayerFunction.AIRGAP, LayerFunction.MEMBRANE,
})


def _material(ctx: CheckContext, ref: str | None) -> Material | None:
    return next((m for m in ctx.plan.library.materials if m.tag == ref), None)


def _interior_first(ctx: CheckContext, assembly: Assembly) -> bool:
    """Is layer 0 the interior face of this stack?

    The catalog's convention is interior -> exterior and that is what a wall follows. A
    FLOOR or deck assembly does not: ``DECK_EPS_INT`` runs cap, foam, furring rib,
    gypsum — top to bottom — because the room it faces is the one UNDER it. Reading the
    convention literally there would put the concrete cap against the ceiling and grade the
    stack backwards, which is the sort of quiet inversion that makes a fire check useless.

    Two signals, then the convention. CLADDING is by definition the weather face. GYPSUM is
    by definition a room face — nobody hangs board outside. ``LayerFunction.FINISH`` looks
    like a third and is a TRAP: catlin's south basement wall finishes its OUTBOARD face with
    a parge coat over the sunken garden, so keying on FINISH reads that wall inside out and
    reports the parge as the thermal barrier over foam that is in fact behind eight inches
    of concrete.
    """
    functions = [layer.function for layer in assembly.layers]
    if LayerFunction.CLADDING in functions:
        return functions.index(LayerFunction.CLADDING) > len(functions) / 2
    gypsum = [index for index, layer in enumerate(assembly.layers)
              if getattr(_material(ctx, layer.material_ref), "gypsum_type", None) is not None]
    if gypsum:
        return gypsum[0] < len(functions) / 2
    return True


def _barrier_verdict(ctx: CheckContext,
                     layers: Sequence[Layer]) -> tuple[str, str]:
    """``(verdict, phrase)`` for the layers between the foam and the room.

    EVERY layer in the span is examined, not just the first: R316.4 asks for an approved
    barrier somewhere between the foam and the interior, and where it sits in the sandwich
    is not the code's business. The roof is why — its polyiso is separated from the room by
    the rafter cavity and then by the ceiling board, and stopping at the first substantial
    layer (the ZIP deck) would have reported UNKNOWN over a gypsum ceiling that is right
    there.

    A layer too THIN to qualify is reported as such rather than passed over silently: a 3/8"
    board is a stated intention to protect the foam that falls short, which is a different
    and more interesting answer than "nothing here protects it".
    """
    thin: list[str] = []
    unclassified: list[str] = []
    for layer in layers:
        if layer.function in _TRANSPARENT_TO_FIRE:
            continue
        material = _material(ctx, layer.material_ref)
        if material is None:
            unclassified.append(f"'{layer.name}' names no material in the catalog")
            continue
        if getattr(material, "gypsum_type", None) is not None:
            if layer.thickness.meters + 1e-9 >= _MIN_GYPSUM.meters:
                return "pass", f"{layer.thickness.fmt()} gypsum ('{layer.name}')"
            thin.append(f"only {layer.thickness.fmt()} of gypsum ('{layer.name}'), under "
                        "R316.4's 1/2\"")
            continue
        density = getattr(material, "density", None)
        if density is not None and density >= _MASS_BARRIER_DENSITY:
            if layer.thickness.meters + 1e-9 >= _MIN_MASS_BARRIER.meters:
                return "pass", (f"{layer.thickness.fmt()} of {material.tag} "
                                f"('{layer.name}'), a mass barrier")
            thin.append(f"only {layer.thickness.fmt()} of {material.tag} ('{layer.name}')")
            continue
        if layer.function is LayerFunction.SHEATHING:
            if layer.thickness.meters + 1e-9 < _MIN_WOOD_PANEL.meters:
                why = ("under the 23/32\" R316.4 names for a wood structural panel, so only "
                       "an NFPA 275 listing could qualify it")
            else:
                why = ("R316.4 also admits 23/32\" wood structural panel, and no field on "
                       "Material says whether this is one")
            unclassified.append(
                f"'{layer.name}' is {layer.thickness.fmt()} of {material.tag}; {why}")
            continue
        unclassified.append(f"'{layer.name}' ({material.tag}) is not identified as an "
                            "approved thermal barrier")
    if unclassified:
        return "unknown", "; ".join(unclassified)
    if thin:
        return "fail", "; ".join(thin)
    return "fail", "nothing between the foam and the room"


#: Element kinds a walls-only listing reaches.
_WALL_KINDS = frozenset({"Wall", "FoundationWall"})


def _listing_limit(material: Material, kinds: set[str], thickness) -> str | None:
    """Why a walls-only listing does NOT waive the barrier here, or None where it does (or
    the material has no such cap)."""
    cap = material.exposed_ok_walls_max
    if cap is None or not material.thermal_barrier_listing:
        return None
    if not kinds <= _WALL_KINDS:
        return f"walls only, and this assembly is used by {', '.join(sorted(kinds))}"
    if thickness.meters > cap.meters + 1e-9:
        return f"walls to {cap.fmt()}"
    return None


def _barrier_finding(ctx: CheckContext, tag: str, material: Material, label: str,
                     thickness, inboard: Sequence[Layer]) -> Finding:
    verdict, phrase = _barrier_verdict(ctx, list(reversed(inboard)))
    if verdict == "pass":
        return _pass(_CID, f"{tag}: {thickness.fmt()} of {material.tag} is behind {phrase}",
                     _CODE)
    if verdict == "fail":
        return _fail(_CID, f"{tag} puts {thickness.fmt()} of {material.tag} ('{label}') "
                           f"toward the interior with {phrase}; R316.4 requires 1/2\" "
                           "gypsum, 23/32\" wood structural panel or an NFPA 275 barrier",
                     (tag,), _CODE)
    return _unknown(_CID, f"{tag}: {phrase}", (tag,), _CODE)


class _Foam(NamedTuple):
    """The foam nearest the room in one assembly, and what stands between them."""

    tag: str
    material: Material
    label: str
    thickness: Length
    inboard: Sequence[Layer]
    limit: str | None       #: why its listing does not reach here


def _first_foams(ctx: CheckContext) -> Iterator[_Foam]:
    # An assembly used by nothing but footings and pads has no interior face for a barrier to
    # be on. R316.4 separates foam from *the interior of a building*; a strip footing is
    # buried on all six sides, and an insulated footing form's whole point is that the foam
    # is between the concrete and the soil. Read off what uses the assembly rather than off
    # the assembly itself, because the same layer stack in a wall would need the barrier.
    _BURIED_ONLY = ("Footing", "Pad")
    used: dict[str, set[str]] = {}
    for element in ctx.plan.all_elements():
        tag = getattr(element, "assembly", None)
        if tag:
            used.setdefault(tag, set()).add(element.element_kind)
    for tag in sorted(used):
        if used[tag] <= set(_BURIED_ONLY):
            continue
        assembly = ctx.plan.library.resolve_assembly(tag)
        if assembly is None or not assembly.layers:
            continue
        if assembly.role == "band":
            # IRC R316.5.3 and R316.5.4: foam plastic installed under a slab-on-ground, or
            # in a foundation, is exempt from R316.4's thermal barrier. A band has no
            # interior-most face at all — it is buried on both sides — so grading one would
            # be reporting that soil is not gypsum.
            continue
        layers = list(assembly.layers)
        if not _interior_first(ctx, assembly):
            layers.reverse()
        # ``default_lining`` is the interior-of-structure finish stack (#34) — it is not in
        # ``layers`` and it is where the gypsum lives on every framed wall in this house.
        # Leaving it out reported UNKNOWN on the whole exterior envelope, over foam that a
        # 5/8" board covers. A room may override it (``Room.wall_lining``), so this grades
        # the DEFAULT: an override that removes the board is a case this does not see, and
        # is named in the module docstring's list of what it does not do.
        layers = list(assembly.default_lining) + layers
        # Walk out from the room. The FIRST foam layer is the one R316.4 is about — foam
        # behind it is already covered by whatever covers this one.
        #
        # A layer's CAVITY FILL is foam too: spray foam in a stud or rafter bay is the
        # textbook R316.4 case — the section's own commentary is about foam behind gypsum.
        # A fill sits at its host layer's depth position, so the barrier span is the same
        # ``layers[:index]``: what protects the joist protects what is packed between the
        # joists.
        for index, layer in enumerate(layers):
            candidates = [(layer.material_ref, layer.name, layer.thickness)] + [
                (fill.material_ref, f"{layer.name} cavity",
                 layer.cavity_thickness(fill)) for fill in layer.cavity_fills
            ]
            foam = next(
                ((mat, label, thickness) for ref, label, thickness in candidates
                 if (mat := _material(ctx, ref)) is not None
                 and getattr(mat, "foam_plastic", False)),
                None,
            )
            if foam is None:
                continue
            material, label, thickness = foam
            yield _Foam(tag, material, label, thickness, layers[:index],
                        _listing_limit(material, used[tag], thickness))
            break


def exposed_foam_reports(ctx: CheckContext) -> dict[str, str]:
    """Assembly -> the report that lets its foam face the room, where nothing covers it."""
    return {foam.tag: re.split(r"\s*[(;:§]", foam.material.thermal_barrier_listing)[0]
            for foam in _first_foams(ctx)
            if foam.material.thermal_barrier_listing and foam.limit is None
            and _barrier_verdict(ctx, list(reversed(foam.inboard)))[0] != "pass"}


@check(Tier.CODE, _CID)
def foam_plastic_thermal_barrier(ctx: CheckContext) -> list[Finding]:
    """Every authored assembly whose interior-most substance is foam plastic needs a
    barrier in front of it."""
    out: list[Finding] = []
    for tag, material, label, thickness, inboard, limit in _first_foams(ctx):
        if limit and not inboard:
            out.append(_fail(_CID, f"{tag}: {thickness.fmt()} of {material.tag} "
                                   f"('{label}') is outside its listing ({limit}) and "
                                   "nothing covers it; R316.4 requires 1/2\" gypsum or "
                                   "another barrier", (tag,), _CODE))
        elif material.thermal_barrier_listing and not limit:
            out.append(_pass(_CID, f"{tag}: {thickness.fmt()} of {material.tag} "
                                   f"('{label}') needs no thermal barrier under its "
                                   f"R316.6 approval: {material.thermal_barrier_listing}",
                             _CODE))
        else:
            out.append(_barrier_finding(ctx, tag, material, label, thickness, inboard))
    if not out:
        if not ctx.model.walls:
            return [_unknown(_CID, "no wall is drawn, so no assembly is in use to read for "
                                   "foam plastic", (), _CODE)]
        return [_na(_CID, "no assembly in use puts foam plastic toward an interior face, so "
                          "R316.4 has nothing to protect", (), _CODE)]
    return out


_RIM_CID = "code.R316_5_11_rim_foam"
#: R316.5.11: spray foam on a sill plate, joist header or rim joist may stand without the
#: R316.4 barrier at <= 3 1/4", 0.5-2.0 pcf, and FSI <= 25 / SDI <= 450 by ASTM E84.
_RIM_MAX = inch(3.25)
_RIM_DENSITY_KG_M3 = (0.5 * 16.0185, 2.0 * 16.0185)
_RIM_E84 = (25.0, 450.0)


@check(Tier.CODE, _RIM_CID)
def rim_foam_exception(ctx: CheckContext) -> list[Finding]:
    """R316.5.11 — rim-cavity spray foam left without a thermal barrier, one finding a rule.

    Grades the foam the ``wall:rim_cavity_foam`` rules derive against the section's three
    limits. A failed limit is UNKNOWN, not FAIL: a ceiling below the band may still be the
    R316.4 barrier, which this does not trace.
    """
    code = "R316.5.11"
    rims: dict[str, list] = {}
    for ret in ctx.model.construction_returns:
        if ret.applies_to == "wall:rim_cavity_foam":
            rims.setdefault(ret.tag, []).append(ret)
    rules = sorted(r.tag for r in ctx.plan.library.construction_rules
                   if r.applies_to == "wall:rim_cavity_foam")
    if not rims and not rules:
        return [_na(_RIM_CID, "no construction rule sprays foam into a rim band", (), code)]
    out: list[Finding] = [
        _unknown(_RIM_CID, f"{tag} sprays rim foam but resolves no rim run (no scope_ref, "
                           "or its scope matches nothing), so its foam is not graded",
                 (tag,), code)
        for tag in rules if tag not in rims]
    for tag, returns in sorted(rims.items()):
        material = _material(ctx, returns[0].material_ref)
        thickness = max(ret.thickness_m for ret in returns)
        if material is None:
            out.append(_unknown(_RIM_CID, f"{tag}'s foam names no catalog material",
                                (tag,), code))
            continue
        cap = _RIM_MAX.meters
        if material.e84_max_thickness is not None:
            cap = min(cap, material.e84_max_thickness.meters)
        short = []
        if thickness > cap + 1e-9:
            short.append(f'{thickness / 0.0254:.2f}" exceeds {cap / 0.0254:.2f}"')
        low, high = _RIM_DENSITY_KG_M3
        if material.density is None or not low - 1e-6 <= material.density <= high + 1e-6:
            short.append(f"density {material.density} kg/m3 is not shown within 0.5-2.0 pcf")
        e84 = material.e84_indices
        if e84 is None or e84[0] > _RIM_E84[0] or e84[1] > _RIM_E84[1]:
            short.append("no ASTM E84 FSI <= 25 / SDI <= 450 is on record for it")
        if short:
            out.append(_unknown(_RIM_CID, f"{tag}: {material.tag} in {len(returns)} rim "
                                          f"run(s) is not shown to meet R316.5.11 — "
                                          f"{'; '.join(short)} — so it needs the R316.4 "
                                          "barrier, which this does not trace",
                                (tag,), code))
        else:
            out.append(_pass(_RIM_CID, f"{tag}: {thickness / 0.0254:.2f}\" of "
                                       f"{material.tag} in {len(returns)} rim run(s) meets "
                                       "R316.5.11 (thickness, density, E84) and needs no "
                                       "thermal barrier", code))
    return out
