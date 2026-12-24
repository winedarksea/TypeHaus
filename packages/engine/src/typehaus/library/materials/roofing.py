"""Asphalt-shingle roofing and the formed aluminium that flashes it (decisions 21-25)."""

from __future__ import annotations

from typehaus.model import Material, ShingleSpec, inch

_OC_DURATION = ("Owens Corning TruDefinition Duration: install instructions Pub. 10014283-L "
                "(07/2026) https://www.owenscorning.com/dms/10014283; brochure Pub. 10024201-E "
                "(08/2026) https://www.owenscorning.com/dms/10024201")

MATERIALS: tuple[Material, ...] = (
    Material(
        tag="asphalt-shingle",
        name="Laminated asphalt shingle, OC TruDefinition Duration",
        # ASHRAE Handbook of Fundamentals, Ch. 26 Table 1: asphalt shingles R-0.44 as
        # installed, spread over the nominal 1/4" the assembly gives them.
        r_per_inch=0.44 / 0.25,
        density=1100.0,
        vapor_permeance_perms=0.0,
        hatch="membrane",
        # OC Duration "Estate Gray" (charcoal grey, not Onyx Black); chip read as ~#4a4b4d.
        color="#4a4b4d",
        finish="laminated-shingle",
        shingle=ShingleSpec(
            d7158_class="H", d3161_class="F",
            # The instructions' listed "use 6 fasteners" pattern (decision 21).
            nails_per_shingle=6,
            nail_shank_in=0.105, nail_head_in=0.375, nail_penetration_in=0.75,
            exposure=inch(5.625), width=inch(39.375),
            source=_OC_DURATION,
        ),
        source=f"{_OC_DURATION}; ASTM D3462, D7158 Class H, D3161 Class F; "
        "UL 2218 and FM 4473 Class 3 impact resistance (brochure Pub. 10024201-E fn. 6)",
    ),
    Material(
        tag="asphalt-starter-strip",
        name="Asphalt shingle starter strip, the shingle maker's starter course",
        hatch="membrane", color="#4a4b4d",  # Estate Gray, as the field shingle
        source=f"Starter course at the eaves and rakes per {_OC_DURATION}",
    ),
    Material(
        tag="shingle-ridge-vent",
        name="Shingle-over rigid ridge vent, GAF Cobra Snow Country Advanced (filtered)",
        hatch="membrane", color="#2b2b2b",  # black plastic, under the caps
        source="GAF Cobra Snow Country Advanced, 12 in. caps: 13-13/16 x 7/8 x 48 in., NFVA "
        "18 in2/LF, 3 in. ring shank nails and EasyTear included; Miami-Dade NOA 18-0521.04, "
        "GAF Cobra 4 ft plastic ridge vent instructions (7/19, #092), FL6267 s.4",
    ),
    Material(
        tag="attic-vent-baffle",
        name="AccuVent ACBP11739 vent baffle",
        hatch="membrane", color="#2b2b2b",
        source="Brentwood Industries Original AccuVent ACBP11739, for 24 in. o.c.: 1.5 x 22.5 x "
        "41 in., 25.7 sq in. of airflow, recycled PVC, one per truss bay (READ 2026-12-24, "
        "https://www.brentwoodindustries.com/product-categories/accuvent)",
    ),
    Material(
        tag="asphalt-ridge-cap",
        name="Hip and ridge shingle, OC ProEdge",
        hatch="membrane", color="#4a4b4d",  # Estate Gray, as the field
        source="OC ProEdge Hip & Ridge, install instructions Pub. 10017200 (04/2025): 12 in. "
        "pieces, 6 in. exposure; data sheet Pub. 10016668-H (03/2017): 22 shingles/bundle, "
        "33 LF/bundle. Ply thickness unpublished: a house standard",
    ),
    Material(
        tag="ridge-vent-nail-3in",
        name="Galvanized 3 in. ring shank ridge nail, 12 ga, 3/8 in. head",
        hatch="metal", color="#9a9a9a",
        source="Supplied with GAF Cobra Snow Country Advanced / Rigid Vent 3 for the cap "
        "shingles; OC ProEdge instructions: 12 ga, 3/8 in. head, through plywood/OSB",
    ),
    Material(
        tag="roofing-nail-galvanized",
        name="Galvanized roofing nail, 12 ga (0.105 in.) shank, 3/8 in. head",
        hatch="metal", color="#9a9a9a",
        source="IRC R905.2.5: galvanized steel, 12 ga shank, 3/8 in. head, 3/4 in. into or "
        "through the deck",
    ),
    Material(
        tag="aluminum-coil-prefinished",
        name="Prefinished aluminium coil stock, 0.019 in. (drip edge, flashing, fascia wrap)",
        r_per_inch=0.0,
        density=2700.0,
        vapor_permeance_perms=0.0,
        hatch="metal",
        color="#f2f0ea",
        source="IRC R905.2.8.1: base and cap flashing not less than 0.019 in. metal; "
        "aluminium density 2700 kg/m3",
    ),
    Material(
        tag="steel-valley-24ga-prefinished",
        name="Prefinished G90 steel valley flashing, 24 ga (0.0239 in.), W-profile",
        r_per_inch=0.0,
        density=7850.0,
        vapor_permeance_perms=0.0,
        hatch="metal",
        color="#3a3c3e",
        source="IRC Table R905.2.8.2: galvanized steel 0.0179 in. (26 ga G90) minimum; "
        "24 ga nominal 0.0239 in. (MSG)",
    ),
)
