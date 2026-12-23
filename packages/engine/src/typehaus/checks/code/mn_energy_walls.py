"""The wood-frame wall row of MN Table R402.1.1 (2012 IECC with Minn. R. 1322), CZ 6.

The table's R-values are NOMINAL insulation (cavity + continuous), not an assembly R: "R-20
or 13+5". R402.1.4 lets the assembly's own U-factor stand in for it (Table R402.1.3, CZ 6
frame wall U-0.057), which is how a wall whose insulation is not a cavity batt passes.
"""

from __future__ import annotations

from typehaus.analysis import assembly_r_value
from typehaus.model.enums import LayerFunction

#: (cavity R, continuous R) pairs of the CZ 6 wood-frame wall row, either one passing.
CZ6_WOOD_WALL_OPTIONS = ((20.0, 0.0), (13.0, 5.0))
#: Table R402.1.3, CZ 6 frame wall.
CZ6_WOOD_WALL_U_MAX = 0.057
REQUIRED_R, REQUIRED_U = "R-20 or 13+5", f"U-{CZ6_WOOD_WALL_U_MAX:g}"


def r_text(value: float) -> str:
    return f"R-{value:.1f}".removesuffix(".0")


def pair_text(cavity: float, continuous: float) -> str:
    return f"R-{cavity:.0f}" + (f"+{continuous:.0f}" if round(continuous) else "")


def meets_wood_wall_r(cavity: float, continuous: float) -> bool:
    return any(cavity + 1e-6 >= c and continuous + 1e-6 >= e for c, e in CZ6_WOOD_WALL_OPTIONS)


def insulation_r(assembly, library) -> float | None:
    """The labelled R of every insulating layer, the lining's board included; None when a
    material has no R per inch."""
    core = nominal_r(assembly, library)
    if core is None:
        return None
    total = core[0] + core[1]
    for layer in assembly.default_lining:
        if layer.function is LayerFunction.INSULATION:
            material = library.material(layer.material_ref)
            if material is None or material.r_per_inch is None:
                return None
            total += material.r_per_inch * layer.thickness.inches
    return total


def nominal_r(assembly, library) -> tuple[float, float] | None:
    """(cavity R, continuous R) as labelled, or None when a material has no R per inch."""
    cavity = continuous = 0.0
    for layer in assembly.depth_layers():
        for fill in layer.cavity_fills:
            material = library.material(fill.material_ref)
            if material is None or material.r_per_inch is None:
                return None
            cavity += material.r_per_inch * layer.cavity_thickness(fill).inches
        if layer.function is LayerFunction.INSULATION and not layer.cavity_fills:
            material = library.material(layer.material_ref)
            if material is None or material.r_per_inch is None:
                return None
            continuous += material.r_per_inch * layer.thickness.inches
    return cavity, continuous


def wood_wall_verdict(plan, tag: str) -> tuple[str, str, str]:
    """(required, provided, verdict) for one above-grade wall assembly: both figures on the
    basis it passes by, the insulation's R or the whole wall's U."""
    either = f"{REQUIRED_R} ({REQUIRED_U})"
    assembly = plan.library.resolve_assembly(tag)
    if assembly is None:
        return either, f"UNKNOWN (assembly {tag} not found)", "unknown"
    nominal = nominal_r(assembly, plan.library)
    whole = assembly_r_value(assembly, plan.library)
    if nominal is None or whole.value is None:
        return (either, whole.fmt() if whole.value is None else "UNKNOWN (no R per inch)",
                "unknown")
    cavity, ci = nominal
    u = 1.0 / whole.value.r_us
    provided = pair_text(cavity, ci)
    if meets_wood_wall_r(cavity, ci):
        return REQUIRED_R, provided, "pass"
    if u <= CZ6_WOOD_WALL_U_MAX + 1e-9:
        return REQUIRED_U, f"U-{u:.3f}", "pass"
    return either, f"{provided}, U-{u:.3f}", "fail"
