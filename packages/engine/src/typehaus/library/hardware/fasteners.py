"""Structural screws through exterior insulation, deflection screws, and panel screws.

Split out of the former ``library/hardware.py``; see the package docstring.
"""

from __future__ import annotations

from typehaus.hardware.catalog import (
    EXPOSURE_DRY,
    ROLE_CONCEALED_ROOFING_PANEL_SCREW,
    ROLE_CONCEALED_SIDING_PANEL_SCREW,
    ROLE_EXPOSED_FASTENER_PANEL_SCREW,
    ROLE_EXTERIOR_INSULATION_SCREW,
    ROLE_GIRT_STANDOFF_SCREW,
    ROLE_PARTITION_DEFLECTION_SCREW,
    ROLE_RIDGE_PLATE_SCREW,
    ROLE_SIDELAP_STITCH_SCREW,
    ROLE_SLAB_PLATE_PIN,
    ROLE_STAIR_LEDGER_SCREW,
    ROLE_STAIR_SPACER_SCREW,
    AllowableLoads,
    FastenerSpacing,
    LedgerTable,
    StructuralHardware,
)
from typehaus.library.hardware._common import _SIMPSON

# Structural wood screws through continuous exterior insulation. Two families cover the
# range: the 0.220" SDWS Timber Screw up to 8" (a wall's foam sandwich), and the 0.190"
# SDWH Timber-Hex beyond it (a roof's, which carries far more foam). Only one family may
# serve the role at a given length, so the two ladders must not overlap.
SDWS_TIMBER_SCREW = StructuralHardware(
    tag="simpson-sdws-timber-screw",
    name="SDWS Timber Screw (0.220 in shank)",
    role=ROLE_EXTERIOR_INSULATION_SCREW,
    manufacturer=_SIMPSON,
    model="SDWS22___DB",
    part_number_by_length_in={
        3.0: "SDWS22300DB", 4.0: "SDWS22400DB", 5.0: "SDWS22500DB",
        6.0: "SDWS22600DB", 8.0: "SDWS22800DB",
    },
    # IAPMO UES ER-192 Table 1: 1-1/2 in of thread at 3 in, 2-3/8 in at 4 in, and 3 in at
    # every length from 5 in up. That is why this family cannot serve a girt crossing — at
    # 8 in over a 6 in clamped stack, 1 in of that thread stands inside the members it is
    # supposed to be pulling together.
    thread_length_in_by_length_in={
        3.0: 1.5, 4.0: 2.375, 5.0: 3.0, 6.0: 3.0, 8.0: 3.0,
    },
    source="Simpson Strong-Tie SDWS Timber Screw product family (strongtie.com/sdws) — "
           "0.220 in shank structural wood screw, Double-Barrier coated (DB); thread "
           "lengths per IAPMO UES ER-192 Table 1",
)

# A skirted stair stringer through its flat 2x4 spacer into a stud (``resolve/stairs/
# bearing._spacer_carriage``): a 3 in stack, so the 6 in SDWS22's 3 in thread (ER-192 Table 1)
# lands wholly in the stud. JLC (Reis, "Building Squeak-Free Stairs", 2002) ties the stringers
# to the studs through 2-by blocking with 6 in structural screws.
SDWS_STAIR_SPACER_SCREW = StructuralHardware(
    tag="simpson-sdws-stair-spacer-screw",
    name="SDWS Timber Screw (0.220 in shank), stringer through spacer to stud",
    role=ROLE_STAIR_SPACER_SCREW,
    manufacturer=_SIMPSON,
    model="SDWS22___DB",
    part_number_by_length_in={6.0: "SDWS22600DB"},
    thread_length_in_by_length_in={6.0: 3.0},
    source="Simpson Strong-Tie SDWS Timber Screw (strongtie.com/sdws), Double-Barrier coated; "
           "thread length per IAPMO UES ER-192 Table 1",
)

WSWH_STAIR_LEDGER_SCREW = StructuralHardware(
    tag="mitek-wswh5-stair-ledger-screw",
    name="WSWH5 washer head screw, 5 in, stair board to wall studs",
    role=ROLE_STAIR_LEDGER_SCREW,
    manufacturer="MiTek",
    model="WSWH5",
    complete_model=True,
    source="MiTek technical bulletin #2507 (5/2023)",
    ledger=LedgerTable(
        source="MiTek technical bulletin #2507 (5/2023), WSWH5 ledger to studs, S-P-F/HF "
               "download and uplift per stud at C_D 1.0 (read 2026-12-27)",
        by_ledger={"2x6": (2, 455.0, 340.0), "2x8": (3, 750.0, 625.0),
                   "2x10": (3, 750.0, 625.0), "2x12": (4, 900.0, 790.0)},
        max_gap_in=1.25,  # two layers of 5/8" gypsum
        placement='each screw within 3/16" of the stud\'s center, 1 1/2" from the board\'s top, '
                  '3/4" from its bottom, 3" from the stud\'s end. Predrill 5/32" where the stud '
                  'is 2" to 4" from the board\'s end; none nearer than 2"',
    ),
)

# A beveled ridge plate down into the double top plate of the wall under it. At +/-1-1/4" off
# the centreline the plate is 2.875" thick, leaving the 3" thread wholly in the 3" plates.
SDWS_RIDGE_PLATE_SCREW = StructuralHardware(
    tag="simpson-sdws-ridge-plate-screw",
    name="SDWS Timber Screw (0.220 in shank), ridge plate to wall top plates",
    role=ROLE_RIDGE_PLATE_SCREW,
    manufacturer=_SIMPSON,
    model="SDWS22___DB",
    part_number_by_length_in={6.0: "SDWS22600DB"},
    thread_length_in_by_length_in={6.0: 3.0},
    source="Simpson Strong-Tie SDWS Timber Screw; IAPMO UES ER-192 rev. 09/08/2026 Table 7 "
           "(HF/SPF W 187 lbf/in, W_max 495 lbf at C_D 1.0, 792 lbf at 1.6) and Table 8 "
           "(1-7/16 in edge, 6 in end, staggered rows)",
)

#: An SDWS22 driven SQUARE into the side grain of a DF/SP main member (ER-192 Table 5 fn. 3),
#: wood to wood, C_D 1.0 as tabulated: ``model -> (Z lbf, at side member in, W lbf/in of
#: thread, thread in, W_max lbf)``.
SDWS22_WOOD_ROWS: dict[str, tuple[float, float, float, float, float]] = {
    "SDWS22400DB": (405.0, 1.5, 179.0, 2.375, 425.0),
}
SDWS22_WOOD_CITATION = ("IAPMO UES ER-192 rev. 09/08/2026, read 2026-10-04: Table 5 Z (DF/SP), "
                        "Table 7 W and W_max (DF/SP main member), fn. 3 square into side "
                        "grain; tabulated at C_D 1.0, NDS adjustment factors apply (§4.1.1)")

# The girt crossing screw, and the only member of its role. Chosen on THREAD, not length:
# 2 in of thread on an 8 in screw leaves 6 in of plain shank to span the 6 in clamped stack
# (girt 1-1/2 in + three-ply block 4-1/2 in), so every turn of the thread is pulling the
# stack together rather than standing in it. See ``engineering/girt_screw.py``.
FASTENMASTER_TIMBERLOK = StructuralHardware(
    tag="fastenmaster-timberlok",
    name="TimberLOK heavy-duty wood screw (0.189 in shank)",
    role=ROLE_GIRT_STANDOFF_SCREW,
    manufacturer="FastenMaster",
    model="TLOK",
    part_number_by_length_in={6.0: "TLOK06", 8.0: "TLOK08", 10.0: "TLOK10"},
    thread_length_in_by_length_in={6.0: 2.0, 8.0: 2.0, 10.0: 2.0},
    # SG < 0.50 (SPF), lateral load perpendicular to grain.
    spacing=FastenerSpacing(
        end_distance=2.625, in_row_spacing=2.625, row_spacing=0.75, in_line_row_spacing=1.375,
        loaded_edge=1.75, unloaded_edge=1.375, min_embedded_thread=1.25,
        source="ICC-ES ESR-1078 (reissued 2026-01) Table 5, SG < 0.50, lateral load "
               "perpendicular to grain (staggered rows per its note 4); Table 2's 1-1/4 in "
               "minimum embedded thread"),
    # SG > 0.50 (KDAT SYP 0.55; an LSL rim's equivalent 0.50 read on the stricter side).
    spacing_dense=FastenerSpacing(
        end_distance=3.0, in_row_spacing=2.625, row_spacing=0.75, in_line_row_spacing=1.875,
        loaded_edge=1.75, unloaded_edge=1.75, min_embedded_thread=1.25,
        source="ICC-ES ESR-1078 (reissued 2026-01) Table 5, SG > 0.50, lateral load "
               "perpendicular to grain (staggered rows per its note 4); Table 2's 1-1/4 in "
               "minimum embedded thread"),
    source="FastenMaster TimberLOK, ICC-ES ESR-1078 (reissued 2026-01) Table 1A — 2 in "
           "thread at every length; coating rated for ACQ-D <= 0.40 pcf per §4.1.7 / "
           "Table 6",
)

# A door sill beam's seat screw (``notes/exterior_door_sill_beam.md`` §3). HeadLOK, not
# TimberLOK, for its flat head: ESR-1078 Table 3 gives it 600 / 400 lb of head pull-through at
# SG 0.55 / 0.42 against TimberLOK's 200 / 110, which the seat's rotation couple needs. Its
# Table 2 floor is 2.0" of embedded thread, so it reaches a backer behind the 1 1/4" rim.
#: Authored by part (``SillCourseFastening.fastener_part``), never length-selected.
ROLE_SILL_SEAT_SCREW = "sill_seat_screw"
_LOK_TABLE_5 = "ICC-ES ESR-1078 (reissued 2026-01) Table 5 (TimberLOK, OlyLOG and HeadLOK)"
FASTENMASTER_HEADLOK = StructuralHardware(
    tag="fastenmaster-headlok",
    name="HeadLOK flat-head structural wood screw (0.191 in shank)",
    role=ROLE_SILL_SEAT_SCREW,
    manufacturer="FastenMaster",
    model="HLGM",
    part_number_by_length_in={10.0: "HLGM10"},
    thread_length_in_by_length_in={10.0: 2.0},
    spacing=FastenerSpacing(
        end_distance=2.625, in_row_spacing=2.625, row_spacing=0.75, in_line_row_spacing=1.375,
        loaded_edge=1.75, unloaded_edge=1.375, min_embedded_thread=2.0,
        source=f"{_LOK_TABLE_5}, SG < 0.50, lateral load perpendicular to grain; Table 2's "
               "2.0 in minimum embedded thread"),
    spacing_dense=FastenerSpacing(
        end_distance=3.0, in_row_spacing=2.625, row_spacing=0.75, in_line_row_spacing=1.875,
        loaded_edge=1.75, unloaded_edge=1.75, min_embedded_thread=2.0,
        source=f"{_LOK_TABLE_5}, SG > 0.50, lateral load perpendicular to grain; Table 2's "
               "2.0 in minimum embedded thread"),
    source="FastenMaster HeadLOK, ICC-ES ESR-1078 (reissued 2026-01) Table 1B — HLGM10, "
           "10 in, 2 in thread incl. tip, shank 0.191 in, root 0.172 in, F_yb 187,300 psi, "
           "allowable tension 1,215 lb, shear 965 lb; coating for ACQ-D <= 0.40 pcf per "
           "4.1.7 / Table 6",
)

# The two SDPW records are ONE role on two shank diameters — the same non-overlapping ladder
# SDWS/SDWH make above. What picks between the two records is NOT length: it is the
# TOP-PLATE condition each is published for, which is why both carry ``fits_nominal`` and why
# ``takeoff/partition_fasteners.py`` selects with ``hardware_for_role_and_nominal``.
#
# ** THIS IS THE ONE SCREW HERE THAT MUST NOT CLAMP. ** A polymer sleeve on the shank holds a
# non-bearing partition's top plate a set distance below the joist or rafter over it, so the
# deck deflects onto nothing while the wall stays braced against out-of-plane load. The gap is
# "the space between the top surface of the top plate and the lower surface of the supporting
# members", and Simpson warn that a 0" gap "may result in unintended loading of the partition
# wall". The offset driver bit in the carton is what sets it.
#
# Installation facts that are constraints, not trivia (C-F-2025TECHSUP p. 100): the top plate
# is PREDRILLED 3/8"; the supporting member is NOT predrilled; "the polymer sleeve shall not
# penetrate the supporting member"; and the supporting member must be at least as thick as the
# minimum penetration. A wall running parallel to and BETWEEN the framing above must be
# fastened to code-prescribed blocking — which is the third case the take-off counts.
#
# ``thread_length_in_by_length_in`` is populated because ER-192 publishes it, but the
# clamped-stack rule it feeds is inapplicable to this part by design.
_SDPW_ALLOWABLE_NOTE = (
    "Allowable lateral load, ASD, C_D = 1.6 (safety factor 5.0), at a 3/4 in gap and the "
    "3/4 in offset the bit sets — C-F-2025TECHSUP p. 101, IAPMO UES ER-192 Table 37. The "
    "table is indexed by GAP and OFFSET, not direction, so F1 and F2 read the same cell. "
    "Uplift is absent and must stay absent: this joint releases vertically."
)

SDPW_DEFLECTOR_SCREW = StructuralHardware(
    tag="simpson-sdpw-deflector-screw",
    name="Strong-Drive SDPW DEFLECTOR screw (0.205 in shank)",
    role=ROLE_PARTITION_DEFLECTION_SCREW,
    manufacturer=_SIMPSON,
    model="SDPW14___",
    exposure=EXPOSURE_DRY,
    part_number_by_length_in={3.5: "SDPW14312", 5.0: "SDPW14500"},
    thread_length_in_by_length_in={3.5: 2.0, 5.0: 2.0},
    fits_nominal=("single 2x top plate", "built-up top plate to 2-1/4 in"),
    source="Simpson Strong-Tie Strong-Drive SDPW DEFLECTOR screw, IAPMO UES ER-192 "
           "(rev. 2026-09-08) and Fastening Systems Technical Guide C-F-2025TECHSUP "
           "pp. 100-101 — washer-head 6-lobe T-25 screw with a polypropylene sleeve "
           "(1.38 in on the 3-1/2 in, blue; 2.88 in on the 5 in, orange) setting a "
           "deflection gap at a non-bearing partition's top plate. Type 17 point, e-coat, "
           "INTERIOR DRY SERVICE ONLY (dry-service treatment chemicals and FRT wood are "
           "permitted). Cartons of 50 (-R50) include the offset driver bit; PWKIT25T is "
           "the replacement bit kit. Minimum penetration into the supporting member 1/2 in, "
           "point included. Published gap capacity up to 3/4 in on the 3-1/2 in and 1-1/2 "
           "in on the 5 in. **This record's allowables and spacings are published for a "
           "single 2x or a built-up top plate to 2-1/4 in — NOT for a double 2x**, which "
           "is the SDPW19600's row below",
    allowable=AllowableLoads(
        lateral_f1_lb=80.0,
        lateral_f2_lb=80.0,
        load_duration_factor=1.6,
        species="SPF (minimum specific gravity 0.42); ER-192 Table 37 covers SPF/HF/DFL/SP "
                "and the value recorded is the one that applies to what is built here. An "
                "I-joist flange must be at least 1-1/8 in thick",
        fasteners="One SDPW14500 through a predrilled 3/8 in hole in the top plate, the "
                  "supporting member undrilled, the sleeve stopping short of it. The 2x + "
                  "3/4 in WSP row at a 3/4 in offset reads 105 / 80 / 45 lbf at a 1/2, 3/4 "
                  "and 1-1/2 in gap; at a 0 in offset, 180 at a 0 in gap and 140 above. "
                  "Maximum spacing at 5 psf, 8 ft / 10 ft walls: 48 / 36 in at a 3/4 in "
                  "gap, 24 / 18 in at 1-1/2 in (p. 101)",
        citation=_SDPW_ALLOWABLE_NOTE,
    ),
)

#: The 0.195 in rung — a different shank, point, pilot and DRIVER (T-40, bit kit PWKIT40T).
#: Picked by plate, not length: Simpson publish its allowables and spacing for the DOUBLE
#: 2x top plate, where the 5 in screw's stop at a 2-1/4 in built-up plate.
SDPW19_DEFLECTOR_SCREW = StructuralHardware(
    tag="simpson-sdpw19-deflector-screw",
    name="Strong-Drive SDPW DEFLECTOR screw (0.195 in shank)",
    role=ROLE_PARTITION_DEFLECTION_SCREW,
    manufacturer=_SIMPSON,
    model="SDPW19___",
    exposure=EXPOSURE_DRY,
    part_number_by_length_in={6.0: "SDPW19600"},
    thread_length_in_by_length_in={6.0: 3.0},
    fits_nominal=("double 2x top plate",),
    source="Simpson Strong-Tie Strong-Drive SDPW DEFLECTOR screw, IAPMO UES ER-192 "
           "(rev. 2026-09-08) and C-F-2025TECHSUP pp. 100-101 — the 6 in length on the "
           "0.195 in shank, sawtooth point, 6-lobe T-40, 3.10 in gray sleeve, e-coat, "
           "interior dry service, cartons of 50 (-R50) with the offset bit. Minimum "
           "penetration into the supporting member 3/4 in, point included; gap capacity to "
           "1-1/2 in. **The row published for a DOUBLE 2x top plate and thinner**, which "
           "is why this and not the 5 in is the part at a 3 in plate stack",
    allowable=AllowableLoads(
        lateral_f1_lb=165.0,
        lateral_f2_lb=165.0,
        load_duration_factor=1.6,
        species="SPF (minimum specific gravity 0.42); ER-192 Table 37 covers SPF/HF/DFL/SP. "
                "The supporting members here are engineered — 11-7/8 in TJI 230 rafters, "
                "I-joists and open-web floor trusses — which ER-192 permits (dimension "
                "lumber, truss, I-joist, glulam, SCL or CLT) at a flange thickness of at "
                "least 1-1/8 in. **The joist maker's own fastener rules have NOT been read**",
        fasteners="One SDPW19600 through a predrilled 3/8 in hole in the double top plate, "
                  "the supporting member undrilled. 165 lbf is the (2) 2x row at a 3/4 in "
                  "gap, IDENTICAL at 0 in and 3/4 in offset; the same row reads 295 lbf at "
                  "a 0 in gap, 205 at 1/2 in and 75 at 1-1/2 in. The companion MAXIMUM "
                  "SPACING table (8 ft / 10 ft walls at 5 psf, C_D = 1.6) bottoms out at "
                  "42 in / 36 in for this part, the most a screw count may leave "
                  "between screws",
        citation=_SDPW_ALLOWABLE_NOTE,
    ),
)

SDWH_TIMBER_HEX_SCREW = StructuralHardware(
    tag="simpson-sdwh-timber-hex-screw",
    name="SDWH Timber-Hex Screw (0.190 in shank)",
    role=ROLE_EXTERIOR_INSULATION_SCREW,
    manufacturer=_SIMPSON,
    model="SDWH19____DB",
    part_number_by_length_in={10.0: "SDWH191000DB", 12.0: "SDWH191200DB"},
    source="Simpson Strong-Tie SDWH Timber-Hex Screw product family "
           "(strongtie.com/sdwh) — long-length structural wood screw for thick "
           "exterior-insulation assemblies",
)

# **Sloped-only and skewed are two different rows, and the house reads the sloped-only
# one.** Every published table splits them (C-C-2026 pp. 178 vs 179; ER-280 Table 11; TJ-4000
# p. 15), because skewing costs fasteners — the header schedule drops 14 -> 13 and the joist
# 12 -> 9, and CSG-TJUS25 p. 10 says why: "All holes must be filled except for the LSSR
# hanger when skewed". catlin's ridge is straight and its rafters land square on it, so the
# skewed row is not this joint's row. The 1,060 lb that circulated in the notes until
# 2026-09-14 was the skewed one.


# A non-bearing partition's PT plate to the basement slab. Mechanically galvanized because
# the plate is ACQ-treated; the washer keeps the head from pulling through a 1-1/2" plate.
PDPAWL_SLAB_PLATE_PIN = StructuralHardware(
    tag="simpson-pdpawl-287mg-slab-plate-pin",
    name="PDPAWL 0.157 x 2-7/8 in powder-actuated pin, 1 in washer, mech. galvanized",
    role=ROLE_SLAB_PLATE_PIN,
    manufacturer=_SIMPSON,
    model="PDPAWL-287MG",
    source="Simpson Strong-Tie PDPAWL powder-driven pin with washer (strongtie.com/pdpawl), "
           "ICC-ES ESR-2138. 2-7/8 in through a 1-1/2 in plate leaves ~1-3/8 in in the "
           "slab. Non-structural partition attachment at 24 in o.c.; a 1/4 in Titen "
           "concrete screw is the like-for-like substitute",
)


# The screw an exposed-fastener wall panel is hung on. Driven through the panel flat (not
# the rib) into the support behind, it is the ONLY penetration in the water plane, so the
# gasket — not the steel — sets the service life of the wall.
#
# 316, not 304: this is a lakeside/road-salt exposure, and a stainless screw head that
# streaks or pits is both the leak path and the thing you look at from the driveway.
#
# Length arithmetic, so the choice is auditable: 1-1/2" through a ~0.02" 26 ga panel into
# the flat 1.5" KDAT outer girt leaves ~1.4" of embedment — the full thickness of the
# nailer, with the tip breaking through into the blind 0.5" vent gap behind it rather than
# stopping in the sheathing. Longer is not better here: a screw that reaches the WRB adds a
# second penetration in a plane that is meant to stay unbroken.
#
# Service life (review of 2026-10-27). The EPDM washer, not the screw, is the limiter, and a
# "capped head" was considered and rejected: the offered caps (ST ZXL zinc-alloy heads,
# Dynamic Fastener stainless caps) sit on CARBON-steel shanks, which would put carbon steel in
# copper-treated KDAT under road salt; the true domed-stainless-washer screws (Rothoblaas
# WBAZ, DIN 7995 + EPDM) are 304 only and WBAZ starts at 2-3/8", past the girt. What buys
# washer life here is the order and the gun, not the head:
#   * confirm on the submittal that the washer is a stainless dished washer bonded to EPDM
#     (one retailer says 316; Simpson's page was not read for it);
#   * painted heads;
#   * drive with a depth-setting nosepiece, never an impact driver — an overdriven washer is
#     the leak, and a crushed one is the one that cracks first;
#   * confirm the sharp point is rated through 24 ga STEEL: Simpson markets it for aluminium.
# Fastened in the FLAT on every profile, corrugated included. Crest fastening is a roof
# practice; on a wall it hangs the washer over a 7/8" void and dents the crown when overdriven.
EXPOSED_FASTENER_PANEL_SCREW = StructuralHardware(
    tag="simpson-t09150hwam-panel-screw",
    name="#9 x 1-1/2\" 316 stainless metal-panel screw, EPDM washer",
    role=ROLE_EXPOSED_FASTENER_PANEL_SCREW,
    manufacturer=_SIMPSON,
    model="T09150HWAM",
    part_number_by_length_in={1.5: "T09150HWAM"},
    source="Simpson Strong-Tie T09150HWAM (strongtie.com) — #9 x 1-1/2\" Type 316 stainless "
           "metal-panel screw, hex washer head with a bonded EPDM sealing washer, for "
           "through-fastening metal panel to a wood support",
)

# The sidelap stitch: Metal Sales' PBR wall approval (FL9482) asks for a 1/4-14 x 7/8"
# self-drilling screw with washer at 24" o.c. down each sidelap. Two laps of 24 ga are
# 0.048", inside the SL2's 0.060" drill capacity. Bi-metal because 300-series stainless cannot
# be hardened to drill: the carbon point ends up in open air behind the lap and does no work.
# 304, not 316, is the owner's call (2026-10-27): it is the stocked part. Both sheets at a lap
# are one metal at one temperature, so the lap does not slip and nothing shears this screw;
# the movement a wall panel takes is against the girt, on the field screws.
SIDELAP_STITCH_SCREW = StructuralHardware(
    tag="sfs-sl2-14-bimet-304-stitch-screw",
    name="#14 (1/4-14) x 7/8\" 304 stainless bi-metal lap screw, bonded seal washer",
    role=ROLE_SIDELAP_STITCH_SCREW,
    manufacturer="SFS",
    model="SL2 #14 Bi-Met 300",
    source="SFS SL2 #14 Metal Self-Drill Lap Screw Bi-Met, HWH, 304 Stainless (us.sfs.com, "
           "read 2026-10-27): SD1 point, 0.060\" max drill, stainless bond seal washer, for "
           "panel-to-panel side lap stitching; 0-2000 rpm gun with depth-sensing nosepiece, "
           "no impact. The 7/8\" length is Metal Sales' and was not listed on the SFS page — "
           "confirm on order",
)


# Concealed panel screws (decision #105): counted off ``Material.panel_fastener_part`` /
# ``panel_fastener_pitch_in``, set only where the panel is NOT ``exposed_fastener``.
# One role per cladding so the cost code can tell the siding crew's from the roofer's.
#
# 304, the stocked part (owner, 2026-10-31; 316 was the 2026-10-30 call): no stocked 316
# #10 x 1-1/2 pancake head was found (Fasteners Plus, All Points, Triangle, McMaster, Bolt
# Depot, Simpson, Metal Sales). 304 is the KDAT-contact stainless the sidelap screw is too.
CONCEALED_SIDING_PANEL_SCREW = StructuralHardware(
    tag="st-fastening-10a150tqpssn-pancake-ss304",
    name="#10 x 1-1/2\" pancake-head metal-to-wood screw, 304 stainless "
         "(ST Fastening 10A150TQPSSN)",
    role=ROLE_CONCEALED_SIDING_PANEL_SCREW,
    manufacturer="ST Fastening",
    model="10A150TQPSSN",
    finish="ss304",
    source="Metal Sales BBD75 install guide (2025-10-16): one #10-12 pancake-head wood screw "
           "per panel per support at the nail strip; length 1-1/2\" for a "
           "1-1/2\" girt. Part: ST Fastening #10 x 1-1/2\" Pancake Head Metal to "
           "Wood ST Clip Screw, 304 Stainless Steel, pkg 250, SKU 10A150TQPSSN "
           "(fastenersplus.com, read 2026-10-31): wood (not drill) point, sold for treated "
           "lumber",
)

# Image II's own nail-strip screw. The PIM names no coating and no stainless option, so
# this is the manual's screw as Metal Sales stocks it (plated), and the source says so.
CONCEALED_ROOFING_PANEL_SCREW = StructuralHardware(
    tag="metal-sales-8243100-pancake-screw",
    name="#10-12 x 1\" pancake-head wood screw, plated (Metal Sales 8243100)",
    role=ROLE_CONCEALED_ROOFING_PANEL_SCREW,
    manufacturer="Metal Sales",
    model="8243100",
    source="Metal Sales Image II Product Installation Manual (3/21) PIM-8: \"#10-12 Pancake "
           "Head Wood Screw\" at the panel seam, no coating stated and no stainless named; "
           "PIM-10 eave/cleat details at 1'-0\" o.c.; FL11560.4-R5 p.3: penetrate the deck "
           "1/4\" minimum, \"corrosion resistant\". Part 8243100 per the Metal Sales "
           "Residential Design Guide p.14",
)
