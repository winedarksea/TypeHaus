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
