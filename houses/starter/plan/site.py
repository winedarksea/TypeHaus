# haus: editable
# A flat Minnesota lot, 100' x 105', street to the south (the house's long side faces it).
#
# Design basis (decision 12): Pg 50 psf (Minn. R. 1303.1700, outside the 29 northern
# counties); V_ult 115 mph statewide (Minn. R. 1309.0301), Exposure B, Risk Category II.
# `grade` is the flat finished grade, 2'-0" under the main deck: the foundation top
# (-1'-1 3/8") stands 10 5/8" clear of it (R404.1.6 asks 6").
from typehaus import (
    MonthlyNormal,
    SetbackSpec,
    Site,
    SpotElevation,
    StreetFrontage,
    UtilityKind,
    UtilityLine,
    deg,
    degF,
    ft,
    pt,
)

# Minneapolis-St. Paul Intl AP (NOAA NCEI USW00014922), U.S. Climate Normals 1991-2020:
# MLY-TAVG-NORMAL, and RH from the hourly temperature/dew-point normals (Magnus, averaged per
# month; NCEI publishes no monthly RH normal). They feed the monthly condensation gate.
_MSP_1991_2020_NORMALS = (
    MonthlyNormal(temp_f=16.2, rh=73.7),  # January
    MonthlyNormal(temp_f=20.6, rh=70.2),  # February
    MonthlyNormal(temp_f=33.3, rh=64.5),  # March
    MonthlyNormal(temp_f=47.1, rh=55.6),  # April
    MonthlyNormal(temp_f=59.5, rh=57.2),  # May
    MonthlyNormal(temp_f=69.7, rh=62.4),  # June
    MonthlyNormal(temp_f=74.3, rh=64.4),  # July
    MonthlyNormal(temp_f=71.8, rh=67.5),  # August
    MonthlyNormal(temp_f=63.5, rh=67.0),  # September
    MonthlyNormal(temp_f=49.5, rh=65.1),  # October
    MonthlyNormal(temp_f=34.8, rh=69.4),  # November
    MonthlyNormal(temp_f=22.0, rh=75.0),  # December
)

SITE = Site(
    lat=44.9778,
    lon=-93.2650,
    elevation=ft(830),
    true_north=deg(0),
    grade=ft(-2),
    design_temp_heating=degF(-15),
    design_temp_cooling=degF(88),
    monthly_normals=_MSP_1991_2020_NORMALS,
    ground_snow_load_psf=50.0,
    design_wind_speed_mph=115.0,
    wind_exposure="B",
    risk_category="II",
    # No soils report: presume IRC Table R401.4.1's lowest row (CL, ML, MH, CH: 1,500 psf), not
    # the profile's metro GM (2,000). ML keeps R404's 45 psf/ft column. A real site replaces it.
    soil_class="ML",
    # Owner's assumption, not a soils report: the cast egress court's footing only (note f).
    cast_well_soil_bearing_psf=2000.0,
    parcel_basis="placeholder",
    # Edge 0 (y=-35') is the street line.
    parcel=(pt(ft(-22), ft(-35)), pt(ft(78), ft(-35)), pt(ft(78), ft(70)),
            pt(ft(-22), ft(70))),
    setbacks=(
        SetbackSpec(edge=0, distance=ft(25), label="FRONT"),
        SetbackSpec(edge=1, distance=ft(10), label="SIDE"),
        SetbackSpec(edge=2, distance=ft(25), label="REAR"),
        SetbackSpec(edge=3, distance=ft(10), label="SIDE"),
    ),
    streets=(StreetFrontage(name="TBD", edge=0, right_of_way_ft=60.0),),
    # R401.3: finished grade falls 6" in the first 10' off the foundation, two stations a
    # side (4' out at 3" down, 9' out at 6" down); the east pair off the garage's frost wall.
    # Clear of the patio, pads and services.
    spot_elevations=(
        # The lawn behind the walk is filled level with it, or it would pond there: the water
        # runs over the walk to the south. South of the gate pad it stays under the pad.
        SpotElevation(position=pt(ft(12, 6), ft(-4)), elevation=ft(-2, -3.5)),
        SpotElevation(position=pt(ft(21, 4), ft(-4)), elevation=ft(-2, -0.75)),
        SpotElevation(position=pt(ft(29), ft(-4)), elevation=ft(-2, -1)),
        SpotElevation(position=pt(ft(11, 6), ft(-9)), elevation=ft(-2, -7)),
        SpotElevation(position=pt(ft(20), ft(-9)), elevation=ft(-2, -6)),
        SpotElevation(position=pt(ft(8), ft(30)), elevation=ft(-2, -3)),
        SpotElevation(position=pt(ft(16), ft(35)), elevation=ft(-2, -6)),
        SpotElevation(position=pt(ft(64), ft(20)), elevation=ft(-2, -3)),
        SpotElevation(position=pt(ft(69), ft(14)), elevation=ft(-2, -6)),
        SpotElevation(position=pt(ft(-4), ft(8)), elevation=ft(-2, -3)),
        SpotElevation(position=pt(ft(-9), ft(18)), elevation=ft(-2, -6)),
    ),
    # Every service comes in from the street and ends where the house takes it, 2' and more
    # clear of RG-FRONT. Sewer: PR-B-MAIN-DRAIN's exit under FT-B-S, two 45s, then straight
    # beside the walk. Water: PR-B-WATER-SVC, straight, 5' from
    # the sunken patio's open side. Gas ends at the meter on the south wall
    # between WIN-105 and the electric meter (plan/gas.py). Power is an underground lateral up the
    # drive's edge to the 200 A meter-main. The pipes to the rain gardens cross over the power.
    utilities=(
        UtilityLine(kind=UtilityKind.SEWER,
                    path=(pt(ft(22, 3), ft(-35)), pt(ft(22, 3), ft(-6, -1)),
                          pt(ft(26, 10), ft(-1, -6)), pt(ft(26, 10), ft(0))),
                    entry=pt(ft(26, 10), ft(0)), depth=ft(8)),
        UtilityLine(kind=UtilityKind.WATER, path=(pt(ft(14, 4), ft(-35)), pt(ft(14, 4), ft(0))),
                    entry=pt(ft(14, 4), ft(0)), depth=ft(7)),
        UtilityLine(kind=UtilityKind.GAS,
                    path=(pt(ft(21, 3), ft(-35)), pt(ft(21, 3), ft(-8)),
                          pt(ft(24, 9.75), ft(-8)), pt(ft(24, 9.75), ft(0))),
                    entry=pt(ft(24, 9.75), ft(0)), depth=ft(3)),
        UtilityLine(kind=UtilityKind.POWER,
                    path=(pt(ft(36, 7), ft(-35)), pt(ft(36, 7), ft(-6)),
                          pt(ft(28, 6), ft(-6)), pt(ft(28, 6), ft(0))),
                    entry=pt(ft(28, 6), ft(0)), depth=ft(3)),
    ),
)
