# haus: editable
# Catlin house countertops — the work surfaces over the casework.
#
# Split out of plan/millwork.py rather than living in it: that file is the owner-milled
# HARDWOOD (stools, shelves, treads — stock a sawyer cuts), and a countertop is a purchased
# fabricated slab set by the yard that cut it. Two subs, two trades, two files.
#
# ** WHAT WAS PROSE UNTIL THIS FILE GREW THESE ELEMENTS: ** the house's stone was a
# HAND FIGURE in a prices.toml comment, added up by a reader off the cabinet schedule, and
# the peninsula's overhang rule was a paragraph in plan/assemblies/ that nothing could
# check. Both are derived now. Each top names the placeables it covers and the resolver
# derives the slab from them, so moving a cabinet moves the square footage and the estimate
# with it (→ resolve/millwork.py).
#
# THE RUNS ARE AUTHORED RATHER THAN GROWN, and this kitchen is exactly why: the peninsula's
# bases butt FURN-M-KIT-CORNER-PEN's leg, so a walk that merged everything it touched would
# hand the fabricator one slab across the range. Which cabinets share a slab is a seam
# decision.
#
# Not here: the four one-piece solid-surface vanity tops (FX-VANITY-24/30/36-*), which are
# moulded with their bowls and bought boxed with the cabinet — they bill in [placeables] as
# part of the fixture, and modelling a top over them would bill them twice. The two
# FABRICATED vanity decks below are the exception, and are the reason the split exists.

from typehaus import ft, inch
from typehaus.model import Countertop, WindowStool

# corner_radius: 1" on every exposed outside corner of a top (owner, 2026-10-29); inside
# corners take the material's stress-relief radius and anything at a wall, seam or tall
# cabinet stays square (`haus countertops`).
#
# KITCHEN QUARTZ (owner, 2026-11-01): 1 5/8" past the frames, 7/8" past the 3/4" AXSTAD
# fronts. Every kitchen top sits on the peninsula's stack: 4" legs + 30" frame + 3/4" ply
# sub-top + 1/16" setting = 34 13/16" underside, 36" top (notes K1, K6).
MAIN_COUNTERTOPS = [
    # The north run: B12, the dishwasher, the 36" sink base and B18, 25 5/8" deep. It and
    # the NE corner were one 128" L until 2026-10-30, longer than any quartz slab
    # (`advisory.countertop_fabrication`), so it seams at the corner cabinet's west face,
    # x=32'-3 3/8", like the peninsula corner.
    Countertop(
        uid="GQ3B84T2WH", tag="CT-M-KIT-N",
        cutouts=("FX-M-KITCH-SINK",),
        hosts=("FURN-M-KIT-E1", "APPL-M-DW", "FURN-M-KIT-SINKBASE", "FURN-M-KIT-E2"),
        material_ref="quartz-counter",
        thickness=inch(1.181),  # 3 cm
        overhang=inch(1.625),
        corner_radius=inch(1),
    ),
    # FURN-M-KIT-CORNER-NE, both legs: its east leg carries the stone to y=32'-3 3/8" beside
    # the range. An L host oversails only its notch faces.
    Countertop(
        uid="7T1GNWPRB3", tag="CT-M-KIT-NE",
        hosts=("FURN-M-KIT-CORNER-NE",),
        material_ref="quartz-counter",
        thickness=inch(1.181),
        overhang=inch(1.625),
        corner_radius=inch(1),
    ),
    # The peninsula-corner carousel, both legs: the east leg to the range, the peninsula leg
    # to the seam at x=32'-3 3/8". A separate slab because a slide-in range
    # interrupts the stone, and the seam is where the free-standing bases start.
    Countertop(
        uid="WRDEA4N59W", tag="CT-M-KIT-E",
        hosts=("FURN-M-KIT-CORNER-PEN",),
        material_ref="quartz-counter",
        thickness=inch(1.181),
        overhang=inch(1.625),
        corner_radius=inch(1),
    ),
    # ** THE PENINSULA IS ONE NOTCHED SLAB. ** 1 5/8" past the frames to the north (depth
    # 1 5/8 + 24 + 15 = 40 5/8), and a 15" seating cantilever behind the bases for the
    # first 73 1/2" from the west end panel, which leaves 25" clear to the tall pantry's
    # nominal west face for its doors and swing-out racks. 15" is past quartz's 14"
    # unsupported cap, so five hidden flat bars carry it (FURN-M-KIT-PEN-BRACKET1..5,
    # notes/kitchen_stock_cabinet_details.md K6). No seam on the knee line: that is the
    # weakest place in the stone.
    Countertop(
        uid="YNNE7K95XB", tag="CT-M-KIT-PENINSULA",
        hosts=("FURN-M-KIT-PEN-END", "FURN-M-KIT-PEN-B36", "FURN-M-KIT-PEN-B24-W",
               "FURN-M-KIT-PEN-B24-E"),
        material_ref="quartz-counter",
        thickness=inch(1.181),
        overhang=inch(1.625),
        depth=inch(40.625),
        unsupported_overhang=inch(15),
        cantilever_side="back",
        cantilever_length=inch(73.5),
        support="brackets",
        corner_radius=inch(1),
    ),
    # The living room's ash slab (plan/living_east_run.py), 1 1/4" over a 1 1/4" sub-top
    # (3/4" + 1/2" ply), 25" deep: 1" over the 24" run's fronts, a straight eased edge. 6/4,
    # and at ash's 11" board cap a three-board glue-up. It runs from the end panel at the
    # slat partition to the pantry across a 1/8" sealed joint, its front 1" proud of S2's
    # (a straight-out Rev-A-Shelf pull-out, so a fabrication check only). The slab top
    # derives from the host top; WIN-M-DINING-E's ash stool meets its back edge in one plane.
    Countertop(
        uid="TPTH3QMGAY", tag="CT-M-LIV-E-N",
        hosts=("FURN-M-LIV-E-END-N", "FURN-M-LIV-E-B24", "FURN-M-LIV-E-B36-MID",
               "FURN-M-LIV-E-B36-PANTRY", "FURN-M-LIV-E-B18-N"),
        material_ref="ash-counter-6q",
        thickness=inch(1.25),
        overhang=inch(1),
        length=inch(114.625),
        profile="eased",
    ),
    # RM-M-BATH2's deck: Corian Glacier White since 2026-10-22, from the tub deck's
    # fabricator and lot, in the deck's edge language — 12 mm with a built-up eased front
    # edge — and a bonded solid-surface bowl in the type's cutout. 19" over the 18" cabinet, the front built up to 1 1/2";
    # 62" long: 60" of cabinet, the 1/2" end panel and 1 1/2" past it.
    Countertop(
        uid="TKX0M17VZQ", tag="CT-M-BATH2-VANITY",
        hosts=("FX-M-BATH2-SINK",),
        cutouts=("FX-M-BATH2-SINK",),
        material_ref="solid-surface-fabricated",
        thickness=inch(0.472),
        length=inch(62),
        overhang=inch(1),
        profile="built-up eased",
        corner_radius=inch(1),
    ),
]

# The alcove's two sink fixtures share one fabricated slab; ORRSJÖN includes its top.
SECOND_COUNTERTOPS = [
    Countertop(uid="1F694EGPAW", tag="CT-S-VANITY", hosts=("FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2"),
               cutouts=("FX-S-VANITY-LAV1", "FX-S-VANITY-LAV2"),
               material_ref="solid-surface-fabricated", thickness=inch(0.472),
               length=inch(61), depth=inch(18), overhang=inch(0), profile="built-up eased",
               corner_radius=inch(1)),
    # From W-S-SN3 south over the end panel, 1/2" past it, 1" past the doors as in Bath2.
    Countertop(uid="6G5DHQAK61", tag="CT-S-SUITEBATH-VANITY", hosts=("FX-S-SUITEBATH-LAV",),
               cutouts=("FX-S-SUITEBATH-LAV",),
               material_ref="solid-surface-fabricated", thickness=inch(0.472),
               length=inch(61), overhang=inch(1), profile="built-up eased",
               corner_radius=inch(1)),
]
ATTIC_COUNTERTOPS = [
    Countertop(uid="0FZ728B09A", tag="CT-A-STUBATH-VANITY", hosts=("FX-A-STUBATH-LAV",),
               cutouts=("FX-A-STUBATH-LAV",), material_ref="solid-surface-fabricated",
               thickness=inch(0.472), length=inch(24), depth=inch(18),
               overhang=inch(0), profile="built-up eased", corner_radius=inch(1)),
]

# --- window stools: plant-room Corian, kitchen quartz -----------------------------------
#
# The four plant-room windows sit in PLANT_EXT_2X6_HUMID, which MW-STANDARD leaves out: oak
# cups and tannin-stains at 70% RH (plan/millwork.py). They were 3 cm quartz remnants until
# 2026-10-22; a materials review moved them to Corian Glacier White, the same lot as
# STOOL-WIN-M-BATH2. They sit at south/west glass in full sun, a quartz resin binder yellows
# under UV, and quartz warranties (Wilsonart, HanStone) exclude UV exposure. Acrylic solid
# surface does not. 12 mm with a built-up eased front, billed as `solid-surface-fabricated`;
# `haus millwork` skips them (not custom-milled).
#
# `depth` is derived from the wall, as the oak ones are. Same 3/4" overhang and 1" horn.
# DRAINAGE: the sill pan (TR-CATLIN-PLANT-OPENING) laps OVER the stool's back edge and the
# Corian is set with a slight fall to the room, no sealant bead at the back — the impervious
# stool is the pan's discharge surface, not a dam. Kerf a drip under the built-up front and
# leave Corian's expansion gap at the jamb returns.
#
# PICTURE FRAME (owner, 2026-11-05): the deep reveal is lined in the same 12 mm Corian, head
# and both jambs glued to the stool, each front edge built up by a strip over the buck. The
# humid membrane is returned onto the buck behind it (TR-CATLIN-PLANT-OPENING) and the pan
# still laps over the stool. The liner has no gypsum to return, so `return_material_ref` is
# what gives these four windows a reveal finish at all; it bills with the stools.
PLANT_STOOLS = [
    WindowStool(uid="XP74RX3EKK", tag="STOOL-WIN-S-PLANT1", window_ref="WIN-S-PLANT1",
                material_ref="solid-surface-fabricated", thickness=inch(0.472),
                overhang=inch(0.75), horn=inch(1), profile="built-up eased",
                corner_radius=inch(0.5), return_material_ref="solid-surface-fabricated",
                return_thickness=inch(0.472)),
    WindowStool(uid="TCHNPGC1RT", tag="STOOL-WIN-S-PLANT2", window_ref="WIN-S-PLANT2",
                material_ref="solid-surface-fabricated", thickness=inch(0.472),
                overhang=inch(0.75), horn=inch(1), profile="built-up eased",
                corner_radius=inch(0.5), return_material_ref="solid-surface-fabricated",
                return_thickness=inch(0.472)),
    WindowStool(uid="W86GNRQ4ZW", tag="STOOL-WIN-S-PLANT3", window_ref="WIN-S-PLANT3",
                material_ref="solid-surface-fabricated", thickness=inch(0.472),
                overhang=inch(0.75), horn=inch(1), profile="built-up eased",
                corner_radius=inch(0.5), return_material_ref="solid-surface-fabricated",
                return_thickness=inch(0.472)),
    WindowStool(uid="YRS03M2AJW", tag="STOOL-WIN-S-PLANT4", window_ref="WIN-S-PLANT4",
                material_ref="solid-surface-fabricated", thickness=inch(0.472),
                overhang=inch(0.75), horn=inch(1), profile="built-up eased",
                corner_radius=inch(0.5), return_material_ref="solid-surface-fabricated",
                return_thickness=inch(0.472)),
]

# The sink and corner pair share the countertop's 3 cm quartz and eased edge for one
# continuous kitchen palette; depth follows each host wall. North and east glass, little
# direct sun: they stay stone (2026-10-22 review).
KITCHEN_STOOLS = [
    WindowStool(uid="N7C4V2M8QK", tag="STOOL-WIN-M-KITCH", window_ref="WIN-M-KITCH",
                material_ref="quartz-counter", thickness=inch(1.181),
                overhang=inch(0.75), horn=inch(1), profile="eased",
                corner_radius=inch(0.5)),
    WindowStool(uid="Z9XJDD5SWM", tag="STOOL-WIN-M-KIT-E", window_ref="WIN-M-KIT-E",
                material_ref="quartz-counter", thickness=inch(1.181),
                overhang=inch(0.75), horn=inch(1), profile="eased",
                corner_radius=inch(0.5)),
    WindowStool(uid="GZZ0Y78PY1", tag="STOOL-WIN-M-KITCH-N", window_ref="WIN-M-KITCH-N",
                material_ref="quartz-counter", thickness=inch(1.181),
                overhang=inch(0.75), horn=inch(1), profile="eased",
                corner_radius=inch(0.5)),
]
