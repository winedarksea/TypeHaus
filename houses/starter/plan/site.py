# haus: editable
# A flat Minnesota lot, 80' x 100', street to the south (the house's long side faces it).
#
# Design basis (decision 12): Pg 50 psf (Minn. R. 1303.1700, outside the 29 northern
# counties); V_ult 115 mph statewide (Minn. R. 1309.0301), Exposure B, Risk Category II.
# `grade` is the flat finished grade, 2'-0" under the main deck: the foundation top
# (-1'-1 3/8") stands 10 5/8" clear of it (R404.1.6 asks 6").
from typehaus import (
    SetbackSpec,
    Site,
    StreetFrontage,
    UtilityKind,
    UtilityLine,
    deg,
    degF,
    ft,
    pt,
)

SITE = Site(
    lat=44.9778,
    lon=-93.2650,
    elevation=ft(830),
    crs="EPSG:26915",
    true_north=deg(0),
    grade=ft(-2),
    design_temp_heating=degF(-15),
    design_temp_cooling=degF(90),
    ground_snow_load_psf=50.0,
    design_wind_speed_mph=115.0,
    wind_exposure="B",
    risk_category="II",
    parcel_basis="placeholder",
    # Edge 0 (y=-30') is the street line.
    parcel=(pt(ft(-22), ft(-30)), pt(ft(58), ft(-30)), pt(ft(58), ft(70)),
            pt(ft(-22), ft(70))),
    setbacks=(
        SetbackSpec(edge=0, distance=ft(25), label="FRONT"),
        SetbackSpec(edge=1, distance=ft(10), label="SIDE"),
        SetbackSpec(edge=2, distance=ft(25), label="REAR"),
        SetbackSpec(edge=3, distance=ft(10), label="SIDE"),
    ),
    streets=(StreetFrontage(name="TBD", edge=0, right_of_way_ft=60.0),),
    # Every service comes in from the street. Gas ends at the meter on the south wall,
    # east of the front door; power is an underground lateral to the meter socket beside
    # it, and the 200 A main panel is in the basement behind that wall. Sewer and water
    # enter through the south foundation wall under the mudroom/laundry wet wall.
    utilities=(
        UtilityLine(kind=UtilityKind.SEWER, path=(pt(ft(21), ft(-30)), pt(ft(21), ft(0))),
                    entry=pt(ft(21), ft(0)), depth=ft(7)),
        UtilityLine(kind=UtilityKind.WATER, path=(pt(ft(23), ft(-30)), pt(ft(23), ft(0))),
                    entry=pt(ft(23), ft(0)), depth=ft(7)),
        UtilityLine(kind=UtilityKind.GAS, path=(pt(ft(28), ft(-30)), pt(ft(28), ft(0))),
                    entry=pt(ft(28), ft(0)), depth=ft(3)),
        UtilityLine(kind=UtilityKind.POWER, path=(pt(ft(31), ft(-30)), pt(ft(31), ft(0))),
                    entry=pt(ft(31), ft(0)), depth=ft(3)),
    ),
)
