"""Catlin plant catalog — illustrative, counted, never priced (like fixture_types.py).

Mature sizes are the published ones where a source is named; the rest are typical and
marked so. The owner swaps entries here; a swap moves no geometry but a plant's spread.
Foliage, bloom, bark and fruit materials carry the render colours (``Material.color``) of
the procedural 3D models, which are built per ``habit``, else ``form``: a swap changes the
model. Five types and their colours are the shared library's (``typehaus.library.plants``).
"""

from __future__ import annotations

from typehaus import Material, PlantType, ft, inch
from typehaus.library.plants import (
    BLUESTEM_JAZZ_FOLIAGE,
    BLUESTEM_JAZZ_SEED,
    COREOPSIS_MOONBEAM_BLOOM,
    COREOPSIS_MOONBEAM_FOLIAGE,
    IRIS_BLOOM,
    IRIS_FOLIAGE,
    MILKWEED_BLOOM,
    MILKWEED_FOLIAGE,
    PT_ASC_INCA,
    PT_COR_MOONBEAM,
    PT_IRI_VERS,
    PT_PAN_NORTHWIND,
    PT_SCH_JAZZ,
    SWITCHGRASS_NORTHWIND_FOLIAGE,
    SWITCHGRASS_NORTHWIND_SEED,
)

_TYPICAL = "typical nursery size; confirm with the supplier"


def _foliage(tag: str, name: str, color: str) -> Material:
    return Material(tag=tag, name=name, color=color,
                    source="illustrative foliage colour for the 3D planting")


FOLIAGE_MATERIALS = (
    BLUESTEM_JAZZ_FOLIAGE,
    _foliage("dropseed-tara-foliage", "Prairie dropseed 'Tara' foliage, fine green", "#7d9a8c"),
    COREOPSIS_MOONBEAM_FOLIAGE,
    _foliage("sedum-angelina-foliage", "Sedum 'Angelina' foliage, chartreuse", "#b8c93c"),
    _foliage("switchgrass-october-sky-foliage", "Switchgrass 'October Sky' foliage, blue-green",
             "#6f9486"),
    SWITCHGRASS_NORTHWIND_FOLIAGE,
    IRIS_FOLIAGE,
    MILKWEED_FOLIAGE,
    _foliage("perennial-foliage", "Mixed perennial foliage", "#6f8c4a"),
    _foliage("apple-foliage", "Apple foliage, deep green", "#4f7a3a"),
    # Bloom, bark and fruit: the models' other parts (a type without one uses its foliage).
    COREOPSIS_MOONBEAM_BLOOM,
    _foliage("allium-millenium-bloom", "Allium 'Millenium' bloom, rose-purple", "#b0609e"),
    _foliage("calamint-bloom", "Calamint bloom, white", "#eeeef0"),
    IRIS_BLOOM,
    MILKWEED_BLOOM,
    BLUESTEM_JAZZ_SEED,
    _foliage("switchgrass-october-sky-seed", "Switchgrass 'October Sky' seed heads, rosy purple",
             "#a0668a"),
    SWITCHGRASS_NORTHWIND_SEED,
    _foliage("apple-bark", "Apple bark, grey-brown", "#6b5a4a"),
    _foliage("apple-fruit", "Apple fruit, red", "#b3262a"),
    _foliage("tomato-foliage", "Tomato foliage, mid green", "#4f7a32"),
    _foliage("tomato-fruit", "Tomato fruit, ripe red", "#c8321e"),
)

PLANT_TYPES = (
    # --- the grid field and its accents (params/landscape_gardens.py) ----------------------
    PT_SCH_JAZZ,
    PT_COR_MOONBEAM,
    PlantType(tag="PT-SED-ANGELINA", botanical_name="Sedum rupestre", cultivar="Angelina",
              common_name="stonecrop", form="groundcover", mature_height=inch(6),
              mature_spread=inch(18), foliage_material="sedum-angelina-foliage",
              bloom="yellow, June; chartreuse foliage, orange in winter", source=_TYPICAL),
    PlantType(tag="PT-HEU-CARAMEL", botanical_name="Heuchera villosa", cultivar="Caramel",
              common_name="coral bells", form="perennial", mature_height=inch(12),
              mature_spread=inch(18), foliage_material="perennial-foliage",
              bloom="apricot-caramel foliage all season", source=_TYPICAL),
    # --- the rain garden floor (zone 1); 'Jazz' takes the rim and slopes (zone 3) -----------
    PlantType(tag="PT-PAN-OCTSKY", botanical_name="Panicum virgatum",
              cultivar="Prairie Winds 'October Sky'", common_name="switchgrass", form="grass",
              mature_height=inch(60), mature_spread=inch(30),
              foliage_material="switchgrass-october-sky-foliage",
              bloom_material="switchgrass-october-sky-seed",
              bloom="rosy-purple seed heads, late summer-fall; blue-green, gold in fall",
              source=("https://www.waltersgardens.com/variety.php?ID=PANOS "
                      "(4.5-5 ft x 2-2.5 ft, upright; withstands periodic flooding)")),
    PT_PAN_NORTHWIND,
    PT_IRI_VERS,
    PT_ASC_INCA,
    # --- the walk pockets (a cycled palette, 16 in sonotube voids) -------------------------
    PlantType(tag="PT-ALL-MILLENIUM", botanical_name="Allium", cultivar="Millenium",
              common_name="ornamental onion", form="perennial", mature_height=inch(18),
              mature_spread=inch(15), foliage_material="perennial-foliage",
              bloom_material="allium-millenium-bloom",
              bloom="rose-purple, July-August", source=_TYPICAL),
    PlantType(tag="PT-CAL-NEPETA", botanical_name="Calamintha nepeta",
              common_name="lesser calamint", form="perennial", mature_height=inch(15),
              mature_spread=inch(18), foliage_material="perennial-foliage",
              bloom_material="calamint-bloom",
              bloom="white, July-October", source=_TYPICAL),
    PlantType(tag="PT-SPO-TARA", botanical_name="Sporobolus heterolepis", cultivar="Tara",
              common_name="prairie dropseed", form="grass", mature_height=inch(24),
              mature_spread=inch(18), foliage_material="dropseed-tara-foliage",
              bloom="airy seed heads, August", source=_TYPICAL),
    PlantType(tag="PT-SAL-PURP", botanical_name="Salvia officinalis", cultivar="Purpurascens",
              common_name="purple sage", form="shrub", mature_height=inch(18),
              mature_spread=inch(18), foliage_material="perennial-foliage",
              bloom="purple-grey foliage, sub-shrub", source=_TYPICAL),
    # --- the raised-garden terrace (params/raised_garden.py): a staked determinate ---------
    PlantType(tag="PT-SOL-TOMATO", botanical_name="Solanum lycopersicum",
              cultivar="Celebrity", common_name="tomato", form="vegetable",
              mature_height=inch(42), mature_spread=inch(24),
              foliage_material="tomato-foliage", fruit_material="tomato-fruit",
              bloom="red fruit, July-September; an annual, replanted each May",
              source=_TYPICAL),
    # --- the espaliers: four Minnesota cultivars that pollinate one another ---------------
    PlantType(tag="PT-MAL-HONEYCRISP", botanical_name="Malus domestica", cultivar="Honeycrisp",
              common_name="apple", form="tree", mature_height=ft(8), mature_spread=ft(6),
              foliage_material="apple-foliage",
              stem_material="apple-bark", fruit_material="apple-fruit",
              bloom="white, May", rootstock="Bud 9",
              source="dwarf rootstock held at the trellis height by pruning"),
    PlantType(tag="PT-MAL-ZESTAR", botanical_name="Malus domestica", cultivar="Zestar!",
              common_name="apple", form="tree", mature_height=ft(8), mature_spread=ft(6),
              foliage_material="apple-foliage",
              stem_material="apple-bark", fruit_material="apple-fruit",
              bloom="white, May", rootstock="M9",
              source="dwarf rootstock held at the trellis height by pruning"),
    PlantType(tag="PT-MAL-HARALSON", botanical_name="Malus domestica", cultivar="Haralson",
              common_name="apple", form="tree", mature_height=ft(8), mature_spread=ft(6),
              foliage_material="apple-foliage",
              stem_material="apple-bark", fruit_material="apple-fruit",
              bloom="white, May", rootstock="Bud 9",
              source="dwarf rootstock held at the trellis height by pruning"),
    PlantType(tag="PT-MAL-SNOWSWEET", botanical_name="Malus domestica", cultivar="SnowSweet",
              common_name="apple", form="tree", mature_height=ft(8), mature_spread=ft(6),
              foliage_material="apple-foliage",
              stem_material="apple-bark", fruit_material="apple-fruit",
              bloom="white, May", rootstock="Bud 9",
              source="dwarf rootstock held at the trellis height by pruning"),
)
