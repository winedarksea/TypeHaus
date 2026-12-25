"""``GPart.catalog``: the raw catalog ref the folded finish key throws away."""

from __future__ import annotations

from typehaus.vocabulary.finishes import layer_material_key


def _parts(model, kind: str):
    return [(element, part) for element in model.geometry.elements
            if element.kind == kind for part in element.parts]


def test_wall_layers_carry_their_raw_material_ref(catlin_model):
    """The detail's whole job is telling one rigid insulation from another; ``material_key``
    cannot — they all fold to ``"rigid"`` through ``family_of``, which is right for a viewer
    material and useless for a hatch.

    The roof is where two different rigid materials still meet in one assembly. The wall is
    checked here for the same property one detail out — a plywood sheathing against a
    sprayed foam against a treated outrigger, none of which a folded finish key can tell
    apart either.
    """
    wall_refs = {part.catalog.material_ref for (_e, part) in _parts(catlin_model, "wall")
                 if part.catalog is not None and part.catalog.material_ref}
    assert {"closed-cell-spray-foam", "struct-1-plywood", "kdat"} <= wall_refs
    roof_refs = {part.catalog.material_ref for (_e, part) in _parts(catlin_model, "roof")
                 if part.catalog is not None and part.catalog.material_ref}
    # Two different rigid materials in one roof stack: the CDX deck against the adhered
    # butyl membrane.
    assert {"roof-adhered-butyl-ht", "struct-1-plywood"} <= roof_refs
    assert layer_material_key("polyiso", "insulation") == \
           layer_material_key("eps", "insulation")


def test_every_wall_layer_part_is_catalogued(catlin_model):
    for (element, part) in _parts(catlin_model, "wall"):
        assert part.catalog is not None, f"{element.uid}/{part.key}"
        # A cut layer's pieces (``layer:gwb-tee-0``) catalogue their source layer's name.
        assert part.catalog.name and part.key.startswith(f"layer:{part.catalog.name}")
        assert part.catalog.role
        assert part.catalog.thickness_m is not None and part.catalog.thickness_m > 0


def test_roof_bands_and_members_and_decks_are_catalogued(catlin_model):
    roof_refs = {part.catalog.material_ref for (_e, part) in _parts(catlin_model, "roof")
                 if part.catalog is not None}
    # `standing-seam-linen-white`, not the library's generic `standing-seam`: the roof took
    # its own material tag on 2026-09-18 to carry the panel's published solar reflectance,
    # which the shared library row cannot claim for every house.
    assert "standing-seam-linen-white" in roof_refs

    members = [(element, part) for (element, part) in _parts(catlin_model, "framing")]
    assert members
    for (element, part) in members:
        assert part.catalog is not None, f"{element.uid}/{part.key}"
        assert part.catalog.profile, f"{element.uid}/{part.key} has no profile"

    decks = _parts(catlin_model, "floor")
    assert decks
    assert all(part.catalog is not None and part.catalog.role == "sheathing"
               for (_e, part) in decks)


def test_a_solid_reports_what_it_is_made_of_not_concrete(catlin_model):
    """``section._solid_material``'s walk, moved into the resolver. A solid that hatches as
    concrete is right for a footing, but category alone cannot identify what a solid is made
    of: this house has crushed-stone footings, a framed platform and a sod roof band. (Its
    KDAT screen slats left the solids on 2026-10-04: SB-BW-BAND's slats are framing members.)
    """
    by_category: dict[str, set[str]] = {}
    for element in catlin_model.geometry.elements:
        solid = next((s for s in catlin_model.solids if s.uid == element.uid), None)
        if solid is None:
            continue
        for part in element.parts:
            if part.catalog is not None and part.catalog.material_ref:
                by_category.setdefault(solid.category, set()).add(part.catalog.material_ref)
    assert by_category, "no solids carried a catalog ref"
    # ** THE BLANKET RULE'S ONE RIGHT CASE, UNTIL 2026-09-15. ** A footing used to be
    # concrete by definition. 2024 IRC R403.5 permits a consolidated crushed-stone
    # footing under a nonretaining cast-in-place foundation, catlin's garage has nine
    # of them, and they hatch and bill as stone — which is the point of reading the
    # material rather than assuming it from the category.
    assert by_category.get("footing") == {"concrete", "footing-crushed-stone"}
    # Since Phase 6b a `slab` solid is a pour; the non-pour kinds resolve to their own
    # slab-family categories, and those are what must not read as concrete.
    assert by_category.get("slab") == {"concrete"}
    assert by_category.get("slab_platform", set()) - {"concrete"}
    assert by_category.get("slab_band", set()) - {"concrete"}
    assert "concrete" not in by_category.get("glazing", set())


def test_catalog_does_not_reach_model_json(catlin_model):
    """Deliberately not mirrored: a TS type for it is a fifth surface to keep in sync.

    ``test_model_json.py`` would demand one the moment the key appeared.
    """
    from typehaus.server.model_json import model_to_dict

    payload = model_to_dict(catlin_model)
    parts: list[dict] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            if "material_key" in node or "member_uid" in node:
                parts.append(node)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(payload)
    assert not [p for p in parts if "catalog" in p], "GPart.catalog leaked into model.json"
