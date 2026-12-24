# Rain gardens RG-FRONT and RG-BACK: sizing, planting and care

**House:** starter
**Elements:** `plan/landscape.py` (basins, beds, door shrubs), the four leaders in
`plan/exterior.py` and `plan/storeys/garage.py`, the service lines in `plan/site.py`.
**Written:** 2026-12-23, by hand from the authored geometry (decision 189).
**Oracle for:** `drainage.rain_garden_capacity`, `drainage.infiltration_setback` and
`drainage.leader_extension_fall`; pinned by `test_starter_roof.py`.

> **Test the soil before digging.** Nothing here proves the ground drains. The basin must empty
> within 48 hours (§4). Call Gopher State One Call (811) first, and confirm the front garden's
> 9'-0" to the street lot line with the city (§5).

Each garden takes one house downspout and one garage downspout, and holds the first inch of
rain. The front is in sun. The back is in the house's shade from about September to April and in
full sun in June and July, so its plants must take both.

## 1. Roof area, plan view with overhangs

| roof half | working | sf | to |
|---|---|---|---|
| RF-MAIN south / north | 38 x 15 | 570 | DS-SE / DS-NE |
| RF-GARAGE south / north | 25 x 12 | 300 | DS-G-SW / DS-G-NW |
| **per garden** | | **870** | |

The dormer sheds onto RF-MAIN's south half and is already inside it.

## 2. Water to hold: 1" of rain on the roof and on the basin itself

| | roof, 870 / 12 | basin, rim area / 12 | needs |
|---|---|---|---|
| RG-FRONT | 72.5 cf | 151.1 / 12 = 12.6 | **85.1 cf** |
| RG-BACK | 72.5 cf | 153.0 / 12 = 12.75 | **85.25 cf** |

## 3. The basins

Rim at -2'-6", floor at -3'-3": 9" deep. Sides 2:1, so the floor is the rim inset 18" and the
mid-depth is the rim inset 9". V = h/6 (top + 4 mid + floor).

| | rim | top | mid | floor | holds |
|---|---|---|---|---|---|
| RG-FRONT | 9'-9" x 15'-6" | 151.1 | 8.25 x 14 = 115.5 | 6.75 x 12.5 = 84.4 | 0.125 x 697.5 = **87.2 cf** |
| RG-BACK | 17'-0" x 9'-0" | 153.0 | 15.5 x 7.5 = 116.25 | 14 x 6 = 84.0 | 0.125 x 702 = **87.75 cf** |

The margins are 2.1 and 2.5 cf, so neither can shrink at 1" of rain.

**Dig and fill.** Dig 12", loosen the bottom, till in 3" of compost, and finish 9" deep with a
level floor. Compost over the rim area: 37.8 + 38.25 = 76 cf, **2.8 cy** for both. Use the soil that
is there: no stone layer, no engineered mix, no underdrain. Never add a little sand to clay; it
drains worse. A bigger storm leaves over the rim to the lawn, so keep the rim level and its low
side away from the house.

## 4. Drainage: unproven until a test

9" in 48 h needs **9 / 48 = 0.19 in/hr**.

| soil (Minnesota Stormwater Manual) | in/hr | 9" gone in | |
|---|---|---|---|
| loam, silt loam | 0.3 | 30 h | works |
| silt | 0.2 | 45 h | just works |
| clay loam | 0.06 | 150 h | does not |

Dig a 10" test hole where each basin will go, fill it, let it drain, fill it again and time the
drop. Slower than 0.19: go shallower and larger, never deeper. Guides differ on the limit:
Wisconsin and Nebraska stop at 8", the University of Minnesota allows 4 to 10".

## 5. Clearances

| | RG-FRONT | RG-BACK | wanted |
|---|---|---|---|
| basement wall | 10.0' | 13.8' | 10' |
| garage stem | 16.8' | 13.9' | 10' |
| nearest lot line | **9.0' (street)** | 20.8' | 10', advised |

The street line reports UNKNOWN, not FAIL: the 10' is the Manual's advice.

**Buried lines by the front garden** (`plan/site.py`; each now ends where the house takes it).
Sewer x = 22'-3", about 8' down; gas 21'-3"; power 36'-7"; water 14'-4". The rim runs
24'-6" to 34'-3", so each clears the basin by 2' or more. The narrow rim bed on the walk side
comes within 15" of the gas line and 3" of the sewer: plant it with a hand trowel.
Minn. Stat. 216D.01 counts powered digging, gardening 12" or deeper and shrub planting 18" or
deeper as excavation. The basins are excavation; the shrub holes (about 10") are not.

## 6. Downspouts and pipes (4" SDR 35)

| leader | run | invert | slope | least cover |
|---|---|---|---|---|
| DS-SE | 13.2' | -35 1/2" to -39" | 2.2% | 4" |
| DS-G-SW | 18.2' | -35 1/2" to -39" | 1.6% | 4" |
| DS-NE | 2.2' | -35 1/4" to -35 3/4" | 1.9% | 7" |
| DS-G-NW | 15.5' | -35 3/4" to -39" | 1.8% | 3 1/2" |

All beat 1/8" a foot (1.04%). Total 49 LF, plus four risers. **The back has one pipe.** DS-NE's runs
26" east along the wall and joins DS-G-NW's at a wye under that leader; from there it goes straight
north, 16" east of the heat pump pad. It carries 870 sf: at 8 in/hr, 870 x 8/12 / 3600 = 0.16 cfs,
or 72 gpm, against about 130 gpm for a full 4" pipe at 1.8% (Manning, n = 0.011). The heat pump
stands 10 1/2" off DS-NE for its air. Both front pipes cross over the buried power line about 6'
off the house: dig there by hand.

The pipes are shallow because the basin is only 9" deep: they land on its floor, so they cannot go
lower. That is fine under lawn, but keep vehicles and tillers off them. Each opens onto river rock
at the foot of the side slope, with no pop-up emitter to freeze shut. If a pipe ices up, the water
spills at the downspout's foot.

## 7. Planting plan

Stake the garden's **south-west rim corner** and measure from it, east then north. The front's is
the corner by the street and the walk; the back's is the one nearest the house on the west. Set
one plant at each crossing of the two lists. A minus is outside the rim, on ordinary soil.

### Front: 97 plants

| plant | no. | feet east | feet north | where |
|---|---|---|---|---|
| Red-twig dogwood 'Arctic Fire Red' | 2 | 2'-3", 7'-9" | 14'-6" | slope by the house, each side of the pipes |
| Blue flag iris | 6 | 4', 5', 6' | 12'-6", 13'-6" | below the pipe outlets, the wettest spot |
| Switchgrass 'Northwind' | 3 | 2'-8", 4'-11", 7'-2" | 10'-9" | floor |
| Plains oval sedge | 12 | 2'-4", then every 12" to 7'-4" | 7'-9", 8'-9" | floor |
| Swamp milkweed and plains oval sedge, alternating | 9 + 9 | 2'-4", then every 12" to 7'-4" | 4'-9", 5'-9", 6'-9" | floor |
| Plains oval sedge | 12 | 2'-4", then every 12" to 7'-4" | 2'-4", 3'-4" | floor |
| Black-eyed Susan 'American Gold Rush' | 4 | 0'-9" | 2'-6", 4'-6", 6'-6", 8'-6" | walk slope |
| Beardtongue 'Husker Red' (optional) | 3 | 0'-9" | 9'-9", 11'-0", 12'-3" | walk slope |
| False indigo 'Blueberry Sundae' | 3 | 9'-0" | 5'-2", 8'-2", 11'-2" | drive slope |
| Little bluestem 'Jazz' | 4 | 8'-6", 9'-6" | 2'-2", 3'-2" | drive slope |
| Aster 'Purple Dome' | 3 | 1'-0", 2'-6", 4'-0" | 0'-9" | street slope |
| Black-eyed Susan 'American Gold Rush' | 2 | 6'-4", 8'-4" | 0'-9" | street slope |
| Aster 'Purple Dome' | 6 | -1'-9", -0'-3" | 0'-9", 2'-3", 3'-9" | walk-side rim |
| Little bluestem 'Jazz' | 16 | -1'-6", -0'-6" | 5', then every 12" to 12' | walk-side rim |
| Coreopsis 'Moonbeam' (optional) | 3 | 6'-0", 7'-6", 9'-0" | -0'-6" | street rim |

Totals: sedge 33, 'Jazz' 20, milkweed 9, aster 9, iris 6, 'Gold Rush' 6, and 3 each of
switchgrass, 'Husker Red', false indigo and 'Moonbeam', with 2 dogwoods.

### Back: 130 plants

| plant | no. | feet east | feet north | where |
|---|---|---|---|---|
| Sprengel's sedge | 12 + 12 | 2', then every 12" to 7'; 10', then every 12" to 15' | 0'-3", 1'-3" | slope by the house, each side of the pipe |
| Blue flag iris | 8 | 7', 8', 9', 10' | 2', 3' | at the pipe outlet |
| Palm sedge | 10 + 10 | 2', then every 12" to 6'; 11', then every 12" to 15' | 2', 3' | floor, each side of the iris |
| Great blue lobelia | 12 | 2', 3', 4', 5' | 4', 5', 6' | floor, west |
| Swamp milkweed and palm sedge, alternating | 9 + 9 | 6', then every 12" to 11' | 4', 5', 6' | floor, middle |
| Turtlehead 'Hot Lips' | 9 | 12'-2", 13'-6", 14'-10" | 4'-2", 5'-6", 6'-10" | floor, east |
| Palm sedge | 10 | 2', then every 12" to 11' | 7' | floor, far side |
| Foxglove beardtongue | 6 + 6 | 0'-3", 1'-3" and 15'-9", 16'-9" | 3'-6", 4'-6", 5'-6" | both end slopes |
| Sprengel's sedge | 6 + 6 | 0'-3", 1'-3" and 15'-9", 16'-9" | 6'-6", 7'-6", 8'-6" | both end slopes |
| Switchgrass 'Northwind' | 5 | 3'-6", then every 2'-6" to 13'-6" | 8'-3" | far slope |

Totals: palm sedge 39, Sprengel's sedge 36, lobelia 12, beardtongue 12, milkweed 9,
turtlehead 9, iris 8, switchgrass 5.

### Front door

One 'Low Scape Mound' chokeberry each side of the stoop, 14'-0" and 22'-0" east of the house's
south-west corner and 2'-6" off the wall. White flowers in spring, dark berries, red in fall. Keep
the east one clipped clear of the gas meter.

### What flowers when

| | front | back |
|---|---|---|
| late May to June | false indigo, iris (violet); dogwood, 'Husker Red' (white) | iris (violet), beardtongue (white) |
| July | milkweed (pink), 'Moonbeam' (yellow) | milkweed (pink), lobelia (blue) |
| August | 'Gold Rush' (gold) | lobelia (blue), turtlehead (pink) |
| September to October | aster (violet), 'Gold Rush', grass seed heads | turtlehead, switchgrass seed heads |
| winter | red dogwood stems, tan switchgrass | tan switchgrass |

### Swaps

- **Back gets under 5 hours of sun in summer:** river oats for 'Northwind'. It self-seeds hard and
  may winter-kill, so cut the heads before they drop.
- **'Jazz' is not sold locally:** 'Standing Ovation'. Sources disagree on whether 'Jazz' is hardy in
  zone 4b.
- **Front floor stays wet:** fox sedge for plains oval sedge.
- **Strictly Minnesota-native:** white turtlehead for 'Hot Lips'.
- **Simpler:** leave out 'Husker Red' or 'Moonbeam'. Put 'Jazz' in the gap.

Left out on purpose: Canada goldenrod, Canada anemone, obedient plant, cup plant and big bluestem
take over a small bed. Joe Pye and the asters 'October Skies' and 'Raydon's Favorite' grew 3' to
5' wide in Chicago's trials.

## 8. Care

Plant from late May through June, or by mid-September. Cut a spade edge and mow a 2' strip all
round: a neat edge is what tells a passer-by the garden is meant.

| when | do |
|---|---|
| first 2 to 3 weeks | water every other day |
| year 1 | about 1" of water a week until frost; weed every 1 to 2 weeks; keep 2" of shredded hardwood mulch, off the outlets |
| year 2 | water in dry spells; weed monthly; fill the gaps; top up the mulch |
| year 3 on | cut everything but the shrubs to 8" to 18" each April; weed about three times a year (Memorial Day, July 4, Labor Day); clear silt off the outlets |
| dogwoods, each early spring | cut the oldest third of the stems to the ground, which keeps them red; pull suckers near the pipe outlets |
| chokeberries | prune right after flowering, only if needed |

No fertilizer. Pile drive snow on the garage side, not in the garden.

## 9. Known limits

- **Drainage is untested** (§4). It is the one thing that can sink the design.
- **The sump pump** (SM-RADON) lets go on the lawn at x = 15', about 14' west of the back garden. If
  the lawn carries that water to the basin, it is not in §2.
- **Gas meter:** at x = 24'-9 3/4" it is about 3'-2" from the electric meter's edge. CenterPoint asks
  for 3' clear all round; confirm with the local utility.
- **The dogwoods stand about 2'-4" from the pipe outlets**, so the yearly sucker pull matters.
- **Dogwood and road salt:** sources disagree.
- **False indigo** wants drained soil, so it stays on the slope. It takes about three years to fill
  in, and its size is the grower's figure.
- **'Moonbeam'** is an eastern US native, not a prairie plant.
- **No source trialled these plants in this wet-then-dry cycle.** Counts and positions are design
  judgment.

## Sources (read 2026-12-23)

Items marked * were seen only as a search excerpt.

- Sizing and soil: UMN Extension, https://extension.umn.edu/landscape-design/rain-gardens;
  Wisconsin DNR 1009,
  https://dnr.wisconsin.gov/sites/default/files/topic/Stormwater/1009RainGarden.pdf;
  Nebraska G1758, https://extensionpubs.unl.edu/publication/g1758/2007/pdf/view/g1758-2007.pdf;
  Minnesota Stormwater Manual,
  https://stormwater.pca.state.mn.us/index.php/Design_infiltration_rates and
  https://stormwater.pca.state.mn.us/minimum_setback_requirements; sand in clay*, Missouri
  Botanical Garden rainscaping guide.
- Digging law: https://www.revisor.mn.gov/statutes/cite/216D.01 and /216D.04.
- Trials: Chicago Botanic Garden grasses,
  https://www.chicagobotanic.org/sites/default/files/pdf/plantevaluation/no43_ornamental_grasses.pdf;
  asters, https://chicagobotanic.org/downloads/planteval_notes/no36_asters.pdf; Joe Pye,
  https://www.chicagobotanic.org/downloads/planteval_notes/no37_joepyeweed.pdf.
- Plants: Prairie Moon Nursery (sedges, milkweed, lobelia, beardtongue); Minnesota Wildflowers;
  Clemson HGIC (iris); Proven Winners and UMN Extension (dogwood, chokeberry). Each type's own
  source is on its row in `library/plants.py`.
- Sun for 'Northwind' (5 hours):
  https://friendsofeloisebutler.org/pages/seasonal/ornamentalgrass.html.
- Care: BWSR Lawns to Legumes care guide,
  https://bwsr.state.mn.us/sites/default/files/2022-08/Care%20Guide%20for%20Lawns%20to%20Legumes%20Plantings%202022.pdf;
  Rice Creek Watershed District,
  https://www.ricecreek.org/wp-content/uploads/document-library/RCWD-Comprehensive-Rain-Garden-Guide.pdf.
- Meter clearance:
  https://www.centerpointenergy.com/en-us/for-business/industry/builders-developers/gas-meter-installation.
- Slope: IRC 2018 Table P3005.3.
