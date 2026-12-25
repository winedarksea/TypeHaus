# haus: editable
# Exterior lane: the two door stoops and the roof's leaders (notes/starter_basis.md §15).
#
# Each stoop is three cast tiers wedding-caked on a compacted stone base, as catlin's north
# entry tiers are: the landing tier and two steps, one 7 1/2" riser each, grade (-2'-3" at
# the foot) to -4 1/2". The concrete stops 1/2" clear of the siding, and the landing falls
# 1/8"/ft south off it (-4 1/2" at its edge). The `Stair` states the flight's code geometry and frames nothing
# (`carriage="cast"`); the concrete is the tiers. Not frost-founded (catlin's call too): a
# monolithic stoop heaves as one piece, and the in-swing doors clear it at any heave.
from library import SALTED_EXTERIOR_MIX
from typehaus import (
    Assembly,
    DischargeExtension,
    DoorwayTreatment,
    Downspout,
    ExteriorDoorInstallation,
    ExteriorDoorSillDesign,
    Layer,
    LayerFunction,
    Slab,
    SlabFall,
    Stair,
    inch,
    pt,
)

# Salted entry, sky-exposed: ACI 318-19 Table 19.3.2.1 F3 (5,000 psi, w/cm 0.40), no steel;
# the garage pours' C2 mix, so outdoors is one order.
STOOP_TIER = Assembly(
    tag="STOOP_TIER_7_5",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(7.5),
              function=LayerFunction.STRUCTURE,
              concrete=SALTED_EXTERIOR_MIX),
    ),
    source="Starter door stoop: one 7 1/2in riser per cast tier, F3/S0/W1/C2 plain concrete, cast on the tier or slab under it")

# The bottom tier, on the walk pad's own 4" of washed rock; the tiers above stand on it.
STOOP_TIER_BASE = Assembly(
    tag="STOOP_TIER_7_5_STONE4",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(7.5),
              function=LayerFunction.STRUCTURE,
              concrete=SALTED_EXTERIOR_MIX),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="Starter door stoop, bottom tier: 7 1/2in F3 plain concrete on 4in compacted washed rock, the walk pad's own bed")

# The walk and the drive: 4" on 4" of stone, at grade. Paving, not foundation.
WALK_PAD = Assembly(
    tag="WALK_PAD_4",
    role="flatwork",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE,
              concrete=SALTED_EXTERIOR_MIX),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="Starter stoop foot pad: 4in F3 plain concrete on 4in washed rock, the walk's first bay")

ASSEMBLIES = [STOOP_TIER, STOOP_TIER_BASE, WALK_PAD]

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

# D-101 (centre x=18'-0"): landing 5'-0" wide x 47 1/2" deep off the 1/2" joint, two 11"
# treads south. Tier 3 is the landing, tier 1 the bottom step.
SLABS = [
    Slab(uid="G50NBBTCVA", tag="SL-STOOP-S-1", printed_name="Stoop", kind="pour", assembly="STOOP_TIER_7_5_STONE4", thickness=inch(7.5),
         outline=(pt(inch(186), inch(-71.75)), pt(inch(246), inch(-71.75)),
                  pt(inch(246), inch(-2.25)), pt(inch(186), inch(-2.25))),
         top_elevation=inch(-19.5)),
    Slab(uid="C0MXRYKF4B", tag="SL-STOOP-S-2", printed_name="Stoop", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(186), inch(-60.75)), pt(inch(246), inch(-60.75)),
                  pt(inch(246), inch(-2.25)), pt(inch(186), inch(-2.25))),
         top_elevation=inch(-12)),
    Slab(uid="B0Q7KZ1D30", tag="SL-STOOP-S-3", printed_name="Stoop", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(186), inch(-49.75)), pt(inch(246), inch(-49.75)),
                  pt(inch(246), inch(-2.25)), pt(inch(186), inch(-2.25))),
         top_elevation=inch(-4.5),
         fall=SlabFall(toward="south", rate_in_per_ft=0.125, low_edge=inch(-49.75))),
    # The foot pads, 5'-0" x 3'-0" at grade (-2'-3"): the surface the bottom riser stands on.
    Slab(uid="VPASCX8PBK", tag="SL-WALK-S", kind="pour", assembly="WALK_PAD_4", thickness=inch(4),
         outline=(pt(inch(186), inch(-107.75)), pt(inch(246), inch(-107.75)),
                  pt(inch(246), inch(-71.75)), pt(inch(186), inch(-71.75))),
         top_elevation=inch(-27)),
]

STAIRS = [
    Stair(uid="B179T1ZSHK", tag="ST-STOOP-S", from_storey="main", to_storey="main",
          base_elevation=inch(-27), top_elevation=inch(-4.5), width=inch(60),
          start=pt(inch(186), inch(-71.75)), run_direction="y", tread_depth=inch(11),
          nosing_depth=inch(0), material="concrete", carriage="cast"),
]

# D-108's steps stand inside the garage, on its storey, straight up to the threshold with no
# landing: D-108 swings in, over the entry, so R311.7.6's enclosed-garage exception and MN
# R311.3.2's (< 30" high) both apply. Three 7.27" risers off the falling garage slab to the
# sill's crest, 22" into the bay, 1/2" off the gypsum, no stone under them. Move the door's
# sill and move both tiers.
SLABS_GARAGE = [
    Slab(uid="CBNX9VY5S4", tag="SL-STOOP-E-2", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(433.9375), inch(164)), pt(inch(455.9375), inch(164)),
                  pt(inch(455.9375), inch(206.25)), pt(inch(433.9375), inch(206.25))),
         top_elevation=inch(-12.29)),
    Slab(uid="WM6TZ4KG32", tag="SL-STOOP-E-3", kind="pour", assembly="STOOP_TIER_7_5", thickness=inch(7.5),
         outline=(pt(inch(433.9375), inch(164)), pt(inch(444.9375), inch(164)),
                  pt(inch(444.9375), inch(206.25)), pt(inch(433.9375), inch(206.25))),
         top_elevation=inch(-5.02)),
]

STAIRS_GARAGE = [
    Stair(uid="M1484685HB", tag="ST-STOOP-E", from_storey="garage", to_storey="garage",
          foot_on="SL-G-FLOOR", top_elevation=inch(2.25), width=inch(42.25),
          start=pt(inch(455.9375), inch(164)), run_direction="x", run_reversed=True,
          tread_depth=inch(11), nosing_depth=inch(0), material="concrete", carriage="cast"),
]

# Both of RF-MAIN's eaves fall east to a 3x4 leader 12" in from the corner: 570 sf of
# plan per eave against ~720 sf a 12 in2 leader clears at 8 in/hr (§15). The leaders stand
# well clear of either stoop, and the dormer's valleys shed onto the main slope, so nothing
# pours onto a landing. Each drops into a buried 4" SDR 35 pipe to its rain garden
# (plan/landscape.py, notes/rain_gardens.md); a frozen pipe spills at the leader's foot. DS-NE's
# runs east along the wall into DS-G-NW's (a wye under that leader), so one pipe goes north.
# Tops are the trough floor (+16'-9.6"), read off the build.
DOWNSPOUTS = [
    Downspout(uid="WFS8GSSCXZ", tag="DS-SE", position=pt(inch(420), inch(-3.3)), outlet=pt(inch(420), inch(-26.8)),
              top_elevation=inch(201.6), bottom_elevation=inch(-14),
              section=(inch(4), inch(3)), material="aluminum-coil-prefinished",
              gutter_ref="RF-MAIN", discharge_ref="RG-FRONT",
              extension=DischargeExtension(
                  path=(pt(inch(420), inch(-3.3)), pt(inch(348), inch(-144))),
                  diameter=inch(4), material="pvc-sdr35",
                  inlet_invert=inch(-35.5), outlet_invert=inch(-39))),
    Downspout(uid="P20CB96D10", tag="DS-NE", position=pt(inch(420), inch(315.3)), outlet=pt(inch(420), inch(338.8)),
              top_elevation=inch(201.6), bottom_elevation=inch(-14),
              section=(inch(4), inch(3)), material="aluminum-coil-prefinished",
              gutter_ref="RF-MAIN", discharge_ref="DS-G-NW",
              extension=DischargeExtension(
                  path=(pt(inch(420), inch(315.3)), pt(inch(446), inch(315.3))),
                  diameter=inch(4), material="pvc-sdr35",
                  inlet_invert=inch(-35.25), outlet_invert=inch(-35.75))),
]
