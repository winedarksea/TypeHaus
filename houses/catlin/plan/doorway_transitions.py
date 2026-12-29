"""Catlin's interior doorway floor transitions (review C5-E6, owner 2026-11-01; catalog).

Each is a design selection with a schematic section (``section_documented``), bought or
milled to suit, never supplier-confirmed: the schedule keeps them PENDING. Bound on the
doors' ``doorway=`` in the storey files. Rises are the modelled finish planes
(notes/floor_heights.md), so ``integrity.doorway_assembly`` fails one the moment its floors
move. Section x is the wall normal with +x on the HIGH floor; ``sign`` is the side of the
host wall's normal that floor is on.

Carpet meets oak and tile at a Z-bar, no reducer (owner: 3/8" cushion): the cushion stops at
the bar, the 0.62" carpet is tucked flush with the 3/4" hard floor, and the field stands
1/4" over it, within the 1/4" vertical change ICC A117.1 303.2 lets go untreated. The
7/16" cushion stood 5/16" (notes/bedroom_carpet.md).
"""

from __future__ import annotations

from typehaus import DoorwayTreatment, Product
from typehaus.library.transitions import doorway as stock
from typehaus.model.doorway import BARE_FINISH

_FLOOR_NOTE = "houses/catlin/notes/floor_heights.md"

CARPET_ZBAR = stock.CARPET_ZBAR.model_copy(update={
    "source": "Installer-supplied carpet edge (owner 2026-11-01): carpet tucked into an "
              "aluminium Z-bar fastened to the subfloor against the hard floor's edge. Brand "
              "and section to the installer; notes/bedroom_carpet.md."})
OAK_REDUCER = Product(
    tag="PROD-CATLIN-OAK-REDUCER", brand="Site-milled",
    name="Site-milled white oak reducer / saddle",
    source="Milled from the house oak (oak-floor-custom) by the floor installer, finished "
           "with the floor. D-M-BED2 takes 5/4 stock; notes/floor_heights.md.")
SCHIENE = stock.SCHIENE
SOLID_SURFACE_REDUCER = Product(
    tag="PROD-CATLIN-SOLID-SURFACE-REDUCER", brand="Shop-fabricated",
    name="Fabricated solid-surface reducer",
    source="D-S-PLANT reducer over the sealed vinyl water stop, cut from the 12 mm "
           "solid surface (solid-surface-fabricated); order after measuring the stack.")
RUBBER_REDUCER = stock.RUBBER_REDUCER.model_copy(update={
    "source": "Rubber reducer edge, height to suit (3/4 in. stall mats, 1/8 in. sheet vinyl), "
              "glued to the substrate. Brand to the installer; confirm the height range."})

TRANSITION_PRODUCTS = (CARPET_ZBAR, OAK_REDUCER, SCHIENE,
                       SOLID_SURFACE_REDUCER, RUBBER_REDUCER)


# Where each section reads from: the floor note.
_FROM_NOTE = dict(url=_FLOOR_NOTE, drawing="schematic design section, "
                  "notes/floor_heights.md; supplier section pending")


def _zbar(sign):
    return stock.z_bar(
        CARPET_ZBAR, "carpet tucked flush with the hard floor; 1/4 in. field rise",
        "Fasten to the subfloor against the oak/tile edge; cushion stops at the bar",
        sign=sign, rise_in=0.25, max_in=0.25,
        pairs=(("catlin-carpet-raised", "oak-floor-bought"),
               ("catlin-carpet-raised", "catlin-tile-limestone")), **_FROM_NOTE)


def _bevel(*args, **kw):
    return stock.bevel_reducer(*args, **kw, **_FROM_NOTE)


# Carpet on the -normal side at D-S-BED1/2/3 and D-M-BATH2.
BEDROOM_ZBAR = DoorwayTreatment(transition=_zbar(-1))

# 0.7244" from the hall LVP up to the carpet: a 1" (5/4) oak saddle on the subfloor, top on
# the carpet plane under the leaf, bevelled 2" down to the plank. Carpet on +normal.
D_M_BED2_SADDLE = DoorwayTreatment(transition=_bevel(
    OAK_REDUCER, "5/4 white oak saddle, 1 3/4 in. flat under the leaf, 2 in. bevel",
    "On the subfloor; LVP floats to its low edge, carpet tucks at its high edge; the "
    "automatic door bottom seals on the flat", "oak-floor-custom", sign=1, rise_in=0.7244094,
    run_in=2.0, depth_in=0.2755906, land_in=1.75, min_in=0.65, max_in=0.75,
    pairs=(("lvp", "catlin-carpet-raised"),)))

# Oak and tile at one plane (D-S-SUITEBATH, D-S-BATH1).
TILE_EDGE_FLUSH = DoorwayTreatment(transition=stock.flush_edge(
    SCHIENE, "aluminium, height to the tile", "Anchoring leg in the tile bed under the "
    "door; oak butts it over a 1/4 in. silicone joint", sign=1,
    pairs=(("oak-floor-bought", "catlin-tile-kaleo-brick"),
           ("oak-floor-bought", "catlin-tile-limestone"),
           ("oak-floor-bought", "catlin-tile-jume-onyx-blue")),
    url=SCHIENE.url, drawing="Schluter-SCHIENE product page; "
    "profile height to the delivered tile"))

# Study oak 0.38" over the plant vinyl: the owner's sloped reducer over the vinyl's sealed
# upturn, ~4 1/2" of run. Oak on -normal.
#
# ** THE WATER STOP IS THE SPILL DAM (notes/plant_reservoir.md). ** RM-S-PLANT has no drain; a
# spill stands on the vinyl behind this profile. The riser is cut from the same 12 mm piece, its
# top on the oak plane: PLANT_RISER_IN above the vinyl, over the 0.25" design allowance
# and the ~0.143" modeled 11.75 gal tank/distribution release. The vinyl butts the toe; the toe, both ends and the
# jamb returns take one silicone bead. The slope stops at the riser's low face.
PLANT_RISER_IN = 0.38
PLANT_RISER_RUN_IN = 0.375


def _plant_reducer():
    run, depth, land = 4.5, 0.12, 0.75
    spec = _bevel(
        SOLID_SURFACE_REDUCER, "12 mm solid surface, 4 1/2 in. slope to the vinyl, 0.38 in. "
        "water-stop riser", "Vinyl butts the toe; toe, ends and jamb returns take one "
        "silicone bead; anchor from the dry side", "solid-surface-fabricated", sign=-1,
        rise_in=PLANT_RISER_IN, run_in=run, depth_in=depth, land_in=land, min_in=0.3,
        max_in=0.4, pairs=(("oak-floor-bought", "catlin-plant-vinyl-raised"),))
    x_riser = -PLANT_RISER_RUN_IN
    slope_top = PLANT_RISER_IN * (run + x_riser) / run
    material = "solid-surface-fabricated"
    parts = (
        stock.part("reducer slope", material, ((-run, -depth), (x_riser, -depth),
                                          (x_riser, slope_top), (-run, 0))),
        stock.part("water-stop riser", material, ((x_riser, -depth), (0, -depth),
                                             (0, PLANT_RISER_IN), (x_riser, PLANT_RISER_IN))),
        stock.part("reducer landing", material, ((0, -depth), (land, -depth),
                                            (land, PLANT_RISER_IN), (0, PLANT_RISER_IN))))
    return spec.model_copy(update={"parts": parts})


D_S_PLANT_REDUCER = DoorwayTreatment(transition=_plant_reducer())

# The gym's 3/4" stall mats meet the 0.735" theater carpet flush (mat on -normal): the
# carpet tucks into a Z-bar against the mat edge, no reducer (owner 2026-11-01).
D_B_PLAY_MAT_ZBAR = DoorwayTreatment(transition=stock.z_bar(
    CARPET_ZBAR, "carpet tucked flush with the stall-mat edge", "Fastened to the slab "
    "against the mat edge; cushion stops at the bar", sign=-1, rise_in=0.015, max_in=0.0625,
    pairs=(("catlin-rubber-stall-mat", "catlin-theater-carpet"),), **_FROM_NOTE))
D_B_SAUNA_MAT_REDUCER = DoorwayTreatment(transition=_bevel(
    RUBBER_REDUCER, "bevelled rubber edge for 3/4 in. mats", "Glued to the slab at the mat "
    "edge, outside the sauna's sealed concrete", "rubber", sign=1, rise_in=0.75,
    run_in=2.0, depth_in=0.0, land_in=1.0, min_in=0.5, max_in=0.75,
    pairs=(("sealed-concrete", "catlin-rubber-stall-mat"),)))

# D-B-GYM's mats on -normal: W-B-CS2 runs south to north, so its normal faces the hall.
D_B_GYM_MAT_REDUCER = DoorwayTreatment(transition=_bevel(
    RUBBER_REDUCER, "bevelled rubber edge for 3/4 in. mats", "Glued to the slab at the mat "
    "edge, outside the hall's sealed concrete", "rubber", sign=-1, rise_in=0.75,
    run_in=2.0, depth_in=0.0, land_in=1.0, min_in=0.5, max_in=0.75,
    pairs=(("sealed-concrete", "catlin-rubber-stall-mat"),)))

# The basement bath's sheet vinyl down to the sealed stair slab (vinyl on -normal).
D_B_BATH_VINYL_REDUCER = DoorwayTreatment(transition=_bevel(
    RUBBER_REDUCER, "rubber reducer for 1/8 in. sheet vinyl", "Glued to the slab; vinyl "
    "tucks under its high lip, sealed", "rubber", sign=-1, rise_in=0.12, run_in=1.0,
    depth_in=0.0, land_in=0.5, max_in=0.125,
    pairs=(("catlin-vinyl-gatsby", "sealed-concrete"),)))

# Attic study oak 0.63" over the studio's sheet vinyl (oak on -normal).
D_A_HALVES_OAK_REDUCER = DoorwayTreatment(transition=_bevel(
    OAK_REDUCER, "3/4 in. oak reducer, 2 in. bevel to the vinyl", "Rabbeted over the oak's "
    "end, glued and pinned to the subfloor; vinyl stops at its low edge, sealed",
    "oak-floor-custom", sign=-1, rise_in=0.63, run_in=2.0, depth_in=0.12, land_in=0.75,
    min_in=0.5, max_in=0.75, pairs=(("oak-floor-custom", "catlin-vinyl-gatsby"),)))

# End of floor onto an unfinished attic deck (review I4-107); BARE_FINISH names the deck.
# Study oak 0.75" over the east loft's bare subfloor: a square oak nosing on the deck,
# rabbeted over the oak's end, nose eased 3/4". Oak on -normal.
D_A_STUDY_OAK_NOSING = DoorwayTreatment(transition=_bevel(
    OAK_REDUCER, "3/4 in. oak nosing, eased 3/4 in. nose to the deck", "Rabbeted over the "
    "oak's end, glued and pinned to the subfloor; the unfinished side stays bare",
    "oak-floor-custom", sign=-1, rise_in=0.75, run_in=0.75, depth_in=0.0, land_in=1.0,
    min_in=0.65, max_in=0.75, pairs=(("oak-floor-custom", BARE_FINISH),)))

# Studio sheet vinyl 0.12" over the pocket's bare subfloor (vinyl on -normal).
D_A_POCKET_VINYL_EDGE = DoorwayTreatment(transition=_bevel(
    RUBBER_REDUCER, "rubber reducer for 1/8 in. sheet vinyl", "Glued to the subfloor; vinyl "
    "tucks under its high lip, sealed", "rubber", sign=-1, rise_in=0.12, run_in=1.0,
    depth_in=0.0, land_in=0.5, max_in=0.125, pairs=(("catlin-vinyl-gatsby", BARE_FINISH),)))
