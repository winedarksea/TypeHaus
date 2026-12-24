# haus: editable
# RF-MAIN: raised-heel trusses at 8:12 over the two-storey box (decision 167).
#
# 2x4 trusses @24" clear-span 26' N-S between the long walls' plates and carry their own
# ridge, so no beam and no posts. The gable ends are gable-end trusses over the flat 8'
# plates of W-202/W-204, with 12" rakes on outlookers (resolve/framing/roof_gable.py).
from typehaus import (
    Dormer,
    EaveDripEdge,
    EaveGutter,
    EaveTrim,
    FasciaBoard,
    Pitch,
    PublishedCapacity,
    Roof,
    RoofForm,
    RoofingStandard,
    SpecifiedReaction,
    inch,
)

_HEEL = "all five truss-side nails in the heel (raised heel: the vertical heel member takes them), the supplier's drawing to show it"
_BASIS = "the order's 200 lb/heel; design uplift is the R802.11 read, 176 lb"
_DEFLECTION = ("L/240 snow", "L/180 total")

ROOFS = [
    Roof(uid="XBT0MMXD86", tag="RF-MAIN", form=RoofForm.GABLE, pitch=Pitch(8, 12),
         bearing_refs=("W-201W", "W-201", "W-201E", "W-203E", "W-203K", "W-203M", "W-203",
                       "W-203W"),
         assembly="HOUSE_ROOF_TRUSS_VENTED", overhang=inch(24),
         edge_overhangs=(("east", inch(12)), ("west", inch(12))),
         ridge_direction="x",
         eave_trim=EaveTrim(
             fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(5.5)),
                     FasciaBoard(material="aluminum-coil-prefinished", thickness=inch(0.019),
                                 depth=inch(6))),
             soffit_material="vinyl-soffit-vented", soffit_thickness=inch(0.25),
             soffit_vented=True,
             # 5" K-style, a 3x4 leader per eave, SE and NE (notes/starter_basis.md §15).
             gutter=EaveGutter(material="aluminum-coil-prefinished", depth=inch(5),
                               thickness=inch(5), top_drop=inch(0.5), edges=("south", "north"),
                               slope="1/16 in/ft, both eaves east, to DS-SE and DS-NE",
                               downspout_ref=("DS-SE", "DS-NE")),
             drip_edge=EaveDripEdge(material="aluminum-coil-prefinished")),
         published_uplift=(
             PublishedCapacity(
                 source="Simpson Strong-Tie C-C-2024 p.288, the H/TSP table, SPF/HF half",
                 table="the truss heel tie; H2.5A, SPF/HF (SG 0.42), uplift 615 lbf at 160%",
                 member="H2.5A", capacity_lb=615.0, demand_lb=176.0, spacing=inch(24),
                 wind_speed_mph=115.0, exposure="B",
                 condition="truss heel to the double top plate, five 0.131x2-1/2in nails each side; demand is IRC R802.11 at 24in o.c., pitch >= 5:12, 115 mph Exp. B, the 28 ft row, 176 lb (rounded up, not interpolated); 15 psf dead included; overhang 24in (notes/p0_reads.md section 13)"),
         ),
         # What the truss order specifies at every heel (decision 20's two statuses): 200 lb
         # net uplift over the R802.11 read, on SPF at TPI's 10 psf bottom-chord dead.
         specified_reactions=(
             SpecifiedReaction(member="*", bearing="W-201W", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-201", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-201E", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-203E", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-203K", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-203M", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-203", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
             SpecifiedReaction(member="*", bearing="W-203W", uplift_lb=200.0, connector="H2.5A", truss_species="SPF", capacity_lb=615.0, reduced_capacity_lb=260.0, design_uplift_lb=176.0, heel_condition=_HEEL, bottom_chord_dead_psf=10.0, basis=_BASIS, deflection=_DEFLECTION),
         )),
]

# DM-S: the overframed attic dormer (decision 168): a cold 2x6 rafter gable on its cheeks (fascia 1x8
# covers the plumb tail cut), ridge N-S and ~11" under RF-MAIN's, its planes stopping at RF-MAIN's
# valleys; the trusses under it run unbroken. 9:12, not 8:12: the dropped rake rafter keeps 4x its seat.
ROOFS_DORMER = [
    Roof(uid="Z3327NGGNR", tag="RF-DM-S", form=RoofForm.GABLE, pitch=Pitch(9, 12),
         bearing_refs=("W-DM-W", "W-DM-E"), assembly="DORMER_ROOF_2X6_COLD", overhang=inch(12),
         ridge_direction="y", ridge_seat="board",
         eave_trim=EaveTrim(
             fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(7.25)),
                     FasciaBoard(material="aluminum-coil-prefinished", thickness=inch(0.019),
                                 depth=inch(8))),
             soffit_material="vinyl-soffit-vented", soffit_thickness=inch(0.25),
             soffit_vented=True,
             drip_edge=EaveDripEdge(material="aluminum-coil-prefinished")),
         published_uplift=(
             PublishedCapacity(
                 source="Simpson Strong-Tie C-C-2024 p.288, the H/TSP table, SPF/HF half",
                 table="the eave tie; H2.5A, SPF/HF (SG 0.42), uplift 615 lbf at 160%",
                 member="H2.5A", capacity_lb=615.0, demand_lb=70.0, spacing=inch(16),
                 wind_speed_mph=115.0, exposure="B",
                 condition="rafter to the cheek wall's double top plate, full published nail schedule; demand is R802.11 at 16in o.c., 7 ft span, 9:12"),
         )),
]

DORMERS = [
    Dormer(uid="7FEJZQNKW8", tag="DM-S", host_roof="RF-MAIN", roof="RF-DM-S", framing="overframed",
           front_wall=("W-DM-F", "W-DM-FE"), cheek_walls=("W-DM-W", "W-DM-E")),
]

# The shingle installation (decisions 21-25); maker reads in notes/sources_makers.md.
# Baffle: Brentwood AccuVent ACBP11739, 1-1/2" x 22-1/2" for the trusses' 24" o.c., 25.7 in2
# airflow (brentwoodindustries.com AccuVent table). The ice barrier runs 24" inside the wall line.
ROOFING = [
    RoofingStandard(
        uid="8KZRPQRWNZ", tag="ROOFING-STANDARD",
        ice_barrier_material="roof-adhered-asphalt-ht",
        starter_strip_material="asphalt-starter-strip",
        ridge_vent_material="shingle-ridge-vent",
        nail_material="roofing-nail-galvanized",
        ridge_vent_nfa_in2_per_ft=18.0,
        # GAF Cobra Snow Country Advanced, 12 in. caps (notes/sources_makers.md, ridge): slot per
        # side off the ridge line, 7/8 in. bare, 1 5/8 in. over a ridge board; stops 6 in. inside
        # an end wall, 12 in. from a roof; the vent runs the whole ridge, 6 in. short of a roof.
        ridge_vent_width=inch(13.8125),
        ridge_vent_height=inch(0.875),
        ridge_vent_stick_length=inch(48),
        ridge_slot_half=inch(0.875),
        ridge_slot_half_board=inch(1.625),
        ridge_slot_end_wall=inch(6),
        ridge_slot_end_roof=inch(12),
        ridge_vent_past_slot=inch(6),
        ridge_vent_short_of_roof=inch(6),
        # OC ProEdge: 12 in. pieces, 6 in. exposure, 33 LF a bundle, a nail each side. Ply
        # thickness is unpublished: the field shingle's 1/4 in., a house standard.
        ridge_cap_material="asphalt-ridge-cap",
        ridge_cap_width=inch(12),
        ridge_cap_exposure=inch(6),
        ridge_cap_lf_per_bundle=33.0,
        ridge_cap_nails_per_piece=2,
        ridge_cap_ply_thickness=inch(0.25),
        ridge_nail_material="ridge-vent-nail-3in",
        baffle_nfa_in2_per_bay=25.7,
        baffle_material="attic-vent-baffle",
        baffle_air_gap=inch(1.5),
        baffles_per_bay=1,
        apron_wall_leg=inch(5),
        apron_roof_leg=inch(4),
        kickout_length=inch(4),
        flashing_material="aluminum-coil-prefinished",
        valley_lining_material="steel-valley-24ga-prefinished",
        valley_lining_metal="galvanized_steel",
        valley_lining_thickness_in=0.0239,
        valley_lining_width=inch(24),
        valley_ice_band_width=inch(36),
        source="Owens Corning TruDefinition Duration install instructions 10014283-L (07/2026); OC Roofing Install Manual, Flashing Against Vertical Front Walls (apron legs)"),
]
