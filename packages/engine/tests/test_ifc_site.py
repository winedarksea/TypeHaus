"""IFC site emission — parcel representation + utility proxies (→ Permit-ready Phase 4)."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_ifc_site_has_representation_and_pset(catlin_ifc_path: Path):
    ifcopenshell = pytest.importorskip("ifcopenshell")

    f = ifcopenshell.open(str(catlin_ifc_path))

    sites = f.by_type("IfcSite")
    assert len(sites) == 1
    assert sites[0].Representation is not None

    props = {}
    for rel in sites[0].IsDefinedBy or ():
        pset = rel.RelatingPropertyDefinition
        if pset.is_a("IfcPropertySet") and pset.Name == "TypeHaus_Site":
            props = {p.Name: p.NominalValue.wrappedValue for p in pset.HasProperties}
    assert "parcel_area_m2" in props
    assert props["parcel_area_m2"] > 0


def test_ifc_has_utility_proxies(catlin_model_ro, catlin_ifc_path: Path):
    ifcopenshell = pytest.importorskip("ifcopenshell")

    f = ifcopenshell.open(str(catlin_ifc_path))

    proxies = [p for p in f.by_type("IfcBuildingElementProxy")
              if (p.Name or "").startswith("UTIL-")]
    # One proxy per segment: the sewer bends round PD-BW-W on its way to the street.
    assert len(proxies) == sum(len(u.path) - 1
                               for u in catlin_model_ro.plan.project.site.utilities)


def test_the_site_sheet_hangs_below_grade_rather_than_standing_on_it(catlin_model_ro,
                                                                    catlin_ifc_path: Path):
    """Soil is what is *under* the grade plane.

    A pad extruded upward from grade would put the ground Revit receives above the ground
    the viewer draws, so every slab-on-grade would stand proud of its own site.
    """
    ifcopenshell = pytest.importorskip("ifcopenshell")
    from typehaus.resolve.geometry_build import EARTH_SHEET_THICKNESS_M
    from typehaus.resolve.site_earth import site_grade_elevation_m

    site = ifcopenshell.open(str(catlin_ifc_path)).by_type("IfcSite")[0]
    solid = site.Representation.Representations[0].Items[0]
    grade = site_grade_elevation_m(catlin_model_ro)
    if solid.is_a("IfcTriangulatedFaceSet"):  # a sloping site: an open surface draped on grade
        zs = [point[2] for point in solid.Coordinates.CoordList]
        assert max(zs) <= grade + 1e-9, "the draped ground rises above the grade plane"
        assert min(zs) < grade, "a draped sheet falls away from the buildings"
        return
    assert solid.Depth == pytest.approx(EARTH_SHEET_THICKNESS_M, abs=1e-9)
    assert solid.Position.Location.Coordinates[2] == pytest.approx(
        grade - EARTH_SHEET_THICKNESS_M, abs=1e-9)
    # Still cut by everything excavated out of it, or the sheet runs through the basement.
    assert solid.SweptArea.is_a("IfcArbitraryProfileDefWithVoids")


def test_a_subfloor_deck_reaches_the_ifc_export(catlin_model_ro, catlin_ifc_path: Path):
    """Blessed diff: no emitter drew a deck, so a floor exported as joists under nothing."""
    ifcopenshell = pytest.importorskip("ifcopenshell")

    decked = [floor for floor in catlin_model_ro.floors if floor.deck_outline]
    assert decked, "the catlin house has floor systems with a subfloor"
    f = ifcopenshell.open(str(catlin_ifc_path))
    decks = {slab.Name for slab in f.by_type("IfcSlab") if slab.Name.endswith("/deck")}
    assert decks == {f"{floor.tag}/deck" for floor in decked}
    for slab in (item for item in f.by_type("IfcSlab") if item.Name.endswith("/deck")):
        assert slab.PredefinedType == "FLOOR"
        assert slab.Representation is not None


def test_true_north_reaches_the_map_conversion_and_context():
    """θ = 90°: plan +x points at grid north (up to convergence); TrueNorth = (1, 0)."""
    ifcopenshell = pytest.importorskip("ifcopenshell")
    from types import SimpleNamespace

    from typehaus import Site, deg, ft
    from typehaus.emit.ifc import lowlevel as ll
    from typehaus.emit.ifc.site import _georef

    site = Site(lat=44.97, lon=-93.26, elevation=ft(800), true_north=deg(90))
    model = SimpleNamespace(plan=SimpleNamespace(project=SimpleNamespace(site=site)))
    f = ll.new_file("test")
    ll.create_entity(f, "IfcProject", name="P")
    body = ll.add_context(f, site)
    _georef(f, None, model, body.ParentContext)
    conv = f.by_type("IfcMapConversion")[0]
    assert (conv.XAxisAbscissa, conv.XAxisOrdinate) == pytest.approx((0.0, 1.0), abs=0.01)
    assert conv.Eastings > 1e5 and conv.Northings > 1e6
    assert body.ParentContext.TrueNorth.DirectionRatios == pytest.approx((1.0, 0.0), abs=1e-9)
    assert ifcopenshell is not None
