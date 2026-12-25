"""The material family a ref reads as: wood, gypsum, metal, masonry and the rest."""

from __future__ import annotations

# Ordered substring table mirroring familyOf() in ui/src/nordic/palette.ts. First match
# wins, so more specific needles precede broader ones. Both surfaces infer a hatch family
# from the raw material ref so the 3D viewer and the glTF export agree on wood/gyp/metal/…
_FAMILY_NEEDLES: tuple[tuple[str, str], ...] = (
    ("gyp", "gypsum"), ("dry", "gypsum"),
    ("osb", "osb"), ("zip", "osb"), ("ply", "osb"),
    ("stud", "lumber"), ("lumber", "lumber"), ("wood", "lumber"), ("spf", "lumber"),
    ("rigid", "rigid"), ("xps", "rigid"), ("eps", "rigid"), ("poly", "rigid"),
    ("batt", "batt"), ("mineral", "batt"), ("fiberglass", "batt"), ("cellulose", "batt"),
    ("wrb", "membrane"), ("membrane", "membrane"), ("barrier", "membrane"),
    ("siding", "siding"), ("clad", "siding"),
    ("metal", "metal"), ("seam", "metal"), ("steel", "metal"),
    ("concrete", "concrete"), ("conc", "concrete"), ("slab", "concrete"),
    ("brick", "masonry"), ("masonry", "masonry"), ("cmu", "masonry"),
    ("block", "masonry"), ("stone", "masonry"), ("veneer", "masonry"),
)


def family_of(material_ref: str | None) -> str | None:
    """Infer a hatch/material family from a material ref by substring (first match wins).

    A Python mirror of familyOf() in ui/src/nordic/palette.ts so the glTF export colours a
    layer by its material family (wood/gyp/metal/…) exactly as the 3D viewer does.
    """
    if not material_ref:
        return None
    s = material_ref.lower()
    for needle, fam in _FAMILY_NEEDLES:
        if needle in s:
            return fam
    return None
