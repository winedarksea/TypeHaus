"""The wood-frame wall row of the place's prescriptive table (2012 IECC Table R402.1.1).

The table's R-values are NOMINAL insulation (cavity + continuous), not an assembly R: "R-20
or 13+5". R402.1.4 lets the assembly's own U-factor stand in for it (Table R402.1.3), which is
how a wall whose insulation is not a cavity batt passes.
"""

from __future__ import annotations

from typehaus.analysis import assembly_r_value
from typehaus.jurisdictions import PrescriptiveEnvelope
from typehaus.model.enums import LayerFunction

UNSTATED = "not stated for this place"


def r_text(value: float) -> str:
    return f"R-{value:.1f}".removesuffix(".0")


def pair_text(cavity: float, continuous: float) -> str:
    return f"R-{cavity:.0f}" + (f"+{continuous:.0f}" if round(continuous) else "")


def required_r(envelope: PrescriptiveEnvelope) -> str:
    """``R-20 or 13+5``; ``""`` where the place states no wall row."""
    return " or ".join(pair_text(*option) if at == 0 else pair_text(*option)[2:]
                       for at, option in enumerate(envelope.wall_options))


def required_u(envelope: PrescriptiveEnvelope) -> str:
    return f"U-{envelope.wall_u_max:g}" if envelope.wall_u_max is not None else ""


def required_wall(envelope: PrescriptiveEnvelope) -> str:
    """Both forms of the row, ``R-20 or 13+5 (U-0.057)``."""
    r, u = required_r(envelope), required_u(envelope)
    return f"{r} ({u})" if r and u else r or u or UNSTATED


def meets_wood_wall_r(envelope: PrescriptiveEnvelope, cavity: float, continuous: float) -> bool:
    return any(cavity + 1e-6 >= c and continuous + 1e-6 >= e for c, e in envelope.wall_options)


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


def wood_wall_verdict(plan, tag: str,
                      envelope: PrescriptiveEnvelope | None) -> tuple[str, str, str]:
    """(required, provided, verdict) for one above-grade wall assembly: both figures on the
    basis it passes by, the insulation's R or the whole wall's U."""
    either = required_wall(envelope) if envelope is not None else UNSTATED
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
    if envelope is None:
        return either, provided, "unknown"
    if meets_wood_wall_r(envelope, cavity, ci):
        return required_r(envelope), provided, "pass"
    if envelope.wall_u_max is not None and u <= envelope.wall_u_max + 1e-9:
        return required_u(envelope), f"U-{u:.3f}", "pass"
    return either, f"{provided}, U-{u:.3f}", "unknown" if either == UNSTATED else "fail"
