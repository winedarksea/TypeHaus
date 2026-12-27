"""Exterior finishes, with coordinated darks from ``plan/exterior_palette.py``.

Swap the facade there, not here. Tags name the PRODUCT, never the colour, so a swap moves no
join key (prices.toml, tests, goldens). Not ``# haus: editable``: it computes from the palette.
"""

from plan.exterior_palette import (
    AZEK, CLOPAY, METAL, POWDER_RAL, UNA_CLAD_MATTE_BLACK, WINDOW,
)
from typehaus import Material

_M = METAL.label

MATERIALS_EXTERIOR_DARKS = [
    # The house's one exterior dark: rake/eave/ridge trim coil, opening casings, guards, the
    # garage fascia and the roof edge chain. Not named "*seam*": renderers key the ribbed
    # standing-seam finish off that substring and this is flat brake-formed stock.
    Material(tag="metal-dark-exterior", name=f"{_M}, formed",
             r_per_inch=0.0, density=7850.0, permeability_perm_in=0.0, hatch="metal",
             color=METAL.hex, product_ref="PROD-STOCK-DARK-TRIM-COIL",
             source=f"RF-HOUSE rake/eave/ridge trim coil, opening casings, exterior guards; {_M}, {METAL.solar}"),
    # The same colour on seamless K-style stock: a different PRODUCT, and prices.toml
    # qualifies [drainage] on the tag (roll-formed on site, not shop-brake-formed).
    Material(tag="metal-dark-kstyle", name=f"Prefinished K-style gutter coil, matched to {_M}",
             r_per_inch=0.0, density=2700.0, permeability_perm_in=0.0, hatch="metal",
             color=METAL.hex, product_ref="PROD-STOCK-DARK-KSTYLE-COIL",
             source=f"garage south eave + balcony gutter/leaders; Metal Sales publishes no K-style gutter line, so seamless aluminium coil colour-matched to {_M}"),
    # The house eave's 6" run and its 3x4 leaders: its own tag so [drainage] prices the size.
    Material(tag="metal-dark-kstyle-6", name=f"Seamless 6 in. K-style aluminium, factory black, matched to {_M}",
             r_per_inch=0.0, density=2700.0, permeability_perm_in=0.0, hatch="metal",
             color=METAL.hex, product_ref="PROD-STOCK-DARK-KSTYLE-COIL",
             source="RF-HOUSE eave gutters and leaders (notes/box_gutter_sizing.md)"),
    # The rainscreen base Z and the balcony base flashings. Metal Sales PVDF Galvalume flat
    # (owner: one maker), 24 ga stocked.
    # Galvalume's oxide does not re-form in chloride the way aluminium's does: hem every
    # edge, keep it off concrete and wet mortar.
    Material(tag="metal-flat-sheet",
             name=f"Metal Sales PVDF flat sheet, Galvalume (AZ50), {METAL.colour}",
             r_per_inch=0.0, density=7850.0, vapor_permeance_perms=0.0, hatch="metal",
             color=METAL.hex,
             source=f"rainscreen base Z-flashing, balcony base flashings; Metal Sales PVDF flat sheet in {METAL.colour} ({METAL.solar}), Galvalume AZ50; 24 ga stocked (Metal Sales PVDF flat-stock data sheet); every exposed edge hemmed; never in contact with concrete or fresh mortar"),
    # The garage stem band (24" on all four walls, 0.050") and its stem-top Z (0.040"), back
    # to aluminium 2026-10-30 for the plowed, salted apron: aluminium's oxide re-forms in
    # chloride. Una-Clad 3105-H14, made in Anoka, MN; Matte Black is stocked in both gauges
    # (Una-Clad colour chart 03/2026). 48" x 120" sheet rips into two 24" bands. Minimum bend
    # radius 2T at 0.040", 3T at 0.050", so hems are open (teardrop), never flattened. The
    # Galvalume corrugated panel oversails the Z: sealant or EPDM between, and never let the
    # aluminium touch concrete or mortar. Tag kept from the 2026-09 band.
    Material(tag="aluminum-flat-pvdf",
             name=f"Una-Clad PVDF aluminium flat sheet, {UNA_CLAD_MATTE_BLACK.colour}",
             r_per_inch=0.0, density=2700.0, vapor_permeance_perms=0.0, hatch="metal",
             color=UNA_CLAD_MATTE_BLACK.hex,
             source=f"garage ICF stem exterior band (all four walls, 0.050\") + stem-top Z-flashing (0.040\"); Una-Clad Kynar 500/Hylar 5000 pre-finished aluminium sheet, ASTM B209 3105-H14, 48\" x 120\", {UNA_CLAD_MATTE_BLACK.colour} (stocked at 0.040\" and 0.050\"), {UNA_CLAD_MATTE_BLACK.solar}; manufactured Anoka MN (Elevate TIS 2016, 2026-08-11); 2T/3T minimum bend radius, open hems; #9 316 stainless gasketed screws; sealant/EPDM where the Galvalume corrugated panel oversails the Z; never in contact with concrete or fresh mortar"),
    # The canopy's steel east posts when EAST_POST_SYSTEM = "steel": ASTM A500 Gr C HSS,
    # galvanized after fabrication (A123) then powder-coated, a "duplex" system. Coaters work
    # to RAL, so it takes METAL's nearest RAL.
    Material(tag="steel-hss-duplex", name="HSS, hot-dip galvanized + powder-coated (duplex)",
             r_per_inch=0.0, density=7850.0, permeability_perm_in=0.0, hatch="metal",
             color=POWDER_RAL.hex,
             source=f"PT-BW-RE/-RNE steel variant — ASTM A500 Gr C, ASTM A123 then powder coat RAL {POWDER_RAL.colour}, the RAL nearest {_M} (notes/canopy_garage_diaphragm.md §5; notes/exterior_darks.md)"),
    # Owner (2026-11-12): darkest stock foundation-coating colour, independent of METAL.
    # Styro lists Concrete Grey and White as stock; the other colours are special order.
    # Keep the legacy tag so assembly, price, task and section-golden join keys stay stable.
    Material(tag="foundation-coating-acrylic-tinted",
        trade="paint",
             name='Styro Industries Tuff II Concrete Grey acrylic foundation coating over mesh (1/8")',
             r_per_inch=0.0, density=1400.0, vapor_permeance_perms=5.0, coating=True,
             hatch="concrete", color="#8e8f8c",
             source='Basement exposed-XPS band, 6" below grade to wall top; Styro Industries Tuff II, stock Concrete Grey (darkest stock colour; White is the other stock option), over Sticky Mesh HD; two 1/16" coats. Display grey is the library approximation, not a measured maker chip. Styro colour sheet, read 2026-11-12: https://images.thdstatic.com/catalog/pdfImages/9e/9ecc5d27-5094-4503-b1f4-d88cefa6b450.pdf'),
    # Site paint on the exterior door faces and frames: no product named, so matched to METAL.
    Material(tag="door-paint-exterior", name=f"Exterior door field paint, matched to {_M}",
             coating=True, color=METAL.hex, finish="paint",
             source=f"Site-applied coating approved for fiberglass/composite frame, matched to a physical {_M} chip; factory colour quote alternate."),
    # The French doors' composite frame (`french_door_installations.py`), field-painted with
    # the door paint above, so it takes the same colour.
    Material(tag="composite-door-frame", name="Therma-Tru composite exterior frame and trim",
             color=METAL.hex,
             source=f"2026 Comp 6.4/6.46; composite profiles, no exposed wood. Exterior face site-painted with door-paint-exterior, matched to {_M} (notes/exterior_darks.md)."),
    # Window frames, by product (`WindowType.frame_material_ref`).
    Material(tag="drutex-alucover-cap", name=f"Drutex Alucover aluminium cap, RAL {WINDOW.colour} matt",
             hatch="metal", color=WINDOW.hex,
             source=f"Drutex IGLO Energy Alucover exterior cap, RAL {WINDOW.colour} matt powder coat (plan/opening_products.py); the configurator offers the full RAL palette for the cap (drutex.com/en-us/products/iglo-energy-alu-cover.html, read 2026-11-07). Colour is RAL's own sRGB (ral-farben.de colour list, read 2026-11-07)."),
    Material(tag="aliplast-maxlight-powder", name=f"Aliplast Max Light powder coat, RAL {WINDOW.colour} matt",
             hatch="metal", color=WINDOW.hex,
             source=f"Aliplast Max Light Modern frame and sash, RAL {WINDOW.colour} matt powder coat, matched to the Drutex caps (plan/opening_products.py); Aliplast powder-coats any RAL to Qualicoat (professionals.aliplast.com/en/colour-palette, read 2026-11-07). Colour is RAL's own sRGB."),
    # The overhead door's leaf (`DT-EXT-OVERHEAD192.leaf_material_ref`).
    Material(tag="clopay-classic-steel", name=f"{CLOPAY.label} factory paint",
             hatch="metal", color=CLOPAY.hex,
             source="Clopay Classic Steel GDU293, Charcoal. Colour sampled from Clopay's paint-color-charcoal chip (clopaydoor.com, read 2026-10-30). The black family wants Black, but clopaydoor.com/classic lists it only as premium, \"available on select models\" (Home Depot GDU266 is R-6.5): ask the dealer for Black at R-12.9 (open, 2026-11-07)."),
    # The French doors' returns and casing.
    Material(tag="captivate-sheet", name=f"{AZEK.label} 3/4 inch sheet trim",
             color=AZEK.hex, product_ref="PROD-AZEK-CAPTIVATE-SHEET",
             source=f"AZEK 2026 product guide AS03448096, 3/4 x 48 x 96 smooth sheet; Captivate {AZEK.colour} factory finish. Field-rip returns/casing; two sheets for both doors. Colour sampled from AZEK's Captivate swatch (azekexteriors.com/products/trim-moulding/prefinished/, read 2026-11-07); a physical sample governs."),
]
