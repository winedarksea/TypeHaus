"""Raised garden — the SRW apron wrapping the sunken garden on three sides.

From the brief's follow-up (2026-07-25): *"W-RG-BLOCK should form a U around the sunken
garden up to the N-S plane of the balcony railing on the arched concrete. It's 3' wider
than the sunken garden wall … it starts at the same height as the top of the sunken garden
wall, and goes down 3' from there (that puts it mostly below grade, which is fine for now),
with this change meaning W-RG-INNER can likely be deleted (W-SG-* replace it effectively)."*

**It is a *retaining apron***: one SRW run wrapping the sunken garden's west, south and
east sides, topping out level with the retaining wall and running 3' down. The soil it
retains is the yard, not a planting bed.

**What the apron holds is the raised terrace between it and the sunken-garden walls.** It
tops out level with those walls and runs down from there; its base and its 6" levelling pad
sit in the yard outboard of it.

** THE BASE COURSE EMBEDMENT WAS NEGATIVE, AND IT IS NOW 8". REDUCED, NOT CLOSED. **
`drop_ft` was 3'-0" and the top was +0'-6", putting the base at -2'-6" against a **-2'-10"**
grade plane: the base course of a dry-stacked SRW retaining three feet of fill stood **4"
clear of finished ground**, with its levelling pad two-thirds exposed. Nothing tied `BASE`
to the ground and nothing checked the two against each other, so it went to 0 FAIL for two
revisions.

Two things changed on 2026-09-10 and the defect is arithmetic now rather than invisible:

* The yard is **modelled**. `plan/site.py` authors three south-yard stations at -3'-4" and
  `resolve/site_earth.local_grade_elevation_m` reads them, so this apron springs from a
  ground elevation somebody wrote down instead of from an assumed global plane.
* The **drop is 4'-0"**, six whole 8" AB courses. Off a top that is now the porch datum at
  0'-0", that lands the base at **-4'-0"** against a yard at **-3'-4"**: the base course is
  buried **8"**, against the ~6" the guidance wants on a 3-foot wall.

**What the wall retains did not change, and it is worth being clear why.** The terrace
still stands 3'-4" above the yard — the apron top came down 2" with the court walls and the
yard is where it always was — so `unbalanced_fill` below is 3'-4" and not the 4'-0" drop.
The extra 8" buys embedment, not retained height. Stating it as the drop would put the run
on IRC R404.1.1's 48" threshold exactly and send five landscape walls into an R404.4
cantilever analysis they have no footing for; see the note beside `_APRON`.

**READ OFF ALLAN BLOCK'S GRAVITY CHART (owner, 2026-11-22).** IRC R404.4 does not engage:
40" of fill, no added load. All five legs are drawn to AB Table 1.3 (level, clay 27 deg, 12 deg
AB Stones: 3'-6" exposed, cap included): base 4" lower (12" buried), AB Capstones on top (top
stays 0'-0"), drain pipe tied into the court's wall column, founding fill to 95% Standard
Proctor. `structural.srw_gravity_chart` holds each to its applicability sheet
(`notes/raised_garden_srw.md` §10); `tiered_retaining` is retired. W-RG-EAST fitted once
TR-SG-RUNNEL's spout and its basin moved 3'-0" off the toe (owner, 2026-11-23). Back to back
with the court (§6); global stability is the court's (`notes/sunken_garden_court_free_body.md`).

Section, at a side leg, west (yard) to east (sunken garden):

    0'-0"    +----+          +----+   <- apron top = W-SG-* top = the porch datum, level
             |    | terrace  |    |
             | SRW|##########| SG |   <- 3'-4" of terrace over the yard: what it retains
             |    |          |wall|
             |    |          |    |
    -3'-4"   . . .|. . yard . |. . .   <- authored, three stations in plan/site.py
             |    |          |    |
    -4'-0"   +----+          |    |   <- apron base, 8" buried, levelling pad below it
        (yard)                     |

**NOBODY WALKS ON THIS. IT IS THE GARDEN (owner decision, 2026-09-14).** The terrace is a
**planting bed**, not a surface — the raised garden IS the garden, and the 3'-4" of soil it
holds is what is planted, not something stood on. Recorded here because the question keeps
being re-raised from the section above: a 3'-4" terrace whose far edge is the top of a
9-foot cut *looks* like a walking surface owed a guard at the court edge, and it is not one.

Two consequences, and they are the reason this is written down rather than left to be
re-derived:

* **No guard is owed at the court edge, so keeping the terrace carries no guard cost.**
  That is the whole of the guard argument in the 2026-09-14 outside review, settled.
* **It is verified, not asserted.** The terrace is authored as a walking surface nowhere —
  no Room, no Slab, no Deck, no Stair lands on it. The one walked thing on any court wall
  top is ``ST-SG-PORCH`` arriving onto ``W-SG-E1``, which
  ``checks/code/mn_residential/stair_guards.py`` already grades under R311.7.1 (12" of that
  wall top is decked flush with the porch plank; see ``_WALL_TOP_ARRIVAL_TOL_M``).

If a path, a step or a seat is ever authored onto this terrace, **this paragraph stops being
true** and the guard question is live again. Change it in the same edit.

**One exception, escape only (owner, 2026-12-13).** D-B-SUNKEN's escape ladder
(`LAD-SG-ESCAPE`, plan/court_ladder.py) climbs W-SG-E2's court face and exits over its top
onto PB-TER-E: the terrace is the yard that route ends in (`code.R310_1_storey_egress`). It
is crossed only in an emergency, nothing is authored onto it, and it stays planted ground with
no guard. The terrace-as-yard and the unguarded edge are AHJ asks
(notes/court_escape_ladder.md).

Plan — a U whose north corners return three feet to the balcony railing:

    y = -9.5'    +--+---- . . . . . . . . . . . . . . . ----+--+   <- balcony returns
                 |  |   (balcony closes the two north corners) |  |
                 |  |    +-------------------------------+     |  |
                 |  |    |        sunken garden          |     |  |
                 |  |    +-------------------------------+     |  |
    y = -33.33'  +--+---------------------------------------------+  <- south leg
               x=4.0                                            x=32.0

- **"3' wider" is measured from the sunken-garden walls' outer faces, not their axes.** That
  is the reading that reproduces the old south leg exactly (its axis was already at
  -33.33333 = -29.83333 - 3.0 - 0.5) and the one that clears the 84"-wide SG strip footings:
  measuring 3' from the axis instead would put the legs *inside* ``FT-SG-W2``/``FT-SG-E2``,
  which span x = [4.5, 11.5] and [24.5, 31.5]. The legs' inner faces land at 4.5 / 31.5 —
  tangent to those footings, no overlap.
- **North limit** is ``BALCONY_FRONT_AXIS_Y_FT`` (-10.5'), the plane ``RL-SG-BALCONY``
  sits on. Consumed from ``params/sunken_garden.py``'s exported contract rather than
  re-derived — two derivations silently diverge the next time a dimension moves. The apron
  closes against the balcony RAILING, so it follows the balcony, not the porch's beam plane
  (``PORCH_FRONT_AXIS_Y_FT``, -9.5').
- **The U's north corners close back to the court walls.** ``W-RG-WEST-BALCONY`` and
  ``W-RG-EAST-BALCONY`` are 3'-6" SRW runs on that same plane, and their inboard ends butt
  the OUTER faces of ``W-SG-W1``/``W-SG-E1`` (x 8'-6" / 27'-6"). They were 2'-9" until
  2026-09-12, leaving a 9" notch at each corner where the terrace fill met the yard behind
  nothing; closing it takes ``TR-SG-LEADER-SE``'s slot with it — see the NODES comment.
- **``W-RG-INNER`` is gone.** Its job was to be the bed's inner cheek; ``W-SG-W2``/``E2``/
  ``S`` are the apron's inner face now, so a second wall on the same axis as ``W-SG-S``
  would be a duplicate. ``W-RG-BLOCK`` keeps uid ``RGW102AAAA`` on the south leg so it
  retains its IFC GlobalId (uuid5 over the uid) across the rewrite — the same deliberate
  uid preservation ``sunken_garden.py`` already practises.

The apron is filed on the ``basement`` storey key with the rest of the freestanding
court structure (absolute elevations, same as the masonry railing walls) — the
house's own main/second wall loops must contain only house walls or storey-orientation
detection traces this structure by mistake.

**The levelling pad is modelled** as a ``FootingBedding`` hosted on each wall rather than on
a footing — ``host_ref`` accepts either, because the excavation and the order of stone are
the same whether concrete or a base course sits on it. A ``Pad`` still does not fit (its top
is pinned to the basement's -9' datum) and a ``Footing`` would put fictional concrete under
a dry-stacked landscape wall.

Not modelled as geometry: the cap, the filter fabric behind the wall rock, the drain pipe
(authored as `SegmentalWallSpec.chart`; its LF and cap adhesive bill in [drainage]). The wall
rock is authored on the spec but not billed.

**The terrace is filled and planted (2026-09-23)**: ``TERRACE_BEDS``, three ``PlantingBed``
strips tiling the U, each carrying 12" of planting soil over compacted fill down to the yard.
A bed is not a walking surface, so the paragraph above stays true. The 12" wall-rock zone
sits inside the fill prism, still unmodelled. **Nothing woody** (tomatoes today):
roots stay off the dimpleboard and the block, and a tree is surcharge no free body carries.

The sewer that ran under the west leg at x = 3 left for the street on 2026-10-01
(plan/site.py). ``site.utility_clearance`` grades trellis posts, trees and basins against
utility lines, not walls, so nothing would catch a future line brought under this one.
"""

from __future__ import annotations

from dataclasses import dataclass

from typehaus import (
    FootingBedding,
    FoundationWall,
    GridLayout,
    Node,
    PlantingBed,
    PublishedSpan,
    SegmentalWallSpec,
    SrwChartSection,
    SrwDrain,
    SrwDrainageZone,
    ft,
    inch,
    pt,
)

from params.sunken_garden import (
    _SG_RETAINED_FACE_IN,
    BALCONY_FRONT_AXIS_Y_FT,
    RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN,
    LOCAL_YARD_GRADE_IN,
    RETAINING_WALL_SPAN_X_FT,
    RETAINING_WALL_THICKNESS_IN,
    RETAINING_WALL_TOP_FT,
    SOUTH_RETAINING_WALL_AXIS_Y_FT,
)
from params.raised_garden_variants import setback_planter_elements
from params.sunken_garden_options import OPTION as SUNKEN_GARDEN_OPTION


@dataclass(frozen=True)
class RaisedGardenSpec:
    """The apron's own numbers. Everything else is read off the sunken garden."""

    # How far outboard of the sunken-garden walls' *outer faces* the apron stands. The
    # brief's "3' wider than the sunken garden wall" — see the module note on why this is
    # measured from the face and not the axis.
    clear_offset_ft: float = 3.0
    # How far the apron runs down from the sunken-garden wall top it starts level with.
    #
    # ** 4'-0", SIX WHOLE 8" COURSES (EIGHT 6" UNTIL 2026-09-21), SET BY THE YARD. **
    # the yard was an assumed flat plane at the -2'-10" global datum and the apron top was
    # +0'-6". Both ends moved: the top is the porch datum at 0'-0" now (one form height
    # across all five court walls), and the yard is authored at -3'-4" by three stations in
    # `plan/site.py`. A 3'-0" drop off the new top lands the base at -3'-0", which is 4"
    # ABOVE the ground — the same negative embedment as before, arrived at the other way.
    #
    # 4'-0" buries the base course 8" — exactly one AB course. An SRW is laid in whole
    # courses, so 8" is the least embedment that is at least the ~6" the guidance wants.
    drop_ft: float = 4.0
    block_thickness_in: float = 12.0  # one SRW unit deep
    block_course_height_in: float = 8.0  # AB Stones coursing
    # The compacted levelling pad the base course beds into: 6" of stone, running 6" past
    # each block face. Both are the ordinary SRW numbers for a wall this short — the pad is
    # wider than the block so the base course can be shifted into line without ending up
    # bearing on the pad's own edge, and it is bearing prep, not drainage, so it carries no
    # tile. It does carry the geotextile: unwrapped stone in this clay silts shut, the same
    # reasoning the court's footing beds are fabric-lined for.
    base_pad_depth_in: float = 6.0
    base_pad_overhang_in: float = 6.0


SPEC = RaisedGardenSpec(
    clear_offset_ft=(SUNKEN_GARDEN_OPTION.planting_width_in / 12.0
                     if SUNKEN_GARDEN_OPTION.planting_layout == "against-wall" else 3.0),
    drop_ft=(3.0 if SUNKEN_GARDEN_OPTION.planting_layout == "against-wall" else 4.0),
)

_block_thickness_ft = SPEC.block_thickness_in / 12.0
_sg_half_thickness_ft = RETAINING_WALL_THICKNESS_IN / 24.0
# Outboard of a sunken-garden wall's outer face by the clear offset, then half the block's
# own thickness again to reach the apron's axis.
_step_out_ft = _sg_half_thickness_ft + SPEC.clear_offset_ft + _block_thickness_ft / 2.0

_sg_x_west, _sg_x_east = RETAINING_WALL_SPAN_X_FT
X_WEST = _sg_x_west - _step_out_ft                       # 5.0
X_EAST = _sg_x_east + _step_out_ft                       # 31.0
Y_SOUTH = SOUTH_RETAINING_WALL_AXIS_Y_FT - _step_out_ft  # -31.33333
Y_NORTH = BALCONY_FRONT_AXIS_Y_FT                        # -10.5

# ** THE RETURNS RUN ALL THE WAY TO THE CONCRETE NOW (owner, 2026-09-12). ** Both ends land
# on the sunken-garden wall's OUTER face — x 8'-6" and 27'-6" — so the terrace fill is
# retained corner to corner and the block butts cast concrete with no notch between them.
# Derived off the court wall rather than typed: the faces move with
# `RETAINING_WALL_SPAN_X_FT` and `RETAINING_WALL_THICKNESS_IN`, which are the two numbers
# that can put them anywhere else.
#
# They stopped 6" short of the balcony deck edge (x 6'-9" / 29'-3") until this date, for
# TR-SG-LEADER-SE's slot, which left a 9" gap at each north corner where the fill met the
# yard behind nothing. Closing it is 9" of block per return and it costs the leader its
# slot — see the NODES comment and `params/sunken_garden.py` beside the leader.
X_WEST_BALCONY = _sg_x_west - _sg_half_thickness_ft      # 8.5
X_EAST_BALCONY = _sg_x_east + _sg_half_thickness_ft      # 27.5

# Level with the sunken-garden wall top. The drop is a whole number of 8" courses by
# construction (reference layout), which is what lets the run be dry-stacked uncut.
TOP = (inch(SUNKEN_GARDEN_OPTION.raised_soil_height_in - 40.0)
       if SUNKEN_GARDEN_OPTION.planting_layout == "against-wall"
       else ft(RETAINING_WALL_TOP_FT))
BASE = TOP - inch(SPEC.drop_ft * 12.0)

NODES = [
    # The south corners and the two balcony junctions are closed corners. A node with exactly
    # one *non*-open-end wall edge raises integrity.wall_loop_open as a hard ERROR
    # (resolve/topology.py), so only the ends at the balcony wall faces remain open.
    Node(uid="RGN001AAAA", tag="N-RG-SW", position=pt(ft(X_WEST), ft(Y_SOUTH)),
         open_end=False),
    Node(uid="RGN002AAAA", tag="N-RG-SE", position=pt(ft(X_EAST), ft(Y_SOUTH)),
         open_end=False),
    Node(uid="RGN003AAAA", tag="N-RG-NW", position=pt(ft(X_WEST), ft(Y_NORTH)),
         open_end=False),
    Node(uid="RGN004AAAA", tag="N-RG-NE", position=pt(ft(X_EAST), ft(Y_NORTH)),
         open_end=False),
    # Short returns close the U against the sunken-garden walls. Their far ends stay OPEN
    # because they terminate on a concrete wall face rather than on another RG wall axis.
    #
    # ** 3'-6", TO THE CONCRETE, SINCE 2026-09-12 — THE 9" NOTCH IS CLOSED. ** Each return
    # was 2'-9" and stopped 6" short of the balcony deck edge, which left a 9" gap between
    # its end and the court wall's outer face (x 7'-6" / 28'-6") where the terrace fill met
    # the yard with nothing retaining it. The gap was refused twice on the leader's account
    # and it was still a hole in a retaining wall; the owner closed it. 3'-6" is 3 1/2 SRW
    # units, so it is still one cut block per course on each return, and the cut is the same
    # trade it always was against a ripped finish board on the deck.
    #
    # ** WHAT IT COSTS: TR-SG-LEADER-SE LOSES ITS SLOT, SO THE EAST RETURN'S CAP IS A RUNNEL. **
    # The leader's 3" pipe resolves at x 27'-10 1/2"..28'-1 1/2" on this same y, so the east
    # return runs UNDER it. A 200 sf deck discharging onto the crest of a dry-stacked
    # segmental wall is the SRW failure mode — water into the joints and into the drainage
    # stone that is the only thing holding the run up — and dropping it on the terrace bed
    # instead feeds the court's soakaway (see the leader). So the AB cap on this return is
    # replaced by `TR-SG-RUNNEL` (2026-09-23), a dark metal U-channel seated on the top
    # course, which carries the water east past `W-RG-EAST` to a basin in the yard. It is
    # authored beside the leader in `params/sunken_garden.py`; the west return keeps its cap.
    Node(uid="RGN005AAAA", tag="N-RG-WEST-BALCONY",
         position=pt(ft(X_WEST_BALCONY), ft(Y_NORTH)), open_end=True),
    Node(uid="RGN006AAAA", tag="N-RG-EAST-BALCONY",
         position=pt(ft(X_EAST_BALCONY), ft(Y_NORTH)), open_end=True),
]

# ``unbalanced_fill`` is authored rather than derived, and has to be. The engine derives
# unbalanced fill as the depth of soil standing against a wall *below grade*, which on the
# outboard (yard) side is only the 8" the base course is buried by. That is a true
# statement about the yard and a false one about the wall: the raised terrace between the
# apron and the sunken-garden walls bears on the apron's INBOARD face, and a dry-stacked
# SRW run needs exactly that fill (plus its batter and its drainage stone) to stand at all.
# Nothing in the model can infer a retained height on the high side of a freestanding wall,
# so it is stated.
#
# ** IT IS THE DIFFERENTIAL, NOT THE WALL'S RUN, AND CONFLATING THE TWO IS A REAL TRAP. **
# The number is the height the terrace stands above the yard: the apron tops out with the
# court walls at 0'-0", the yard is authored at -3'-4", so 3'-4" of fill on the inboard
# face is unopposed by anything on the outboard one. Below -3'-4" both faces stand in the
# same undisturbed ground and it balances.
#
# It happened to equal ``drop_ft`` while ``drop_ft`` was 3'-0" and the base course stood 4"
# clear of the yard, because zero outboard soil makes the two the same. They are not the
# same any more and writing ``ft(SPEC.drop_ft)`` here would state 4'-0" — which is IRC
# R404.1.1's 48" threshold hit exactly, sending five landscape walls into an R404.4
# engineered analysis (a cantilever concrete stem on a strip footing) that a segmental
# gravity wall has no footing for and is the wrong model of anyway. The extra 8" of drop
# buys EMBEDMENT. It does not retain anything.
#
# So it tracks the exposure, which is where that 3'-4" is computed and pinned.
# ** THE UNIT IS ALLAN BLOCK AB STONES, 12° SETBACK (owner, 2026-09-21; AB Classic, 6°, was
# OVER). ** Every number is AB's own: the unit off the AB Collection sheet (the same
# 8x12x18, 75 lb as AB Classic — only the setback differs), the design depth and in-place
# weight off the manual's gravity sample (p.11, which IS a 12° wall: d 0.97 ft, 130 pcf with
# the cores filled — the hollow unit alone is 125), and the interface shear off Table 1.2's
# collection-wide minimum. The cap and chart row are `_chart`, below. notes/raised_garden_srw.md §1.
#
# ** THE WALL ROCK IS AUTHORED (2026-09-21). ** AB's gravity construction puts 12" of wall
# rock behind every course (manual p.22, Step 4). It is graded as the near-heel zone of a
# two-zone trial wedge at AB's 36° for sand/gravel (Table 2.1); AB's Table 3.1 gives crushed
# stone "34° +", and the note prints that end too. It is NOT billed (not in any assembly):
# a quantity the takeoff owes. notes/raised_garden_srw.md §2b.
WALL_ROCK = SrwDrainageZone(
    width=inch(12),
    friction_angle_deg=36.0,
    source="AB Commercial Installation Manual (allanblock.com/PDF/ABCommManual.pdf): p.22 gravity wall Step 4 'a minimum of 12 in (300 mm) behind the wall with wall rock'; p.20 wall rock 0.25-1.5 in compactible aggregate, <=10% passing #200, >=120 pcf; p.16 Table 2.1 Sand/Gravel 36 deg",
)
AB_STONE = SegmentalWallSpec(
    source="Allan Block AB Stones: AB Collection specifications (allanblock.com/installation/commercial-installation/ab-collection; Commercial Installation Manual p.7 Table 1.1) 8in H x 12in D x 18in L, 75 lb, 12 deg setback; AB Commercial Installation Manual (allanblock.com/PDF/ABCommManual.pdf) p.11 gravity sample (batter 12 deg) d 0.97 ft, wall density 130 pcf, Table 1.2 unit shear strength 645 lb/ft",
    batter_deg=12.0,
    unit_depth=ft(0.97),
    unit_weight_pcf=130.0,
    interface_shear_lb_per_ft=645.0,
    drainage_zone=WALL_ROCK,
)

# ** THE TABLE 1.3 SECTION, ALL FIVE LEGS (owner, 2026-11-22). ** AB Capstone 4" x 12" x 18" (allanblock.com AB
# Collection page) on six 8" courses: the base drops 4" so the top stays 0'-0" (court datum)
# and the exposure incl. cap is the old 40"/36". Buried block is 12" (AB wants 6"). Each field of
# `SrwChartSection` is a condition of the row; `structural.srw_gravity_chart` compares it to
# what is drawn. Drain: 4" perforated pipe at the back of the base trench, level, stubbed
# through the terrace into the court wall's 12" stone column (`wall_column`), which runs to the
# court's soakaway course: an underground drainage system, the AB alternative to daylight (a
# pipe at -4'-4" cannot daylight to a -3'-4" yard). Founding fill: AB p.20 and p.24 (95% Std
# Proctor), p.22 Step 4 (8" lifts). Sources: Manual Table 1.3 p.10, steps p.22.
_CHART_ROW = PublishedSpan(
    source="Allan Block Commercial Installation Manual (allanblock.com/PDF/ABCommManual.pdf), Table 1.3 p.10; AB Capstone 4 x 12 x 18 in: allanblock.com/installation/commercial-installation/ab-collection",
    table="Table 1.3 Maximum Wall Heights - AB Gravity Walls, 12 deg AB Stones only, Level, Clay 27 deg: 3 ft 6 in",
    member="AB Stones", span=ft(3, 6),
    condition="heights are EXPOSED heights incl. a cap block; no seismic; the footnote's 'final designs by a local PE' is the maker's disclaimer (R404.4 is not engaged at <= 48 in of fill); not a surcharge row",
    page="10")


def _chart(outlet: str) -> SegmentalWallSpec:
    return SegmentalWallSpec(
        source=AB_STONE.source, batter_deg=12.0, unit_depth=ft(0.97), unit_weight_pcf=130.0,
        interface_shear_lb_per_ft=645.0, drainage_zone=WALL_ROCK, cap="AB Capstone",
        published=_CHART_ROW,
        chart=SrwChartSection(
            batter_deg=12.0, soil_phi_deg=27.0, cap_height=inch(4), min_buried=inch(6),
            min_wall_rock=inch(12), founding_compaction_pct=95.0, lift=inch(8),
            drain=SrwDrain(pipe="4 in perforated pipe in filter sock, level at the back of "
                                "the wall-rock base", outlet_ref=outlet, diameter=inch(4)),
            toe_clearance=ft(1, 6),     # the owner's, 2026-11-24
            cap_adhesive_coverage=ft(60)))  # one 29 oz tube of masonry adhesive per 60 LF


_CAPPED_BASE = BASE - inch(4)
_APRON = dict(
    assembly="RETAINING_BLOCK_12", top_elevation=TOP, bottom_elevation=BASE, srw=AB_STONE,
    unbalanced_fill=inch(SUNKEN_GARDEN_OPTION.raised_soil_height_in
                         if SUNKEN_GARDEN_OPTION.planting_layout == "against-wall"
                         else RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN),
)
_CAPPED = dict(bottom_elevation=_CAPPED_BASE)

# ** THE THREE PERIMETER LEGS ARE WASHED WHITE ON THEIR YARD FACE AND THE TWO BALCONY RETURNS
# ARE NOT (2026-09-13). ** Same wall, same block, same bed — one extra 2-coat mineral silicate
# wash over the exposed 3'-4", to bounce light down onto a lawn that is only partially sunny.
# The returns are excluded because they have no lawn-facing face at all: they run east-west at
# y -10'-6" closing the U against the court walls, retaining terrace fill to the south with the
# balcony underside to the north, so layer 0 on them would land in the FILL. The reasoning, the
# layer-0 face table and the substrate risk are all on `RETAINING_BLOCK_12_WASHED` in
# plan/assemblies.py — read it before moving any of these five nodes.
#
# Of the three, the SOUTH leg does most of the work: 28' of face pointing south over the yard,
# where the east and west legs each catch half a day. All three are in scope; that is the order
# if the scope is ever cut.
# The wash is a coating (no depth), so the washed legs sit on their node lines unaligned.
_APRON_WASHED = dict(_APRON, assembly="RETAINING_BLOCK_12_WASHED")
_APRON_SOUTH = dict(_APRON_WASHED, **_CAPPED, srw=_chart("FB-SG-S"))
_APRON_WEST = dict(_APRON_WASHED, **_CAPPED, srw=_chart("FB-SG-W2"))
_APRON_EAST = dict(_APRON_WASHED, **_CAPPED, srw=_chart("FB-SG-E2"))

# ** THE RETURNS RETAIN TO THE NORTH YARD, NOT THE SOUTH ONE (2026-09-22). ** `_APRON`'s
# differential is the south yard's at -3'-4"; each return's yard face looks at the north bench
# stations — (12,-2) at -3'-0" and (26,-3) at -3'-1" — so its differential is 36" / 37". The
# old 40" overtopped the 4'-0" wall by 4"/3" (a MISMATCH the free body capped). Not taken: two
# SpotElevations on the bench at -3'-4" (site-wide blast radius); raised_garden_srw.md §4. Both
# returns are chart legs now (exposure 36" / 37" incl. cap, §10).
_APRON_RETURN_W = dict(_APRON, unbalanced_fill=inch(36), **_CAPPED, srw=_chart("FB-SG-W2"))
_APRON_RETURN_E = dict(_APRON, unbalanced_fill=inch(37), **_CAPPED, srw=_chart("FB-SG-E2"))

WALLS = [
    # The south leg keeps W-RG-BLOCK's tag *and* its uid: the tag is what the energy and
    # grading exemptions match on by "W-RG-" prefix, and the uid is what its IFC GlobalId is
    # derived from. It is 28' now rather than 20' — it runs corner to corner of the U.
    FoundationWall(uid="RGW102AAAA", tag="W-RG-BLOCK",
                   start_node="N-RG-SW", end_node="N-RG-SE", **_APRON_SOUTH),
    # The two legs north to the arch wall's plane. New walls, new uids.
    FoundationWall(uid="RGW103AAAA", tag="W-RG-WEST",
                   start_node="N-RG-NW", end_node="N-RG-SW", **_APRON_WEST),
    FoundationWall(uid="RGW104AAAA", tag="W-RG-EAST",
                   start_node="N-RG-SE", end_node="N-RG-NE", **_APRON_EAST),
    FoundationWall(uid="RGW105AAAA", tag="W-RG-WEST-BALCONY",
                   start_node="N-RG-NW", end_node="N-RG-WEST-BALCONY", **_APRON_RETURN_W),
    FoundationWall(uid="RGW106AAAA", tag="W-RG-EAST-BALCONY",
                   start_node="N-RG-EAST-BALCONY", end_node="N-RG-NE", **_APRON_RETURN_E),
]

# The levelling pad under every leg. Hosted on the wall, not on a footing: there is no
# footing, and inventing one would order concrete nobody pours. The bed's top is the wall's
# own underside — **-4'-4"** with the capped base, 12" below the authored -3'-4" yard — so the
# excavation runs to -4'-10", which is a buried levelling pad and no longer the two-thirds
# exposed one the module note used to have to confess to.
#
# The bands butt at the shared corner nodes rather than overlapping — ``rect_between`` is
# not extended past an axis end, the same convention ``_resolve_footing`` follows — so the
# stone at each corner is billed once. The trade-off is the other way: each 90° corner
# leaves a 2' x 2' notch of its own footprint unbilled, about 0.15 cu yd across the three
# of them. Under a landscape wall that is inside the compaction allowance.
BEDDINGS = [
    FootingBedding(
        uid=f"RGB{i:03d}AAAA",
        tag=f"FB-{w.tag[2:]}",
        host_ref=w.tag,
        undercut=inch(SPEC.base_pad_depth_in),
        width=inch(SPEC.block_thickness_in + 2 * SPEC.base_pad_overhang_in),
        aggregate="MnDOT Class 5 aggregate base",
        # AB's own "Sand/Gravel 36°" (Commercial Installation Manual) for a compacted
        # crushed base. The ground under it (27.8°-32.0°, read off IBC 1610.1) governs.
        friction_angle_deg=36.0,
        geotextile=True,
        # AB's drain pipe (p.22 Step 3) is NOT the bed's tile: `drain_tile=True` makes the drainage
        # graph demand authored leads and `inlet_refs` on the court beds (L1's band), so the pipe
        # is `SegmentalWallSpec.chart.drain`, graded by outlet and billed in [drainage].
        drain_tile=False,
    )
    for i, w in enumerate(WALLS, start=1)
]

# ** THE TERRACE: SOIL, FILL AND ONE ROW OF TOMATOES (owner, 2026-09-23). ** Three strips,
# not one U: `grid_cells` strikes one lattice off the bed's bounding box, and across the U's
# 25' the east strip's row would land off its centreline and be culled. Each strip insets by
# half its own width, which leaves exactly one row on the centre line (the rain-garden floor's
# trick). Edges are the apron's inner block face and the court walls' dimpleboard face, so the
# soil laps neither. Finished soil is flush with the top course: the terrace height every
# SRW and court record already assumes. One row of staked tomatoes, 3'-0" apart.
_ter_block_half_ft = _block_thickness_ft / 2.0
_ter_court_face_ft = _sg_half_thickness_ft + _SG_RETAINED_FACE_IN / 12.0
_TER_W_OUT, _TER_E_OUT = X_WEST + _ter_block_half_ft, X_EAST - _ter_block_half_ft
_TER_S_OUT, _TER_N = Y_SOUTH + _ter_block_half_ft, Y_NORTH - _ter_block_half_ft
_TER_W_IN, _TER_E_IN = _sg_x_west - _ter_court_face_ft, _sg_x_east + _ter_court_face_ft
_TER_S_IN = SOUTH_RETAINING_WALL_AXIS_Y_FT - _ter_court_face_ft
TERRACE_SOIL_IN = 12.0
_TER_BED = dict(
    type_ref="PT-SOL-TOMATO",
    grid=GridLayout(spacing=inch(36), edge_inset=ft((_TER_S_IN - _TER_S_OUT) / 2.0)),
    ground_elevation=TOP,
    soil_depth=inch(TERRACE_SOIL_IN), soil="screened topsoil / planting mix",
    fill_depth=inch(RETAINING_EXPOSURE_ABOVE_LOCAL_GRADE_IN - TERRACE_SOIL_IN),
    fill="compacted granular terrace fill",
)


def _ter_rect(x0: float, y0: float, x1: float, y1: float):
    return (pt(ft(x0), ft(y0)), pt(ft(x1), ft(y0)), pt(ft(x1), ft(y1)), pt(ft(x0), ft(y1)))


TERRACE_BEDS = [
    PlantingBed(uid="6D8VCS0XXS", tag="PB-TER-S",
                outline=_ter_rect(_TER_W_OUT, _TER_S_OUT, _TER_E_OUT, _TER_S_IN), **_TER_BED),
    PlantingBed(uid="2FGDVK0Y6Y", tag="PB-TER-W",
                outline=_ter_rect(_TER_W_OUT, _TER_S_IN, _TER_W_IN, _TER_N), **_TER_BED),
    PlantingBed(uid="QETBCAY7CV", tag="PB-TER-E",
                outline=_ter_rect(_TER_E_IN, _TER_S_IN, _TER_E_OUT, _TER_N), **_TER_BED),
]

if SUNKEN_GARDEN_OPTION.planting_layout == "yard-grade":
    BASEMENT_ELEMENTS = []
elif SUNKEN_GARDEN_OPTION.planting_layout == "setback":
    BASEMENT_ELEMENTS = setback_planter_elements(
        court_west_axis_ft=_sg_x_west,
        court_east_axis_ft=_sg_x_east,
        court_south_axis_ft=SOUTH_RETAINING_WALL_AXIS_Y_FT,
        court_wall_thickness_in=RETAINING_WALL_THICKNESS_IN,
        north_ft=Y_NORTH,
        bed_width_in=SUNKEN_GARDEN_OPTION.planting_width_in,
        setback_in=SUNKEN_GARDEN_OPTION.planter_setback_in,
        yard_grade_in=LOCAL_YARD_GRADE_IN,
        soil_height_in=SUNKEN_GARDEN_OPTION.raised_soil_height_in,
    )
else:
    BASEMENT_ELEMENTS = [*NODES, *WALLS, *BEDDINGS, *TERRACE_BEDS]
