"""Structural and non-structural wood panels."""

from __future__ import annotations

from typehaus.library.materials._common import _APA
from typehaus.model import Material

MATERIALS: tuple[Material, ...] = (
    Material(
        tag="osb",
        name="OSB sheathing",
        structural_panel=True,
        sheet_stock=True,
        r_per_inch=1.25,
        density=650.0,
        permeability_perm_in=0.4,
        hatch="osb",
        color="#c9a86a",
        source=f'{_APA}: OSB 7/16" 0.91, 15/32-1/2" 0.70, 19/32-5/8" 0.72, '
        '23/32-3/4" 0.49 perm — 0.35-0.45 perm-in across those four thicknesses',
    ),
    Material(
        tag="struct-1-plywood",
        name="Structural 1 plywood",
        structural_panel=True,
        sheet_stock=True,
        r_per_inch=1.25,
        density=600.0,
        # NDS 2018 Table 12.3.3B: Structural I plywood, all plies Group 1 species.
        specific_gravity=0.50,
        permeability_perm_in=0.30,
        hatch="osb",
        color="#c9a86a",
        source=f'{_APA}: 0.8 perm for 3/8" Exterior-type plywood (species-weighted '
        "from a 0.45-1.43 perm dry-cup series) = 0.30 perm-in",
    ),
    # ZIP-R is a bonded WRB/OSB/polyiso/facer sandwich, not a depth of one substance, so its
    # rating is authored as a panel permeance.
    Material(
        tag="zip-r",
        name="ZIP System R-sheathing",
        sheet_stock=True,
        r_per_inch=4.0,
        # 59 lb per 4x8 R-6 panel (R-3: 57 lb): Huber, R-sheathing Panel Weights and Quantities.
        areal_density_kg_m2=9.0,
        vapor_permeance_perms=0.95,
        hatch="osb",
        color="#3f6d3a",
        source="Huber ZIP System R-sheathing published ASTM E96 Procedure B (wet cup) "
        "assembly permeance 0.8-1.1 perm; midpoint of the published range",
    ),
    # Plain ZIP — OSB with a bonded WRB facer, no foam. Unlike ZIP-R it *is* a depth of one
    # substance (the facer is a film), so it carries an R per inch like the OSB it is, and
    # its rating is authored as a panel permeance because the facer, not the wood, governs.
    # The taped seams are what make it the air barrier; the panel is the vapour retarder.
    Material(
        tag="zip-sheathing",
        name="ZIP System sheathing",
        structural_panel=True,
        sheet_stock=True,
        r_per_inch=1.25,
        density=650.0,
        vapor_permeance_perms=2.0,
        hatch="osb",
        color="#3f6d3a",
        source="Huber ZIP System sheathing published ASTM E96 Procedure A (dry cup) "
        'panel permeance 2-3 perm at 7/16-1/2"; low end of the published range',
    ),
    Material(
        tag="plywood-subfloor",
        name='3/4" plywood subfloor',
        sheet_stock=True,
        r_per_inch=1.25,
        density=600.0,
        permeability_perm_in=0.30,
        hatch="osb",
        color="#c9a86a",
        source=f'{_APA}: 0.8 perm for 3/8" Exterior-type plywood = 0.30 perm-in',
    ),
    Material(
        tag="osb-subfloor",
        name='3/4" T&G OSB subfloor',
        sheet_stock=True,
        r_per_inch=1.25,
        density=650.0,
        permeability_perm_in=0.4,
        hatch="osb",
        color="#c9a86a",
        source=f'{_APA}: 23/32-3/4" OSB 0.49 perm; Sturd-I-Floor 24 oc, tongue and groove',
    ),
    Material(
        tag="cabinet-plywood",
        trade="carpentry",
        name='Paint-grade veneer-core hardwood plywood (nominal 5/8")',
        r_per_inch=1.25,
        density=610.0,
        permeability_perm_in=0.30,
        hatch="lumber",
        color="#c8a97a",
        source=("Paint-grade veneer-core hardwood plywood catalog properties; "
                "permeance per APA plywood data. Measure delivered panels and shim "
                "to the adjacent 5/8 in. drywall finish plane."),
    ),
    Material(
        tag="cdx-plywood",
        # No thickness: the layer carries it (15/32", 19/32" and 5/8" in catlin alone).
        name="CDX sheathing plywood, 4- or 5-ply, Exposure 1",
        structural_panel=True,
        sheet_stock=True,
        r_per_inch=1.25,
        density=600.0,
        # NDS Table 12.3.3B (11.3.2B in earlier editions), "other grades" of plywood, as quoted
        # at web.mst.edu/jthomas/classes/5260/concept/11/05 (read 2026-12-25).
        specific_gravity=0.42,
        permeability_perm_in=0.30,
        hatch="osb",
        color="#c9a86a",
        source="APA Rated Sheathing CDX properties and published plywood permeance data.",
    ),
    Material(
        tag="plywood-underlayment-sanded",
        name='23/32" sanded-face underlayment plywood, T&G (Sturd-I-Floor 24 oc)',
        sheet_stock=True,
        r_per_inch=1.25,
        density=600.0,
        permeability_perm_in=0.30,
        hatch="osb",
        color="#dcc79a",
        source="APA underlayment/subfloor and Sturd-I-Floor published properties.",
    ),
)
