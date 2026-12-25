"""What the sawn-wood calculations share: the stock a member's assembly names, and NDS §3.7.1."""

from __future__ import annotations

import math
from typing import Any

#: NDS 2018 §3.7.1.5's c for sawn lumber.
SAWN_C = 0.8


def column_stability(length_in: float, least_in: float, fc_star_psi: float,
                     emin_psi: float) -> tuple[float, float]:
    """NDS §3.7.1.5: ``(F_cE, C_P)`` of a sawn member, K_e = 1.0 pinned head and foot."""
    fce = 0.822 * emin_psi / (length_in / least_in) ** 2
    ratio = fce / fc_star_psi
    term = (1.0 + ratio) / (2.0 * SAWN_C)
    return fce, term - math.sqrt(term ** 2 - ratio / SAWN_C)


def structural_stock(ctx: Any, assembly: str | None) -> tuple[Any, str | None, str]:
    """``(library material, its stress_grade, that in words)`` of ``assembly``'s STRUCTURE
    layer. The grade picks an NDS row; ``None`` is a gap to report, never a species assumed."""
    from typehaus.resolve.assembly_material import assembly_structure_material

    ref = assembly_structure_material(ctx.plan, assembly)
    material = ctx.plan.library.material(ref) if ref else None
    grade = getattr(material, "stress_grade", None)
    return material, grade, grade or f"{ref or 'no material'}, which states no stress_grade"


# Table 4D explicitly publishes these Southern Pine timber values for WET service.
FC_WET_PSI = 525.0
FB_WET_PSI = 850.0
EMIN_WET_PSI = 440_000.0
#: ``Material.stress_grade`` -> (Fc, Fb, E_min psi), the wet row above.
TIMBER_WET = {"Southern Pine No. 2": (FC_WET_PSI, FB_WET_PSI, EMIN_WET_PSI)}

#: ``Material.stress_grade`` -> (Fc-perp psi, wet C_M): NDS 2018 Supplement Table 4D timbers and
#: NDS Table 4.3.8 — the chord post the plates bear on is graded wet like the rest of it. A
#: grade with no row here is reported, never read as Southern Pine.
POST_FC_PERP = {"Southern Pine No. 2": (375.0, 0.67)}


def fc_perp_of(ctx: Any, tag: str, assembly: str | None,
               missing: list[str]) -> tuple[float, float] | None:
    """``POST_FC_PERP`` for the timber ``tag``'s assembly names, or ``None`` and the gap."""
    _material, grade, stated = structural_stock(ctx, assembly)
    row = POST_FC_PERP.get(grade or "")
    if row is None:
        text = (f"wet NDS design values for {tag}'s species and grade (it is {stated}; known "
                f"here: {', '.join(POST_FC_PERP)})")
        if text not in missing:
            missing.append(text)
    return row
