"""The furniture half of the symbol registry — a table, not a pile of bespoke functions.

Each entry names a family from ``_families`` and the two or three parameters that make this
piece of furniture that piece of furniture. Adding a catalog size (a 72" sofa beside the 84")
needs no entry here at all: the same symbol renders at whatever W×D×H the type declares.
"""

from __future__ import annotations

from functools import partial

from typehaus.model.placeable_symbols._cantilever_chair import cantilever_chair
from typehaus.model.placeable_symbols._cellular_blind import cellular_blind
from typehaus.model.placeable_symbols._chaise_lounge import chaise_lounge
from typehaus.model.placeable_symbols._chess_table import chess_table
from typehaus.model.placeable_symbols._closet_wire import closet_corner_wire, closet_wire
from typehaus.model.placeable_symbols._corner_bookcase import corner_bookcase
from typehaus.model.placeable_symbols._curtain_rod import curtain_rod
from typehaus.model.placeable_symbols._desk import drawer_desk
from typehaus.model.placeable_symbols._families import (
                                                        Geometry,
                                                        bed,
                                                        besta,
                                                        case,
                                                        counter_case,
                                                        drying_rack,
                                                        pedestal_seat,
                                                        peg_rail,
                                                        potted_plant,
                                                        round_slab,
                                                        rounded_slab,
                                                        sauna_bench,
                                                        screen,
                                                        seating,
                                                        sectional,
                                                        sectional_points,
                                                        shelving,
                                                        slab,
)
from typehaus.model.placeable_symbols._fiddle_leaf_fig import fiddle_leaf_fig
from typehaus.model.placeable_symbols._footrest import footrest
from typehaus.model.placeable_symbols._frame import box, rect
from typehaus.model.placeable_symbols._hammock_chair import hammock_chair
from typehaus.model.placeable_symbols._hanging_daybed import hanging_daybed
from typehaus.model.placeable_symbols._ikea_fado import ikea_fado_table_lamp
from typehaus.model.placeable_symbols._ikea_hektar import ikea_hektar_floor_lamp
from typehaus.model.placeable_symbols._ikea_nymane import ikea_nymane_wall_lamp
from typehaus.model.placeable_symbols._ikea_tertial import ikea_tertial_work_lamp
from typehaus.model.placeable_symbols._mirrors import arch_shelf_mirror
from typehaus.model.placeable_symbols._paper_holder import pivoting_paper_holder
from typehaus.model.placeable_symbols._plain_mirrors import plain_mirror
from typehaus.model.placeable_symbols._plants import (
                                                        hanging_vine_planter,
                                                        small_potted_plant,
                                                        wall_plant_stand,
)
from typehaus.model.placeable_symbols._rolling_cart import rolling_cart
from typehaus.model.placeable_symbols._sauna_bench import sauna_open_bench
from typehaus.model.placeable_symbols._sauna_recliner import (
                                                        sauna_recliner,
                                                        sauna_recliner_mattress,
)
from typehaus.model.placeable_symbols._sektion import (
                                                        sektion_corner_base,
                                                        sektion_corner_points,
                                                        sektion_drawer_base,
)
from typehaus.model.placeable_symbols._sektion_axstad import (
                                                        sektion_axstad_base,
                                                        sektion_axstad_drawers,
)
from typehaus.model.placeable_symbols._sektion_corner_wall import sektion_corner_wall
from typehaus.model.placeable_symbols._sektion_plinth_base import sektion_plinth_wall_base
from typehaus.model.placeable_symbols._sektion_seat import (
                                                        seat_cushion,
                                                        sektion_open_base,
                                                        sektion_open_high,
                                                        sektion_seat_base,
)
from typehaus.model.placeable_symbols._sektion_tall import (
                                                        DRAWER_INTERIOR,
                                                        OPEN_LOWER_INTERIOR,
                                                        sektion_cover_panel,
                                                        sektion_tall,
)
from typehaus.model.placeable_symbols._sit_stand_desk import sit_stand_desk
from typehaus.model.placeable_symbols._slat_partition import slat_partition
from typehaus.model.placeable_symbols._step_unit import step_unit
from typehaus.model.placeable_symbols._strandmon import strandmon
from typehaus.model.placeable_symbols._tannforsen import tannforsen_wall
from typehaus.model.placeable_symbols._tapestry import wall_tapestry
from typehaus.model.placeable_symbols._tapestry_rod import tapestry_rod_clips
from typehaus.model.placeable_symbols._towel_hardware import towel_bar, towel_hook
from typehaus.model.placeable_symbols._wardrobe import (
                                                        DOUBLE_HANG_INTERIOR,
                                                        DRESS_INTERIOR,
                                                        SHELVES_INTERIOR,
                                                        SHOW_HANG_INTERIOR,
                                                        SHOW_INTERIOR,
                                                        closet_board,
                                                        wardrobe,
                                                        wardrobe_corner,
                                                        wardrobe_corner_points,
                                                        wardrobe_sliding_pair,
)
from typehaus.model.placeable_symbols.registry import register_symbols
from typehaus.quantities import inch

__all__ = ["sectional_points", "sektion_corner_points", "wardrobe_corner_points"]

# The painted-casework pair, named once so a change of kitchen colour is a one-line edit.
CABINET = "cabinet-cream"
CABINET_SHADE = "cabinet-cream-dark"
# SEKTION offers doors up to 24" wide, so cabinets through that width keep one door.
CABINET_SINGLE_DOOR_MAX_WIDTH_M = inch(24).meters


def solid_surface_access_leaf(width: float, depth: float, height: float) -> Geometry:
    """Draw and model the flush solid-surface access panel at its declared footprint."""
    return ((rect(0, 0, width, depth, fill="solid-surface-white"),),
            (box(0, 0, 0, height, width, depth, "solid-surface-white"),))

register_symbols({
    "footrest": footrest,
    "curtain-rod": curtain_rod,
    "tapestry-rod-clips": tapestry_rod_clips,
    "cellular-blind": cellular_blind,
    # Seating. Seat count is what separates a sofa from a loveseat from an armchair.
    "sofa": seating(arms=True, seats=3),
    "loveseat": seating(arms=True, seats=2),
    "armchair": seating(arms=True, seats=1),
    "strandmon": strandmon,
    # Plug-in lamps: furniture, not luminaires (no box, no circuit).
    "ikea-hektar-floor-lamp": ikea_hektar_floor_lamp,
    "ikea-tertial-work-lamp": ikea_tertial_work_lamp,
    "ikea-fado-table-lamp": ikea_fado_table_lamp,
    "ikea-nymane-wall-lamp": ikea_nymane_wall_lamp,
    "sectional": sectional(),
    # A dining chair has no arms and a slim back; its "seats" count is the single pad.
    "dining-chair": seating(arms=False, seats=1, back_depth_m=0.10),
    # Bent wood side members carry a seat shell; see _cantilever_chair.py for the frame.
    "cantilever-chair": cantilever_chair,
    "chaise-lounge": chaise_lounge,
    "office-chair": pedestal_seat(),
    # Tables and desks. The apron is what stops a dining table reading as a coffee table in
    # elevation, and the coffee/end tables deliberately skip it — they are open underneath.
    "dining-table": slab(leg_inset_m=0.09, apron=True),
    "rounded-dining-table": rounded_slab(leg_inset_m=0.09, apron=True),
    "chess-table": chess_table,
    "hammock-chair": hammock_chair,
    "hanging-daybed": hanging_daybed,
    "round-table": round_slab(pedestal=True),
    "coffee-table": slab(leg_inset_m=0.05, apron=False),
    "end-table": slab(leg_inset_m=0.04, apron=False),
    "desk": slab(leg_inset_m=0.06, apron=True, modesty_panel=True),
    "drawer-desk": drawer_desk,
    "sit-stand-desk": sit_stand_desk,
    # A top the WALL carries — cleats, a ledger, or fold-down brackets. No legs and no
    # modesty panel, because both would stand in the knee space a wall-hung desk exists to
    # keep open, and a fold-down leaf cannot have either and still fold.
    "wall-desk": slab(leg_inset_m=0.06, apron=True, modesty_panel=False, legs=False),
    # Casegoods, distinguished by their drawer grid.
    "seat-cushion": seat_cushion,
    "dresser": case(rows=3, cols=2),
    "chest": case(rows=5, cols=1),
    "rolling-cart": rolling_cart,
    "step-unit": step_unit,
    "nightstand": case(rows=2, cols=1),
    "media-console": case(rows=2, cols=3, pulls=False),
    "bookcase": shelving(shelves=5),
    "corner-bookcase": corner_bookcase,
    "slat-partition": slat_partition,
    # Five interior shelves plus base and cap; only the cap has the light-brown stain.
    "hemnes-bookcase": shelving(shelves=7, body_color="appliance-white",
                               back_color="casework-shadow", top_color="wood"),
    "wardrobe-show": wardrobe(SHOW_INTERIOR),
    "wardrobe-show-hang": wardrobe(SHOW_HANG_INTERIOR),
    "wardrobe-dress": wardrobe(DRESS_INTERIOR),
    "wardrobe-double-hang": wardrobe(DOUBLE_HANG_INTERIOR),
    "wardrobe-shelves": wardrobe(SHELVES_INTERIOR),
    "wardrobe-corner": wardrobe_corner,
    "wardrobe-sliding-pair": wardrobe_sliding_pair,
    "closet-board": closet_board,
    "closet-corner-wire": closet_corner_wire,
    "closet-wire": closet_wire,
    # Wall-hung utility joinery, not a case: a plate and a ladder of bars. It shares the
    # casegoods' stained ``wood`` because that is what a folding rack is made of.
    "wall-rack": drying_rack(bars=5),
    "peg-rail": peg_rail(pegs=6),
    # A plain mirror is a furnishing, not a luminaire: no lamp, no housing.
    "arch-shelf-mirror": arch_shelf_mirror(),
    "plain-round-mirror-nickel": plain_mirror("round", "brushed-nickel"),
    "plain-arch-mirror-nickel": plain_mirror("arch", "brushed-nickel"),
    "plain-arch-mirror-chrome": plain_mirror("arch", "metal"),
    "plain-arch-mirror-black": plain_mirror("arch", "metal-black"),
    "plain-soft-rectangle-mirror-nickel": plain_mirror("soft-rectangle", "brushed-nickel"),
    "plain-soft-rectangle-mirror-chrome": plain_mirror("soft-rectangle", "metal"),
    "plain-capsule-mirror-nickel": plain_mirror("capsule", "metal"),

    "bed": bed(pillows=2, headboard=True),
    "tv": screen(stand=True),
    "tv-wall": screen(stand=False),
    "wall-tapestry": wall_tapestry,
    # The one furnishing that is not joinery: a pot with leaves over it. Five blades is the
    # fewest that still reads as a canopy rather than as a star at plan scale.
    "potted-plant": potted_plant(leaves=5),
    "fiddle-leaf-fig": fiddle_leaf_fig,
    "small-potted-plant": small_potted_plant,
    "wall-plant-stand": wall_plant_stand,
    "hanging-vine-planter": hanging_vine_planter,
    # Fitted casework. A base cabinet is a carcass under a counter slab, so it is the one
    # family that draws its top rather than its doors; wall and tall units are cases whose
    # cell grid says how the front divides. Narrow cabinets get one door; wider units keep
    # their paired or triple fronts. The same symbols cover every catalog width.
    #
    # Painted cream rather than the stained ``wood`` the casegoods wear: fitted millwork is
    # finished on site as one run, and the light cream is what puts the grey counter slab and
    # the stainless appliances in relief instead of losing them against a brown box.
    "base-cabinet": counter_case(body=CABINET, kick_color=CABINET_SHADE),
    # An L corner base (SEKTION carousel): drawn off ``sektion_corner_points``, the same ring
    # its catalog ``footprint_shape`` states.
    "corner-base": sektion_corner_base(),
    "corner-wall-cabinet": sektion_corner_wall,
    "wall-cabinet": case(
        rows=1, cols=2, pulls=True, color=CABINET, face_color=CABINET_SHADE,
        single_door_max_width_m=CABINET_SINGLE_DOOR_MAX_WIDTH_M),
    "tall-cabinet": case(rows=1, cols=1, pulls=True, color=CABINET, face_color=CABINET_SHADE),
    # Past about 24" a full-height door stops being a door — it racks on its own weight and
    # needs half its width of swing — so wide tall units carry a pair. Same carcass as
    # ``tall-cabinet``; the cell grid is the whole difference, which is what this registry
    # distinguishes symbols by.
    "tall-cabinet-double": case(
        rows=1, cols=2, pulls=True, color=CABINET, face_color=CABINET_SHADE,
        single_door_max_width_m=CABINET_SINGLE_DOOR_MAX_WIDTH_M),
    # Three bays is where a tall unit stops being a cabinet and becomes a wall of storage:
    # 72" of carcass behind three 24" doors, which is the widest front that still divides on
    # the 24" module the doubles use.
    "tall-cabinet-triple": case(
        rows=1, cols=3, pulls=True, color=CABINET, face_color=CABINET_SHADE,
        single_door_max_width_m=CABINET_SINGLE_DOOR_MAX_WIDTH_M),
    "besta": besta(),
    "tannforsen-wall": tannforsen_wall,
    # A hidden steel flat bar under a cantilevered top: the type's own W x D x H, in steel.
    "countertop-bracket": lambda width, depth, height: (
        (rect(0, 0, width, depth),), (box(0, 0, 0, height, width, depth, "metal"),)),
    # Sauna joinery. Not casegoods and not tables: a bench is a platform on end supports, and
    # the two-tier version is the one piece of furniture whose *height* is a code-of-practice
    # number rather than an ergonomic average — see ``sauna_bench``.
    "sauna-bench": sauna_bench(tiers=1),
    "sauna-open-bench": sauna_open_bench,
    "sauna-bench-tiered": sauna_bench(tiers=2),
    "sauna-recliner": sauna_recliner,
    "sauna-recliner-mattress": sauna_recliner_mattress,
})
register_symbols({
    "pivoting-paper-holder": pivoting_paper_holder,
    "towel-bar": towel_bar,
    "towel-hook": towel_hook,
    "pivoting-paper-holder-chrome": partial(pivoting_paper_holder, color="metal"),
    "towel-bar-chrome": partial(towel_bar, color="metal"),
    "towel-hook-chrome": partial(towel_hook, color="metal"),
    "solid-surface-access-leaf": solid_surface_access_leaf,
    "sektion-drawer-base": sektion_drawer_base(),
    "sektion-tall-drawers": sektion_tall(DRAWER_INTERIOR),
    "sektion-tall-open-lower": sektion_tall(OPEN_LOWER_INTERIOR),
    "sektion-cover-panel": sektion_cover_panel,
    "sektion-seat-base": sektion_seat_base,
    "sektion-open-high": sektion_open_high,
    "sektion-open-base": sektion_open_base,
    "sektion-axstad-base": sektion_axstad_base,
    "sektion-axstad-drawers": sektion_axstad_drawers,
    "sektion-plinth-wall-base": sektion_plinth_wall_base,
}, ifc_parts=True)
register_symbols({
    # The one base that is drawn hollow: its counter is cut and its carcass is a shell, so the
    # sink dropped into it is visible rather than entombed. The hole is deliberately smaller
    # than the sink — a drop-in's flange laps *over* the counter — which is what leaves real
    # bearing all round instead of a hairline the two edges fight over.
    "sink-base": counter_case(body=CABINET, kick_color=CABINET_SHADE, cutout=(0.83, 0.78)),
}, cuts_own_counter=True)
