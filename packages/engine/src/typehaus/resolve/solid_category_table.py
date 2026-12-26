"""The rows of the ``SolidCategory`` registry (:mod:`.solid_categories`).

Several rows carry ``ifc_class="IfcFooting"`` for things that are not footings (a plant, a
glazing panel, a sleeve). That is the old silent fallback made visible: registered as-is so
the IFC export stayed byte-identical, and each one is now a one-field fix.
"""

from __future__ import annotations

from typehaus.resolve.solid_category_row import SolidCategory as C

_FOOTING = "IfcFooting"  # the former fallback; see the module docstring
_COVER = "IfcCovering"
_ACC = "IfcDiscreteAccessory"
_PIPE = "IfcPipeSegment"
_CHAMBER = "IfcDistributionChamberElement"
_GEO = "IfcGeographicElement"
_HARD = "hard"  # a placeable body may not enter it


def _pipe(system: str, label: str, trade: str = "plumbing") -> C:
    """A routed pipe run: exported as segments by ``emit/ifc/mep.py``, billed by the foot."""
    return C(f"pipe_{system}", label=label, trade=trade, billed_elsewhere=True, collision=_HARD)


def _duct(system: str, label: str) -> C:
    return C(f"duct_{system}", label=label, trade="mechanical", billed_elsewhere=True,
             collision=_HARD)


def _accessory(kind: str, label: str | None = None, trade: str | None = "plumbing") -> C:
    """An in-line supply device: ``_emit_pipe_accessories`` owns its IFC."""
    return C(kind, label=label, trade=trade, billed_elsewhere=True)


def _trim(name: str, trade: str, ifc: str | None = _COVER, elevation: str | None = "trim",
          finish: str | None = "accessory", label: str | None = None,
          metallic: bool = False) -> C:
    return C(name, trade=trade, ifc_class=ifc, elevation_family=elevation,
             finish_group=finish, billed_elsewhere=True, label=label, metallic=metallic)


def _drain(name: str, ifc: str, predefined: str, object_type: str | None = None,
           elevation: str | None = None, trade: str = "drainage",
           label: str | None = None, metallic: bool = False) -> C:
    """Stormwater: IFC groups exactly these into ``IfcDistributionSystem/STORMWATER``."""
    return C(name, trade=trade, ifc_class=ifc, ifc_predefined=predefined,
             ifc_object_type=object_type, elevation_family=elevation,
             finish_group="accessory", billed_elsewhere=True, label=label, metallic=metallic)


ROWS: tuple[C, ...] = (
    # Standalone structure: same lumber as the studs; a concrete pier re-files by material.
    C("beam", trade="framing", ifc_class="IfcBeam", elevation_family="body",
      finish_group="element", material_refile="cast", supports_on_top=True, collision=_HARD),
    C("column", trade="framing", ifc_class="IfcColumn", elevation_family="body",
      finish_group="element", material_refile="cast", supports_on_top=True, collision=_HARD),
    # The bead in a round column's reveal ring (Post.top), billed in [column_trim].
    _trim("column_bead", trade="concrete"),
    # Routed plumbing, one category per PipeSystem.
    *(_pipe(s, label) for s, label in (
        ("drain", "Waste pipe"),
        ("vent", "Vent pipe"),
        ("water_hot", "Hot water pipe"),
        ("water_cold", "Cold water pipe"),
        ("gas", "Gas pipe"),
        ("radon", "Radon pipe"),
        ("sump_discharge", "Sump discharge"))),
    # A lineset, billed in [linesets].
    _pipe("refrigerant", "Refrigerant lineset", trade="mechanical"),
    _pipe("flue", "Burner vent (flue)", trade="mechanical"),  # a burner's vent and intake (#179)
    _pipe("combustion_air", "Combustion-air pipe", trade="mechanical"),
    *(C(name, trade="plumbing", ifc_class="IfcPipeFitting", ifc_predefined="USERDEFINED",
        ifc_object_type=name.upper(), billed_elsewhere=True, collision=_HARD)
      for name in ("cleanout_fitting", "cleanout_extension", "cleanout_cap")),
    # In-line supply devices, one per PipeAccessoryKind. ``trap_primer`` has no trade row
    # and takes the fallback trade (unchanged behaviour).
    *(_accessory(k, label) for k, label in (
        ("main_shutoff", "Main shutoff valve"),
        ("shutoff", "Isolation valve"),
        ("backflow_preventer", None),
        ("vacuum_breaker", None),
        ("water_hammer_arrestor", "Water-hammer arrestor"),
        ("ro_stub", "RO tap provision (capped)"),
        ("penetration_seal", "Envelope penetration seal"),
        ("expansion_tank", None),
        ("prv", None),
        ("union", "Pipe union"),
        ("backwater_valve", "Backwater valve"))),
    _accessory("trap_primer", trade=None),
    # A cast-in block-out, graded by the plumbing rough-in rules.
    C("pipe_sleeve", trade="plumbing", ifc_class=_FOOTING, label="Cast-in sleeve"),
    # Raceways, split power vs comms for colour.
    C("conduit_power", trade="electrical", billed_elsewhere=True, collision=_HARD,
      label="Power conduit"),
    C("conduit_data", trade="electrical", billed_elsewhere=True, collision=_HARD,
      label="Data conduit"),
    # Grounding (#123): rods and bare conductors, billed in [grounding]/[grounding_conductors].
    C("grounding_electrode", trade="electrical", billed_elsewhere=True, label="Ground rod"),
    C("grounding_conductor", trade="electrical", billed_elsewhere=True),
    # A derived device box (resolve/device_boxes.py); its device carries the collision.
    C("electrical_box", trade="electrical", ifc_class="IfcJunctionBox", ifc_predefined="POWER",
      billed_elsewhere=True, label="Device box"),
    # A box's bracket, bar hanger or brace (resolve/box_supports.py, #149); its own solid
    # so the box's hull stays body-only. Billed with the box in [electrical_boxes].
    C("electrical_box_support", trade="electrical", ifc_class="IfcMechanicalFastener",
      billed_elsewhere=True, label="Box mount"),
    # A derived wall plate over a flush bank (resolve/device_banks.py), billed with the boxes.
    C("wall_plate", trade="electrical", ifc_class=_ACC, ifc_predefined="USERDEFINED",
      ifc_object_type="WALLPLATE",
      billed_elsewhere=True),
    # Vent terminals and routed air.
    _trim("vent", "mechanical", ifc="IfcBuildingElementProxy"),
    *(_duct(s, label) for s, label in (
        ("supply", "Supply duct"),
        ("return", "Return duct"),
        ("exhaust", "Exhaust duct"),
        ("dryer", "Dryer exhaust duct"),
        ("transfer", "Transfer opening"),
        ("outdoor_air", "Outdoor-air duct"))),
    # A wrapped duct's insulation (resolve/duct_wrap.py); billed off the run in
    # duct_insulation. Not hard: the run envelopes already grade that OD, and the wrap
    # follows its duct into the machine it lands on, where the run itself is pardoned.
    C("insulation_wrap", trade="mechanical", ifc_class=_COVER, ifc_predefined="INSULATION",
      billed_elsewhere=True, label="Duct insulation"),
    # An air terminal's in-cavity boot, spigot or damper (resolve/terminal_necks.py), billed
    # with the terminal.
    C("terminal_neck", trade="mechanical", ifc_class="IfcDuctFitting",
      ifc_predefined="TRANSITION", billed_elsewhere=True, label="Grille boot / valve collar"),
    # A duct run's derived parts and hangers (resolve/duct_part_solids.py), billed off
    # ``model.duct_parts`` / ``duct_supports``. Not hard: a collar, boot or transition meets
    # its own duct and the machine's port on purpose.
    C("duct_fitting", trade="mechanical", ifc_class="IfcDuctFitting", billed_elsewhere=True),
    C("duct_damper", trade="mechanical", ifc_class="IfcDamper", ifc_predefined="BALANCINGDAMPER",
      billed_elsewhere=True, label="Collar damper"),
    C("duct_connector", trade="mechanical", ifc_class="IfcFlowFitting", billed_elsewhere=True,
      label="Flex / vibration connector"),
    C("duct_support", trade="mechanical", ifc_class="IfcMechanicalFastener",
      billed_elsewhere=True, label="Duct hanger"),
    # A hung machine's trapeze rods, struts and bridges (resolve/equipment_hanger_solids.py),
    # billed off ``model.equipment_hangers``.
    C("equipment_hanger", trade="mechanical", ifc_class="IfcMechanicalFastener",
      billed_elsewhere=True),
    # Metal-wall penetrations and exterior mounts (resolve/wall_penetrations.py, #142),
    # billed off ``model.wall_penetrations`` / ``mount_blocks`` in [wall_penetrations].
    *(C(name, label=label, trade=trade, ifc_class=_ACC, ifc_predefined="USERDEFINED",
        ifc_object_type=name.upper(), billed_elsewhere=True)
      for name, trade, label in (
        ("wall_sleeve", "siding", None),
        ("penetration_boot", "siding", "Pipe boot"),
        ("lineset_inlet", "mechanical", "Lineset wall inlet"),
        ("mount_block", "siding", "Mounting block"),
        ("mount_strut", "electrical", "Strut standoff"),
        ("lineset_cover", "mechanical", None))),
    # Fenestration.
    _trim("glazing", "openings", ifc=_FOOTING, elevation="glaz"),
    _trim("glazing_trim", "openings", ifc=_FOOTING, elevation="sash"),
    # Roof edge trim and what fastens into the standing seam.
    _trim("flashing", "roofing", metallic=True),
    _trim("opening_head_flashing", "siding", metallic=True),
    C("cladding_trim", trade="siding", ifc_class=_COVER, ifc_predefined="USERDEFINED",
      ifc_object_type="FLASHING",
      elevation_family="trim", finish_group="accessory", billed_elsewhere=True),
    _trim("opening_sill_pan", "openings", elevation=None),
    _trim("opening_flashing_membrane", "openings", elevation=None),
    # A concrete-wall window's cast-in buck and head bar (resolve/concrete_window_buck.py).
    _trim("opening_buck", "openings", ifc="IfcMember", elevation=None, label="Window buck"),
    _trim("opening_termination_bar", "openings", elevation=None, label="Termination bar"),
    C("ridge_cap", trade="roofing", ifc_class=_FOOTING, finish_group="accessory"),
    _trim("snow_guard", "roofing", ifc=_ACC, metallic=True),
    # A 3" clip is a dot at 1/4"=1'-0": real, visible, and not drawn in elevation.
    _trim("seam_clamp", "roofing", ifc=_ACC, elevation=None, metallic=True),
    _trim("panel_strap", "roofing", ifc=_ACC, elevation=None, metallic=True),
    # The siding contractor's trim.
    _trim("fascia", "siding"),
    _trim("eave_soffit", "siding"),
    _trim("wall_corner", "siding", metallic=True),
    _trim("beam_cap", "siding", metallic=True),
    # Perforated aluminium behind the trim: a covering like the trim it sits in, hidden in
    # elevation.
    C("bug_screen", trade="siding", ifc_class=_COVER, ifc_predefined="USERDEFINED",
      ifc_object_type="INSECTSCREEN", finish_group="accessory", billed_elsewhere=True,
      label="Insect screen", metallic=True),
    _trim("screen_slat", "siding", ifc=_FOOTING, elevation=None, finish=None),
    _trim("movement_joint", "masonry"),  # a brick wythe's sealant end joint
    _trim("sealant_joint", "siding"),  # a sealant joint on a slab or an isolation board
    _trim("joint_cover", "siding"),  # a strip over a walking joint or a bare board
    # Stormwater, gutter to daylight.
    _drain("gutter", _PIPE, "GUTTER", elevation="trim", trade="gutters", metallic=True),
    _drain("downspout", _PIPE, "RIGIDSEGMENT", elevation="trim", trade="gutters", metallic=True),
    _drain("sump", _CHAMBER, "SUMP", label="Sump pit"),
    _drain("drain_tile", _PIPE, "FLEXIBLESEGMENT"),
    _drain("french_drain", _CHAMBER, "TRENCH"),
    _drain("drywell", _CHAMBER, "USERDEFINED", "SOAKAWAY"),
    _drain("rain_garden_media", _CHAMBER, "USERDEFINED", "BIORETENTION"),
    _drain("rain_garden_stone", _CHAMBER, "USERDEFINED", "BIORETENTION"),
    _drain("leader_extension", _PIPE, "RIGIDSEGMENT"),
    _drain("area_drain", "IfcWasteTerminal", "GULLYSUMP"),
    _drain("area_drain_riser", _PIPE, "RIGIDSEGMENT"),
    # Illustrative planting and a planting bed's own earth (resolve/landscape.py).
    C("plant", trade="landscaping", ifc_class=_FOOTING, finish_group="accessory"),
    C("trellis", trade="landscaping", ifc_class=_FOOTING, finish_group="accessory"),
    C("planting_soil", trade="landscaping", ifc_class=_GEO, ifc_predefined="USERDEFINED",
      ifc_object_type="PLANTING_SOIL", finish_group="accessory"),
    C("planting_fill", trade="earth", ifc_class=_GEO, ifc_predefined="USERDEFINED",
      ifc_object_type="TERRACE_FILL", finish_group="accessory", label="Planting bed fill"),
    # Earthwork (resolve/wall_column.py, resolve/excavation.py): billed in the takeoff's
    # ``excavation`` section off their records, drawn here. The column is the bed's own stone,
    # so it files under drainage and earth alike, as the bed record family does.
    C("drain_column", trade="drainage", also_trades=("earth",), ifc_class=_GEO,
      ifc_predefined="USERDEFINED", ifc_object_type="DRAIN_COLUMN", billed_elsewhere=True,
      label="Drain column (#57 stone)"),
    C("backfill_native", trade="earth", ifc_class=_GEO, ifc_predefined="USERDEFINED",
      ifc_object_type="BACKFILL", billed_elsewhere=True, label="Native backfill"),
    C("backfill_cap", trade="earth", ifc_class=_GEO, ifc_predefined="USERDEFINED",
      ifc_object_type="BACKFILL_CAP", billed_elsewhere=True, label="Backfill cap (clay)"),
    C("backfill_stone", trade="earth", ifc_class=_GEO, ifc_predefined="USERDEFINED",
      ifc_object_type="BACKFILL_STONE", billed_elsewhere=True, label="Stone backfill"),
    # A below-grade escape well (resolve/window_wells.py, #172): billed in [window_wells].
    *(C(name, trade="earth", also_trades=("landscaping",), ifc_class="IfcBuildingElementProxy",
        ifc_predefined="USERDEFINED", ifc_object_type=name.upper(), elevation_family="body",
        finish_group="element", billed_elsewhere=True, collision=_HARD)
      for name in ("window_well_wall", "window_well_cap")),
    *(C(name, trade="earth", also_trades=("drainage",), ifc_class=_GEO,
        ifc_predefined="USERDEFINED", ifc_object_type=name.upper(), billed_elsewhere=True)
      for name in ("window_well_stone", "window_well_drain_column")),
    # A cast court's strip and floor (#191). Not slab-family: its floor joins the open
    # excavation floors by record, and no reader takes it for a Slab element.
    *(C(name, label=label, trade="concrete", also_trades=("earth",),
        ifc_class="IfcBuildingElementProxy",
        ifc_predefined="USERDEFINED", ifc_object_type=name.upper(), elevation_family=None,
        finish_group="element", billed_elsewhere=True, collision=_HARD, supports_on_top=True,
        is_pour=True)
      for name, label in (("window_well_footing", None),
                          ("window_well_slab", "Window well floor slab"))),
    _trim("window_well_cover", "earth", elevation="body"),
    _trim("window_well_ladder", "earth", ifc=_ACC, elevation=None),
    # A slab's drawn base course: re-filed by its layer's material, as the takeoff bills it.
    C("sub_slab", trade="earth", ifc_class=_FOOTING, finish_group="element",
      material_refile="layer", label="Under-slab layer"),
    # The drywaller's overhead surfaces.
    C("soffit", trade="drywall", ifc_class=_COVER, elevation_family="body",
      finish_group="accessory", billed_elsewhere=True, collision=_HARD),
    C("ceiling", trade="drywall", ifc_class=_COVER, ifc_predefined="CEILING",
      billed_elsewhere=True),
    # A ceiling hatch into a truss attic (resolve/attic_accesses.py, #173): the kit, billed in
    # [openings]; its two end blocks, billed in [framing] off model.attic_accesses.
    C("attic_access", trade="carpentry", ifc_class=_COVER, ifc_predefined="CEILING",
      finish_group="accessory", billed_elsewhere=True, label="Attic access hatch"),
    C("attic_access_block", trade="framing", ifc_class="IfcMember",
      ifc_predefined="USERDEFINED", ifc_object_type="BLOCKING", billed_elsewhere=True),
    # A horizontal attic fill rendered above a room ceiling. Its material carries the face
    # colour (fiberglass is pink), and its trade puts it under Walls → Insulation in the viewer.
    C("insulation", trade="insulation", ifc_class=_COVER, ifc_predefined="INSULATION",
      billed_elsewhere=True),
    # A floor opening's well lining: sheet_goods / coating_areas bill it off ResolvedFloor.
    C("opening_lining", trade="drywall", ifc_class=_COVER, ifc_predefined="CLADDING",
      billed_elsewhere=True),
    # A free wall end's board and its paint: sheet_goods / coating_areas bill model.wall_ends.
    C("wall_end_board", trade="drywall", ifc_class=_COVER, ifc_predefined="CLADDING",
      billed_elsewhere=True),
    # A leafless through opening's return board and paint: billed off model.passage_wraps.
    C("passage_return", trade="drywall", ifc_class=_COVER, ifc_predefined="CLADDING",
      material_refile="finish", billed_elsewhere=True),
    # A stool's solid-surface picture frame is the fabricator's (``material_refile``).
    C("window_return", trade="drywall", ifc_class=_COVER, ifc_predefined="CLADDING",
      material_refile="finish", billed_elsewhere=True),
    # A chase fireblock in the deck plane (resolve/opening_fireblock.py). Runs pass its voids,
    # so not hard; sheet_goods / fireblocking bill it off model.fireblocks.
    C("fireblock", trade="framing", ifc_class="IfcPlate", ifc_predefined="USERDEFINED",
      ifc_object_type="FIREBLOCK", material_refile="layer", billed_elsewhere=True),
    C("tub_batt", trade="insulation", ifc_class=_COVER, ifc_predefined="INSULATION",
      finish_group="element", billed_elsewhere=True, layer_group="insulation"),
    C("tub_insulation_return", trade="insulation", ifc_class=_COVER,
      ifc_predefined="INSULATION", finish_group="element", billed_elsewhere=True,
      layer_group="insulation"),
    C("tub_mortar_bed", trade="plumbing", ifc_class="IfcBuildingElementPart",
      finish_group="element", billed_elsewhere=True),
    # Pours, and what is cast into them.
    C("slab", trade="concrete", ifc_class="IfcSlab", elevation_family="body",
      finish_group="element", material_refile="laid", is_pour=True, slab_family="slab",
      supports_on_top=True, collision=_HARD),
    # A Slab that is not a pour (resolve/slab_kind.py): laid decking, a wall-carried
    # platform, a ground band. Routed as a slab; the material re-files its trade.
    *(C(f"slab_{kind}", trade="concrete", ifc_class="IfcSlab", elevation_family="body",
        finish_group="element", material_refile="laid", slab_family="slab",
        supports_on_top=True, collision=_HARD)
      for kind in ("deck", "platform", "band")),
    # A slab's own FINISH layer on its top (resolve/slab_layers.py): drawn apart from the
    # structure beneath it, so it carries what stands on the slab and what collides with it.
    C("slab_finish", trade="carpentry", ifc_class=_COVER, finish_group="element",
      supports_on_top=True, collision=_HARD),
    C("footing", trade="concrete", ifc_class=_FOOTING, elevation_family="body",
      finish_group="element", material_refile="laid", is_pour=True, supports_on_top=True,
      collision=_HARD),
    C("pad", trade="concrete", ifc_class=_FOOTING, elevation_family="body",
      finish_group="element", material_refile="laid", is_pour=True, supports_on_top=True,
      collision=_HARD),
    C("dowel", trade="concrete", ifc_class="IfcReinforcingBar", finish_group="accessory"),
    # A sill return's drawn plate and gasket (resolve/sill_solids.py): billed and exported
    # off the construction return, so drawn only.
    C("sill_plate", trade="framing", ifc_class="IfcPlate", finish_group="element",
      billed_elsewhere=True),
    C("sill_gasket", trade="framing", ifc_class=_COVER, finish_group="accessory",
      billed_elsewhere=True),
    C("thermal_break", trade="concrete", ifc_class="IfcBuildingElementProxy",
      finish_group="accessory"),
    # Guards and handrails. Infill exports as part of its railing (diff/semantic.py has no
    # IfcPlate row, so a lite exported that way would vanish from the census).
    _trim("railing", "stairs", ifc="IfcRailing", elevation="rail", metallic=True),
    _trim("railing_infill", "stairs", ifc="IfcRailing", elevation="rail", metallic=True),
    _trim("railing_glass", "stairs", ifc="IfcRailing", elevation=None),
    # A spiral kit's parts (resolve/stairs/spiral_solids.py), billed whole in [stair_kits].
    C("spiral_stair_column", trade="stairs", ifc_class="IfcColumn", finish_group="element",
      billed_elsewhere=True, collision=_HARD),
    C("spiral_stair_platform", trade="stairs", ifc_class="IfcSlab", ifc_predefined="LANDING",
      finish_group="element", billed_elsewhere=True, supports_on_top=True, collision=_HARD),
    _trim("spiral_stair_rail", "stairs", ifc="IfcRailing", elevation=None),
    # Structural hardware rides with the members it joins. The carved-off families stay
    # FRAMING deliberately: this decides the viewer's container, the cost code decides who
    # is quoted (takeoff/cost_codes.py).
    _trim("connector", "framing", ifc="IfcMechanicalFastener", elevation=None, metallic=True),
    _trim("connector_embedded", "framing", ifc=_FOOTING, elevation=None, finish=None,
      label="Cast-in connector", metallic=True),
    _trim("connector_hanger", "framing", ifc=_FOOTING, elevation=None, finish=None,
      label="Joist hanger", metallic=True),
    # Geometry-IR kinds that are not ResolvedSolid categories.
    C("wall", elevation_family="body", non_solid=True, collision=_HARD),
    # A wall's skin above its plate (resolve/model_wall_skin.py): drawn as its wall.
    C("wall_skin", elevation_family="body", non_solid=True),
    C("floor", elevation_family="body", finish_group="element", non_solid=True,
      supports_on_top=True, collision=_HARD),
    C("roof", elevation_family="roof", finish_group="element", non_solid=True),
    C("solar_panel", elevation_family="roof", non_solid=True),
    C("earth", finish_group="element", non_solid=True),
    C("framing", non_solid=True),
    C("stair", non_solid=True),
    # A placeable's body (resolve/placeable_bodies.py). The glTF draws it from canvas_objects.
    C("equipment", trade="mechanical", elevation_family="body", non_solid=True,
      collision=_HARD),
    # Drawn by elevation_project's own part split (glass / door / sash), not by family.
    C("opening", non_solid=True),
    # Window stools have their own millwork takeoff and IFC emitter.
    C("window_stool", non_solid=True),
    # Derived interior trim (→ resolve/interior_trim.py): own takeoff, own IFC coverings.
    C("baseboard", non_solid=True),
    C("door_casing", non_solid=True),
)
