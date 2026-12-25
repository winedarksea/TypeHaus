# haus: editable
# Simple flat site: no spot elevations authored, so the elevation grade line falls back
# to flat Site.grade (decision 2 in the Permit-ready plan set plan).
#
# Stated here: what holds across Minnesota, V_ult 115 mph (Minn. R. 1309.0301) and a dwelling's
# Risk Category II. The rest is the lot's, and its checks are UNKNOWN until it is stated:
# `design_temp_heating` and `design_temp_cooling`, `monthly_normals`, `ground_snow_load_psf` by
# county (Minn. R. 1303.1700), `wind_exposure`, `soil_class`, `grade`, `setbacks`, `utilities`.
#
# STAND-INS, which no check can tell from a real lot: `lat`, `lon` and `elevation`, which every
# site must have, and the parcel, marked "placeholder". Replace all four first.
from typehaus import Site, deg, ft, pt

SITE = Site(
    lat=44.9778,
    lon=-93.2650,
    elevation=ft(830),
    true_north=deg(0),
    design_wind_speed_mph=115.0,
    risk_category="II",
    parcel_basis="placeholder",
    parcel=(pt(ft(-28), ft(-30)), pt(ft(52), ft(-30)), pt(ft(52), ft(70)),
            pt(ft(-28), ft(70))),
)
