"""Vinyl siding accessories, by the stick (``VINYL_SIDING_KIT``; decision #162).

Joined to the catalog in ``catalog.PROFILES``. Nailed through their hems like the siding
(CTS205: 8-12 in. on accessories), so no stitch screws are billed. The sections are
schematic centrelines sized to a 3/4 in. projection siding; the stock lengths are the
common 12 ft 6 in. (corner posts 10 ft) and were not read off a CertainTeed price list,
so they stand as a house standard.
"""

from typehaus.library.trim.profile import TrimProfile

_CTS205 = ("CertainTeed Vinyl Siding Installation Guide CTS205 (c 01/17); "
           "stock length a house standard (not read)")

#: Receives a siding end at heads, jambs, rakes and roof lines. (outboard, along): the back
#: leg runs under the siding, the 7/8 in. throat opens away from the edge it finishes.
VINYL_J_CHANNEL = TrimProfile(
    "Vinyl J-channel, 3/4 in. pocket",
    stock_lengths_in=(150.0,),
    section_in=((0.0, 1.5), (0.0, 0.0), (0.875, 0.0), (0.875, 0.625)),
    receiver_throat_in=0.875,
    min_lap_in=1.0,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=_CTS205,
)
#: Holds the cut top course under a window sill: the pocket opens downward.
VINYL_UNDERSILL_TRIM = TrimProfile(
    "Vinyl undersill (utility) trim",
    stock_lengths_in=(150.0,),
    section_in=((0.0, -1.25), (0.0, 0.0), (0.75, 0.0), (0.75, -0.5)),
    receiver_throat_in=0.75,
    min_lap_in=1.0,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=_CTS205,
)
#: The first course locks into it at the wall's foot.
VINYL_STARTER_STRIP = TrimProfile(
    "Vinyl starter strip",
    stock_lengths_in=(150.0,),
    section_in=((0.0, 2.25), (0.0, 0.0), (0.375, 0.0), (0.375, 0.5)),
    min_lap_in=0.0,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=_CTS205,
)
#: Carries the soffit's wall edge and closes the top course under the eave.
VINYL_F_CHANNEL = TrimProfile(
    "Vinyl F-channel, 3/4 in.",
    stock_lengths_in=(150.0,),
    section_in=((0.0, -1.5), (0.0, 0.0), (0.875, 0.0), (0.875, -0.625)),
    receiver_throat_in=0.875,
    min_lap_in=1.0,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=_CTS205,
)
#: A post with a 3/4 in. pocket each side, 3 1/2 in. faces; (along a, along b) off the corner.
VINYL_OUTSIDE_CORNER_POST = TrimProfile(
    "Vinyl outside corner post, 3/4 in. pockets",
    stock_lengths_in=(120.0,),
    section_in=((0.0, 3.5), (0.0, 0.0), (3.5, 0.0)),
    min_lap_in=0.75,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=_CTS205,
)

PROFILES = {key: value for key, value in globals().copy().items() if isinstance(value, TrimProfile)}
