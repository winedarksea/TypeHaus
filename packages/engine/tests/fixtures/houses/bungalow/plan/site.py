# haus: editable
from typehaus import SetbackSpec, Site, StreetFrontage, deg, degF, ft, inch, pt

SITE = Site(
    lat=46.78, lon=-92.10, elevation=ft(900), crs="EPSG:26915", true_north=deg(0),
    grade=inch(-8), design_temp_heating=degF(-20), design_temp_cooling=degF(85),
    ground_snow_load_psf=50.0, design_wind_speed_mph=115.0, wind_exposure="B",
    risk_category="II", soil_class="ML", parcel_basis="placeholder",
    parcel=(pt(ft(-20), ft(-35)), pt(ft(60), ft(-35)), pt(ft(60), ft(65)), pt(ft(-20), ft(65))),
    setbacks=(
        SetbackSpec(edge=0, distance=ft(25), label="FRONT"),
        SetbackSpec(edge=1, distance=ft(10), label="SIDE"),
        SetbackSpec(edge=2, distance=ft(20), label="REAR"),
        SetbackSpec(edge=3, distance=ft(10), label="SIDE"),
    ),
    streets=(StreetFrontage(name="Meadow Lane", edge=0, right_of_way_ft=60.0),),
)
