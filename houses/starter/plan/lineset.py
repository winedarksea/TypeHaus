# haus: editable
# The heat pump's lineset (decision #139): one PipeRun, 3/4" vapour x 3/8" liquid ACR, lagged
# and taped with the control cable into one bundle, outdoor unit -> cased coil. In through the
# east rim beside the pad, down out of the x 416-432 bay, west along y=84 under FS-MAIN
# (clear of the supply trunk's y 92-108), south past the gas drop to the coil's side (its stubs, not its body).
# Filed on basement (datum -8'-9 3/8"): elevations are basement-relative.

from typehaus import LinesetStandard, PipeRun, PipeSystem, Product, ft, inch, pt

LINESET_PRODUCTS = (
    Product(tag="PROD-LINESET-KIT", brand="(retail)", model="3/4 x 3/8 in. line set",
            name="Pre-insulated 3/4 x 3/8 in. ACR line set, brazed at both ends",
            source="Retail line set: soft ACR pair, 1/2 in. closed-cell lagging on the suction line, sold in 25/35/50 ft. Brand CONFIRM at order."),
)

LINESET_STANDARD = [
    LinesetStandard(uid="HX6400V731", tag="LINESET-STANDARD",
                    stock_kit_lengths=(ft(25), ft(35), ft(50)),
                    service_loop=ft(2), insulation='1/2" closed-cell elastomeric',
                    control_cable_diameter=inch(0.5), kit_product_ref="PROD-LINESET-KIT",
                    port_tolerance=inch(18),
                    source="House standard: one pre-insulated line set per system, 2 ft service loop, brazed at the coil and the outdoor valves. Port tolerance 18 in.: both units' stations are schematic centres, and the GLZS5's valves sit at its cabinet corner, 14 1/2 in. off its centre."),
]

LINESETS_BASEMENT = [
    PipeRun(uid="62D40RMBSX", tag="PR-B-RFG-HP", system=PipeSystem.REFRIGERANT, serves=("EQ-B-COIL",),
            material="copper_acr", diameter=inch(0.75), liquid_diameter=inch(0.375),
            path=(pt(inch(445.5), inch(84)), pt(inch(440), inch(84)), pt(inch(440), inch(84)),
                  pt(inch(424), inch(84)), pt(inch(424), inch(84)), pt(inch(205), inch(84)),
                  pt(inch(205), inch(44)), pt(inch(205), inch(44)), pt(inch(200.5), inch(44))),
            elevations=(inch(90.375), inch(90.375), inch(99.375), inch(99.375), inch(84),
                        inch(84), inch(84), inch(47.625), inch(47.625))),
]
