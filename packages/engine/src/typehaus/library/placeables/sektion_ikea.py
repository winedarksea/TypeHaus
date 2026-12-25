"""Opt-in IKEA rows for the SEKTION ladder: frame by cabinet tag, fronts and hardware.

Identity only, never a price: article number, name, retail pack and stick length; a ``sku=""``
is an article nobody has read. A house keeps its finish choice, symbols and exceptions.
"""

from __future__ import annotations

from typehaus.library.placeables.havback import BAGGANAS_PULL_BLACK
from typehaus.library.placeables.sektion_parts import SektionHardware
from typehaus.model import Product
from typehaus.quantities import inch

_READ = "IKEA US listing, read 2026-10-30."
_SELECTOR = ("IKEA US size selector, read 2026-10-30; article from the listing URL, "
             "confirm at order.")


def _ikea(tag: str, sku: str, model: str, name: str, source: str = _SELECTOR, *,
          pack: int = 1, stock_in: float | None = None) -> Product:
    return Product(tag=tag, brand="IKEA", model=model, name=name, sku=sku,
                   url=f"https://www.ikea.com/us/en/p/-{sku.replace('.', '')}/" if sku else None,
                   source=source, pack_quantity=pack,
                   stock_length=inch(stock_in) if stock_in else None)


BAGGANAS_KNOB_BLACK = Product(
    tag="PROD-IKEA-BAGGANAS-KNOB-BLACK", brand="IKEA", model="BAGGANÄS black knob",
    sku="903.384.17", name="BAGGANÄS black knob, 13/16-inch diameter", pack_quantity=2,
    url="https://www.ikea.com/us/en/p/bagganaes-knob-black-90338417/",
    source=('IKEA US read 2026-10-22: diameter 13/16, projection 15/16 inch.'),
)
BASE_FRAME_12 = _ikea("PROD-IKEA-SEKTION-BASE-12-24-30", "102.653.92", "SEKTION 12x24x30 base",
                      'SEKTION white base cabinet frame, 12 x 24 x 30"')
BASE_FRAME_18 = _ikea("PROD-IKEA-SEKTION-BASE-18-24-30", "202.653.96", "SEKTION 18x24x30 base",
                      'SEKTION white base cabinet frame, 18 x 24 x 30"')
BASE_FRAME_36 = _ikea("PROD-IKEA-SEKTION-BASE-36-24-30", "802.653.98", "SEKTION 36x24x30 base",
                      'SEKTION white base cabinet frame, 36 x 24 x 30"',
                      _READ + " Not sold online: stock check in store. Sink base uses it too.")
CORNER_BASE_FRAME = _ikea(
    "PROD-IKEA-SEKTION-CORNER-BASE-38", "705.967.56", "SEKTION corner base 38x24x30",
    'SEKTION white corner base cabinet frame, 38 x 24 x 30"',
    ('IKEA US s79582533 sub-articles, read 2026-10-30: frame 705.967.56, UTRUSTA '
            'carousel 606.018.00, corner hinges 104.272.62 and VALLSTENA fronts; legs and '
            'knob separate.'))
WALL_FRAME_30_30 = _ikea("PROD-IKEA-SEKTION-WALL-30-15-30", "702.654.69", "SEKTION 30x15x30 wall",
                         'SEKTION white wall cabinet frame, 30 x 14 3/4 x 30"', _READ)
WALL_FRAME_36_30 = _ikea("PROD-IKEA-SEKTION-WALL-36-15-30", "902.654.49", "SEKTION 36x15x30 wall",
                         'SEKTION white wall cabinet frame, 36 x 14 3/4 x 30"')
WALL_FRAME_30_20 = _ikea("PROD-IKEA-SEKTION-WALL-30-15-20", "102.654.53", "SEKTION 30x15x20 wall",
                         'SEKTION white wall cabinet frame, 30 x 14 3/4 x 20"')
WALL_FRAME_36_20 = _ikea("PROD-IKEA-SEKTION-WALL-36-15-20", "302.654.71", "SEKTION 36x15x20 wall",
                         'SEKTION white wall cabinet frame, 36 x 14 3/4 x 20"')
HIGH_FRAME_24_80 = _ikea("PROD-IKEA-SEKTION-HIGH-24-24-80", "202.654.38", "SEKTION 24x24x80 high",
                         'SEKTION white high cabinet frame, 24 x 24 x 80"', _READ)
TOP_FRAME_30_20 = _ikea(
    "PROD-IKEA-SEKTION-TOP-30-24-20", "402.655.12", "SEKTION 30x24x20 top, ventilated",
    'SEKTION white top cabinet with ventilation, 30 x 24 x 20"',
    "IKEA US listing, verified 2026-10-05: 23 5/8 bare depth, 24 with suspension rail.")
AXSTAD_DOORS = (
    _ikea("PROD-IKEA-AXSTAD-DOOR-12-30", "104.260.45", "AXSTAD door 12x30",
          'AXSTAD door, matte white, 12 x 30"'),
    _ikea("PROD-IKEA-AXSTAD-DOOR-15-20", "504.260.48", "AXSTAD door 15x20",
          'AXSTAD door, matte white, 15 x 20"'),
    _ikea("PROD-IKEA-AXSTAD-DOOR-15-30", "304.260.49", "AXSTAD door 15x30",
          'AXSTAD door, matte white, 15 x 30"'),
    _ikea("PROD-IKEA-AXSTAD-DOOR-18-20", "304.260.54", "AXSTAD door 18x20",
          'AXSTAD door, matte white, 18 x 20"'),
    _ikea("PROD-IKEA-AXSTAD-DOOR-18-30", "004.260.55", "AXSTAD door 18x30",
          'AXSTAD door, matte white, 18 x 30"', _READ),
    _ikea("PROD-IKEA-AXSTAD-DOOR-18-40", "804.260.56", "AXSTAD door 18x40",
          'AXSTAD door, matte white, 18 x 40"'),
    _ikea("PROD-IKEA-AXSTAD-DOOR-24-30", "004.260.79", "AXSTAD door 24x30",
          'AXSTAD door, matte white, 24 x 30"', _READ),
    _ikea("PROD-IKEA-AXSTAD-DOOR-24-50", "604.260.81", "AXSTAD door 24x50",
          'AXSTAD door, matte white, 24 x 50"',
          "IKEA US listing, read 2026-10-31: 23 7/8 x 49 7/8, 3/4 thick."),
    _ikea("PROD-IKEA-AXSTAD-CORNER-PAIR-13-30", "204.260.83", "AXSTAD bifold pair for corner base",
          'AXSTAD 2-piece door for corner base cabinet, matte white, 13 x 30"',
          "Replaces the VALLSTENA pair in s79582533. " + _SELECTOR),
)
AXSTAD_DRAWER_FRONTS = (
    _ikea("PROD-IKEA-AXSTAD-DRAWER-18-10", "204.260.64", "AXSTAD drawer front 18x10",
          'AXSTAD drawer front, matte white, 18 x 10"'),
    _ikea("PROD-IKEA-AXSTAD-DRAWER-24-10", "504.260.67", "AXSTAD drawer front 24x10",
          'AXSTAD drawer front, matte white, 24 x 10"'),
    _ikea("PROD-IKEA-AXSTAD-DRAWER-36-10", "304.260.73", "AXSTAD drawer front 36x10",
          'AXSTAD drawer front, matte white, 36 x 10"'),
    # The 24x24x15 top's lift-up front: IKEA sells no 24x15 door, so its drawer front.
    _ikea("PROD-IKEA-AXSTAD-DRAWER-24-15", "304.260.68", "AXSTAD drawer front 24x15",
          'AXSTAD front, matte white, 24 x 15", as a lift-up door'),
)
MAXIMERA_MEDIUM = (
    _ikea("PROD-IKEA-MAXIMERA-MEDIUM-18-24", "002.656.65", "MAXIMERA medium 18x24",
          'MAXIMERA drawer, medium, white, 18 x 24"', "IKEA US listing, read 2026-10-21."),
    _ikea("PROD-IKEA-MAXIMERA-MEDIUM-24-24", "802.656.66", "MAXIMERA medium 24x24",
          'MAXIMERA drawer, medium, white, 24 x 24"', "IKEA US listing, read 2026-10-02."),
    _ikea("PROD-IKEA-MAXIMERA-MEDIUM-36-24", "602.656.67", "MAXIMERA medium 36x24",
          'MAXIMERA drawer, medium, white, 36 x 24"'),
    _ikea("PROD-IKEA-MAXIMERA-HIGH-18-24", "502.656.82", "MAXIMERA high 18x24",
          'MAXIMERA drawer, high, white, 18 x 24"', "IKEA US listing, read 2026-10-21."),
)
VOXTORP_FRONTS = tuple(
    _ikea(f"PROD-IKEA-VOXTORP-{kind.upper()}-{w}-{h}", sku, f"VOXTORP {kind} {w}x{h}",
          f'VOXTORP {kind}, matte white, {w} x {h}"', "IKEA US listing, read 2026-10-02/21.")
    for kind, w, h, sku in (("door", 24, 30, "102.733.30"), ("door", 24, 20, "302.733.29"),
                            ("drawer", 24, 10, "802.733.41"), ("door", 18, 30, "802.733.22"),
                            ("door", 18, 20, "002.733.21"), ("drawer", 18, 15, "202.733.20"),
                            ("drawer", 18, 10, "402.733.38"), ("door", 24, 15, "602.733.42")))
UTRUSTA_HINGE = _ikea("PROD-IKEA-UTRUSTA-HINGE-110", "805.248.82", "UTRUSTA hinge 110",
                      "UTRUSTA hinge with built-in damper for kitchen, 110°, 2-pack", _READ, pack=2)
UTRUSTA_HORIZONTAL_HINGE = _ikea(
    "PROD-IKEA-UTRUSTA-HINGE-HORIZONTAL", "804.654.15", "UTRUSTA horizontal hinge",
    "UTRUSTA hinge with damper for horizontal door, white, 2-pack", _READ, pack=2)
UTRUSTA_CORNER_HINGES = _ikea(
    "PROD-IKEA-UTRUSTA-HINGE-CORNER", "104.272.62", "UTRUSTA hinges for corner base",
    "UTRUSTA hinges with damper for the corner base bifold", "s79582533 sub-article, 2026-10-30.")
UTRUSTA_CAROUSEL = _ikea("PROD-IKEA-UTRUSTA-CAROUSEL", "606.018.00", "UTRUSTA carousel",
                         "UTRUSTA carousel for corner base cabinet",
                         "s79582533 sub-article, 2026-10-30.")
SEKTION_LEG = _ikea("PROD-IKEA-SEKTION-LEG", "905.560.71", "SEKTION leg",
                    'SEKTION leg for cabinet, 4 1/2" (3 1/2-5 1/8" adjustable), 2-pack', _READ,
                    pack=2)
FORBATTRA_TOE_KICK = _ikea("PROD-IKEA-FORBATTRA-TOEKICK-84", "602.668.17", "FÖRBÄTTRA toe kick",
                           'FÖRBÄTTRA toe kick, white, 84 x 4 1/2 x 3/8"', _READ, stock_in=84)
UTRUSTA_SHELVES = tuple(
    _ikea(f"PROD-IKEA-UTRUSTA-SHELF-{w}-{d}", sku, f"UTRUSTA shelf {w}x{d}",
          f'UTRUSTA shelf, white, {w} x {"14 3/4" if d == 15 else d}", 2-pack',
          _READ if sku == "002.655.33" else _SELECTOR, pack=2)
    for w, d, sku in ((12, 24, "902.655.24"), (18, 24, "202.655.32"), (24, 24, "002.655.33"),
                      (36, 24, "802.655.34"), (12, 15, "402.655.31"), (30, 15, "502.655.35"),
                      (36, 15, "402.655.26")))
TOP_FRAME_24_15 = Product(
    tag="PROD-IKEA-SEKTION-TOP-24-24-15", brand="IKEA", model="SEKTION 24x24x15 top",
    sku="904.997.35", name='SEKTION white top cabinet with ventilation, 24 x 24 x 15"',
    url="https://www.ikea.com/us/en/p/sektion-top-cabinet-with-ventilation-white-90499735/",
    source=('IKEA US listing, read 2026-10-02: 23 5/8" without rail, 24" with rail; 15" '
            'frame, 3/4" panels, vent cut-outs in top and bottom panels. IKEA\'s '
            'configuration pairs it with a 24x15 front on UTRUSTA 804.654.15 horizontal '
            'hinges.'),
)
BASE_FRAME_24 = Product(
    tag="PROD-IKEA-SEKTION-BASE24-30", brand="IKEA", model="SEKTION base frame 24x24x30",
    name='SEKTION 24x24x30" base frame', sku="902.653.88",
    url="https://www.ikea.com/us/en/p/sektion-base-cabinet-white-90265388/",
)
WALL_FRAME_12_30 = Product(
    tag="PROD-IKEA-SEKTION-WALL12-30", brand="IKEA", model="SEKTION wall frame 12x15x30",
    name='SEKTION 12x14 3/4x30" wall frame', sku="102.654.72",
    url="https://www.ikea.com/us/en/p/sektion-wall-cabinet-white-10265472/",
)
CORNER_WALL_FRAME = Product(
    tag="PROD-IKEA-SEKTION-CORNER-W26-30", brand="IKEA", model="SEKTION corner wall frame",
    name='SEKTION 26x26x30" corner wall frame', sku="102.655.04",
    url="https://www.ikea.com/us/en/p/sektion-corner-wall-cabinet-white-10265504/",
    source="Stock diagonal front with a 15-inch AXSTAD matte-white door; hinges included, "
           "rail separate.",
)
HIGH_FRAME_18_90 = Product(
    tag="PROD-IKEA-SEKTION-HIGH-18-24-90", brand="IKEA", model="SEKTION 18x24x90",
    sku="002.654.39", name='SEKTION white high cabinet frame, 18 x 24 x 90"',
    url="https://www.ikea.com/us/en/p/sektion-high-cabinet-white-00265439/",
    source='IKEA US listing, read 2026-10-21: 18" wide, 23 5/8" without rail, '
           '24" with rail, 90" frame. Legs, rail, shelves, fronts and drawers are additional.',
)
SUSPENSION_RAIL = Product(
    tag="PROD-IKEA-SEKTION-RAIL-84", brand="IKEA", model="SEKTION suspension rail 84",
    sku="602.615.27", name='SEKTION suspension rail, galvanized, 84"', stock_length=inch(84),
    url="https://www.ikea.com/us/en/p/sektion-suspension-rail-galvanized-60261527/",
    source=('IKEA US listing, read 2026-10-22; cut to the run.'),
)
BASE_FRAME_15 = Product(
    tag="PROD-IKEA-SEKTION-BASE-15-24-30", brand="IKEA", model="SEKTION 15x24x30 base",
    sku="002.653.97", name='SEKTION white base cabinet frame, 15 x 24 x 30"',
    url="https://www.ikea.com/us/en/catalog/products/00265397/",
    source=('IKEA US listing, read 2026-10-21: screws included. Legs, fronts, drawers and '
            'cover panels sold separately.'),
)
MAXIMERA_MEDIUM_15_24 = Product(
    tag="PROD-IKEA-MAXIMERA-MEDIUM-15-24", brand="IKEA", model="MAXIMERA medium 15x24",
    sku="002.656.70", name='MAXIMERA medium drawer, white, 15 x 24"',
    url="https://www.ikea.com/us/en/p/maximera-drawer-medium-white-00265670/",
    source=('IKEA US listing, read 2026-10-21: full extension, soft close, 55 lb max load.'),
)
AXSTAD_DRAWER_15_10 = Product(
    tag="PROD-IKEA-AXSTAD-MATTE-15-10", brand="IKEA", model="AXSTAD matte white 15x10",
    sku="804.260.61", name='AXSTAD matte white drawer front, 15 x 10"',
    url="https://www.ikea.com/us/en/p/axstad-drawer-front-matte-white-80426061/",
    source=('IKEA US listing, read 2026-10-21: actual 14 7/8 x 9 7/8 x 3/4". Knob/handle '
            'sold separately.'),
)


SEKTION_IKEA_PRODUCTS = (
    BAGGANAS_KNOB_BLACK, BASE_FRAME_12, BASE_FRAME_18, BASE_FRAME_36, CORNER_BASE_FRAME,
    WALL_FRAME_30_30, WALL_FRAME_36_30, WALL_FRAME_30_20, WALL_FRAME_36_20,
    HIGH_FRAME_24_80, TOP_FRAME_30_20, *AXSTAD_DOORS, *AXSTAD_DRAWER_FRONTS,
    *MAXIMERA_MEDIUM, *VOXTORP_FRONTS, UTRUSTA_HINGE, UTRUSTA_HORIZONTAL_HINGE,
    UTRUSTA_CORNER_HINGES, UTRUSTA_CAROUSEL, SEKTION_LEG, FORBATTRA_TOE_KICK,
    *UTRUSTA_SHELVES, TOP_FRAME_24_15, BASE_FRAME_24, WALL_FRAME_12_30,
    CORNER_WALL_FRAME, HIGH_FRAME_18_90, SUSPENSION_RAIL, BASE_FRAME_15,
    MAXIMERA_MEDIUM_15_24, AXSTAD_DRAWER_15_10, BAGGANAS_PULL_BLACK,
)

# The frame each cabinet size orders; a size not listed orders nothing.
SEKTION_IKEA_FRAMES = {
    "SEKT-B12": "PROD-IKEA-SEKTION-BASE-12-24-30", "SEKT-B18": "PROD-IKEA-SEKTION-BASE-18-24-30",
    "SEKT-B24": "PROD-IKEA-SEKTION-BASE24-30", "SEKT-B36": "PROD-IKEA-SEKTION-BASE-36-24-30",
    "SEKT-SINK-B36": "PROD-IKEA-SEKTION-BASE-36-24-30",
    "SEKT-CORNER-B38": "PROD-IKEA-SEKTION-CORNER-BASE-38",
    "SEKT-CORNER-W26-30": "PROD-IKEA-SEKTION-CORNER-W26-30",
    "SEKT-W12-30": "PROD-IKEA-SEKTION-WALL12-30",
    "SEKT-W30-30": "PROD-IKEA-SEKTION-WALL-30-15-30",
    "SEKT-W36-30": "PROD-IKEA-SEKTION-WALL-36-15-30",
    "SEKT-W30-20": "PROD-IKEA-SEKTION-WALL-30-15-20",
    "SEKT-W36-20": "PROD-IKEA-SEKTION-WALL-36-15-20",
    "SEKT-TS24-15": "PROD-IKEA-SEKTION-TOP-24-24-15",
    "SEKT-TS30-20": "PROD-IKEA-SEKTION-TOP-30-24-20",
    "SEKT-HIGH24-80": "PROD-IKEA-SEKTION-HIGH-24-24-80",
    "SEKT-HIGH18-90": "PROD-IKEA-SEKTION-HIGH-18-24-90",
}

_SHELVES = {(w, d): f"PROD-IKEA-UTRUSTA-SHELF-{w}-{d}"
            for w, d in ((12, 24), (18, 24), (24, 24), (36, 24), (12, 15), (30, 15), (36, 15))}
_COMMON = {"hinge": "PROD-IKEA-UTRUSTA-HINGE-110",
           "lift_hinge": "PROD-IKEA-UTRUSTA-HINGE-HORIZONTAL",
           "leg": "PROD-IKEA-SEKTION-LEG", "toe_kick": "PROD-IKEA-FORBATTRA-TOEKICK-84",
           "rail": "PROD-IKEA-SEKTION-RAIL-84"}

# AXSTAD matte white fronts, BAGGANÄS black knob and pull.
AXSTAD_HARDWARE = SektionHardware(
    fronts={
        **{("door", w, h): f"PROD-IKEA-AXSTAD-DOOR-{w}-{h}"
           for w, h in ((12, 30), (15, 20), (15, 30), (18, 20), (18, 30), (18, 40), (24, 30),
                        (24, 50))},
        **{("drawer", w, 10): f"PROD-IKEA-AXSTAD-DRAWER-{w}-10" for w in (18, 24, 36)},
        ("drawer", 15, 10): "PROD-IKEA-AXSTAD-MATTE-15-10",
        ("lift", 24, 15): "PROD-IKEA-AXSTAD-DRAWER-24-15",
    },
    drawers={**{(w, 10): f"PROD-IKEA-MAXIMERA-MEDIUM-{w}-24" for w in (18, 24, 36)},
             (15, 10): "PROD-IKEA-MAXIMERA-MEDIUM-15-24"},
    shelves=_SHELVES, knob="PROD-IKEA-BAGGANAS-KNOB-BLACK",
    pull="PROD-IKEA-BAGGANAS-PULL-BLACK", **_COMMON,
)

# VOXTORP matte white fronts, no loose hardware.
VOXTORP_HARDWARE = SektionHardware(
    fronts={("door", 24, 30): "PROD-IKEA-VOXTORP-DOOR-24-30",
            ("door", 24, 20): "PROD-IKEA-VOXTORP-DOOR-24-20",
            ("door", 18, 30): "PROD-IKEA-VOXTORP-DOOR-18-30",
            ("door", 18, 20): "PROD-IKEA-VOXTORP-DOOR-18-20",
            ("drawer", 24, 10): "PROD-IKEA-VOXTORP-DRAWER-24-10",
            ("drawer", 18, 10): "PROD-IKEA-VOXTORP-DRAWER-18-10",
            ("drawer", 18, 15): "PROD-IKEA-VOXTORP-DRAWER-18-15",
            ("lift", 24, 15): "PROD-IKEA-VOXTORP-DOOR-24-15"},
    drawers={(24, 10): "PROD-IKEA-MAXIMERA-MEDIUM-24-24",
             (18, 10): "PROD-IKEA-MAXIMERA-MEDIUM-18-24",
             (18, 15): "PROD-IKEA-MAXIMERA-HIGH-18-24"},
    shelves=_SHELVES, **_COMMON,
)
