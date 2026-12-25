"""Vinyl siding accessories, by the stick (``VINYL_SIDING_KIT``, ``VINYL_LINEAL_KIT``; #162).

Joined to the catalog in ``catalog.PROFILES``. Nailed through their hems like the siding
(CTS205: 8-12 in. on accessories), so no stitch screws are billed. The sections are
schematic centrelines sized to a 3/4 in. projection siding. Codes and stock lengths marked
``_SPEC26`` are read off CertainTeed's 2026 Siding Spec Guide; the rest stand as a house
standard.
"""

from typehaus.library.trim.profile import TrimProfile

_CTS205 = ("CertainTeed Vinyl Siding Installation Guide CTS205 (c 01/17); "
           "stock length a house standard (not read)")
_SPEC26 = "CertainTeed 2026 Siding Spec Guide (Vinyl Carpentry accessories)"
_TRIM23 = "CertainTeed Decorative Trim brochure 040079 (05/23)"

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
#: The first course locks into it at the wall's foot. Monogram and Monogram XL take the metal
#: strip: the 2-1/4" vinyl one (53601) is "for use with all sidings except ... Monogram and
#: Monogram XL" (_SPEC26 p. 55).
VINYL_STARTER_STRIP = TrimProfile(
    "Metal starter strip, 2-1/2 in. (53602)",
    stock_lengths_in=(120.0,),
    section_in=((0.0, 2.5), (0.0, 0.0), (0.375, 0.0), (0.375, 0.5)),
    min_lap_in=0.0,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=f"{_SPEC26} p. 55: 53602, mill finish, 10 ft, 2-1/2 in. wide",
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

#: A 3-1/2 in. flat casing round a window or door, snapped onto the window & door starter
#: (53605); its 3/4 in. channel receives the siding. (outboard, along): the back leg runs
#: under the siding, the face stands 1-7/16 in. proud (the 5 in. lineal's drawn depth).
VINYL_LINEAL = TrimProfile(
    "3-1/2 in. Lineal (54706)",
    stock_lengths_in=(240.0,),
    section_in=((0.0, 4.25), (0.0, 0.0), (1.4375, 0.0), (1.4375, 3.5), (0.75, 3.5)),
    receiver_throat_in=0.75,
    face_in=3.5,
    closure="53605",
    sill_insert="56916",
    pooled=True,
    min_lap_in=1.0,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=f"{_SPEC26} p. 48: 54706, matte, 20 ft, for use with 53605; {_TRIM23}: "
           "\"The 3/4\" channel receives siding panels\", 1-7/16 in. depth",
)
#: The wide corner: 6 in. faces on a foam insert, 3/4 in. pockets. (along a, along b).
VINYL_SUPERCORNER = TrimProfile(
    "Traditional SuperCorner, 6 in. face (51420)",
    stock_lengths_in=(240.0,),
    section_in=((0.0, 6.0), (0.0, 0.0), (6.0, 0.0)),
    pooled=True,
    min_lap_in=0.75,
    fastener_rows=0,
    lap_sealant=False,
    maker="CertainTeed",
    source=f"{_SPEC26} p. 44: 51420, matte, 20 ft, with foam insert; {_TRIM23}: "
           "\"a wide 6\" face\"",
)

PROFILES = {key: value for key, value in globals().copy().items() if isinstance(value, TrimProfile)}

#: Parts billed by the LF beside a profile (``TrimProfile.closure`` / ``sill_insert``).
SUPPLIES = {
    "53605": ("Window & door starter strip (53605), under lineals", "LF", f"{_SPEC26} p. 55"),
    "56916": ("Dual undersill trim (56916), in the sill lineal", "LF", f"{_SPEC26} p. 54"),
}
