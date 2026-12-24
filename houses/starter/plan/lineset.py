# haus: editable
# The heat pump's lineset (decision #139): one PipeRun, 3/4" vapour x 3/8" liquid ACR, lagged
# and taped with the control cable into one bundle, outdoor unit -> cased coil. Down off the
# stand's valves, in through the north rim at x=32'-9 1/2" (FS-MAIN's 384-400 bay), down out of
# the bay, south under BM-MAIN-E, then west along y=86 (south of the supply trunk) to the
# coil's side (its stubs, not its body).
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
            path=(pt(inch(393.5), inch(338)), pt(inch(393.5), inch(318)), pt(inch(393.5), inch(318)),
                  pt(inch(393.5), inch(300)), pt(inch(393.5), inch(300)), pt(inch(393.5), inch(170)),
                  pt(inch(393.5), inch(170)), pt(inch(393.5), inch(140)), pt(inch(393.5), inch(140)),
                  pt(inch(393.5), inch(86)), pt(inch(205), inch(86)), pt(inch(205), inch(40.125)),
                  pt(inch(205), inch(40.125)), pt(inch(200.5), inch(40.125))),
            elevations=(inch(108), inch(108), inch(99.375), inch(99.375), inch(85), inch(85),
                        inch(78), inch(78), inch(85), inch(85), inch(85), inch(85), inch(47.625),
                        inch(47.625))),
]
