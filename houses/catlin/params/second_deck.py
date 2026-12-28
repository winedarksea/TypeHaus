"""The second floor's deck, split at the centre bearing line: trusses west, joists east.

Every second-floor service that has to cross the joist run — the plumbing stacks and
supply risers serving ``RM-S-PLANT``/the suite bath cluster, the radon/plumbing chase, the
hydrant distribution, the data conduits — is west of x=18', so that half is where open-web
trimmable floor trusses pay for themselves: services cross *through* the webs (8 7/8" clear
chord-to-chord) instead of being bored, soffited or chased. The east half is bedrooms and a
study with only incidental crossings, so it keeps the cheaper TJI 230 I-joist.

Both members are the same 11 7/8" depth, deliberately — the deck plane, the finished floor
and the ceiling below all stay flat across the split, exactly as the wood/wood halves of
``params/main_deck.py`` do. Unlike that module's concrete/wood boundary, this one needs
**no movement joint and no finish break**: same depth, same stiffness class, one
continuous ceiling plane. ``notes/mixed_deck_movement_joint.md`` does not apply here.

**Why two FloorSystems and not one.** Same reasoning as ``main_deck.py``:
``FloorSystem.outline`` scopes only the perpendicular extent, and span boundaries come
from the bearing refs' axis midpoints — one system naming all three bearing lines would
frame joists straight through the material change at x=18'. ``BM-M-HALL``'s axis midpoint
in x is 18', the same as ``W-M-C2``, so including it in both halves' bearing_refs injects
no third span boundary.

**Why a params module and not the editable storey file.** Same reason as
``main_deck.py`` (its own docstring, lines 43-47): the shared depth wants to be one
constant, and an editable file may hold only literals and cannot import from ``params/``.
FloorSystems are not UI-movable, so nothing is lost by keeping this out of
``plan/storeys/second.py`` — and it lets ``main_deck.py`` import the depth from here
instead of restating it, since the concrete band's depth derivation matches whatever this
module's members share.

**Known cost of the west/trusses choice.** ``FO-S-STAIR`` (x 10'-3⅜"..17'-8⅝",
y 26'-0⅜"..35'-5⅜") lands in the west half. Five joist lines clip to about 10'-0¾" there
and are cut from 12' stock, 11.65" off each end, inside TrimJoist's 12" limit
(``OpenWebShape``). The opening's parallel edges (running
with the joist direction) resolve to doubled truss members — the correct real detail, a
girder-truss pair; its perpendicular edges already resolve to multi-ply LVL headers via
``opening_header_profile``.

**Stock, and what the truss is built to.** TrimJoist J12 stock runs 4'-24' in 2' increments,
each end trimmable up to 12" (an OSB TrimEnd). The west field's *bearing grid* is 18'-0";
the truss is **17'-11"** —
``resolve/floor_ends.py`` cuts it to where it stops, behind the 1 1/4" rim at the west
framing face and 3 1/2" onto the x=18' plate. Clear span 17'-3 1/4". An 18' blank trimmed
1" in all still covers it (``takeoff/framing.py::_order_length_ft``), but 17'-11" is the number on
the fabricator's order, which ``haus takeoff``'s fabrication schedule states.
"""

from typehaus.geometry import rect
from plan.framing_standards import SUBFLOOR_FASTENING
from params.sill_seat_backers import BALCONY_SEAT_BACKERS
from params.truss_orders import WEST_FLOOR_TRUSS_ORDER
from typehaus import (Beam, DeckLayer, FloorSystem, JoistReinforcement, JoistSpec, Layer,
                      LayerFunction, Node, PlyFastening, PublishedSpan, ft, inch, pt)
from typehaus.library import joists

# Both members share one depth, deliberately — see the module docstring. ``main_deck.py``
# imports ``_DEPTH``/``_SUBFLOOR`` from here rather than restating them, so the concrete
# band's depth derivation can never drift from what this deck actually frames.
_TRUSS = "11.875 floor truss"
# TJI 230 house-wide (owner, 2026-11-01, C3-E4): the roof's series, so one flange (2 5/16")
# and one hanger (IUS2.37/11.88). The generic "11.875 I-joist" was a 2 1/2" flange no
# maker sells.
_JOIST = "11.875 TJI 230"
_DEPTH = inch(11.875)
_OC = inch(16)
# 23/32" plywood, modelled at its 3/4" nominal on every deck (notes/floor_heights.md).
_SUBFLOOR = inch(0.75)

def _condition(row, *remarks):
    """The library row, its maker's condition joined to how this house meets it."""
    text = row.condition
    for old, new in remarks:
        assert old in text, old
        text = text.replace(old, new)
    return row.model_copy(update={"condition": text})


# Every TJI floor field in the house reads this one row (main_deck.py, FS-S-EAST; FS-ATTIC
# restates it, being editable).
TJI_230_FLOOR_SPAN = _condition(joists.TJI_230_FLOOR_SPAN, (
    "point loads are outside the row",
    "point loads (the RM-M-BATH2 tub, the WashTower) are outside the row and answered by "
    "the JoistReinforcement blocking"))

# FS-M-NE's open-web trusses at 16" o.c. (decision #112). The 17.92' tip-to-tip blank is
# inside the 18'-0" row; the peninsula's point load is answered by a doubled truss
# (``params/main_deck.py``), and the bounce by two strongbacks.
TRIFORCE_OJ418S_FLOOR_SPAN = _condition(
    joists.TRIFORCE_OJ418S_FLOOR_SPAN,
    ("the 25 psf dead-load column",
     "OJ418S as the basis of design (any fabricator's 11 7/8\" truss to the same row); "
     "the 25 psf dead-load column"),
    ("point loads are outside the row",
     "point loads (the peninsula) are outside the row and answered by the doubled truss; "
     "L/720 live is on the order for a stiffer floor"))

# How the x=18' plate is split. ``W-M-C2`` is a 2x6: 5 1/2" of seat, both decks landing on
# it from opposite sides. Both products ask 1 3/4" minimum, but J12's published reaction
# rises with the seat (3,000 / 3,500 / 4,000 lb at 1 3/4 / 3 1/2 / 5 1/2"), so the truss takes
# the larger share: 3 1/2" truss, 2" I-joist, both clear of their minimum with the plate
# exactly spent. The two must sum to 5 1/2" or the halves do not meet, which is why they are stated together;
# ``integrity.floor_end_bearing`` grades the result.
_TRUSS_BEARING = inch(3.5)
_JOIST_BEARING = inch(2.0)

# The main floor's ceiling below both halves — 5/8" gypsum board, room side (and only
# layer). The living room's resilient channel (``CR-LIVING-CEIL-RC`` in
# ``plan/assemblies/``) still bills separately as a ``ConstructionRule`` return.
_CEILING_GWB = (Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.625),
                      function=LayerFunction.FINISH),)
_CENTRE_X = ft(18)
_HOUSE = ft(36)
_ZERO = ft(0)


_rect = rect


# ** FS-S-WEST IS TRIMJOIST J12 (11 7/8"). ** ``joists.J12_WEB_OPENINGS`` holds the published
# openings and ``resolve/open_web.py`` places them on every truss. The panel pitch is a working
# figure (``panel_pitch_assumed``): replace it with the shop layout when it arrives. The stock
# remainder is absorbed in the end diagonal and the trim split evenly.
J12_FLOOR_SPAN = _condition(joists.J12_FLOOR_SPAN, (
    "5 1/2\" of bearing",
    "5 1/2\" of bearing; the 15 psf DEAD column needs TrimJoist's confirmation wherever tile "
    "sits on this half (a tile bed runs above 15 psf)"))

# ** TWO TRUSS LINES MOVED OFF THE 16" MODULE. **
# (laid station, new station) in y (owner, 2026-09-23). The fabricator's layout replaces
# the whole field; these say only where a line must NOT stand.
#   * 26'-8" -> 27'-0": clears the shifted hot riser, stack and basin vent (2026-10-21).
#   * 34'-8" -> 34'-5 3/4": clears the radon/plumbing chase (VR-M-STACK, now at
#     y=35'-1.3") and the ERV exhaust risers in FO-M-ERV-EA.
_LINE_MOVES = ((inch(320), inch(324)), (inch(416), inch(413.75)))

# West half: open-web trusses, so every second-floor plumbing stack, supply riser and the
# radon/plumbing chase can cross the deck through the webs instead of a soffit or chase.
WEST_FLOOR = FloorSystem(
    uid="1JXQ975X9E", tag="FS-S-WEST",
    joists=JoistSpec(member=_TRUSS, spacing=_OC, direction="x",
                     bearing_refs=("W-M-W2", "W-M-C2", "BM-M-HALL"),
                     web_openings=joists.J12_WEB_OPENINGS,
                     line_overrides=_LINE_MOVES,
                     # Both gable-end edge lines are a 1 1/4" LSL rim board, as on every TJI
                     # field (owner, 2026-11-18; north added 2026-11-22: the main wall's 4x10
                     # sheet laps the band, and a joint there needs backing at its face).
                     edge_rim_board="1.3E TimberStrand LSL",
                     edge_rims=("lo", "hi"),
                     end_bearing=(("W-M-C2", _TRUSS_BEARING),)),
    subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=_SUBFLOOR,
                       nailing=SUBFLOOR_FASTENING),
    ceiling_below=_CEILING_GWB,
    published_span=J12_FLOOR_SPAN,
    truss_order=WEST_FLOOR_TRUSS_ORDER,
    # W-S-SN3 and FO-A-HALL's south trimmer load W-M-HS3/HS4 as a line (~240 plf) along the
    # trusses, between the y=256 and y=272 lines. ONE 1 1/4" LSL rim board on edge (`plies=2` is
    # the y=272 truss plus this one sister), full depth,
    # nailed to the y=272 truss's chord, lies on the plate under the wall (y 269..270 1/4",
    # clear of the chords' faces at 257 3/4"/270 1/4"). TJ-8000 vertical 5,400 plf (decision 22);
    # TrimJoist's layout carries it (notes/header_spans_r602_7.md §4b). It starts at x=131":
    # P-S-SN3-SQUASH carries the line to 121 3/4", and 128.4" is ED-M-LAUNDRY-TRACK's bar, which
    # needs the full 16" bay; the ladder's 16" module is met (121 3/4 -> 137 3/4).
    reinforcements=(
        JoistReinforcement(at=pt(inch(157), inch(269.5)), plies=2, member="1.25x11.875 rim",
                           blocking=False, extent=(inch(131), inch(216)),
                           source="TJ-8000 1 1/4\" 1.3E rim on edge under W-S-SN3 on "
                                  "W-M-HS3/HS4's plate; 5,400 plf vertical against ~240 plf"),
    ),
    outline=_rect(_ZERO, _ZERO, _CENTRE_X, _HOUSE),
    openings=("FO-S-STAIR", "FO-S-ERV-CHASE", "FO-S-ERV-LAUNDRY", "FO-S-BATH1-WC-DRAIN", "FO-S-BATH1-TUB-DRAIN",
              "FO-S-ERV-SUITEBATH"),
    source="catlin second floor, west half — 11 7/8\" open-web floor trusses at 16\" o.c. "
           "spanning 18'-0\" from W-M-W2 to the x=18' bearing line south of FO-S-STAIR, "
           "and 10'-3 1/4\" to that opening's west header north of it, chosen for the "
           "plumbing/HVAC crossings this half carries",
)

# ST-S2A's column (params/study_gallery.py). At x=311" the kit's platform clears the finished
# ceiling by 80.15"; each inch east costs 1/2" of that, each inch west narrows the desk side of the
# study. y=69" leaves the landing 36 3/4" to the north wall. One 7" LVL, flush with the joists,
# carries it and the study's two posts: 1/2" past the 6" base plate each side.
SPIRAL_CENTER = pt(inch(311), inch(69))
_SPIRAL_NODES = [
    Node(uid="N8JNF2GNWG", tag="N-M-SPIRAL-W", position=pt(inch(216.75), SPIRAL_CENTER.y),
         open_end=True),
    Node(uid="TYZYPBKGCW", tag="N-M-SPIRAL-E", position=pt(inch(430.25), SPIRAL_CENTER.y),
         open_end=True),
]
SPIRAL_BEAM = Beam(
    uid="JD6ZNJ3CD8", tag="BM-M-SPIRAL", start_node="N-M-SPIRAL-W", end_node="N-M-SPIRAL-E",
    size="4-1.75x11.875 LVL", bearing_refs=("W-M-C1", "W-M-E1"), assembly="BEAM_LVL",
    top_elevation=ft(10),
    published_span=PublishedSpan(
        source="Weyerhaeuser TJ-9000 (July 2026), Beam, Header and Column Specifier's Guide, p.8, Floor Load Tables (100% load duration), 2.0E Microllam LVL",
        table="3-1/2\" (2-ply) x 11-7/8\", 18'-6\" span: Total Load 316 plf, Live Load L/360 218 plf; twice that for four plies",
        member="4-1.75x11.875 LVL", span=ft(18, 6), capacity_plf=632.0, live_capacity_plf=436.0,
        shear_lb=15800.0, min_bearing_in=1.5, deflection_limit="L/360",
        condition="the guide prints no 7 in LVL column, so this is two 2-ply rows side by side; span centre to centre of bearing, read at the next tabulated span; total load at L/240, net of the beam's weight; shear is p.4's 3,950 lb a ply; dry use; loaded on top across all four plies (p.30: 6-3/4 in SDW22 screws from one face, two rows at 24 in o.c.); notes/spiral_column_load.md",
        ply_fastening=PlyFastening(fastener="screw", rows=2, spacing=inch(24), part="SDW22634", faces="one",
                                   at_point_loads=4)))  # by the two posts, spiral_column_load.md §4
#: The y=64" line would crowd the beam: it moves south, a whole joist offcut clear.
BEAM_NEIGHBOUR = (inch(64), inch(60))

# W-S-SS2 carries the landing's ledger and runs along the joists, so the y=112" joist is
# tripled toward it: both sisters stand under its studs (R502.4). They bear on W-M-E1 and stop at
# x=248", clear of the hall alarm's box.
LANDING_WALL_PAIR = JoistReinforcement(
    at=pt(inch(311), inch(108)), plies=3, blocking=True,
    extent=(inch(248), inch(430.25)), source="notes/study_landing.md")

# East half: keeps FS-SECOND's original specification and uid — the half whose IFC
# GlobalId should survive (decision #16).
EAST_FLOOR = FloorSystem(
    uid="CSF603AAAA", tag="FS-S-EAST",
    joists=JoistSpec(member=_JOIST, spacing=_OC, direction="x",
                     bearing_refs=("W-M-C2", "W-M-E1", "BM-M-HALL"),
                     # FURN-M-LIV-TRACK-S's ceiling track screws up into this line; it runs
                     # parallel to the joists, 6 1/2" off the y=16" line.
                     extra_lines=(inch(9.5),),
                     line_overrides=(BEAM_NEIGHBOUR,),
                     edge_rim_board="1.3E TimberStrand LSL",  # 1 1/4" (owner, 2026-11-18)
                     edge_rims=("lo", "hi"),
                     end_bearing=(("W-M-C2", _JOIST_BEARING),)),
    subfloor=DeckLayer(material_ref="plywood-subfloor", thickness=_SUBFLOOR,
                       nailing=SUBFLOOR_FASTENING),
    # The main floor's ceiling: this deck's underside *is* that ceiling (unchanged from
    # the old FS-SECOND). Plain board, not type X: R302.13 doesn't reach this floor.
    ceiling_below=_CEILING_GWB,
    outline=_rect(_CENTRE_X, _ZERO, _HOUSE, _HOUSE),
    published_span=TJI_230_FLOOR_SPAN,
    reinforcements=(
        LANDING_WALL_PAIR,
        # D-S-BALCONY's jamb packs stand on the y=0 LSL edge rim, which TJ-8000 rates for
        # vertical load: the squash plies a TJI needed are gone (note §5, 2026-11-18).
        *BALCONY_SEAT_BACKERS,
    ),
    source="catlin second floor, east half — 11 7/8\" TJI 230 joists at 16\" o.c. spanning "
           "18'-0\" from the x=18' bearing line to W-M-E1, unchanged from the old "
           "whole-floor FS-SECOND",
)

# On the main storey: it bears on that storey's walls.
MAIN_ELEMENTS = [*_SPIRAL_NODES, SPIRAL_BEAM]
SECOND_ELEMENTS = [WEST_FLOOR, EAST_FLOOR]
