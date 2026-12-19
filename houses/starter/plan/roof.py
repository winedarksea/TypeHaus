# haus: editable
# RF-MAIN: the Cape's 12:12 gable over the 18" knee walls (decisions 8, 9, 18-25).
#
# 2x12 rafters @16" bear on the knee-wall plates and sit on a dropped LVL ridge, which comes in
# three segments on posts: one in each gable and one in each bedroom/core partition. Every
# post lands on the bearing line below (W-110..W-113 over BM-MAIN and W-B-STR-S).
from typehaus import (
    Beam,
    Dormer,
    EaveDripEdge,
    EaveTrim,
    FasciaBoard,
    Pitch,
    Post,
    PublishedCapacity,
    PublishedSpan,
    Roof,
    RoofForm,
    RoofingStandard,
    ft,
    inch,
    pt,
)

ROOFS = [
    Roof(uid="XBT0MMXD86", tag="RF-MAIN", form=RoofForm.GABLE, pitch=Pitch(12, 12),
         bearing_refs=("W-201W", "W-201", "W-201D", "W-201E", "W-203E", "W-203M", "W-203", "W-203W"),
         assembly="CAPE_ROOF_2X12_VENTED", overhang=inch(16),
         edge_overhangs=(("east", inch(12)), ("west", inch(12))),
         ridge_direction="x", ridge_seat="bearing",
         eave_trim=EaveTrim(
             fascia=(FasciaBoard(material="spf", thickness=inch(1.5), depth=inch(7.25)),
                     FasciaBoard(material="aluminum-coil-prefinished", thickness=inch(0.019),
                                 depth=inch(8))),
             soffit_material="vinyl-soffit-vented", soffit_thickness=inch(0.25),
             soffit_vented=True,
             drip_edge=EaveDripEdge(material="aluminum-coil-prefinished")),
         eave_blocking="2x12",
         published_uplift=(
             PublishedCapacity(
                 source="Simpson Strong-Tie C-C-2024 p.288, the H/TSP table, SPF/HF half",
                 table="the eave tie; H2.5A, SPF/HF (SG 0.42), uplift 615 lbf at 160%",
                 member="H2.5A", capacity_lb=615.0, demand_lb=129.0, spacing=inch(16),
                 wind_speed_mph=115.0, exposure="B",
                 condition="rafter to the knee wall's double top plate, full published nail schedule; the nailing is not modelled here"),
             PublishedCapacity(
                 source="Simpson Strong-Tie C-C-2024 p.288, the H/TSP table, SPF/HF half",
                 table="the ridge tie; H2.5A, SPF/HF (SG 0.42), uplift 615 lbf at 160%",
                 member="H2.5A", capacity_lb=615.0, demand_lb=129.0, spacing=inch(16),
                 wind_speed_mph=115.0, exposure="B",
                 condition="rafter to the LVL ridge beam it bears on, full published nail schedule; the nailing is not modelled here"),
         )),
    # DM-S's gable over BATH 2: 12:12 on the cheek walls, its ceiling joists the ties (decision
    # 10), so a ridge board, not a beam (R802.3). Its planes stop at RF-MAIN's valleys.
    Roof(uid="0W0WDD8MXJ", tag="RF-DM-S", form=RoofForm.GABLE, pitch=Pitch(12, 12),
         bearing_refs=("W-DM-W", "W-DM-E"), assembly="CAPE_ROOF_2X12_VENTED", overhang=inch(12),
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
                 condition="rafter to the cheek wall's double top plate, full published nail schedule; the nailing is not modelled here"),
         )),
]

DORMERS = [
    Dormer(uid="7FEJZQNKW8", tag="DM-S", host_roof="RF-MAIN", roof="RF-DM-S", front_wall=("W-DM-F", "W-DM-FE"),
           cheek_walls=("W-DM-W", "W-DM-E")),
]

# The shingle installation (decisions 21-25); maker reads in notes/sources_makers.md.
# Baffle: Brentwood AccuVent ACBP11754, 1-1/2" x 14-1/2" for 16" o.c., 15.5 in2 airflow
# (brentwoodindustries.com AccuVent table). The 14.3 in2 soffit share then governs each bay:
# 2 x 14.3 = 28.6 in2 of intake per bay against 24.0 of ridge (Cape decision 20).
ROOFING = [
    RoofingStandard(
        uid="8KZRPQRWNZ", tag="ROOFING-STANDARD",
        ice_barrier_material="roof-adhered-asphalt-ht",
        starter_strip_material="asphalt-starter-strip",
        ridge_vent_material="shingle-ridge-vent",
        nail_material="roofing-nail-galvanized",
        ridge_vent_nfa_in2_per_ft=18.0,
        baffle_nfa_in2_per_bay=15.5,
        apron_wall_leg=inch(5),
        apron_roof_leg=inch(4),
        flashing_material="aluminum-coil-prefinished",
        valley_lining_material="steel-valley-24ga-prefinished",
        valley_lining_metal="galvanized_steel",
        valley_lining_thickness_in=0.0239,
        valley_lining_width=inch(24),
        valley_ice_band_width=inch(36),
        source="Owens Corning TruDefinition Duration install instructions 10014283-L (07/2026); OC Roofing Install Manual, Flashing Against Vertical Front Walls (apron legs)"),
]

# Dropped ridge in three segments, each read off TJ-9000 (07/2026) p.14, "2.0E Microllam LVL:
# Roof - Snow 115% (PLF)", span centre to centre of bearing. The demand is derived
# (structural.ridge_published_span): D 15 + S 35 psf over 14.33' of plan to the eave tails =
# 717 plf. That bounds the assembly's own weight, 11.3 psf per sloped sf = 16.0 psf in plan,
# over the 13' the ridge really carries plus 12 plf of beam: 675 plf (notes/cape_basis.md §3).
_TJ9000 = "Weyerhaeuser TJ-9000 Trus Joist Beam, Header and Column Specifier's Guide (July 2026)"
BEAMS = [
    Beam(uid="N5M3S1DQNQ", tag="BM-RIDGE-W", start_node="N-2WR", end_node="N-2RC", size="2-1.75x11.875 LVL",
         bearing_refs=("PO-RIDGE-W", "PO-RIDGE-CW"),
         published_span=PublishedSpan(
             source=_TJ9000, page="14",
             table="3-1/2\" (2-ply) x 11-7/8\" 2.0E Microllam, 12' span: 1,128 plf total (total load controls, so L/240 holds it)",
             member="2-1.75x11.875 LVL", span=ft(12), capacity_plf=1128.0,
             deflection_limit="L/240",
             condition="uniform load; lateral support at bearings and at 24\" o.c. (the rafters); min. end bearing 2.6\"")),
    Beam(uid="J5NBRA5379", tag="BM-RIDGE-C", start_node="N-2RC", end_node="N-2E2", size="2-1.75x11.875 LVL",
         bearing_refs=("PO-RIDGE-CW", "PO-RIDGE-CE"),
         published_span=PublishedSpan(
             source=_TJ9000, page="14",
             table="3-1/2\" (2-ply) x 11-7/8\" 2.0E Microllam, 14' span: 825 plf total, 734 plf at L/240",
             member="2-1.75x11.875 LVL", span=ft(14), capacity_plf=734.0,
             deflection_limit="L/240",
             condition="uniform load; the L/240 column read as the capacity; lateral support at bearings and at 24\" o.c. (the rafters); min. end bearing 2.2\"")),
    Beam(uid="MQG97X92Y8", tag="BM-RIDGE-E", start_node="N-2E2", end_node="N-2ER", size="2-1.75x11.875 LVL",
         bearing_refs=("PO-RIDGE-CE", "PO-RIDGE-E"),
         published_span=PublishedSpan(
             source=_TJ9000, page="14",
             table="3-1/2\" (2-ply) x 11-7/8\" 2.0E Microllam, 12' span: 1,128 plf total (total load controls, so L/240 holds it)",
             member="2-1.75x11.875 LVL", span=ft(12), capacity_plf=1128.0,
             deflection_limit="L/240",
             condition="uniform load; lateral support at bearings and at 24\" o.c. (the rafters); min. end bearing 2.6\"")),
]

# 6x6 DF-L No. 2 posts stand on the upper deck, up to the ridge beam's soffit: in the gables'
# 2x6 line, and cased proud of the 2x4 partitions. Each gives every segment end 2-3/4" of
# bearing. ridge_post/<tag> grades them at that grade (NDS Table 4D).
POSTS = [
    Post(uid="X8DTJD0W94", tag="PO-RIDGE-W", position=pt(inch(2.75), ft(13)), size="6x6", assembly="POST_DFL_NO2", supported_by="FS-UPPER", within_wall="W-204"),
    Post(uid="KMHQSQ5F02", tag="PO-RIDGE-CW", position=pt(ft(11, 4), ft(13)), size="6x6", assembly="POST_DFL_NO2", supported_by="FS-UPPER", within_wall="W-210"),
    Post(uid="4F3MWGXY9M", tag="PO-RIDGE-CE", position=pt(ft(24, 8), ft(13)), size="6x6", assembly="POST_DFL_NO2", supported_by="FS-UPPER", within_wall="W-212"),
    Post(uid="NF77Y1MEW9", tag="PO-RIDGE-E", position=pt(inch(429.25), ft(13)), size="6x6", assembly="POST_DFL_NO2", supported_by="FS-UPPER", within_wall="W-202"),
]
