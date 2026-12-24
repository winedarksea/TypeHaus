# haus: editable
# Two rain gardens and the front-door shrubs (decision 189, notes/rain_gardens.md).
#
# Each basin takes one house and one garage leader: 1" of rain off 870 sf of roof, 9" deep,
# 2:1 sides, native soil loosened and 3" of compost tilled in; no stone, no underdrain. The
# leaders' pipes (one shared at the back) let go on river rock at the foot of the house-side
# slope. Drifts on a 12" grid (wider for big plants); in a basin a plant stands on the slope or
# floor under it. The rim beds outside RG-FRONT are ordinary garden soil. Delete PB-RF-HUSKER or PB-RF-MOONBEAM and the rest stands.
# A bed's tag must not extend another's (a prefix match would bill it twice).
#
#   front, seen from the street (x east, y north)    back, seen from the house
#     dogwood  [rock, iris]  dogwood                    switchgrass along the far side
#     beardtongue  switchgrass   false indigo           lobelia  milkweed+sedge  turtlehead
#     bluestem  sedge, milkweed  false indigo           palm sedge  iris  palm sedge
#     aster     sedge            bluestem               Sprengel's  rock  Sprengel's
#     aster     aster  gold rush   moonbeam
from typehaus import AccentRule, GridLayout, Plant, PlantingBed, RainGarden, ft, inch, pt

RAIN_GARDENS = [
    # Between the walk and the drive: 10' off the basement, 9' off the street line.
    RainGarden(uid="WSNHQH2SSZ", tag="RG-FRONT",
               outline=(pt(inch(294), inch(-312)), pt(inch(411), inch(-312)),
                        pt(inch(411), inch(-126)), pt(inch(294), inch(-126))),
               rim_elevation=ft(-2, -6), ponding_depth=inch(9), side_slope=2.0,
               media_depth=inch(3), media="compost tilled into the loosened native soil",
               inlet_refs=("DS-SE", "DS-G-SW"), overflow_ref="daylight"),
    # 14' north of the basement, 10' past the egress well, centred on the one pipe that feeds it
    # (DS-G-NW's, with DS-NE on it).
    RainGarden(uid="NK39Y83Z5V", tag="RG-BACK",
               outline=(pt(inch(344), inch(483)), pt(inch(548), inch(483)),
                        pt(inch(548), inch(591)), pt(inch(344), inch(591))),
               rim_elevation=ft(-2, -6), ponding_depth=inch(9), side_slope=2.0,
               media_depth=inch(3), media="compost tilled into the loosened native soil",
               inlet_refs=("DS-G-NW",), overflow_ref="daylight"),
]

FRONT_PLANTS = [
    Plant(uid="G73S30G65A", tag="PL-RF-DOGWOOD-1", type_ref="PT-COS-ARCTIC", position=pt(inch(321), inch(-138))),
    Plant(uid="WWXF6WYQVA", tag="PL-RF-DOGWOOD-2", type_ref="PT-COS-ARCTIC", position=pt(inch(387), inch(-138))),
    # Floor, north to south.
    PlantingBed(uid="884B352Q1Q", tag="PB-RF-IRIS", type_ref="PT-IRI-VERS",
                outline=(pt(inch(336), inch(-168)), pt(inch(372), inch(-168)),
                         pt(inch(372), inch(-144)), pt(inch(336), inch(-144))),
                grid=GridLayout(spacing=inch(12))),
    PlantingBed(uid="QFS39SQF3M", tag="PB-RF-SWITCHGRASS", type_ref="PT-PAN-NORTHWIND",
                outline=(pt(inch(312), inch(-201)), pt(inch(393), inch(-201)),
                         pt(inch(393), inch(-168)), pt(inch(312), inch(-168))),
                grid=GridLayout(spacing=inch(27), edge_inset=inch(9))),
    PlantingBed(uid="9KMTYNEPTD", tag="PB-RF-SEDGE-N", type_ref="PT-CAR-BREVIOR",
                outline=(pt(inch(312), inch(-225)), pt(inch(393), inch(-225)),
                         pt(inch(393), inch(-201)), pt(inch(312), inch(-201))),
                grid=GridLayout(spacing=inch(12))),
    # Every other square of these three rows is a milkweed; sedge between.
    PlantingBed(uid="6EJH6SN9M9", tag="PB-RF-MILKWEED", type_ref="PT-CAR-BREVIOR",
                outline=(pt(inch(312), inch(-261)), pt(inch(393), inch(-261)),
                         pt(inch(393), inch(-225)), pt(inch(312), inch(-225))),
                grid=GridLayout(spacing=inch(12)),
                accents=AccentRule(type_refs=("PT-ASC-INCA",), every=2, a=1, b=1)),
    PlantingBed(uid="HA8PMESDS0", tag="PB-RF-SEDGE-S", type_ref="PT-CAR-BREVIOR",
                outline=(pt(inch(312), inch(-294)), pt(inch(393), inch(-294)),
                         pt(inch(393), inch(-261)), pt(inch(312), inch(-261))),
                grid=GridLayout(spacing=inch(12))),
    # Slopes: walk side, drive side, street end.
    PlantingBed(uid="3J2P88MVPJ", tag="PB-RF-GOLDRUSH-W", type_ref="PT-RUD-GOLDRUSH",
                outline=(pt(inch(294), inch(-294)), pt(inch(312), inch(-294)),
                         pt(inch(312), inch(-198)), pt(inch(294), inch(-198))),
                grid=GridLayout(spacing=inch(24), edge_inset=inch(9))),
    PlantingBed(uid="KX8YTB679V", tag="PB-RF-HUSKER", type_ref="PT-PEN-HUSKER",
                outline=(pt(inch(294), inch(-198)), pt(inch(312), inch(-198)),
                         pt(inch(312), inch(-162)), pt(inch(294), inch(-162))),
                grid=GridLayout(spacing=inch(15), edge_inset=inch(3))),
    PlantingBed(uid="FXNGRN31HH", tag="PB-RF-INDIGO", type_ref="PT-BAP-SUNDAE",
                outline=(pt(inch(393), inch(-267)), pt(inch(411), inch(-267)),
                         pt(inch(411), inch(-162)), pt(inch(393), inch(-162))),
                grid=GridLayout(spacing=inch(36), edge_inset=inch(9))),
    PlantingBed(uid="11WPGZAXJ6", tag="PB-RF-JAZZ-E", type_ref="PT-SCH-JAZZ",
                outline=(pt(inch(393), inch(-294)), pt(inch(411), inch(-294)),
                         pt(inch(411), inch(-267)), pt(inch(393), inch(-267))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="R9MXZMZ5F0", tag="PB-RF-ASTER-S", type_ref="PT-SYM-PURDOME",
                outline=(pt(inch(294), inch(-312)), pt(inch(354), inch(-312)),
                         pt(inch(354), inch(-294)), pt(inch(294), inch(-294))),
                grid=GridLayout(spacing=inch(18), edge_inset=inch(6))),
    PlantingBed(uid="P3CG538HZR", tag="PB-RF-GOLDRUSH-S", type_ref="PT-RUD-GOLDRUSH",
                outline=(pt(inch(354), inch(-312)), pt(inch(411), inch(-312)),
                         pt(inch(411), inch(-294)), pt(inch(354), inch(-294))),
                grid=GridLayout(spacing=inch(24), edge_inset=inch(9))),
    # Dry rim, outside the basin: along the walk side, and by the drive.
    PlantingBed(uid="PDH754WYA8", tag="PB-RF-ASTER-W", type_ref="PT-SYM-PURDOME",
                outline=(pt(inch(270), inch(-312)), pt(inch(294), inch(-312)),
                         pt(inch(294), inch(-258)), pt(inch(270), inch(-258))),
                grid=GridLayout(spacing=inch(18), edge_inset=inch(3))),
    PlantingBed(uid="WSZARS45BP", tag="PB-RF-JAZZ-W", type_ref="PT-SCH-JAZZ",
                outline=(pt(inch(270), inch(-258)), pt(inch(294), inch(-258)),
                         pt(inch(294), inch(-162)), pt(inch(270), inch(-162))),
                grid=GridLayout(spacing=inch(12))),
    PlantingBed(uid="VNT5RCN6SJ", tag="PB-RF-MOONBEAM", type_ref="PT-COR-MOONBEAM",
                outline=(pt(inch(357), inch(-324)), pt(inch(411), inch(-324)),
                         pt(inch(411), inch(-312)), pt(inch(357), inch(-312))),
                grid=GridLayout(spacing=inch(18), edge_inset=inch(6))),
]

BACK_PLANTS = [
    # Floor: iris at the pipe, palm sedge each side and behind.
    PlantingBed(uid="FMKKNHVST8", tag="PB-RB-IRIS", type_ref="PT-IRI-VERS",
                outline=(pt(inch(422), inch(501)), pt(inch(470), inch(501)),
                         pt(inch(470), inch(525)), pt(inch(422), inch(525))),
                grid=GridLayout(spacing=inch(12))),
    PlantingBed(uid="G4V7Q00G1H", tag="PB-RB-PALM-SW", type_ref="PT-CAR-MUSK",
                outline=(pt(inch(362), inch(501)), pt(inch(422), inch(501)),
                         pt(inch(422), inch(525)), pt(inch(362), inch(525))),
                grid=GridLayout(spacing=inch(12))),
    PlantingBed(uid="Q8Y1CS1TKP", tag="PB-RB-PALM-SE", type_ref="PT-CAR-MUSK",
                outline=(pt(inch(470), inch(501)), pt(inch(530), inch(501)),
                         pt(inch(530), inch(525)), pt(inch(470), inch(525))),
                grid=GridLayout(spacing=inch(12))),
    PlantingBed(uid="Z4YWMCGJJG", tag="PB-RB-LOBELIA", type_ref="PT-LOB-SIPH",
                outline=(pt(inch(362), inch(525)), pt(inch(410), inch(525)),
                         pt(inch(410), inch(561)), pt(inch(362), inch(561))),
                grid=GridLayout(spacing=inch(12))),
    PlantingBed(uid="JV5NFT756C", tag="PB-RB-MILKWEED", type_ref="PT-CAR-MUSK",
                outline=(pt(inch(410), inch(525)), pt(inch(482), inch(525)),
                         pt(inch(482), inch(561)), pt(inch(410), inch(561))),
                grid=GridLayout(spacing=inch(12)),
                accents=AccentRule(type_refs=("PT-ASC-INCA",), every=2, a=1, b=1)),
    PlantingBed(uid="10F5WQ62CT", tag="PB-RB-TURTLEHEAD", type_ref="PT-CHE-HOTLIPS",
                outline=(pt(inch(482), inch(525)), pt(inch(530), inch(525)),
                         pt(inch(530), inch(573)), pt(inch(482), inch(573))),
                grid=GridLayout(spacing=inch(16), edge_inset=inch(6))),
    PlantingBed(uid="394REVRN6P", tag="PB-RB-PALM-N", type_ref="PT-CAR-MUSK",
                outline=(pt(inch(362), inch(561)), pt(inch(482), inch(561)),
                         pt(inch(482), inch(573)), pt(inch(362), inch(573))),
                grid=GridLayout(spacing=inch(12))),
    # Slopes: house side (2' left open over the pipe), ends, then the far side.
    PlantingBed(uid="C5RSBFX54Z", tag="PB-RB-SPRENGEL-SW", type_ref="PT-CAR-SPREN",
                outline=(pt(inch(362), inch(483)), pt(inch(434), inch(483)),
                         pt(inch(434), inch(501)), pt(inch(362), inch(501))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="A1SYHJBJ38", tag="PB-RB-SPRENGEL-SE", type_ref="PT-CAR-SPREN",
                outline=(pt(inch(458), inch(483)), pt(inch(530), inch(483)),
                         pt(inch(530), inch(501)), pt(inch(458), inch(501))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="DZ2VB92XY1", tag="PB-RB-TONGUE-W", type_ref="PT-PEN-DIGIT",
                outline=(pt(inch(344), inch(519)), pt(inch(362), inch(519)),
                         pt(inch(362), inch(555)), pt(inch(344), inch(555))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="4Z3KVN5BBZ", tag="PB-RB-TONGUE-E", type_ref="PT-PEN-DIGIT",
                outline=(pt(inch(530), inch(519)), pt(inch(548), inch(519)),
                         pt(inch(548), inch(555)), pt(inch(530), inch(555))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="QSJ0WNRFMA", tag="PB-RB-SPRENGEL-W", type_ref="PT-CAR-SPREN",
                outline=(pt(inch(344), inch(555)), pt(inch(362), inch(555)),
                         pt(inch(362), inch(591)), pt(inch(344), inch(591))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="0EJCDBKEAB", tag="PB-RB-SPRENGEL-E", type_ref="PT-CAR-SPREN",
                outline=(pt(inch(530), inch(555)), pt(inch(548), inch(555)),
                         pt(inch(548), inch(591)), pt(inch(530), inch(591))),
                grid=GridLayout(spacing=inch(12), edge_inset=inch(3))),
    PlantingBed(uid="HJEP70H3X2", tag="PB-RB-SWITCHGRASS", type_ref="PT-PAN-NORTHWIND",
                outline=(pt(inch(371), inch(573)), pt(inch(521), inch(573)),
                         pt(inch(521), inch(591)), pt(inch(371), inch(591))),
                grid=GridLayout(spacing=inch(30), edge_inset=inch(9))),
]

# Three on one line, 2'-0" off the wall. DOOR-W and DOOR-E stand evenly about the door. DOOR-W and
# COURT-E are a pair, evenly between the patio wall and the stoop; the line keeps COURT-E clear of
# the open gate. The gas meter takes the room for a second one on the right.
DOOR_SHRUBS = [
    Plant(uid="8FV17TERQW", tag="PL-DOOR-W", type_ref="PT-ARO-LOWMOUND", position=pt(inch(168), inch(-24))),
    Plant(uid="37RJPVCV88", tag="PL-DOOR-E", type_ref="PT-ARO-LOWMOUND", position=pt(inch(264), inch(-24))),
]

# Red-twig dogwood round the sunken patio (plan/court.py): three west, an unbroken three south.
# East, by the house, a low chokeberry, paired with PL-DOOR-W, leaves the gate its swing. They
# screen the drop; they are not a guard.
COURT_SHRUBS = [
    Plant(uid="7RQK074TCJ", tag="PL-COURT-W1", type_ref="PT-COS-ARCTIC", position=pt(inch(-24), inch(-18))),
    Plant(uid="969P9SHRAD", tag="PL-COURT-W2", type_ref="PT-COS-ARCTIC", position=pt(inch(-24), inch(-50))),
    Plant(uid="4G6Y5MSG17", tag="PL-COURT-W3", type_ref="PT-COS-ARCTIC", position=pt(inch(-24), inch(-82))),
    Plant(uid="734GYEAFRE", tag="PL-COURT-S1", type_ref="PT-COS-ARCTIC", position=pt(inch(12), inch(-110))),
    Plant(uid="JKHMZVE707", tag="PL-COURT-S2", type_ref="PT-COS-ARCTIC", position=pt(inch(54), inch(-110))),
    Plant(uid="214RSEEDCK", tag="PL-COURT-S3", type_ref="PT-COS-ARCTIC", position=pt(inch(96), inch(-110))),
    Plant(uid="GN6C6937JG", tag="PL-COURT-E", type_ref="PT-ARO-LOWMOUND", position=pt(inch(138), inch(-24))),
]
