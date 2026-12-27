"""Catlin's feeder panels: two copies of the library's panel rows, and the garage subpanel.

NOT ``# haus: editable``: the editable dialect has no ``model_copy``, and a panel type is
catalog data, not geometry. The backup subpanel stays in plan/mep_electrical.py.
"""

from library.electrical import panel_type

from typehaus import ElectricalDeviceType, Product, Service, ServicePort, ft, inch

# The backup subpanel's type lives in plan/mep_electrical.py (editable); its product here.
_QO225_SHEET = ("Schneider Electric product data sheet QO154L225PG (Jul 2021), read 2026-12-26: "
                "'225A convertible main lugs', 54 spaces, 'Wire Size AWG 6...300 kcmil "
                "aluminium/copper', 'Max Short Circuit Current Rating 65 kA', 39.37 x 14.25 in, "
                "box 12, cover ordered separately "
                "(https://powermaticstoragepublic.s3-us-west-1.amazonaws.com/PartAttachment/"
                "1911898/Product%20Datasheet-1631030835687.pdf)")

PANEL_PRODUCTS = (
    Product(tag="PROD-SQUARED-QO154L225PG", brand="Square D", model="QO154L225PG",
            name="QO load centre, 225 A convertible main lugs, 54 spaces, NEMA 1",
            source=_QO225_SHEET),
    Product(tag="PROD-SQUARED-QO112L125PG", brand="Square D", model="QO112L125PG",
            name="QO load centre, 125 A main lugs, 12 spaces, NEMA 1",
            source="Schneider Electric product data sheet QO112L125PG, read 2026-11-14 "
                   "(https://www.se.com/us/en/product/QO112L125PG/)"),
)

PANEL_TYPES = (
    # ``bus_amps=225`` is what `code.NEC_705_12_interconnection` runs the 120% rule against:
    # 1.2 x 225 = 270 A over a 200 A feeder breaker plus the 41.25 A source.
    #
    # ``service_amps=200`` is the OCPD ahead of this panel, the 200 A feeder breaker in
    # ED-M-METER (main-lug panel). Without it the 705.12 check borrows the 320 A service size.
    # ``sccr_a``: the sheet's 65 kA is the enclosure's maximum. With no main of its own the panel is worth
    # its 10 kA QO branch breakers until a listed series rating with the meter-main is shown (408.6). 4/0 Al feeder is inside the lugs' 6 AWG-300 kcmil range.
    # Cover: QOCMF54UC surface (se.com lists QO154L225PG with it; confirm on order).
    panel_type("ED-T-PANEL-225A", tag="ED-T-PANEL",
               name="225A bus, main lugs, 54 spaces (feeder 1 of the 320A service)",
               sccr_a=10000, product_ref="PROD-SQUARED-QO154L225PG",
               source=_QO225_SHEET + "; plus QOCMF54UC surface cover, 1.04 in deep: "
                                     "se.com/us/en/product/QOCMF54UC",
               # Lugs at the top of the interior, fed from above (convertible main).
               main_feed_end="top", main_lugs=True,
               # Type 1 cover, mains top: "hinged on the Right side ... standard design and
               # CANNOT be changed" (Schneider FAQ FA100849, read 2026-11-28; QO and Homeline).
               door_hinge="right"),
    # Feeder 2 of the Class 320 service: the wellness and EV loads, which are what made the
    # 120.82 total need a service upgrade in the first place. 20 spaces for the 5 two-pole
    # circuits in use, including the workshop. ``bus_amps=200`` equals the main:
    # nothing backfeeds this bus, and a 225A bus here would buy headroom nobody needs.
    panel_type("ED-T-PANEL-200A", tag="ED-T-PANEL-2",
               name="200A main (feeder 2 of the 320A service)", sccr_a=22000,
               # Homeline Type 1 cover, same fixed right hinge as ED-T-PANEL (FAQ FA100849).
               door_hinge="right",
               ports=(ServicePort(tag="feed", service=Service.POWER_240,
                                  position=(ft(0), ft(0), ft(0))),)),
    # The garage subpanel (owner, 2026-11-14): one 90 A feeder from ED-B-PANEL-2, so the
    # garage is one supply (225.30) and its main breaker is the 225.31 building disconnect.
    # Square D HOM1224M100PRB product data sheet (se.com): 12 spaces / 24 circuits, 100 A
    # main breaker, "Bus Rated Current 125.0 A", "Max Short Circuit Current Rating 22 kA",
    # main lugs "AWG 6...AWG 1 copper", NEMA 3R, 18.9 x 14.8 x 4.5 in, operating ambient
    # 23-104 F (the garage is unheated: electrician to confirm). No ``bus_amps``: nothing
    # backfeeds it. Ground bar ordered separately (PK-series kit).
    ElectricalDeviceType(tag="ED-T-PANEL-GARAGE",
                         name="Square D Homeline HOM1224M100PRB, 100A main breaker, 12 spaces, "
                              "NEMA 3R (garage subpanel)",
                         footprint=(inch(14.8), inch(4.5)), height=inch(18.9),
                         plan_symbol="panel", spaces=12, service_amps=100, sccr_a=22000,
                         # NEMA 3R side-hinged: "requires a minimum of 1.25" on the left side
                         # ... for the door to open" (Schneider FAQ FA123730, read 2026-11-28).
                         # The sheet gives that clearance, not the hinge side: left is read from it.
                         door_hinge="left",
                         source="Square D HOM1224M100PRB product data sheet (Schneider "
                                "Electric): 12 spaces, 100 A main, 22 kA, 18.9 x 14.8 x 4.5 in",
                         ports=(ServicePort(tag="feed", service=Service.POWER_240,
                                            position=(ft(0), ft(0), ft(0))),)),
)
