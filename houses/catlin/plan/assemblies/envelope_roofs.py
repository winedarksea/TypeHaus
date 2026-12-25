# haus: editable
# Catlin assemblies — the house, garage and canopy roofs.
# Split out of plan/assemblies.py verbatim.
from typehaus import (
    Assembly,
    CavityFill,
    ControlLayer,
    FramingSpec,
    Layer,
    LayerFunction,
    SheathingNailing,
    inch,
)
from library import (
    PAINT_FINISH,
)


# Physical panel and membrane dimensions; see notes/roof_sheathing_and_membranes.md.
ROOF_DECK_THICKNESS = inch(0.59375)
HOUSE_ROOF_MEMBRANE_THICKNESS = inch(0.030)
GARAGE_ROOF_MEMBRANE_THICKNESS = inch(0.040)


# --- hot roof (unvented; flash-and-batt in the bay) ------------------------------
#
# Four layers: the bay, one deck, one membrane, the panel. It replaced a nine-layer roof
# (an R-19 batt loose in an 11 7/8" bay, 1/2" taped ZIP, a 0.04-perm self-adhered deck
# vapour barrier, TWO staggered 3" polyiso courses, a 5/8" OSB nailbase screwed through the
# foam on 539 x 10" SDWH screws, a permeable synthetic underlayment and a 1/4" nylon vent
# mat under the metal — R-55.1 at 19.9" deep, against a code minimum of R-49).
#
# The move is flash-and-batt — 5" of closed-cell foam sprayed against the deck underside
# with an R-30C batt compressed in front of it — and the three things that make it work are
# each recorded where they are decided, not here:
#
#   1. **It is legal with zero above-deck foam.** IRC/MSRC R806.5 item 5.1.3: air-impermeable
#      insulation in direct contact with the sheathing underside at the Table R806.5 minimum
#      (R-25 in zone 6, R-30 in zone 7), with the air-permeable insulation directly under it.
#      5" of ccSPF is R-32.5 and clears BOTH rows, so the zone reading cannot go wrong.
#      Item 2's other condition is already met and is why the lining below is paint and
#      nothing else: NO INTERIOR CLASS I VAPOUR RETARDER, ever, on this ceiling.
#      `checks/code/unvented_roof.py` grades all of it.
#   2. **The condensation gate had to change, not be dodged.** No unvented stack under a
#      0-perm metal panel can pass a steady-state Glaser walk at any foam thickness — with
#      no outward flux the method equilibrates every plane to interior vapour pressure by
#      construction. The old stack bought its margin by leaving 5.6" of the bay deliberately
#      UNFILLED as a drying path; this one fills the bay, and the honest answer is that the
#      criterion changed: R806.5 item 5.1.3 makes the foam's own outer face the condensing
#      surface and holds it warm, and outward drying is not required.
#      `checks/building_science/condensation_verdict.py::r806_5_deferral_message` says so in the report.
#   3. **The air barrier moved from tape to foam.** The taped ZIP was the air/water control
#      plane; the ccSPF is now the air and vapour plane (bonded, seamless, ~0.32 perm at 5"
#      = Class II) and the adhered membrane is the water plane. That is a more reliable
#      pair than a taped panel, and it is what R806.5 item 5.1.3 contemplates.
#
# **The vent mat and the permeable underlayment went together, because they were one
# decision.** Above the underlayment sits an impermeable metal panel: the only thing a
# 20-perm underlayment can dry into is the vented gap the mat made. Delete the mat and the
# permeable sheet is drying into a sealed panel underside — it buys nothing while still
# being a mechanically-fastened, non-self-sealing water layer under ~1,160 nail-flange screws. So
# it is mat + permeable sheet, or adhered membrane + nothing. The second wins on labour, on
# oil canning, and on water control, and the membrane's butyl self-seals around every one of
# those screws — which is the actual water risk on a roof with no field penetrations
# (the 48 PV mounts are non-penetrating S-5! seam clamps).
#
# **19/32" CDX plywood, not 1/2" ZIP and not a grooved panel.** Smooth (the best bed an
# adhered membrane and an oil-canning-prone pan can have), span-rated 40/20 so 24" o.c. is
# inside the ordinary multi-span table (see the roof deck note for exceptions). The
# grade stamp, panel layout and dry substrate matter to the metal and membrane installation.
# **It oversails the last joist at each eave, spanning the
# wall girts** — which is why the deck, the membrane and the panel bill on the roof's sloped
# `surface_area_m2` (1,547.9 SF) while the bay fills bill on `roof_ceiling_area_m2`
# (1,449.0 SF); those are two different planes and `takeoff/envelope.py` keeps them apart.
# That cantilever is not graded by anything in the engine and belongs in the PE scope.
#
# **24" o.c. forces the heavier joist, and that is the deal.** At 16" a TJI 110 carries the
# 17'-9 3/4" HORIZONTAL run at Ps = 35 psf (Pg 50, Ramsey); at 24" it does not, and the 230
# is the first series that does. ** THE ALLOWABLE IS 18'-4", NOT THE 19'-3" THIS COMMENT USED
# TO CARRY: ** that figure was an interpolation between two published rows to 35 psf, which
# is a move `checks/structural/snow.py` refuses for its own table and which must not be made
# for a manufacturer's either. The honest read of TJ-4000's published row is 18'-4" — the
# margin is 6-1/4", not 15". Net of the upcharge the framing still comes down, and the better
# half is thermal: the framing factor falls from 0.07 to 0.05 at no cost.
#
# `structural.rafter_span` now grades this roof PRESCRIPTIVELY against that published row,
# authored as `Roof.published_span` on RF-HOUSE (2026-09-11; it was UNKNOWN/engineered at
# both spacings before). What the engine still will NOT tell you: no sheathing-span or
# gypsum-ceiling rule reads the spacing at all — fine here, 5/8" gypsum board is rated for a 24"
# o.c. ceiling where 1/2" is not, and neither is verified. And the printed table assumes
# BEARING at the high end where these joists HANG off the ridge on LSSR hangers: confirm in
# ForteWEB, and see notes/roof_rafter_span_read.md §3, which is the open item.
#
# Metal Sales Image II Striated: 24 ga, direct-fastened through its nail flange.
ROOF = Assembly(
    tag="ROOF",
    layers=(
        Layer(name="rafter", material_ref="spf", thickness=inch(11.875),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="11.875 TJI 230", spacing=inch(24)),
              # ~R-53 whole-assembly on a 0.05 framing factor, and every point of it now
              # lives INSIDE the joist depth. The bay is authored interior -> exterior, the
              # way the layer list is: the batt first, the foam that touches the deck last.
              # `Layer.cavity_fills` is what reads it — the two are in SERIES with each other
              # and in PARALLEL with the joist, which runs past both.
              #
              # The batt is an R-30C cathedral batt (8 1/4" nominal) COMPRESSED into the
              # 6 7/8" the foam leaves, which is why it is authored at 6.875" against a
              # material whose R/inch is the compressed value — it arrives oversized on
              # purpose, friction-fits the flange pockets and is held tight by the drywall,
              # so there is no sag void over a 20' run of 6:12 slope.
              cavity=(
                  CavityFill(material_ref="fiberglass-r30c", thickness=inch(6.875),
                             framing_factor=0.05),
                  CavityFill(material_ref="closed-cell-spray-foam", thickness=inch(5.0),
                             framing_factor=0.05,
                             control={ControlLayer.AIR, ControlLayer.VAPOR,
                                      ControlLayer.THERMAL}),
              )),
        # 19/32" CDX, APA Rated Sheathing 40/20: deck, screw substrate and metal-pan bed
        # in one panel — and no longer any part of the air barrier: that moved to the foam under it.
        # FORTIFIED RSRS-01 ring-shank at 4" o.c. everywhere (notes/fortified_roof_cert.md).
        Layer(name="sheathing", material_ref="cdx-plywood", thickness=ROOF_DECK_THICKNESS,
              function=LayerFunction.SHEATHING,
              nailing=SheathingNailing(part="RSRS-01 0.113x2.375", edge_oc_in=4.0, field_oc_in=4.0,
                                       source="2025 FORTIFIED Home Standard 4.2.2: RSRS-01 at 4 in. o.c. maximum in all areas of the roof")),
        # High-temp self-adhered butyl over the WHOLE deck, not an eave band. This is also
        # the strongest form of the FORTIFIED sealed-roof-deck requirement, and it retires
        # the open "screwed nailbase vs RSRS-01" item in notes/fortified_roof_cert.md §4.2.2
        # by deleting the nailbase that raised it.
        Layer(name="membrane", material_ref="roof-adhered-butyl-ht",
              thickness=HOUSE_ROOF_MEMBRANE_THICKNESS,
              function=LayerFunction.MEMBRANE,
              control={ControlLayer.AIR, ControlLayer.WATER}),
        # `standing-seam-linen-white`, not the library's generic `standing-seam`: identical
        # in every building-science number, and it carries the published SR this roof's
        # SOL-AIR cooling term reads (notes/solar_gain_basis.md section 6).
        # Profile envelope, measured perpendicular to the deck.
        Layer(name="roofing", material_ref="standing-seam-linen-white", thickness=inch(1.0),
              function=LayerFunction.CLADDING),
    ),
    default_lining=(
        PAINT_FINISH,
        Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.625),
              function=LayerFunction.FINISH),
    ),
    source="catlin-house ifcplot/assemblies.py HOUSE_ROOF (hot roof); the screwed nailbase over two 3\" polyiso courses (2026-08-20) deleted 2026-08-31 for 5\" ccSPF flash-and-batt in the bay under an adhered butyl membrane, IRC R806.5 item 5.1.3",
)

# The garage service step-down, SL-G-STEP-1..4, is a real `Stair` (ST-G-SERVICE in
# plan/storeys/garage.py) in pressure-treated KDAT. SL-G-STEP-0 survives as the 3'-0"
# landing at the threshold, pours with the slab, and names no assembly of its own.

GARAGE_ROOF = Assembly(
    tag="GARAGE_ROOF",
    layers=(
        # STANDARD-HEEL trusses (2x4 chords + webs), the cheapest truss a plant builds
        # (owner, 2026-10-08). No `heel_height`: the engine's standard heel is the SBCA one,
        # top-chord plumb depth 3.689" + a 1/4" butt cut = 3.939" at 4:12, measured at the
        # OUTSIDE face of bearing, with the bottom chord across the whole 5-1/2" plate
        # (2026-10-31, decision #108). The truss carries the ridge, so no ridge beam.
        #
        # The heel was a 9.25" energy heel until the garage was accepted as what it is:
        # an insulated garage, occasional spot heat, not a heated room. Moderate insulation is
        # enough, not full depth to the plate. Dropping
        # it lowers this deck and the canopy's by 5.75" together, which is what let the
        # canopy's collector blocks come down from 3-1/2x16 LSL to 2-2x10 SPF (2-2x8 since the 2026-10-31 standard heel).
        #
        # The fill is loose-fill fiberglass blown onto the ceiling plane, 14.5" settled —
        # R-38 nominal across the field (owner). It now TAPERS at the eave: over the plate
        # there is only the heel's depth less the baffle, so the last bay or two carry less
        # than R-38. 14.5" is thicker than this layer's own 11.875" because the fill lies on
        # the bottom chord in a vented attic void far deeper than that anywhere but the
        # eave. R806.3: a vent baffle in EVERY eave bay keeps the blow off the soffit inlet.
        # Nothing moves geometrically: a CavityFill adds no thickness to the stack
        # (→ CavityFill), it is a parallel thermal path with the chords, not a series one.
        # The attic above it is the vent void the PVC soffit feeds (ROOFS in
        # storeys/garage.py). framing_factor is the 2x4 bottom chord at this assembly's
        # authored 24" o.c. (1.5/24); the blow buries the chords, so this is the
        # conservative reading of the bridge.
        #
        # ** 24" o.c., AND ff MUST STAY 0.0625 WITH IT. ** A 24'-span 2x4 fink is an
        # essentially unchanged truss at either spacing, so this buys ~33% fewer trusses of
        # the same design. The two numbers have to move together: 0.0625 is 1.5/24, and
        # 0.09 (the 16" o.c. figure) would silently under-credit the R-38 blow by crediting
        # bottom chord over 9% of a ceiling that is only 6.25% chord.
        Layer(name="truss", material_ref="spf", thickness=inch(11.875),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x4", roof_frame="truss",
                                  spacing=inch(24),
                                  chord_member="2x4", web_member="2x4"),
              cavity=CavityFill(material_ref="blown-fiberglass", thickness=inch(14.5),
                                framing_factor=0.0625)),
        # The designed diaphragm's 8d common HDG at 6" boundary (canopy_garage_diaphragm.md);
        # 12" field per IRC Table R602.3(1). Not RSRS-01: a 0.113 nail is not the 8d the
        # diaphragm was graded on, and FORTIFIED covers the house roof.
        Layer(name="deck", material_ref="struct-1-plywood", thickness=ROOF_DECK_THICKNESS,
              function=LayerFunction.SHEATHING,
              nailing=SheathingNailing(part="8d common 0.131x2.5", edge_oc_in=6.0, field_oc_in=12.0,
                                       source="canopy_garage_diaphragm.md: deck boundary 8d HDG at 6 in; IRC Table R602.3(1) 12 in field",
                                       code_row="IRC 2018 Table R602.3(1) item 31")),
        Layer(name="membrane", material_ref="roof-adhered-asphalt-ht",
              thickness=GARAGE_ROOF_MEMBRANE_THICKNESS,
              function=LayerFunction.MEMBRANE,
              control={ControlLayer.AIR, ControlLayer.WATER}),
        Layer(name="roofing", material_ref="standing-seam-image-ii-garage-vented",
              thickness=inch(1.0), function=LayerFunction.CLADDING),
    ),
    # Gypsum ceiling on the bottom chord — the air barrier the loose fill sits on. 5/8"
    # and not 1/2" for two reasons: nothing in the code forces a thickness here (RM-GARAGE
    # shares no wall with a dwelling room, so R302.5/R302.6 do not reach a detached garage
    # — code.R302_5_garage_separation says exactly that), and 5/8" is the sag-resistant
    # board for a ceiling. It is also what GARAGE_WALL_2X6's lining already uses, so the
    # garage is one board thickness throughout.
    #
    # PRIMER, NOT PAINT, and that is a decision rather than an omission (owner): the
    # ceiling is taped and primed, not finished. GARAGE_WALL_2X6 keeps its paint, so the
    # garage is board-and-paint on the walls and board-and-primer overhead. The primer is
    # authored so the board is not bare: bare gypsum facing a used room is painted by the
    # room (resolve/room_paint.py).
    default_lining=(
        Layer(name="primer", material_ref="gwb-primer", thickness=inch(0.01),
              function=LayerFunction.FINISH),
        Layer(name="gwb-ceil", material_ref="gwb", thickness=inch(0.625),
              function=LayerFunction.FINISH),
    ),
    source="catlin-house detached garage roof (vented 4:12 truss attic); gypsum ceiling + 9.25\" blown fiberglass added 2026-08-20; standard-heel trusses 2026-10-08",
)

# The north entry canopy, over the open passage between the house and the garage.
#
# ** STRUCTURALLY IDENTICAL TO GARAGE_ROOF, AND THAT IS THE POINT. ** Same 2x4 fink at
# 24" o.c., same standard heel, same deck/membrane/roofing. RF-BW-CANOPY bears at +7'-4" on
# BM-BW-RW/RE, whose 5-1/2" faces stand exactly on the garage's 2x6 plate lines (x 6'-0 7/16"
# to 6'-5 15/16" and 29'-6 1/16" to 29'-11 9/16" behind the 7/16" ZIP, 2026-11-18), so the two
# roofs order ONE truss, 23'-11 1/8" out to out, and share ONE plane: change this layer's
# depth, spacing or heel, or either bearing line, and the canopy steps off the garage roof.
# The sheathing runs continuous across the garage south wall line even though the `Roof` elements are separate, and since 2026-09-29
# it is again the canopy's lateral path — but now a DESIGNED one: six LSTA24 straps across
# the joint, LTP4 clips from the gable frame into W-G-S, and every part graded at 100% on
# lateral_system/RF-BW-CANOPY (RF-BW-CANOPY.diaphragm.delivers_to,
# notes/canopy_garage_diaphragm.md). AN-BW-ROOF says so, and so must the drawings.
#
# ** WHAT IS DELETED IS THE WHOLE REASON IT IS A SEPARATE ASSEMBLY. ** No `cavity` and no
# `default_lining`. `roof_ceiling_area_m2` bills off the BEARING footprint, so extending
# RF-GARAGE over the passage instead would have ordered R-38 blown fiberglass and a 5/8"
# gypsum ceiling over 144 sf of open outdoor bay — about $350-700 of material, and an
# insulated ceiling with no conditioned space under it is building-science nonsense besides.
# An open canopy has no thermal boundary to hold, so it carries none.
CANOPY_ROOF = Assembly(
    tag="CANOPY_ROOF",
    layers=(
        Layer(name="truss", material_ref="spf", thickness=inch(11.875),
              function=LayerFunction.STRUCTURE,
              framing=FramingSpec(member="2x4", roof_frame="truss",
                                  spacing=inch(24),
                                  chord_member="2x4", web_member="2x4")),
        # The designed diaphragm's 8d common HDG at 6" boundary (canopy_garage_diaphragm.md);
        # 12" field per IRC Table R602.3(1). Not RSRS-01: a 0.113 nail is not the 8d the
        # diaphragm was graded on, and FORTIFIED covers the house roof.
        Layer(name="deck", material_ref="struct-1-plywood", thickness=ROOF_DECK_THICKNESS,
              function=LayerFunction.SHEATHING,
              nailing=SheathingNailing(part="8d common 0.131x2.5", edge_oc_in=6.0, field_oc_in=12.0,
                                       source="canopy_garage_diaphragm.md: deck boundary 8d HDG at 6 in; IRC Table R602.3(1) 12 in field",
                                       code_row="IRC 2018 Table R602.3(1) item 31")),
        Layer(name="membrane", material_ref="roof-adhered-asphalt-ht",
              thickness=GARAGE_ROOF_MEMBRANE_THICKNESS,
              function=LayerFunction.MEMBRANE,
              control={ControlLayer.AIR, ControlLayer.WATER}),
        Layer(name="roofing", material_ref="standing-seam-image-ii-garage", thickness=inch(1.0),
              function=LayerFunction.CLADDING),
    ),
    source="north entry canopy over the open passage; GARAGE_ROOF's structure with no insulation and no ceiling (2026-09-10)",
)
