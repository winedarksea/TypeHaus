"""What the sawn-wood calculations share: the stock a member's assembly names."""

from __future__ import annotations

from typing import Any


def structural_stock(ctx: Any, assembly: str | None) -> tuple[Any, str | None, str]:
    """``(library material, its stress_grade, that in words)`` of ``assembly``'s STRUCTURE
    layer. The grade picks an NDS row; ``None`` is a gap to report, never a species assumed."""
    from typehaus.resolve.assembly_material import assembly_structure_material

    ref = assembly_structure_material(ctx.plan, assembly)
    material = ctx.plan.library.material(ref) if ref else None
    grade = getattr(material, "stress_grade", None)
    return material, grade, grade or f"{ref or 'no material'}, which states no stress_grade"
