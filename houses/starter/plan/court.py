# haus: editable
# The sunken patio under WIN-101 (decision 191, notes/starter_basis.md 18): the basement escape
# window opens onto it, a steel-stringer stair climbs out east to a gate, and a walk joins the
# gate pad to the front walk and the drive.
#
# Clear 100" x 78", x 10-110, y 0 to -78, centred on the window at x=60: the chaise lies along the
# west wall (plan/placeables.py) and a chair fits the northeast corner. The west wall runs on from
# W-B-W. Walls and footing are one pour with W-B-S, derived by the WindowWell off
# plan/window_wells.py.
# The floor sits 10 3/16" under the sill, for flood depth: one 7 1/2" step lower than 8" walls allow.
# The 10" walls stay on Table R404.1.1(6), and no lower step does: frost cover is 43" of 42".
# It falls 1/8"/ft south, away from the window, to -6'-2 3/8". Two holes in the slab, filled with the stone
# below, drain it: under the window at its width, and under the stair (screed the last 8" back to
# that one). They are a fifth of the floor, so they can half clog and still drain. Both stay 8"
# off the walls, so the slab props them, and clear of the stringers' feet.
from typehaus import (
    PublishedSpan,
    Railing,
    RailingKind,
    Slab,
    SlabFall,
    Slice,
    SliceKind,
    Stair,
    WindowWell,
    ft,
    inch,
    pt,
)
from typehaus.model import SurfacePostMount, WellNotch

COURT = [
    WindowWell(uid="7FKA7GA80D", tag="WW-B-EGRESS", serves_opening="WIN-B-EGRESS",
               printed_name="Sunken patio",
               projection=inch(78), width=inch(100), drain="stone_to_footing_drain", cover=False,
               slab_openings=(
                   (pt(inch(42), inch(-32)), pt(inch(78), inch(-32)),
                    pt(inch(78), inch(-8)), pt(inch(42), inch(-8))),
                   (pt(inch(72), inch(-70)), pt(inch(102), inch(-70)),
                    pt(inch(102), inch(-46)), pt(inch(72), inch(-46)))),
               # The stair's way through the east wall. Its 10" top is a step, one riser under the gate sill.
               notch=WellNotch(side="east", start=inch(-78), end=inch(-42),
                               sill_elevation=inch(-36.6875)),
               steps_ref="ST-COURT"),
]

# Five 7 1/2" risers, four 10 1/4" treads on the stringers' own notches; two 2x6 a tread, with a
# 3/4" nose. The notch's concrete is the fifth step, walled both sides, and SL-GATE-SILL the sixth riser.
# Tread 4 is 30" over its base, so no guard.
COURT_STAIRS = [
    Stair(uid="795KPQCYD5", tag="ST-COURT", from_storey="main", to_storey="main",
          base_elevation=inch(-74.1875), top_elevation=inch(-36.6875), width=inch(36),
          start=pt(inch(69), inch(-78)), run_direction="x", tread_depth=inch(11),
          nosing_depth=inch(0.75), material="kdat", stringer_profile="1.5x9.25",
          stringer_material="steel-black-powder",
          published_stringer_span=PublishedSpan(
              source="Pylex 13901-07 installation guide, 2024-02-07",
              table="4-step stringer 13904: 100 psf allowable, stringers 66 in. apart at most",
              member="1.5x9.25", span=inch(41), carried_span=ft(5, 6), load_psf=100.0,
              condition="Two 2x6 per tread, each on #10 x 1 in. screws; anchor the top flange to the concrete wall. The guide shows lags into wood only: CONFIRM the anchors with the maker")),
]

# R311.7.8: one rail on two posts, at the patio floor and on the notch's sill, 1 3/4" clear of
# the court wall. A wall rail would not do: that wall's top is below the rail's upper half.
COURT_RAILS = [
    Railing(uid="5RMAS03779", tag="RL-COURT", path=(pt(inch(66), inch(-75.5)), pt(inch(113), inch(-75.5))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=inch(-74.1875),
            post_spacing=inch(47), post_size="2x2", rail_count=1, mount="surface",
            role="handrail", serves_stair="ST-COURT", top_height=inch(36), extend_stair_rake=True,
            graspable_profile="1.5in round — Type I", type_ref="RAILING-EXT-STEEL-HANDRAIL-KIT",
            surface_post_mounts=(SurfacePostMount(elevation=inch(-74.1875), substrate="concrete"),
                                 SurfacePostMount(elevation=inch(-36.6875), substrate="concrete")),
            start_termination="newel", end_termination="newel"),
    # The gate: an adjustable steel frame with a weathering-steel skin, on two 4x4s anchored to
    # the outside of the wall. Hinged north, it swings out over the pad; a latch, never a lock,
    # because this is the escape route (R310.4). Posts and leaf stop 1" or more over the pad.
    Railing(uid="BCXCEFXM08", tag="RL-COURT-GATE", path=(pt(inch(121.75), inch(-79.75)), pt(inch(121.75), inch(-40.25))),
            kind=RailingKind.METAL_SURFACE_MOUNT, height=inch(36), base_elevation=inch(-27.4375),
            post_spacing=inch(48), post_size="4x4", rail_count=2, mount="surface", infill="panel",
            post_material="kdat", rail_material="steel-black-powder",
            infill_material="corten-steel", gate=True),
]

# The walk, on SL-WALK-S's line and 3'-0" wide. East, it climbs 4 5/8" to the drive. West, it
# drops 2 1/2" to the gate pad in 2'-6", 1:12, and 1/8" more at the joint. The pad falls south,
# across the gate, 1/8" to 1/2" under the stair's sill, so no water runs down the stair. It can go
# no lower: the top riser may differ from the rest by 3/8" (R311.7.5.1). SL-GATE-SILL is its
# thickened west edge, level, and that lip.
COURT_WALK = [
    Slab(uid="E9TXD09MNK", tag="SL-WALK-E", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(246), inch(-107.75)), pt(inch(444), inch(-107.75)),
                  pt(inch(444), inch(-71.75)), pt(inch(246), inch(-71.75))),
         top_elevation=inch(-27),
         fall=SlabFall(toward="west", rate_in_per_ft=0.2825, low_edge=inch(246))),
    Slab(uid="FJFFJ42W2W", tag="SL-WALK-W", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(156), inch(-107.75)), pt(inch(186), inch(-107.75)),
                  pt(inch(186), inch(-71.75)), pt(inch(156), inch(-71.75))),
         top_elevation=inch(-29.5),
         fall=SlabFall(toward="west", rate_in_per_ft=1.0, low_edge=inch(156))),
    Slab(uid="8P6SRS0X6S", tag="SL-GATE-PAD", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(120), inch(-107.75)), pt(inch(156), inch(-107.75)),
                  pt(inch(156), inch(-42)), pt(inch(126), inch(-42)),
                  pt(inch(126), inch(-78)), pt(inch(120), inch(-78))),
         top_elevation=inch(-30),
         fall=SlabFall(toward="south", rate_in_per_ft=0.125, low_edge=inch(-107.75))),
    Slab(uid="7CCZT23HZS", tag="SL-GATE-SILL", kind="pour", assembly="WALK_PAD_4", thickness=inch(8),
         outline=(pt(inch(120), inch(-78)), pt(inch(126), inch(-78)),
                  pt(inch(126), inch(-42)), pt(inch(120), inch(-42))),
         top_elevation=inch(-29.1875)),
]

COURT_SECTIONS = [
    # Through the escape window and its drain opening, then
    # along the stair, from the west wall to the gate pad.
    Slice(uid="EM5WQ4V3N4", tag="SL-S-COURT", kind=SliceKind.SECTION,
         title="Sunken patio section at the escape window",
         cut_origin=pt(ft(5, 4), ft(0)), cut_direction="y",
         crop=(pt(ft(-12), ft(-10.5)), pt(ft(5), ft(1)))),
    Slice(uid="CWHFNBVF6M", tag="SL-S-COURT-STAIR", kind=SliceKind.SECTION,
         title="Sunken patio section at the stair",
         cut_origin=pt(ft(0), ft(-5)), cut_direction="x",
         crop=(pt(ft(-2), ft(-10.5)), pt(ft(15), ft(1)))),
]
