"""Starter kitchen types and products (decisions #181, #185).

NOT ``# haus: editable``: type rows and ``model_copy``. The placements are in the editable
``plan/kitchen.py``; the layout and its reads are ``notes/starter_basis.md`` section 20.

IKEA SEKTION frames, MAXIMERA drawers and flat white VALLSTENA fronts, bought as IKEA's own
complete sets. A set leaves out its rail, legs, toe kick and pulls, so the types carry those.
"""

from __future__ import annotations

from typehaus import (
    ApplianceType,
    FixtureType,
    Footprint2D,
    FurnitureType,
    LuminaireForm,
    LuminaireType,
    Material,
    Mount,
    PortCertainty,
    MountKind,
    Product,
    ProductPart,
    Service,
    ServicePort,
    ft,
    inch,
    pt,
)
from typehaus.library import ALL_ELECTRICAL_DEVICE_TYPES
from typehaus.library.placeables import BAGGANAS_PULL_BLACK, SEKTION_CASEWORK_TYPES, front_zone
from typehaus.library.placeables.ports import water_stubs

_LIST = "IKEA US listing, read 2026-12-22: frame, VALLSTENA fronts, hinges or drawers, shelf."


def _ikea(tag: str, sku: str, model: str, name: str, source: str = _LIST, **extra) -> Product:
    return Product(tag=f"PROD-IKEA-{tag}", brand="IKEA", sku=sku, model=model, name=name,
                   source=source, **extra)


# --- the bought parts no set includes ---------------------------------------------------
_READ = "IKEA US listing, read 2026-10."
LEG = _ikea("SEKTION-LEG", "905.560.71", "SEKTION leg",
            'SEKTION leg, 4 1/2" (3 1/2-5 1/8" adjustable), 2-pack', _READ, pack_quantity=2)
TOE_KICK = _ikea("FORBATTRA-TOEKICK-84", "602.668.17", "FÖRBÄTTRA toe kick",
                 'FÖRBÄTTRA toe kick, white, 84 x 4 1/2"', _READ, stock_length=inch(84))
RAIL = _ikea("SEKTION-RAIL-84", "602.615.27", "SEKTION suspension rail 84",
             'SEKTION suspension rail, galvanized, 84"', _READ, stock_length=inch(84))


def _parts(width: float, pulls: int, *, floor: bool = True) -> tuple[ProductPart, ...]:
    """Legs 4, or 6 from 30" wide, as the library's SEKTION rules; rail and kick by the run."""
    parts = [ProductPart(role="rail", product_ref=RAIL.tag, length=inch(width)),
             ProductPart(role="pull", product_ref=BAGGANAS_PULL_BLACK.tag, quantity=pulls)]
    if floor:
        parts += [ProductPart(role="leg", product_ref=LEG.tag, quantity=6 if width >= 30 else 4),
                  ProductPart(role="toe_kick", product_ref=TOE_KICK.tag, length=inch(width))]
    return tuple(parts)


_SEKT = {t.tag: t for t in SEKTION_CASEWORK_TYPES}
_GLYPH = "sektion-vallstena-kitchen-"  # library/symbols/sektion_vallstena.py


def _set(tag: str, base: str, glyph: str, name: str, product: Product, pulls: int, *,
         floor: bool = True, parts: tuple[ProductPart, ...] | None = None) -> FurnitureType:
    row = _SEKT[base]
    return row.model_copy(update={
        "tag": tag, "name": name, "product_ref": product.tag, "plan_symbol": _GLYPH + glyph,
        "parts": parts or _parts(row.footprint[0].inches, pulls, floor=floor)})


# A corner set counts as catlin's: the base hangs on one 38" rail and kicks both 14" notch
# faces; the wall cabinet's two backs each take a 26" rail. One pull on each door set.
_PULL = ProductPart(role="pull", product_ref=BAGGANAS_PULL_BLACK.tag)
_CORNER_BASE_PARTS = (
    ProductPart(role="rail", product_ref=RAIL.tag, length=inch(38)), _PULL,
    ProductPart(role="leg", product_ref=LEG.tag, quantity=6),
    ProductPart(role="toe_kick", product_ref=TOE_KICK.tag, length=inch(28)))
_CORNER_WALL_PARTS = (
    ProductPart(role="rail", product_ref=RAIL.tag, quantity=2, length=inch(26)), _PULL)


# --- bases: IKEA complete sets, white frame, VALLSTENA white ----------------------------
SET_SINK = _ikea("SEKTION-SINK-B36", "995.065.00", "SEKTION/VALLSTENA sink base 36x24x30",
                 'Base cabinet for sink with two doors, 36 x 24 x 30"')
SET_WASTE = _ikea("SEKTION-WASTE-B15", "495.064.37", "SEKTION/VALLSTENA pull-out base 15x24x30",
                  'Base cabinet with pull-out for waste bins, 15 x 24 x 30"')
SET_DRAWERS = _ikea("SEKTION-DRAWERS-B36", "095.064.20", "SEKTION/MAXIMERA base 36x24x30, 3 drawers",
                    'Base cabinet with three full-extension drawers, 36 x 24 x 30"')
SET_B12 = _ikea("SEKTION-B12", "695.063.99", "SEKTION/VALLSTENA base 12x24x30",
                'Base cabinet, one door and shelves, 12 x 24 x 30"')
SET_CORNER_BASE = _ikea("SEKTION-CORNER-B38", "795.825.33", "SEKTION/VALLSTENA corner base, carousel",
                        'Corner base cabinet with carousel, 38 x 24 x 30"')

# --- uppers and the pantry ---------------------------------------------------------------
SET_W15 = _ikea("SEKTION-W15-40", "495.063.24", "SEKTION/VALLSTENA wall 15x15x40",
                'Wall cabinet, one door and shelf, 15 x 15 x 40"')
SET_W18 = _ikea("SEKTION-W18-40", "595.063.28", "SEKTION/VALLSTENA wall 18x15x40",
                'Wall cabinet, one door and shelf, 18 x 15 x 40"')
SET_W24 = _ikea("SEKTION-W24-40", "895.063.36", "SEKTION/VALLSTENA wall 24x15x40",
                'Wall cabinet, two doors and shelf, 24 x 15 x 40"')
SET_W36_20 = _ikea("SEKTION-W36-20", "695.063.42", "SEKTION/VALLSTENA wall 36x15x20",
                   'Wall cabinet, two doors, 36 x 15 x 20"')
SET_CORNER_WALL = _ikea("SEKTION-CORNER-W26-40", "395.063.86", "SEKTION/VALLSTENA corner wall 26x15x40",
                        'Corner wall cabinet, one door and two shelves, 26 x 15 x 40"')
SET_W30_30 = _ikea("SEKTION-W30-30", "295.063.39", "SEKTION/VALLSTENA wall 30x15x30",
                   'Wall cabinet, two doors and shelf, 30 x 15 x 30"')
SET_HIGH = _ikea("SEKTION-HIGH18-80-D15", "195.061.94", "SEKTION/VALLSTENA high 18x15x80",
                 'High cabinet, two doors and three shelves, 18 x 15 x 80"')

PANTRY = FurnitureType(
    tag="KIT-HIGH18-80-D15", name='Shallow high cabinet 18 x 15 x 80" (pantry, broom)',
    footprint=(inch(18), inch(15.5)), height=inch(84.5), plan_symbol=_GLYPH + "tall-shallow",
    storage=True, work_surface=False, toe_kick_depth=inch(2), product_ref=SET_HIGH.tag,
    parts=_parts(18, 2), source="IKEA SEKTION 15 in. deep high frame on 4 1/2 in. legs.")


# --- fillers ----------------------------------------------------------------------------
# Ripped from white side panels. Drawn full depth because each carries the top: a front
# strip and ledger cleats screwed to the studs.
COVER_PANEL = _ikea("VALLSTENA-PANEL-26X36", "305.965.84", "VALLSTENA cover panel 26x36",
                    'VALLSTENA cover panel, white, 26 x 36 x 5/8"',
                    "IKEA US listing, read 2026-12-22. Strips are cut full height, off its width.",
                    stock_length=inch(26), stock_width=inch(36))


PANEL_WALL = _ikea("VALLSTENA-PANEL-15X40", "305.965.79", "VALLSTENA cover panel 15x40",
                   'VALLSTENA cover panel, white, 15 x 40 x 1/2"',
                   "IKEA US listing, read 2026-12-22.", stock_length=inch(15), stock_width=inch(40))


def _filler(tag: str, width: float, name: str, cut: float,
            counter: bool | None = True, glyph: str = "filler") -> FurnitureType:
    return FurnitureType(
        tag=f"KIT-FILLER-{tag}", name=name,
        footprint=(inch(width), inch(24)), height=inch(36), plan_symbol=_GLYPH + glyph,
        work_surface=counter, toe_kick_depth=inch(3) if glyph == "filler" else inch(2),
        parts=(ProductPart(role="cover_panel", product_ref=COVER_PANEL.tag,
                           cut=(inch(cut), inch(36))),),
        source="House detail: cover-panel strip on 2x2 cleats at the wall and the return.")


FILLER_DW = _filler("1_5", 1.5, 'Dishwasher side panel and scribe, 1 1/2"', 24, None, "side-panel")
PANEL_RANGE = _filler("0_625", 0.625, 'Range side panel, 5/8"', 24, glyph="side-panel")
# The finish faces fall 0.01" short of the nominal run.
FILLER_W = _filler("6_125", 6.115, 'Filler and top cleats, 6 1/8"', 6.125)
FILLER_N = _filler("7", 6.99, 'Filler and top cleats, 7"', 7)
FILLER_WALL = FurnitureType(
    tag="KIT-FILLER-W1-40", name='Wall cabinet filler, 1 x 40"',
    footprint=(inch(0.98), inch(15)), height=inch(40), plan_symbol="sektion-cover-panel",
    parts=(ProductPart(role="cover_panel", product_ref=PANEL_WALL.tag, cut=(inch(1), inch(40))),),
    source="House detail: cover-panel strip screwed to the next frame's side.")

KITCHEN_FURNITURE_TYPES = (
    _set("KIT-SINK-B36", "SEKT-SINK-B36", "sink", 'Sink base 36"', SET_SINK, 2),
    _set("KIT-WASTE-B15", "SEKT-B15", "waste", 'Pull-out waste base 15"', SET_WASTE, 1),
    _set("KIT-DRAWERS-B36", "SEKT-B36", "drawers", 'Three-drawer base 36"', SET_DRAWERS, 3),
    _set("KIT-B12", "SEKT-B12", "base-door", 'Door base 12"', SET_B12, 1),
    _set("KIT-CORNER-B38", "SEKT-CORNER-B38", "corner-base", 'Corner base 38", carousel',
         SET_CORNER_BASE, 1, parts=_CORNER_BASE_PARTS),
    _set("KIT-W15-40", "SEKT-W15-40", "wall", 'Wall cabinet 15 x 40"', SET_W15, 1, floor=False),
    _set("KIT-W18-40", "SEKT-W18-40", "wall", 'Wall cabinet 18 x 40"', SET_W18, 1, floor=False),
    _set("KIT-W24-40", "SEKT-W24-40", "wall", 'Wall cabinet 24 x 40"', SET_W24, 2, floor=False),
    _set("KIT-W36-20", "SEKT-W36-20", "wall", 'Wall cabinet 36 x 20", over the sink', SET_W36_20, 2,
         floor=False),
    _set("KIT-CORNER-W26-40", "SEKT-CORNER-W26-40", "corner-wall", 'Corner wall cabinet 26 x 40"',
         SET_CORNER_WALL, 1, parts=_CORNER_WALL_PARTS),
    _set("KIT-W30-30", "SEKT-W30-30", "wall", 'Wall cabinet 30 x 30", over the hood', SET_W30_30, 2,
         floor=False),
    PANTRY, FILLER_DW, PANEL_RANGE, FILLER_W, FILLER_N, FILLER_WALL,
)

# --- the sink: the money goes here ------------------------------------------------------
# A 16 ga drop-in: the faucet stands on the steel deck and the rim covers the cut laminate.
KRAUS_SINK = Product(
    tag="PROD-KRAUS-KHT300-33", brand="Kraus", model="KHT300-33",
    name='33 x 22" drop-in single bowl, 16 gauge stainless, faucet deck',
    url="https://www.kraususa.com/media/catalog/product/documentation/KHT300-33-Spec%20Sheet.pdf",
    source="Spec sheet read 2026-12-22: 33 x 22 overall, 31 x 18 x 10 bowl, two 1 3/8 in. deck "
           "holes, 3 1/2 in. drain centred 4 1/2 in. off the bowl's rear, 36 in. minimum base, "
           "1 1/2 in. maximum top. One retailer lists it discontinued: check stock first.")
FAUCET_KITCHEN = Product(
    tag="PROD-DELTA-9178-AR-DST", brand="Delta", model="Leland 9178-AR-DST",
    name="Leland single-handle pull-down kitchen faucet, arctic stainless",
    source="Retail listings via search, 2026-12-22, page not read: fits one hole, or three under "
           "its escutcheon. Its deck hole is the sink's centred one; cap the other.")
KITCHEN_SINK = FixtureType(
    tag="FX-KITCHEN-SINK-33-DROPIN", name='33" single-bowl drop-in kitchen sink',
    footprint=(inch(33), inch(22)), height=inch(25), basin=False, kitchen_outlet=True,
    flood_rim_height=inch(10), plan_symbol="kitchen-sink-drop-in-single",
    mount=Mount(kind=MountKind.WALL, elevation=inch(26)),
    # Inside the flange by 1/2 in. all round; the maker's template governs.
    countertop_cutout=Footprint2D(points=(pt(inch(-16), inch(-10.5)), pt(inch(16), inch(-10.5)),
                                          pt(inch(16), inch(10.5)), pt(inch(-16), inch(10.5)))),
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    # z is from the body base, 26 in. AFF: stubs at 18 in. AFF.
    ports=water_stubs(10, -8, certainty=PortCertainty.EXACT,
                      note="House setout: wall stubs 18 in. AFF, 4 in. each side, held by the "
                           "builder. Neither sink nor faucet sheet gives a supply height."),
    product_ref=KRAUS_SINK.tag,
    parts=(ProductPart(role="faucet", product_ref=FAUCET_KITCHEN.tag),),
    source="Kraus KHT300-33 spec sheet. The cutout is not published: 32 x 21 in. is nominal, "
           "cut to the template in the box.")

# --- the refrigerator --------------------------------------------------------------------
# A 33 in. top-freezer: reversible door, no dispenser, the cheapest reliable class.
REFRIGERATOR = ApplianceType(
    tag="APPL-REFRIGERATOR-33", name='33" top-freezer refrigerator, reversible door',
    footprint=(inch(33), inch(33)), height=inch(67), plan_symbol="top-freezer-refrigerator",
    needs=frozenset({Service.POWER_120}),
    ports=(ServicePort(tag="power", service=Service.POWER_120, position=(ft(0), ft(0), ft(2))),),
    clearances=(front_zone(inch(33), inch(33), ft(3), "refrigerator door swing"),),
    source="House standard: any 33 in. class top-freezer with a reversible door and no "
           "dispenser, e.g. Whirlpool WRT311FZDW (32 3/4 W x 32 7/8 D x 66 1/4 H; 1/2 in. "
           "sides, 1 in. back, by search listing). The bay is 34 3/4 in.: a unit "
           "over 33 3/4 in. wide does not fit it with those 1/2 in. sides.")

# --- under-cabinet light ----------------------------------------------------------------
UNDERCABINET = LuminaireType(
    tag="ED-T-LT-UNDERCAB", name="Under-cabinet LED bar, hardwired and linkable",
    form=LuminaireForm.STRIP, footprint=(inch(1), inch(1)), height=inch(1),
    lamp="LED integrated, 120 V", watts_per_ft=6.0, lumens=500.0, cct_k=3000, cri=90,
    voltage=120, type_mark="UC",
    source="House standard: a hardwired, linkable 120 V bar, 3000 K, CRI 90. Load and output are "
           "the GE 93129099 24 in. bar's (12 W, 1,000 lm; plug-in). GE 93129572 is the "
           "hardwired sibling, sheet not read.")

# The dishwasher's receptacle: alone on a 20 A circuit, so rated 20 A (210.21(B)(1)).
RECEPTACLE_20 = next(t for t in ALL_ELECTRICAL_DEVICE_TYPES if t.tag == "ED-T-RECEPTACLE").model_copy(
    update={"tag": "ED-T-RECEPTACLE-20", "name": "Receptacle, 20 A", "nema": "5-20R"})

# --- materials --------------------------------------------------------------------------
KITCHEN_MATERIALS = (
    Material(tag="laminate-counter", name="Square-edge laminate countertop, 1 1/2 in., matte",
             color="#d9d5cc", hatch="lumber", slab_size_in=(144.0, 60.0),
             source="Local fabricator: HGS laminate (0.039 in., horizontal grade) on moisture-"
                    "resistant particleboard, balancing backer, square self edge. Wilsonart HD "
                    "or Formica matte. Seal every cut edge; foil or steel guard over the DW."),
    Material(tag="tile-wall-white", name="White ceramic wall tile, large format", color="#f4f3ef",
             source="Stock 12 x 24 in. class glazed ceramic on thinset, light grey grout."),
)

KITCHEN_PRODUCTS = (LEG, TOE_KICK, RAIL, SET_SINK, SET_WASTE, SET_DRAWERS, SET_B12,
                    SET_CORNER_BASE, SET_W15, SET_W18, SET_W24, SET_W36_20, SET_W30_30,
                    SET_CORNER_WALL, SET_HIGH, COVER_PANEL, PANEL_WALL,
                    KRAUS_SINK, FAUCET_KITCHEN)
KITCHEN_FIXTURE_TYPES = (KITCHEN_SINK,)
KITCHEN_APPLIANCE_TYPES = (REFRIGERATOR,)
KITCHEN_DEVICE_TYPES = (UNDERCABINET, RECEPTACLE_20)
