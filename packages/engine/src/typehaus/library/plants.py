"""Shared plant catalog: Minnesota rain-garden and foundation plants (decision #189).

Illustrative and unpriced, like every ``PlantType``. Sizes are what the named source prints
(read 2026-12-23), or "typical". ``habit`` names the species' 3D shape
(``resolve/plant_habits``); the foliage, bloom, stem and fruit materials are its colours.
"""

from __future__ import annotations

from typehaus.model import Material, PlantType
from typehaus.quantities import inch

_TYPICAL = "typical nursery size; confirm with the supplier"
_CBG_ASTER = "https://chicagobotanic.org/downloads/planteval_notes/no36_asters.pdf"


def _color(tag: str, name: str, color: str) -> Material:
    return Material(tag=tag, name=name, color=color,
                    source="illustrative foliage colour for the 3D planting")


# --- colours: the five types catlin planted first ---------------------------------------------
BLUESTEM_JAZZ_FOLIAGE = _color("bluestem-jazz-foliage",
                               "Little bluestem 'Jazz' foliage, blue-green", "#7d9a8c")
BLUESTEM_JAZZ_SEED = _color("bluestem-jazz-seed", "Little bluestem 'Jazz' seed heads, bronze",
                            "#a8744a")
COREOPSIS_MOONBEAM_FOLIAGE = _color("coreopsis-moonbeam-foliage",
                                    "Coreopsis foliage with pale-yellow bloom", "#c9c96a")
COREOPSIS_MOONBEAM_BLOOM = _color("coreopsis-moonbeam-bloom",
                                  "Coreopsis 'Moonbeam' bloom, pale yellow", "#efe08a")
SWITCHGRASS_NORTHWIND_FOLIAGE = _color("switchgrass-northwind-foliage",
                                       "Switchgrass 'Northwind' foliage, olive to blue-green",
                                       "#62805a")
SWITCHGRASS_NORTHWIND_SEED = _color("switchgrass-northwind-seed",
                                    "Switchgrass 'Northwind' seed heads, golden beige",
                                    "#c4a878")
IRIS_FOLIAGE = _color("iris-foliage", "Blue flag iris foliage, grey-green", "#6f8f78")
IRIS_BLOOM = _color("iris-bloom", "Blue flag iris bloom, blue-violet", "#6c5fb0")
MILKWEED_FOLIAGE = _color("milkweed-foliage", "Swamp milkweed, dark green with pink bloom",
                          "#6d7f4a")
MILKWEED_BLOOM = _color("milkweed-bloom", "Swamp milkweed bloom, pink", "#d77fa0")

PLANT_MATERIALS = (
    BLUESTEM_JAZZ_FOLIAGE, BLUESTEM_JAZZ_SEED, COREOPSIS_MOONBEAM_FOLIAGE,
    COREOPSIS_MOONBEAM_BLOOM, SWITCHGRASS_NORTHWIND_FOLIAGE, SWITCHGRASS_NORTHWIND_SEED,
    IRIS_FOLIAGE, IRIS_BLOOM, MILKWEED_FOLIAGE, MILKWEED_BLOOM,
    _color("oval-sedge-foliage", "Plains oval sedge foliage, fresh green", "#7f9c52"),
    _color("oval-sedge-seed", "Plains oval sedge seed heads, tan-green", "#b7a56a"),
    _color("palm-sedge-foliage", "Palm sedge foliage, bright green", "#79a148"),
    _color("palm-sedge-seed", "Palm sedge seed heads, straw", "#bda566"),
    _color("sprengel-sedge-foliage", "Sprengel's sedge foliage, mid green", "#6c9150"),
    _color("sprengel-sedge-seed", "Sprengel's sedge seed heads, pale straw", "#cdb87c"),
    _color("baptisia-foliage", "False indigo foliage, blue-green", "#6f9383"),
    _color("baptisia-sundae-bloom", "False indigo 'Blueberry Sundae' bloom, violet-blue",
           "#5b55b8"),
    _color("beardtongue-foliage", "Foxglove beardtongue foliage, mid green", "#6a8d4c"),
    _color("beardtongue-bloom", "Foxglove beardtongue bloom, white", "#f3f0f2"),
    _color("husker-red-foliage", "Beardtongue 'Husker Red' foliage, maroon-green", "#7a4f52"),
    _color("lobelia-foliage", "Great blue lobelia foliage, light green", "#789a50"),
    _color("lobelia-bloom", "Great blue lobelia bloom, blue", "#4f6fd0"),
    _color("turtlehead-foliage", "Turtlehead foliage, dark green", "#4f7a4a"),
    _color("turtlehead-hot-lips-bloom", "Turtlehead 'Hot Lips' bloom, rose pink", "#dc6a9c"),
    _color("rudbeckia-foliage", "Black-eyed Susan foliage, grey-green", "#6c8a55"),
    _color("rudbeckia-gold-bloom", "Rudbeckia 'American Gold Rush' bloom, gold", "#f2b51d"),
    _color("rudbeckia-cone", "Rudbeckia cone, dark brown", "#4a3226"),
    _color("aster-foliage", "New England aster foliage, mid green", "#5f8450"),
    _color("aster-purple-dome-bloom", "Aster 'Purple Dome' bloom, violet", "#7a4fc0"),
    _color("aster-disc", "Aster disc, yellow", "#e6b93a"),
    _color("dogwood-foliage", "Red-osier dogwood foliage, mid green", "#6b9150"),
    _color("dogwood-stem-red", "Dogwood 'Arctic Fire Red' stem, red", "#c22f2c"),
    _color("dogwood-bloom", "Red-osier dogwood bloom, creamy white", "#f2efe0"),
    _color("chokeberry-foliage", "Black chokeberry foliage, glossy dark green", "#447038"),
    _color("chokeberry-bloom", "Black chokeberry bloom, white", "#f6f3f0"),
    _color("chokeberry-fruit", "Black chokeberry fruit, purple-black", "#3a2740"),
    _color("chokeberry-bark", "Black chokeberry bark, grey-brown", "#6d5b4c"),
)

# --- grasses and sedges ------------------------------------------------------------------------
PT_SCH_JAZZ = PlantType(
    tag="PT-SCH-JAZZ", botanical_name="Schizachyrium scoparium", cultivar="Jazz",
    common_name="little bluestem", form="grass", mature_height=inch(30), mature_spread=inch(18),
    foliage_material="bluestem-jazz-foliage", bloom_material="bluestem-jazz-seed",
    bloom="blue-green summer, burgundy-bronze autumn",
    source=("https://www.missouribotanicalgarden.org/PlantFinder/"
            "PlantFinderDetails.aspx?taxonid=299967&isprofile=0&pt=11 "
            "(24-30 in x 12-18 in, upright, does not flop)"))
PT_PAN_NORTHWIND = PlantType(
    tag="PT-PAN-NORTHWIND", botanical_name="Panicum virgatum", cultivar="Northwind",
    common_name="switchgrass", form="grass", habit="northwind-switchgrass",
    mature_height=inch(60), mature_spread=inch(36),
    foliage_material="switchgrass-northwind-foliage",
    bloom_material="switchgrass-northwind-seed",
    bloom="golden seed heads, late summer; yellow-beige in fall, holds in winter",
    source=("http://pw.waltersgardens.com/variety.php?ID=PANNO "
            "(4-6 ft x 2-3 ft, rigidly upright clump)"))
PT_CAR_BREVIOR = PlantType(
    tag="PT-CAR-BREVIOR", botanical_name="Carex brevior", common_name="plains oval sedge",
    form="grass", habit="oval-sedge", mature_height=inch(24), mature_spread=inch(15),
    foliage_material="oval-sedge-foliage", bloom_material="oval-sedge-seed",
    bloom="small oval seed heads, June-July",
    source="https://www.prairiemoon.com/carex-brevior-plains-oval-sedge (~2 ft; spread typical)")
PT_CAR_MUSK = PlantType(
    tag="PT-CAR-MUSK", botanical_name="Carex muskingumensis", common_name="palm sedge",
    form="grass", habit="palm-sedge", mature_height=inch(30), mature_spread=inch(24),
    foliage_material="palm-sedge-foliage", bloom_material="palm-sedge-seed",
    bloom="narrow seed heads, June-July; yellow in fall",
    source=("https://www.prairiemoon.com/carex-muskingumensis-palm-sedge "
            "(2-3 ft; slow rhizomes, to 36 in wide in time)"))
PT_CAR_SPREN = PlantType(
    tag="PT-CAR-SPREN", botanical_name="Carex sprengelii", common_name="Sprengel's sedge",
    form="grass", habit="sprengel-sedge", mature_height=inch(30), mature_spread=inch(18),
    foliage_material="sprengel-sedge-foliage", bloom_material="sprengel-sedge-seed",
    bloom="arching, drooping seed heads, May-July",
    source=("https://minnesotawildflowers.info/grass-sedge-rush/sprengels-sedge "
            "(1-3 ft; spread typical)"))

# --- flowers -----------------------------------------------------------------------------------
PT_IRI_VERS = PlantType(
    tag="PT-IRI-VERS", botanical_name="Iris versicolor", common_name="blue flag iris",
    form="perennial", habit="blue-flag-iris", mature_height=inch(30), mature_spread=inch(18),
    foliage_material="iris-foliage", bloom_material="iris-bloom", bloom="blue-violet, May-June",
    source=_TYPICAL)
PT_BAP_SUNDAE = PlantType(
    tag="PT-BAP-SUNDAE", botanical_name="Baptisia", cultivar="Blueberry Sundae",
    common_name="false indigo", form="perennial", habit="false-indigo",
    mature_height=inch(36), mature_spread=inch(36), foliage_material="baptisia-foliage",
    bloom_material="baptisia-sundae-bloom", bloom="violet-blue spikes, late May-June",
    source=("https://www.chicagobotanic.org/sites/default/files/pdf/plantinfo/"
            "baptisia_fine_gardening2017.pdf (the size is the grower's: 36 x 30-36 in; "
            "about 3 years to fill)"))
PT_PEN_DIGIT = PlantType(
    tag="PT-PEN-DIGIT", botanical_name="Penstemon digitalis",
    common_name="foxglove beardtongue", form="perennial", habit="beardtongue",
    mature_height=inch(36), mature_spread=inch(18), foliage_material="beardtongue-foliage",
    bloom_material="beardtongue-bloom", bloom="white bells, June-July",
    source=("https://www.prairiemoon.com/penstemon-digitalis-foxglove-beardtongue "
            "(3-4 ft; spread typical)"))
PT_PEN_HUSKER = PlantType(
    tag="PT-PEN-HUSKER", botanical_name="Penstemon digitalis", cultivar="Husker Red",
    common_name="foxglove beardtongue", form="perennial", habit="beardtongue",
    mature_height=inch(30), mature_spread=inch(24), foliage_material="husker-red-foliage",
    bloom_material="beardtongue-bloom", bloom="white, May-June; maroon spring foliage",
    source=("https://hort.extension.wisc.edu/articles/husker-red-foxglove-beardtongue-"
            "penstemon-digitalis-husker-red/ (2-3 ft x 2 ft)"))
PT_LOB_SIPH = PlantType(
    tag="PT-LOB-SIPH", botanical_name="Lobelia siphilitica", common_name="great blue lobelia",
    form="perennial", habit="blue-lobelia", mature_height=inch(30), mature_spread=inch(15),
    foliage_material="lobelia-foliage", bloom_material="lobelia-bloom",
    bloom="blue spikes, July-September; short-lived, self-sows",
    source=("https://www.prairiemoon.com/lobelia-siphilitica-great-blue-lobelia "
            "(2-3 ft; spread typical)"))
PT_CHE_HOTLIPS = PlantType(
    tag="PT-CHE-HOTLIPS", botanical_name="Chelone lyonii", cultivar="Hot Lips",
    common_name="turtlehead", form="perennial", habit="turtlehead", mature_height=inch(30),
    mature_spread=inch(24), foliage_material="turtlehead-foliage",
    bloom_material="turtlehead-hot-lips-bloom", bloom="pink, August-September",
    source="https://gertens.com/hot-lips-turtlehead (to 3 ft; spread typical)")
PT_ASC_INCA = PlantType(
    tag="PT-ASC-INCA", botanical_name="Asclepias incarnata", common_name="swamp milkweed",
    form="perennial", habit="swamp-milkweed", mature_height=inch(48), mature_spread=inch(24),
    foliage_material="milkweed-foliage", bloom_material="milkweed-bloom",
    bloom="pink, July-August", source=_TYPICAL)
PT_COR_MOONBEAM = PlantType(
    tag="PT-COR-MOONBEAM", botanical_name="Coreopsis verticillata", cultivar="Moonbeam",
    common_name="threadleaf coreopsis", form="perennial", mature_height=inch(18),
    mature_spread=inch(24), foliage_material="coreopsis-moonbeam-foliage",
    bloom_material="coreopsis-moonbeam-bloom", bloom="pale yellow, June-September",
    source=("https://www.northcreeknurseries.com/plant-name/"
            "Coreopsis-verticillata-Moonbeam (18 in mound, rhizomatous to ~24 in: "
            "divide every 3-4 years to hold the grid)"))
PT_RUD_GOLDRUSH = PlantType(
    tag="PT-RUD-GOLDRUSH", botanical_name="Rudbeckia", cultivar="American Gold Rush",
    common_name="black-eyed Susan", form="perennial", habit="black-eyed-susan",
    mature_height=inch(24), mature_spread=inch(30), foliage_material="rudbeckia-foliage",
    bloom_material="rudbeckia-gold-bloom", fruit_material="rudbeckia-cone",
    bloom="gold, late July-September; dark seed heads in winter",
    source="https://northerngardener.org/?p=20153 (22-26 in x 24-36 in)")
PT_SYM_PURDOME = PlantType(
    tag="PT-SYM-PURDOME", botanical_name="Symphyotrichum novae-angliae", cultivar="Purple Dome",
    common_name="New England aster", form="perennial", habit="dome-aster",
    mature_height=inch(18), mature_spread=inch(24), foliage_material="aster-foliage",
    bloom_material="aster-purple-dome-bloom", fruit_material="aster-disc",
    bloom="violet, September-October", source=f"{_CBG_ASTER} (16 x 24 in in trial)")

# --- shrubs ------------------------------------------------------------------------------------
PT_COS_ARCTIC = PlantType(
    tag="PT-COS-ARCTIC", botanical_name="Cornus sericea", cultivar="Farrow (Arctic Fire Red)",
    common_name="red-osier dogwood", form="shrub", habit="redtwig-dogwood",
    mature_height=inch(48), mature_spread=inch(48), foliage_material="dogwood-foliage",
    bloom_material="dogwood-bloom", stem_material="dogwood-stem-red",
    bloom="white, May-June; red stems all winter",
    source=("https://www.provenwinners.com/plants/cornus/"
            "arctic-fire-red-osier-dogwood-cornus-stolonifera (3-5 ft each way)"))
PT_ARO_LOWMOUND = PlantType(
    tag="PT-ARO-LOWMOUND", botanical_name="Aronia melanocarpa", cultivar="Low Scape Mound",
    common_name="black chokeberry", form="shrub", habit="mound-chokeberry",
    mature_height=inch(24), mature_spread=inch(30), foliage_material="chokeberry-foliage",
    bloom_material="chokeberry-bloom", stem_material="chokeberry-bark",
    fruit_material="chokeberry-fruit",
    bloom="white, spring; purple-black berries; bright red in fall",
    source=("https://www.provenwinners.com/plants/aronia/"
            "low-scape-mound-aronia-melanocarpa (18-36 in each way)"))

PLANT_TYPES = (
    PT_SCH_JAZZ, PT_PAN_NORTHWIND, PT_CAR_BREVIOR, PT_CAR_MUSK, PT_CAR_SPREN, PT_IRI_VERS,
    PT_BAP_SUNDAE, PT_PEN_DIGIT, PT_PEN_HUSKER, PT_LOB_SIPH, PT_CHE_HOTLIPS, PT_ASC_INCA,
    PT_COR_MOONBEAM, PT_RUD_GOLDRUSH, PT_SYM_PURDOME, PT_COS_ARCTIC, PT_ARO_LOWMOUND)
