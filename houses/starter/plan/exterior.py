# haus: editable
# Exterior lane: the two door stoops and the roof's leaders (notes/starter_basis.md §15).
#
# Each stoop is three cast tiers wedding-caked on a compacted stone base, as catlin's north
# entry tiers are: the landing tier and two steps, one 7 1/2" riser each, grade (-2'-3" at
# the foot) to -4 1/2". The `Stair` states the flight's code geometry and frames nothing
# (`carriage="cast"`); the concrete is the tiers. Not frost-founded (catlin's call too): a
# monolithic stoop heaves as one piece, and the in-swing doors clear it at any heave.
from typehaus import (
    Assembly,
    ConcreteSpec,
    DischargeExtension,
    DoorwayTreatment,
    Downspout,
    ExteriorDoorInstallation,
    ExteriorDoorSillDesign,
    Layer,
    LayerFunction,
    Slab,
    Stair,
    inch,
    pt,
)

# Salted entry, sky-exposed: ACI 318-19 Table 19.3.2.1 F3 (5,000 psi, w/cm 0.40), no steel.
STOOP_TIER = Assembly(
    tag="STOOP_TIER_7_5",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(7.5),
              function=LayerFunction.STRUCTURE,
              concrete=ConcreteSpec(fc_psi=5000.0, w_cm_max=0.40, air_content_pct=6.0,
                                    air_tolerance_pct=1.5, exposure_f="F3", exposure_s="S0",
                                    exposure_w="W1", exposure_c="C0")),
    ),
    source="Starter door stoop: one 7 1/2in riser per cast tier, F3/S0/W1/C0 plain concrete on a compacted washed-rock base (not modelled)")

# The walk pad each flight's foot lands on: 4" on 4" of stone, at grade.
WALK_PAD = Assembly(
    tag="WALK_PAD_4",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE,
              concrete=ConcreteSpec(fc_psi=5000.0, w_cm_max=0.40, air_content_pct=6.0,
                                    air_tolerance_pct=1.5, exposure_f="F3", exposure_s="S0",
                                    exposure_w="W1", exposure_c="C0")),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="Starter stoop foot pad: 4in F3 plain concrete on 4in washed rock, the walk's first bay")

ASSEMBLIES = [STOOP_TIER, WALK_PAD]

# Both exterior doors are DT-EXT-SWING36 (manifest merges this onto the library type). The
# sill is a schematic envelope of an adjustable in-swing composite sill on a sloped pan,
# frame flush with the ZIP: no product is ordered yet, so the exact section stays open.
EXT_SWING_DOORWAY = DoorwayTreatment(
    exterior_installation=ExteriorDoorInstallation(
        interior_material_ref="poplar-trim-paint",
        factory_frame_depth=inch(6.5625),
        # Stock 1 1/4 x 2 brickmould; the siding kit's J laps it.
        casing_width=inch(2), casing_thickness=inch(1.25),
        sill_design=ExteriorDoorSillDesign(
            source_url="https://www.enduraproducts.com/adjustable-door-sills-2/",
            source_drawing="Endura Z-Series adjustable inswing sill family, cap set to a 1-1/4in crest; schematic envelope at the 6-9/16in jamb, supplier to confirm the ordered section",
            # The cap set to a 1 1/4" crest on a 1/4" seat: 1.38" over the entry's finish,
            # inside R311.3.1's 1 1/2".
            threshold_depth=inch(6.5625), threshold_height=inch(1.25), cap_depth=inch(3),
            seat_height=inch(0.25), approach_minimum_height=inch(0.5), pan_across_ro=True)))

# D-101 (centre x=18'-0"): landing 5'-0" wide x 4'-0" deep off the siding face, two 11"
# treads south. Tier 3 is the landing, tier 1 the bottom step.
SLABS = [
    Slab(uid="G50NBBTCVA", tag="SL-STOOP-S-1", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(186), inch(-71.75)), pt(inch(246), inch(-71.75)),
                  pt(inch(246), inch(-1.75)), pt(inch(186), inch(-1.75))),
         top_elevation=inch(-19.5)),
    Slab(uid="C0MXRYKF4B", tag="SL-STOOP-S-2", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(186), inch(-60.75)), pt(inch(246), inch(-60.75)),
                  pt(inch(246), inch(-1.75)), pt(inch(186), inch(-1.75))),
         top_elevation=inch(-12)),
    Slab(uid="B0Q7KZ1D30", tag="SL-STOOP-S-3", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(186), inch(-49.75)), pt(inch(246), inch(-49.75)),
                  pt(inch(246), inch(-1.75)), pt(inch(186), inch(-1.75))),
         top_elevation=inch(-4.5)),
    # D-108 (centre y=15'-5"): the same stoop turned east.
    Slab(uid="43FRNDYC7V", tag="SL-STOOP-E-1", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(433.75), inch(155)), pt(inch(503.75), inch(155)),
                  pt(inch(503.75), inch(215)), pt(inch(433.75), inch(215))),
         top_elevation=inch(-19.5)),
    Slab(uid="CBNX9VY5S4", tag="SL-STOOP-E-2", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(433.75), inch(155)), pt(inch(492.75), inch(155)),
                  pt(inch(492.75), inch(215)), pt(inch(433.75), inch(215))),
         top_elevation=inch(-12)),
    Slab(uid="WM6TZ4KG32", tag="SL-STOOP-E-3", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(433.75), inch(155)), pt(inch(481.75), inch(155)),
                  pt(inch(481.75), inch(215)), pt(inch(433.75), inch(215))),
         top_elevation=inch(-4.5)),
    # The foot pads, 5'-0" x 3'-0" at grade (-2'-3"): the surface the bottom riser stands on.
    Slab(uid="VPASCX8PBK", tag="SL-WALK-S", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(186), inch(-107.75)), pt(inch(246), inch(-107.75)),
                  pt(inch(246), inch(-71.75)), pt(inch(186), inch(-71.75))),
         top_elevation=inch(-27)),
    Slab(uid="50CBFWJ22A", tag="SL-WALK-E", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(503.75), inch(155)), pt(inch(539.75), inch(155)),
                  pt(inch(539.75), inch(215)), pt(inch(503.75), inch(215))),
         top_elevation=inch(-27)),
]

STAIRS = [
    Stair(uid="B179T1ZSHK", tag="ST-STOOP-S", from_storey="main", to_storey="main",
          base_elevation=inch(-27), top_elevation=inch(-4.5), width=inch(60),
          start=pt(inch(186), inch(-71.75)), run_direction="y", tread_depth=inch(11),
          nosing_depth=inch(0), material="concrete", carriage="cast"),
    Stair(uid="M1484685HB", tag="ST-STOOP-E", from_storey="main", to_storey="main",
          base_elevation=inch(-27), top_elevation=inch(-4.5), width=inch(60),
          start=pt(inch(503.75), inch(155)), run_direction="x", run_reversed=True,
          tread_depth=inch(11), nosing_depth=inch(0), material="concrete", carriage="cast"),
]

# RF-MAIN's two 38' eaves fall one way, west, to a 3x4 leader at each west corner: 570 sf of
# plan per eave against ~720 sf a 12 in2 leader clears at 8 in/hr (§15). The leaders stand
# 10'-8" and more from either stoop, and the dormer's valleys shed onto the main slope, so
# nothing pours onto a landing. Each lets go on grade through a 6' extension, its outlet
# 6' clear of the foundation. Tops are the trough floor (+16'-9.6"), read off the build.
DOWNSPOUTS = [
    Downspout(uid="WFS8GSSCXZ", tag="DS-SW", position=pt(inch(6), inch(-3.3)), outlet=pt(inch(6), inch(-26.8)),
              top_elevation=inch(201.6), bottom_elevation=inch(-24),
              section=(inch(4), inch(3)), material="aluminum-coil-prefinished",
              gutter_ref="RF-MAIN", discharge_ref="daylight",
              extension=DischargeExtension(
                  path=(pt(inch(6), inch(-3.3)), pt(inch(6), inch(-75.3))),
                  diameter=inch(4), material="aluminum-coil-prefinished",
                  inlet_invert=inch(-24), outlet_invert=inch(-27.5))),
    Downspout(uid="P20CB96D10", tag="DS-NW", position=pt(inch(6), inch(315.3)), outlet=pt(inch(6), inch(338.8)),
              top_elevation=inch(201.6), bottom_elevation=inch(-24),
              section=(inch(4), inch(3)), material="aluminum-coil-prefinished",
              gutter_ref="RF-MAIN", discharge_ref="daylight",
              extension=DischargeExtension(
                  path=(pt(inch(6), inch(315.3)), pt(inch(6), inch(387.3))),
                  diameter=inch(4), material="aluminum-coil-prefinished",
                  inlet_invert=inch(-24), outlet_invert=inch(-27.5))),
]
