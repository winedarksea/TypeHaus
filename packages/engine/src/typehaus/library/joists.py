"""Published floor-joist data, transcribed from the makers: spans, hole charts, openings.

Rows are opt-in: a house names the one its joists are bought to (``FloorSystem.published_span``,
``JoistSpec.web_openings``, ``Library.joist_hole_charts``). ``condition`` holds the maker's
limits only; a house adds how it meets them with a ``model_copy``.
"""

from __future__ import annotations

from typehaus.model import (
    JoistFlangeAllowance,
    JoistHoleChart,
    PublishedHole,
    PublishedSpan,
    PublishedWebOpenings,
)
from typehaus.quantities import ft, inch

# --- Weyerhaeuser TJI 230, 11 7/8" --------------------------------------------------------

_TJI = "11.875 TJI 230"
_TJI_SOURCE = ("ICC-ES ESR-1153 (TJI joists), Figure 2, Table A; with Weyerhaeuser TJ-4000 "
               "Specifier's Guide p.8 \"Allowable Holes\" for the 5\" and 7\" columns and the "
               "1 1/2\" field hole")
_TJI_TABLE = ("Table A, End Support: minimum distance from edge of hole to inside face of "
              "nearest end support, 11-7/8\" TJI 230, round hole")

# (round hole size, Table A distance), as printed: 2" 1'-0", 3" 1'-6", 4" 2'-0", 5" 2'-6",
# 6 1/2" 3'-0", 7" 3'-6", 8 7/8" 6'-6". ESR-1153 omits the 5"/7" columns; the rest agree.
_TJI_LADDER = ((2.0, 12), (3.0, 18), (4.0, 24), (5.0, 30), (6.5, 36), (7.0, 42), (8.875, 78))

TJI_230_HOLES = JoistHoleChart(
    member=_TJI,
    source=_TJI_SOURCE,
    table=_TJI_TABLE,
    rows=tuple(PublishedHole(source=_TJI_SOURCE, table=f'{_TJI_TABLE}: {size:g}" column',
                             member=_TJI, max_diameter=inch(size),
                             zone_from_bearing=inch(dist))
               for size, dist in _TJI_LADDER),
    # Fn 1: "the clear distance between multiple holes must be twice the length of the
    # longest dimension of the largest hole".
    min_spacing_diameters=2.0,
    # TJ-4000: "1 1/2" holes may be cut anywhere in web outside of hatched zone" (6" at each
    # support) "if they are located 3" away horizontally (edge-to-edge) from a larger hole".
    field_hole_max=inch(1.5),
    field_hole_zone=inch(6),
    condition=("uniform loads; distances from END supports only (Table B, intermediate or "
               "cantilever, not transcribed); no span-adjustment factor is published; "
               "holes anywhere vertically in the web, 1/8\" of web left top and bottom; "
               "no flange cut or notched"),
)

JOIST_HOLE_CHARTS = (TJI_230_HOLES,)

# Load hung from a TJI bottom flange (a hung machine's trapeze): TB-808's one line.
TJI_230_FLANGE = JoistFlangeAllowance(
    member=_TJI,
    source="Weyerhaeuser TB-808, Bottom Flange TJI Joist Attachment Connections (July 2025, "
           "expires 7/2027): \"Maximum allowable bottom flange concentrated load is 500 lb. "
           "every 5 ft. (250 lb. each side of flange). Do not increase for load duration.\"",
    max_load_lb=500, max_side_load_lb=250, window=ft(5),
    condition="bridge bearing on the flange top beside the web; the load is also carried in "
              "the joist's design",
)

JOIST_FLANGE_ALLOWANCES = (TJI_230_FLANGE,)

# The 40/20 column covers tile and mortar beds; L/480 is Weyerhaeuser's recommendation over
# the code's L/360 (21'-11").
TJI_230_FLOOR_SPAN = PublishedSpan(
    source="Weyerhaeuser TJ-4000 Trus Joist TJI Joist Specifier's Guide (July 2025) p.7, \"Floor "
           "Span Tables\"",
    table="L/480 live load deflection, 40 PSF live / 20 PSF dead, 11-7/8\" TJI 230 at 16\" o.c.: "
          "19'-10\"",
    member=_TJI,
    span=ft(19, 10),
    load_psf=40.0,
    spacing=inch(16),
    edition="July 2025",
    page="7",
    condition="clear distance between supports, uniform loads, the more restrictive of simple or "
              "continuous span; single layer of 24\" o.c. span-rated GLUE-NAILED floor panels "
              "(reduce 6\" if nailed only); 1 3/4\" minimum end bearing without web stiffeners, 3 "
              "1/2\" intermediate; long-term creep under dead load not considered; point loads "
              "are outside the row",
)

# --- Open-web floor trusses, 11 7/8" ------------------------------------------------------

_TRUSS = "11.875 floor truss"

TRIFORCE_OJ418S_FLOOR_SPAN = PublishedSpan(
    source="TRIFORCE (Open Joist) U.S. Specifier Guide, \"Maximum Allowable Spans\" floor table",
    table="L/480 live load deflection, 40 PSF live / 25 PSF dead, 11-7/8\" OJ418S (18' stock) at "
          "16\" o.c.: 18'-0\"",
    member=_TRUSS,
    span=ft(18),
    load_psf=40.0,
    spacing=inch(16),
    edition="2023-05-11",
    page="5",
    condition="glue-nailed 23/32\" floor panels; 1 1/2\" minimum end bearing; uniform load only; "
              "the 25 psf dead-load column; point loads are outside the row",
)

# TRIFORCE's published web opening (p.19, read 2026-11-06): 7 1/4" round, 5 3/4" square or
# 3 x 13 through the diagonal webs of an 11 7/8" joist. p.4 draws 2x2 diagonals "24" o.c. typ."
# and ONE 34 1/8" OSB end panel (trimmable to 24", either end; one <= 1 1/2" hole in it, else
# TRIFORCE Analyzer). Where the panel and the end posts land is not modelled, so the pockets'
# stations stay assumed (``panel_pitch_assumed``): mep.open_web_panel reads UNKNOWN on them.
TRIFORCE_OJ_WEB_OPENINGS = PublishedWebOpenings(
    source="TRIFORCE (Open Joist) U.S. Specifier Guide, U.S. Edition 2023-05-11 "
           "(BAR0145UA_20230511_V3), p.19 \"Mechanical Clearances\"; p.4 web layout",
    table="Maximum Size of Pipes, Ducts and Cable Trays Through Diagonal Web Members, "
          "11 7/8\": round D 7 1/4\"",
    member=_TRUSS,
    round_diameter=inch(7.25),
    panel_pitch=inch(24), panel_pitch_assumed=True,
    condition="the round column only (5 3/4\" square and 3\" x 13\" rectangle not modelled); "
              "the 34 1/8\" OSB end panel (one hole <= 1 1/2\") and its end are not placed, "
              "so a pocket within ~35\" of either end may be OSB; the 24\" o.c. diagonals are "
              "p.4's typical spacing, the stations the shop drawing's",
)

# TrimJoist J12: D = round through a web pocket; R1 = the rectangle inside a framed 18" duct
# chase, only at the centreline of the STOCK length; R2 = "s" openings for small pipe and wire.
# The panel pitch is on TrimJoist's shop layout, not published: 24" Warren panels are a working
# figure and ``panel_pitch_assumed`` says so (``OpenWebShape.assumptions``).
J12_WEB_OPENINGS = PublishedWebOpenings(
    source="TrimJoist Load & Opening Charts (trimjoist.com, 2026); DrJ report 2205-03; "
           "Technical Guide Rev 4",
    table="11 7/8\" J12 web openings: D round, R1 and R2 rectangles; TrimEnd and stock",
    member=_TRUSS,
    round_diameter=inch(5),
    r1_width=inch(16), r1_height=inch(8), r1_at_stock_centreline=True,
    chase_width=inch(18),
    r2_width=inch(9), r2_height=inch(4),
    trim_end=inch(12), stock_increment=ft(2), stock_min=ft(4), stock_max=ft(24),
    panel_pitch=inch(24), panel_pitch_assumed=True,
    condition="a chase moves no more than 12\" off the stock centre, even custom; chords "
              "3 1/2\" #1 SYP, webs SYP metal-plated (ANSI/TPI 1-2022); no R2 or D opening "
              "in the shaded panels beside R1; shaded 's' openings are for small pipe and wire",
)

# What J12 publishes for the floor: 16" o.c., 40 psf live, L/480 23'-2" (L/600 21'-6").
J12_FLOOR_SPAN = PublishedSpan(
    source="TrimJoist Load & Opening Charts (trimjoist.com, 2026); DrJ report 2205-03; "
           "Technical Guide Rev 4",
    table="11 7/8\" J12 at 16\" o.c., 40 psf live / 15 psf dead, L/480: 23'-2\" (L/600: 21'-6\")",
    member=_TRUSS,
    span=ft(23, 2),
    load_psf=40.0,
    spacing=inch(16),
    edition="Technical Guide Rev 4",
    condition="L/480 deflection; clear span only, simple span, uniform load; 1 3/4\" minimum "
              "bearing; no concentrated loads without consulting TrimJoist; max reaction "
              "3,000 / 3,500 / 4,000 lb at 1 3/4 / 3 1/2 / 5 1/2\" of bearing",
)

# --- Boise VERSA-LAM LVL, 2-ply 1 3/4" x 11 7/8" -------------------------------------------

# The zone is the figure's shaded box, each hole fully inside it.
VERSA_LAM_HEADER_HOLES = PublishedHole(
    source=("Boise Cascade EWP, BCI Joist and Versa-Lam LVL Specifier Guide: U.S. East, "
            'MTP-E7000 Rev. 07/26, p.26 "Versa-Lam LVL Allowable Holes"'),
    table=('Allowable Round Holes, beam depth 9 1/4" to less than 18": max. hole diameter 2"; '
           "shaded area = middle 1/3 of depth by middle 1/3 of span"),
    member="2-1.75x11.875 LVL", max_diameter=inch(2),
    zone_fraction=1 / 3, depth_fraction=1 / 3, min_spacing_diameters=2.0,
    condition=("VERSA-LAM 2.1E 3100; table valid only for beams supporting uniform load "
               "(concentrated loads or larger holes: BC Calc or Boise EWP Engineering); round "
               "holes only; at most 3 holes in any 4 ft; holes not stacked; plumbing or wiring "
               "only"),
    load_basis="uniform load only")
