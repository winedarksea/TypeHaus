"""The export's colour vocabulary: layer function / member category → RGBA, plus the material
finish colours that follow a named material rather than its category.

Mirrored by ui/src/three/members.ts ``CATEGORY_COLOR`` and ui/src/three/materials.ts — a tone
that changes here has to change there too, or the .glb and the live viewer disagree.
"""

from __future__ import annotations

from typehaus.emit.draw.palette import family_of, material_color, material_family_color
from typehaus.library.wood_appearance import NATURAL_WOOD_COLORS
from typehaus.model.layer_functions import by_value
from typehaus.resolve.assembly_material import assembly_structure_material
from typehaus.resolve.model import ResolvedModel

# function/category → RGBA color (linear, 0..1). Keys are lowercased layer functions and
# member categories; anything unmatched falls back to a neutral gray.
_PALETTE: dict[str, tuple[float, float, float, float]] = {
    **by_value("rgba"),  # type: ignore[dict-item]  # every LayerFunction (model/layer_functions)
    "lining": (0.90, 0.89, 0.86, 1.0),
    # "air_gap" has never matched anything; kept so a caller reaching for it gets a colour.
    "air_gap": (0.80, 0.85, 0.90, 0.35),
    # framing member categories
    "stud": (0.70, 0.52, 0.33, 1.0),
    "plate": (0.66, 0.48, 0.30, 1.0),
    "header": (0.60, 0.42, 0.26, 1.0),
    "raked_plate": (0.66, 0.48, 0.30, 1.0),
    "corner": (0.64, 0.46, 0.29, 1.0),
    "stringer": (0.60, 0.42, 0.26, 1.0),
    "tread": (0.70, 0.52, 0.33, 1.0),
    "winder": (0.70, 0.52, 0.33, 1.0),
    "stair_subdeck": (0.72, 0.55, 0.36, 1.0),
    "riser": (0.70, 0.52, 0.33, 1.0),
    # Painted trim white; a skirt's own material colour normally wins.
    "stair_skirt": (0.94, 0.93, 0.90, 1.0),
    # Gypsum; its material colour normally wins.
    "stair_soffit": (0.92, 0.92, 0.90, 1.0),
    # Opening framing. These existed in ui/src/three/members.ts CATEGORY_COLOR only, so a
    # header's king/jack/cripple studs read as lumber in the browser and as the grey fallback
    # in the GLB. Same tones as their whole-stud/plate/header siblings, as the viewer has.
    "king": (0.70, 0.52, 0.33, 1.0),
    "jack": (0.70, 0.52, 0.33, 1.0),
    "cripple": (0.70, 0.52, 0.33, 1.0),
    "sill": (0.66, 0.48, 0.30, 1.0),
    "bearing_stiffener": (0.60, 0.42, 0.26, 1.0),
    # Stair landing platforms and the U-stair well partition read as framing lumber;
    # the concrete-wall hanger/ledger band uses the black connector tone. Mirrored in
    # ui/src/three/members.ts CATEGORY_COLOR (GLB/three.js parity convention).
    "landing": (0.72, 0.55, 0.36, 1.0),
    # The joists, rims and posts under a landing deck: framing lumber, a shade under the
    # deck they carry. Mirrors CATEGORY_COLOR in ui/src/three/members.ts.
    "landing_framing": (0.639, 0.463, 0.247, 1.0),  # 0xa3763f — as blocking
    # The winder newel carries every winder's narrow end — a post-sized member, so it takes
    # the header/stringer tone rather than the lighter tread lumber.
    "newel": (0.60, 0.42, 0.26, 1.0),
    "partition": (0.70, 0.52, 0.33, 1.0),
    "trimmer": (0.66, 0.48, 0.30, 1.0),
    "hanger": (0.10, 0.10, 0.11, 1.0),
    "joist": (0.72, 0.55, 0.36, 1.0),
    # Plies sistered onto a joist line under a point load (resolve/floors.py). Same stock as
    # the joist it doubles, a shade darker so a reinforced line reads as one in the viewer.
    "sister_joist": (0.66, 0.48, 0.30, 1.0),
    "ledger": (0.66, 0.48, 0.30, 1.0),   # a chase lid's ledgers (FloorOpening.lid)
    # A 2x on edge through an open-web field's webs (resolve/floor_strongbacks.py).
    "strongback": (0.66, 0.48, 0.30, 1.0),
    "rim": (0.66, 0.48, 0.30, 1.0),
    # Furring strapping (resolve/framing/furring.py). Lighter than a stud: 1x4 battens
    # over the sheathing are the last lumber outboard of the wall, and reading them as
    # a paler grid over the darker frame is how a rainscreen is told apart from it.
    "strapping": (0.757, 0.596, 0.416, 1.0),  # 0xc1986a
    # The truss wall's own three pieces plus the window buck (resolve/framing/truss_wall.py).
    # All four sit OUTBOARD of the sheathing with the strapping above, so they are keyed off
    # its tone rather than the frame's: the block a shade darker than a batten (it is 2x
    # stock flat on the sheathing), the ladder blocking darker again (it is the piece a
    # window bears on), and the two plywood pieces pulled toward the pale, flat grey-tan a
    # sheet good reads as so a 1/2" tab is never mistaken for a stick of lumber. Every one of
    # them also carries a ``material``, so both renderers colour them by that in practice —
    # these are the fallback, and the fallback has to be right too.
    "truss_block": (0.706, 0.541, 0.361, 1.0),    # 0xb48a5c
    "truss_blocking": (0.639, 0.463, 0.247, 1.0), # 0xa3763f — as blocking
    "truss_tab": (0.800, 0.706, 0.565, 1.0),      # 0xccb490
    "truss_filler": (0.639, 0.463, 0.247, 1.0),   # 0xa3763f — as blocking
    # The Larsen/Swinburne plywood corner box: same 1/2" plywood, same pale flat tone as
    # the tab it is billed alongside, so a corner reads as sheet good and not lumber.
    "truss_corner_cap": (0.800, 0.706, 0.565, 1.0),  # 0xccb490 — as truss_tab
    "buck": (0.788, 0.694, 0.549, 1.0),           # 0xc9b18c
    "ridge_beam": (0.55, 0.38, 0.22, 1.0),
    "brace": (0.639, 0.463, 0.247, 1.0),         # 0xa3763f — as blocking
    "strap": (0.35, 0.36, 0.38, 1.0),            # steel strap brace
    # Stick-framed roof lumber + the blocking that fills between it. Values chosen to
    # round-trip exactly to the hex literals in ui/src/three/members.ts CATEGORY_COLOR.
    "rafter": (0.678, 0.498, 0.310, 1.0),        # 0xad7f4f
    "door_blocking": (0.639, 0.463, 0.247, 1.0),
    "blocking": (0.639, 0.463, 0.247, 1.0),      # 0xa3763f
    "outlooker": (0.722, 0.549, 0.361, 1.0),     # 0xb88c5c
    "barge_rafter": (0.549, 0.384, 0.220, 1.0),  # 0x8c6238
    # roof truss members + the birdsmouth seat cut
    # One member per truss, so one colour where four chord/web/heel tones used to be.
    "roof_truss": (0.70, 0.52, 0.33, 1.0),
    "seat_cut": (0.58, 0.40, 0.24, 1.0),
    "floor": (0.82, 0.80, 0.76, 1.0),
    "roof": (0.35, 0.37, 0.40, 1.0),
    "slab": (0.55, 0.56, 0.57, 1.0),
    "slab_deck": (0.55, 0.56, 0.57, 1.0),
    "slab_platform": (0.55, 0.56, 0.57, 1.0),
    "slab_band": (0.55, 0.56, 0.57, 1.0),
    "slab_finish": (0.93, 0.92, 0.90, 1.0),
    "footing": (0.48, 0.49, 0.50, 1.0),
    "pad": (0.50, 0.51, 0.52, 1.0),
    "column": (0.60, 0.60, 0.62, 1.0),  # concrete/wood posts (sonotube, 6x6 pillars)
    "beam": (0.62, 0.46, 0.28, 1.0),  # PT / built-up wood beams
    "furniture": (0.46, 0.31, 0.20, 1.0),
    # The site sheet under the building. 0x806040 is the viewer's soil brown
    # (ui/src/three/builders/site.ts buildEarth); the viewer draws it at 0.28 opacity with
    # depth writes off, which is an overlay trick with no importer equivalent, so the export
    # ships the same tone opaque.
    "earth": (0.502, 0.376, 0.251, 1.0),
    # opening fillings — frame/leaf/panel read as wood; glazing is translucent blue-grey
    # (0x8fb7c9 @ 0.48), matching ui/src/components/Panel3D.tsx buildOpening. The frame tone is
    # the viewer's light-theme member wood (0xb3854f, ui/src/nordic/palette.ts); the .glb has no
    # theme to follow, so it ships the default one buildOpening reads for the same boxes.
    "opening_frame": (0.702, 0.522, 0.310, 1.0),
    "glass": (0.561, 0.718, 0.788, 0.48),
    # Exterior window casing (resolve/geometry_openings.py). This entry plus the mirrored
    # CATEGORY_COLOR.window_trim in ui/src/three/members.ts are the whole recolor. Rounds
    # exactly to 0x1c1f24 — the house's one exterior dark, shared with the roof-edge trim
    # coil and the guards (which author it as their Material.color). It reads as the
    # charcoal 0x3a3d40 was meant to be: the viewer's ambient lifts a dark albedo well above
    # itself, so the authored value has to sit under the tone you want on screen.
    "window_trim": (0.110, 0.122, 0.141, 1.0),
    # The sectional overhead door's panel (resolve/geometry_openings.py). Charcoal grey, and
    # deliberately NOT the window_trim dark above: a 16' door panel carrying the trim coil's
    # near-black filled a whole elevation with matte black. Rounds to 0x3a3d40 — the tone the
    # trim comment calls "the charcoal it was meant to read as", authored here rather than
    # dimmed, because a flat panel this size takes far more of the viewer's ambient than a
    # 1 1/4" casing face does. Mirrored into ui/src/three via the vocabulary manifest.
    "overhead_door": (0.227, 0.239, 0.251, 1.0),
    # An interior door's solid leaf: white enamel. A cool white, set apart from the warm
    # gypsum (0xefeae2) so the leaf does not vanish into its wall. Mirrored into
    # ui/src/three via the vocabulary manifest.
    "door_leaf": (0.973, 0.976, 0.980, 1.0),
    "door_frame": (0.973, 0.976, 0.980, 1.0),
    # White oak default for the Murphy cabinet if no authored house wood material is present.
    "oak_bookcase": (0.788, 0.690, 0.549, 1.0),  # #c9b08c, same as the house's oak shelving
    # Concealed-frame reveal (resolve/geometry_door_products.py): the stop face seen only
    # through the 1/8" gap, dark so the line survives a renderer with no ambient occlusion.
    "shadow_gap": (0.180, 0.180, 0.188, 1.0),
    # Lever sets on swing leaves: satin nickel (619).
    "door_hardware": (0.690, 0.690, 0.671, 1.0),
    # accessories (→ resolve/accessories.py)
    "railing": (0.80, 0.81, 0.83, 1.0),   # aluminum guard — posts + rails, the frame
    # Guard infill, split from the frame because the frame's tone and metalness are wrong for
    # both halves of it (→ resolve/railings/parts.py). Opaque infill — pickets, cable, mesh,
    # a solid sheet — reads as the same mill aluminium as the frame it hangs in; a translucent
    # lite gets the opening glazing's blue-grey at its alpha, and is deliberately NOT in
    # METALLIC_SOLID_CATEGORIES, where glass renders as dark metal.
    #
    # Both are fallbacks that a real guard rarely reaches: a category only becomes
    # ``railing_glass`` because a material declared itself see-through, and that material's
    # own colour wins over this table.
    "railing_infill": (0.80, 0.81, 0.83, 1.0),
    "railing_glass": (0.561, 0.718, 0.788, 0.48),
    "dowel": (0.20, 0.55, 0.35, 1.0),     # GFRP rebar (green)
    "thermal_break": (0.95, 0.55, 0.15, 1.0),  # XPS foam block (orange)
    "sill_plate": (0.70, 0.68, 0.51, 1.0),    # PT SYP, as pt-syp
    "sill_gasket": (0.37, 0.50, 0.60, 1.0),   # sill seal, as sill-seal
    # Dark display steel makes the thin connector leaves visible against lumber; product
    # coatings remain a catalog fact rather than a colour claim in the review model.
    "connector": (0.10, 0.10, 0.11, 1.0),
    "connector_embedded": (0.10, 0.10, 0.11, 1.0),
    "connector_hanger": (0.10, 0.10, 0.11, 1.0),
    # The two roof/skin hardware families, split off ``connector`` because they are different
    # products and a category is what the 3D inspector labels a solid with. Both are mill
    # aluminium sitting on the standing-seam skin rather than the hot-dip galvanized steel a
    # hanger or a hold-down is, so they read lighter than the connector tone above.
    "snow_guard": (0.72, 0.73, 0.75, 1.0),
    "seam_clamp": (0.72, 0.73, 0.75, 1.0),
    "panel_strap": (0.72, 0.73, 0.75, 1.0),
    # Breezeway slat infill (→ resolve/screens.py). KDAT on edge, so it reads as the same
    # treated stock as the beam it hangs under rather than as the mill aluminium above.
    "screen_slat": (0.62, 0.46, 0.28, 1.0),
    "sump": (0.30, 0.32, 0.34, 1.0),       # pit
    "vent": (0.88, 0.88, 0.86, 1.0),       # painted vent pipe
    # routed plumbing runs (→ resolve/mep.py _emit_run_solids), riser-diagram colors
    "pipe_drain": (0.20, 0.20, 0.22, 1.0),       # ABS/PVC waste, near-black
    "cleanout_fitting": (0.16, 0.16, 0.18, 1.0),
    "cleanout_extension": (0.22, 0.22, 0.24, 1.0),
    "cleanout_cap": (0.80, 0.66, 0.22, 1.0),
    "pipe_vent": (0.88, 0.88, 0.86, 1.0),        # same as the vent risers
    "pipe_water_hot": (0.80, 0.25, 0.22, 1.0),   # red PEX
    "pipe_water_cold": (0.20, 0.40, 0.75, 1.0),  # blue PEX
    "pipe_gas": (0.85, 0.75, 0.20, 1.0),         # yellow CSST
    "pipe_radon": (0.55, 0.58, 0.60, 1.0),       # bare gray
    "pipe_sump_discharge": (0.90, 0.90, 0.88, 1.0),  # white PVC, the leader extension's
    "pipe_refrigerant": (0.12, 0.12, 0.13, 1.0),  # black elastomeric lagging over the pair
    "pipe_flue": (0.92, 0.92, 0.90, 1.0),            # white Sch 40 PVC
    "pipe_combustion_air": (0.86, 0.88, 0.90, 1.0),  # the same PVC, a cooler white
    # In-line supply devices, one category per PipeAccessoryKind (→ emit/trades.py). Brass
    # for anything with a body you turn or that holds pressure, so hardware reads as hardware
    # against the PEX it interrupts; the two that are not valves get their own tone.
    "main_shutoff": (0.72, 0.58, 0.28, 1.0),          # brass
    "shutoff": (0.72, 0.58, 0.28, 1.0),
    "backflow_preventer": (0.72, 0.58, 0.28, 1.0),
    "vacuum_breaker": (0.72, 0.58, 0.28, 1.0),
    "ro_stub": (0.72, 0.58, 0.28, 1.0),
    "prv": (0.72, 0.58, 0.28, 1.0),
    "water_hammer_arrestor": (0.62, 0.64, 0.66, 1.0),  # sealed steel chamber, not a valve
    "expansion_tank": (0.62, 0.64, 0.66, 1.0),         # steel vessel, not a valve
    "penetration_seal": (0.95, 0.72, 0.35, 1.0),       # the foam/gasket kit, not plumbing metal
    # Raceways (→ resolve/mep.py _emit_run_solids, one category per side of the NEC
    # 722.15(A) power-vs-comms line). Deliberately *outside* the riser-diagram hues above:
    # a raceway drawn in red or blue would read as a supply line in the one view where
    # telling them apart matters — the basement ceiling, where CD-B-KITCHEN runs the length
    # of the house alongside the hot and cold trunks. Violet and teal are what the plumbing
    # convention leaves free, and they separate cleanly from each other, which is the
    # distinction that actually earns a colour here.
    "conduit_power": (0.545, 0.302, 0.702, 1.0),  # 0x8b4db3
    "electrical_box": (0.62, 0.64, 0.66, 1.0),  # galvanized steel
    "electrical_box_support": (0.55, 0.57, 0.59, 1.0),  # plated steel bracket or bar
    "wall_plate": (0.86, 0.86, 0.84, 1.0),  # white nylon; a plate material's colour wins
    "conduit_data": (0.180, 0.659, 0.608, 1.0),   # 0x2ea89b
    "grounding_electrode": (0.722, 0.451, 0.200, 1.0),  # copper-clad rod
    "grounding_conductor": (0.722, 0.451, 0.200, 1.0),  # bare copper
    # The cast-in block-out (→ resolve/mep.py _emit_sleeve_solid). Not concrete — it is the
    # hole, and reading as the pour it sits in would defeat the point of drawing it — and not
    # pipe metal either: the cream is the fibre void former the concrete crew actually sets.
    "pipe_sleeve": (0.851, 0.788, 0.639, 1.0),    # 0xd9c9a3
    # Routed air (→ resolve/mep_ducts.py, one category per DuctSystem). Galvanized greys
    # tinted by what the run carries, because the question you ask standing in front of a
    # duct box is which way the air is going: fresh air warm, stale air cool, and the two
    # outdoor legs saturated enough to pick out of a wall at a glance — those are the two a
    # reader is hunting for on the elevation. Kept clear of the plumbing hues above so a
    # basement ceiling full of both still reads.
    "duct_supply": (0.780, 0.800, 0.820, 1.0),      # bright galv, the fresh side
    "duct_return": (0.560, 0.590, 0.620, 1.0),      # darker galv, the stale side
    "duct_exhaust": (0.470, 0.510, 0.560, 1.0),     # cooler still — leaving the house
    "duct_dryer": (0.860, 0.680, 0.420, 1.0),       # its own system, its own colour (M1502)
    "duct_transfer": (0.700, 0.720, 0.700, 1.0),    # a louver, not a duct: muted
    "duct_outdoor_air": (0.360, 0.640, 0.780, 1.0),  # outdoor air, insulated and sealed
    "insulation_wrap": (0.160, 0.165, 0.170, 1.0),  # closed-cell elastomeric is black
    "terminal_neck": (0.700, 0.720, 0.740, 1.0),  # the stamped boot behind a grille
    # Derived duct parts and hangers (-> resolve/duct_part_solids.py): the run's own galvanized,
    # a shade off its duct so a collar or boot reads against the tube it joins.
    "duct_fitting": (0.690, 0.710, 0.730, 1.0),    # take-off, tee, reducer, transition, boot
    "duct_damper": (0.560, 0.580, 0.600, 1.0),     # collar with its balancing damper
    "duct_connector": (0.300, 0.310, 0.320, 1.0),  # flex / vibration connector, a dark sleeve
    "duct_support": (0.420, 0.440, 0.460, 1.0),    # strap or rod, darker than the duct
    "equipment_hanger": (0.420, 0.440, 0.460, 1.0),  # trapeze rod and strut, as duct_support
    # Metal-wall penetrations and mounts (-> resolve/wall_penetrations.py, #142); a solid
    # naming its Material draws that colour first.
    "wall_sleeve": (0.93, 0.93, 0.91, 1.0),       # white PVC sleeve lip
    "penetration_boot": (0.14, 0.15, 0.16, 1.0),  # EPDM boot, black
    "lineset_inlet": (0.93, 0.93, 0.91, 1.0),     # white PVC wall inlet
    "mount_block": (0.95, 0.96, 0.94, 1.0),       # white cellular PVC
    "mount_strut": (0.66, 0.68, 0.69, 1.0),       # pre-galvanized strut
    "lineset_cover": (0.93, 0.93, 0.91, 1.0),     # white PVC lineset cover
    "solar": (0.10, 0.14, 0.28, 1.0),      # PV module glass, deep blue
    "fascia": (0.92, 0.92, 0.90, 1.0),     # PVC fascia
    "soffit": (0.88, 0.88, 0.85, 1.0),     # dropped soffit box / soffit skin member
    "eave_soffit": (0.88, 0.88, 0.85, 1.0),  # vented soffit panel under the overhang
    # A room's own ceiling plane (resolve/ceilings.py). Painted-gwb tone; almost every
    # ceiling states its own FINISH material and wins over this fallback (see _solid_color),
    # so this is only what an unpainted/uncoloured ceiling material falls back to.
    "ceiling": (0.93, 0.92, 0.89, 1.0),
    "opening_lining": (0.93, 0.92, 0.89, 1.0),  # a well's band of the same board
    "wall_end_board": (0.93, 0.92, 0.89, 1.0),  # a free wall end, the same board
    "passage_return": (0.93, 0.92, 0.89, 1.0),  # a through opening's wrap, the same board
    "tub_batt": (0.78, 0.76, 0.74, 1.0),  # authored mineral-wool colour wins
    "tub_insulation_return": (0.78, 0.76, 0.74, 1.0),
    "tub_mortar_bed": (0.64, 0.62, 0.56, 1.0),
    "window_return": (0.93, 0.92, 0.89, 1.0),  # explicit gypsum / paint materials win
    "fireblock": (0.80, 0.66, 0.45, 1.0),  # a chase's plywood fireblock (material wins)
    "attic_access": (0.90, 0.89, 0.86, 1.0),  # a ceiling hatch kit's frame and lid
    "attic_access_block": (0.80, 0.66, 0.45, 1.0),  # its end blocks, framing lumber
    "gutter": (0.85, 0.86, 0.87, 1.0),     # metal gutter
    # stormwater below the gutter (→ emit/trades.py, trade "drainage")
    "downspout": (0.85, 0.86, 0.87, 1.0),  # the gutter's own aluminium, drawn down the wall
    # Perforated tile is a warmer near-black than the ABS waste `pipe_drain` above, so a
    # buried drainage view can tell the storm ring from the sanitary run it parallels.
    "drain_tile": (0.16, 0.15, 0.13, 1.0),   # corrugated HDPE tile
    "french_drain": (0.62, 0.60, 0.56, 1.0),  # washed-rock trench
    "drywell": (0.52, 0.50, 0.47, 1.0),      # soakaway aggregate, darker than the trench
    "rain_garden_media": (0.36, 0.29, 0.21, 1.0),  # planting soil in the basin
    "rain_garden_stone": (0.52, 0.50, 0.47, 1.0),  # the drywell's washed rock
    "leader_extension": (0.90, 0.90, 0.88, 1.0),   # white solid PVC
    "area_drain": (0.20, 0.20, 0.21, 1.0),         # black PE basin and grate
    "area_drain_riser": (0.90, 0.90, 0.88, 1.0),   # white solid PVC
    # Foliage takes its PlantType's material colour; this is only the fallback.
    "plant": (0.42, 0.52, 0.30, 1.0),
    "trellis": (0.55, 0.47, 0.36, 1.0),            # KDAT post, weathered
    "planting_soil": (0.24, 0.16, 0.10, 1.0),      # a bed's topsoil: rich dark brown
    "planting_fill": (0.40, 0.31, 0.22, 1.0),      # the fill under it, a lighter earth
    # A slab's base course/board; its material's own colour wins where it states one.
    "sub_slab": (0.56, 0.55, 0.53, 1.0),
    # Earthwork. Washed stone reads a lighter warm grey than the concrete it lies beside;
    # native backfill is a mid clay-brown and its cap a darker, wetter clay.
    "drain_column": (0.62, 0.60, 0.55, 1.0),
    "backfill_native": (0.45, 0.35, 0.25, 1.0),
    "backfill_cap": (0.33, 0.25, 0.18, 1.0),
    "backfill_stone": (0.62, 0.60, 0.55, 1.0),
    # An escape well (#172): block reads its material; stone as the drain column; the cover
    # a clear grey; the ladder galvanized; a concrete window's buck treated wood.
    "window_well_wall": (0.66, 0.64, 0.61, 1.0),
    "window_well_cap": (0.70, 0.68, 0.65, 1.0),
    "window_well_footing": (0.48, 0.49, 0.50, 1.0),
    "window_well_slab": (0.62, 0.62, 0.60, 1.0),
    "window_well_stone": (0.62, 0.60, 0.55, 1.0),
    "window_well_drain_column": (0.62, 0.60, 0.55, 1.0),
    "window_well_cover": (0.80, 0.84, 0.86, 0.45),
    "window_well_ladder": (0.66, 0.68, 0.69, 1.0),
    "opening_buck": (0.55, 0.50, 0.38, 1.0),
    "opening_termination_bar": (0.71, 0.73, 0.75, 1.0),
    "ridge_closure": (0.85, 0.86, 0.87, 1.0),
    "roof_panel_hem": (0.85, 0.86, 0.87, 1.0),
    "ridge_cap": (0.85, 0.86, 0.87, 1.0),  # vented standing-seam ridge cap
    "corner_trim": (0.85, 0.86, 0.87, 1.0),  # eave corner trim (continuous skin)
    "drip_edge": (0.75, 0.77, 0.80, 1.0),  # formed drip edge (pitched section)
    "flashing": (0.75, 0.77, 0.80, 1.0),   # metal flashing
    "cladding_trim": (0.75, 0.77, 0.80, 1.0),   # formed wall/roof trim
    "spiral_stair_column": (0.08, 0.08, 0.09, 1.0),  # powder-coated steel kit
    "spiral_stair_platform": (0.08, 0.08, 0.09, 1.0),
    "spiral_stair_rail": (0.08, 0.08, 0.09, 1.0),
    "column_bead": (0.95, 0.95, 0.93, 1.0),     # primed half-round in a column reveal
    "bug_screen": (0.71, 0.73, 0.75, 1.0),   # perforated mill aluminium, flat in the GLB
    "opening_head_flashing": (0.08, 0.09, 0.10, 1.0),
    "opening_sill_pan": (0.30, 0.13, 0.12, 1.0),
    "opening_flashing_membrane": (0.30, 0.13, 0.12, 1.0),
    "wall_corner": (0.75, 0.77, 0.80, 1.0),  # formed-metal wall corner closure
    "movement_joint": (0.45, 0.38, 0.33, 1.0),  # brick-matched silicone joint
    "sealant_joint": (0.60, 0.60, 0.58, 1.0),  # grey sealant; a painted one reads its material
    "beam_cap": (0.75, 0.77, 0.80, 1.0),  # mill-finish aluminium beam cap
    # LightRun's channel + tape (→ emit/gltf/emitter.py::_add_light_run). Mirrors
    # ui/src/three/builders/structure.ts COVE_CHANNEL_COLOR / LED_TAPE_COLOR.
    "cove_channel": (0.80, 0.80, 0.80, 1.0),  # mill-finish aluminium extrusion
    "led_tape": (1.00, 0.92, 0.72, 1.0),      # warm-white tape, bright rather than lit
    "cove_lens": (0.96, 0.96, 0.94, 1.0),     # frosted diffuser
    "cove_flange": (0.93, 0.92, 0.89, 1.0),   # mudded wing, the ceiling's gypsum white
    # Alarm heads by AlarmKind (→ emit/gltf/parts.py::_add_alarm_head); the viewer's classic
    # ``palette.alarm`` (ui/src/nordic/palette.ts).
    "alarm_smoke": (0.75, 0.22, 0.17, 1.0),
    "alarm_co": (0.85, 0.54, 0.12, 1.0),
    "alarm_combo": (0.56, 0.23, 0.56, 1.0),
    "alarm_heat": (0.88, 0.40, 0.10, 1.0),
    "alarm_leak": (0.18, 0.50, 0.72, 1.0),
    "alarm_freeze": (0.23, 0.65, 0.69, 1.0),
}
_FALLBACK = (0.70, 0.70, 0.70, 1.0)


def _color(key: str) -> tuple[float, float, float, float]:
    return _PALETTE.get(key.lower(), _FALLBACK)


def _hex_rgba(hex_str: str) -> tuple[float, float, float, float]:
    # Fed straight into baseColorFactor like the existing _solid_color path; no sRGB→linear
    # conversion, matching the emitter's other palette values which are authored directly.
    #
    # ``#RRGGBBAA`` is how a material declares that it is see-through: ``emit/gltf/scene.py``
    # switches a material below 1.0 to ``alphaMode: BLEND`` and makes it double-sided. A sheet
    # of polycarbonate that renders opaque is not a glazed breezeway, it is a shed.
    h = hex_str.lstrip("#")
    if len(h) in (6, 8):
        alpha = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, alpha)
    return _FALLBACK


# Finish classification mirrors ui/src/three/materials.ts so the export approximates the
# viewer's procedural finishes with one flat base colour (no baked textures): a standing-seam
# wall reads near-white, CMU reads grey block, white brick reads whitewashed, and any other
# recognised material falls back to its material-family colour.
#
# A house material's own colourway (a brick blend, a trim coil) is its authored ``color``,
# read through ``authored_colors``; no house tag is keyed here (decision #57).
# ``_FINISH_BASE`` is keyed by the engine's finish vocabulary (model/materials.py
# ``Material.finish``, mirrored by MASONRY_STYLES in ui/src/three/materials.ts). A resolved
# layer carries only its material *ref*, not the authored Material, so the ref is matched
# against that vocabulary by name first — an exact, spelling-independent hit for any material
# whose tag is its finish — and only then falls back to the substring guesswork below.
_SEAM_BASE = "#e8e8e2"          # Panel3D.tsx createStandingSeamMaterial base (0xE8E8E2)
_CMU_BASE = "#9c988f"           # materials.ts CMU_STYLE.base
_WHITE_BRICK_BASE = "#e9e6df"   # materials.ts WHITE_BRICK_STYLE.base
# Glen-Gery Columbia Roman Maximus brick — materials.ts
# ROMAN_MAXIMUS_BRICK_STYLE.base and ROMAN_MAXIMUS_SOLDIER_STYLE.base. The off-white
# colourway of the Roman Maximus unit; the `finish` key names the UNIT GEOMETRY, so a colour
# swap moves this value and nothing else — and standing the units on end moved the key
# ("roman-maximus-soldier") without moving the colour, which is why both keys share it.
_ROMAN_MAXIMUS_BRICK_BASE = "#e4ddc9"
# The garage's east (overhead-door) wall accent coil — Western States Metal
# Roofing "Classic Green", materials.ts CLASSIC_GREEN_SEAM_BASE. A second colourway of the
# same 26 ga. nail-strip panel, so it keeps the seam profile and only the paint differs.
_CLASSIC_GREEN_SEAM_BASE = "#2f5233"


_FINISH_BASE: dict[str, str] = {
    "standing-seam": _SEAM_BASE,
    # The exposed-fastener PBR panel is the SAME white as the seamed skin — one paint, five
    # specifications — so it shares the base and differs only in its normal map. Its own
    # entry rather than a shared key, because this table is matched exactly and a finish
    # with no row falls to the "metal" family blue-grey.
    "ribbed-panel": _SEAM_BASE,
    # The garage's 7/8" corrugated panel — the same coil white a third time, on a third
    # profile. Mirrors FINISH_BASE in ui/src/nordic/palette.ts.
    "corrugated": _SEAM_BASE,
    # The house's north/south board & batten panel — the same coil white a fourth time,
    # on a fourth profile. Mirrors FINISH_BASE in ui/src/nordic/palette.ts.
    "board-and-batten": _SEAM_BASE,
    "cmu": _CMU_BASE,
    "roman-maximus-brick": _ROMAN_MAXIMUS_BRICK_BASE,
    "roman-maximus-soldier": _ROMAN_MAXIMUS_BRICK_BASE,
    "classic-green-seam": _CLASSIC_GREEN_SEAM_BASE,
    # Cellular PVC trim (the garage SOFFIT; its fascia went to formed metal)
    # is factory-white, not the "siding" family's
    # blue-grey the substring guess falls to. Same white as post-paint-white — both are
    # painted trim, just different substrates.
    "pvc-cellular": "#f4f2ee",
}


# The `Material.finish` values that mean "one of the house's white steel wall skins". The
# declaration side of `_is_standing_seam` below, which can only guess from a tag.
_METAL_PANEL_FINISHES = frozenset(
    {"standing-seam", "ribbed-panel", "corrugated", "board-and-batten"})


def _is_standing_seam(material_ref: str | None) -> bool:
    if not material_ref:
        return False
    s = material_ref.lower()
    return "seam" in s or (family_of(material_ref) == "metal" and "standing" in s)


def _is_cmu(material_ref: str | None) -> bool:
    if family_of(material_ref) != "masonry":
        return False
    s = (material_ref or "").lower()
    return "cmu" in s or "block" in s or "concrete mason" in s


def _is_white_brick(material_ref: str | None) -> bool:
    s = (material_ref or "").lower()
    return "white" in s or "limewash" in s or "whitewash" in s


def srgb_material_color(material: object) -> tuple[float, float, float, float]:
    """Linear glTF factors for explicitly sRGB material-driven assemblies."""
    color = _hex_rgba(material_color(getattr(material, "hatch", None),
                                     getattr(material, "color", None)))

    def linear(channel: float) -> float:
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    return (linear(color[0]), linear(color[1]), linear(color[2]), color[3])


def _authored_material_color(material: object) -> tuple[float, float, float, float]:
    """Wood hexes are sRGB; glTF baseColorFactor is linear, as THREE.Color already is.

    Keep the legacy non-wood palette separate: converting it here would change unrelated
    finishes. All wood paths (including furniture) must use this same conversion.
    """
    color = _hex_rgba(material_color(getattr(material, "hatch", None),
                                     getattr(material, "color", None)))
    if getattr(material, "species", None) not in NATURAL_WOOD_COLORS:
        return color
    return srgb_material_color(material)


def authored_colors(model: ResolvedModel) -> dict[str, object]:
    """The catalog materials that state their own colour, keyed by tag.

    The ``authored`` argument of :func:`_material_finish_color` — built once per export and
    threaded through the wall/roof layer colouring, because a resolved layer carries only its
    material *ref* and cannot reach the catalog on its own.
    """
    return {m.tag: m for m in model.plan.library.materials if m.color}


def _material_finish_color(material_ref: str | None,
                           function: str,
                           authored: dict | None = None) -> tuple[float, float, float, float]:
    """Colour a material by its named finish, else its authored catalog colour, else its
    family + finish classification, mirroring the viewer's materialColor
    (ui/src/nordic/palette.ts: FINISH_BASE → authored ``color`` → family inference — keep
    the precedence in step). ``function`` is the lowercased layer function string
    ("cladding", …), used for the standing-seam test and as the fallback palette key when no
    family is recognised. ``authored`` is the :func:`authored_colors` dict; without it this
    guessed a family for every layer, so an authored wall-paint colour reached the viewer
    but never the .glb."""
    named = _FINISH_BASE.get((material_ref or "").lower())
    if named is not None:
        return _hex_rgba(named)
    material = authored.get(material_ref or "") if authored else None
    declared = (getattr(material, "finish", None) or "").lower()
    # A cladding layer that reads as one of the house's metal skins is painted the coil
    # white BEFORE its authored ``color`` is consulted. All five skins author
    # ``color="#6b7076"`` — that is the *drawing* hatch tone `material_color` pairs with
    # hatch="metal", not the paint — while the viewer paints every one of them 0xE8E8E2
    # (`createStandingSeamMaterial`'s base). Reading the authored value first made the .glb
    # disagree with the live viewer about the whole house's cladding, which is the one thing
    # `glb-emitter-parity` exists to prevent.
    #
    # The skin is DECLARED first and guessed second, the same precedence
    # `ui/src/three/builders/walls.ts` takes: `pbr-panel-26` declares
    # ``finish="ribbed-panel"`` and deliberately keeps "seam" out of its tag, so the
    # substring test below cannot see it.
    #
    # **The DECLARED finish is consulted HERE, inside the skin branch, and not before it.**
    # `walls.ts` reads `finishBaseColor(appearance.finish)` only on the `seam` branch; every
    # other layer goes through `materialColor` (ref + authored colour, never the finish). A
    # finish is a SPEC, not a colourway: checking it outside this branch would collapse every
    # material sharing one — `cmu-8`, `cmu-12` and `retaining-block` all declare
    # `finish="cmu"` but author three different greys. Scoped here, `pbr-panel-26` still gets
    # the coil white on a cladding layer (its finish is in `_METAL_PANEL_FINISHES`), the green
    # coil still gets its green (its tag carries "seam", matching "classic-green-seam"), and
    # everything else keeps what it authored.
    #
    # **The DECLARED half is not gated on ``function``; the GUESS is.** A material that
    # authors ``finish="corrugated"`` has said what it is, and it is the same coil-white sheet
    # whether an assembly files it as cladding or as its one structural layer.
    # ``ENTRY_SCREEN_SKIRT`` is the second kind — a self-supporting skin whose single layer IS
    # the element, the shape ``integrity.assembly_layers`` forces on it — and under a blanket
    # cladding gate it fell through to its authored ``color``, which for all five skins is the
    # drawing hatch tone, so the skirt exported slate grey beside the white wall it continues.
    # ``_is_standing_seam`` keeps the gate: a substring test on the ref cannot tell a rib from
    # a fold. Mirrors ``ui/src/three/builders/walls.ts`` — keep the two in step.
    declared_skin = declared in _METAL_PANEL_FINISHES
    if declared_skin or (function == "cladding" and _is_standing_seam(material_ref)):
        return _hex_rgba(_FINISH_BASE.get(declared, _SEAM_BASE))
    if material is not None:
        return _authored_material_color(material)
    if family_of(material_ref) == "masonry":
        if _is_cmu(material_ref):
            return _hex_rgba(_CMU_BASE)
        if _is_white_brick(material_ref):
            return _hex_rgba(_WHITE_BRICK_BASE)
        return _hex_rgba(material_family_color(material_ref))  # default red brick → masonry
    if family_of(material_ref) is not None:
        return _hex_rgba(material_family_color(material_ref))
    return _color(function)


def _layer_color(layer, authored: dict | None = None) -> tuple[float, float, float, float]:
    """Colour a resolved wall layer: named finish, then the material's authored catalog colour
    (``authored`` = :func:`authored_colors`), then material family; falls back to the function
    palette for layers with no recognisable material ref."""
    return _material_finish_color(layer.material_ref, layer.function, authored)


def _room_floor_color(model: ResolvedModel,
                      floor_finish: str | None) -> tuple[float, float, float, float]:
    """The colour a room's floor finish reads in, or the neutral floor tone when unfinished.

    The lookup is exact — the finish string *is* the material tag — and it resolves through the
    material's authored ``color``/``hatch``, which is the same path
    ``ui/src/nordic/palette.ts::materialColor`` takes in the live viewer, so the two agree
    (→ ``glb-emitter-parity``). An unrecognised finish string falls back rather than raising:
    a typo shows up as bare deck here and as an UNKNOWN row in the takeoff.
    """
    if not floor_finish:
        return _color("floor")
    material = next((m for m in model.plan.library.materials if m.tag == floor_finish), None)
    if material is None:
        return _color("floor")
    return _authored_material_color(material)


def _solid_color(model: ResolvedModel, solid) -> tuple[float, float, float, float]:
    """A solid with an authored assembly (e.g. a composite/aluminum deck) reads with its
    material colour; otherwise it falls back to the per-category palette.

    A trim run names its material directly rather than through an assembly, and that ref wins
    over the category — it is how a gutter ordered in the roof's trim coil says so. Only a
    *named* finish or a catalog material with an authored colour counts: the generic refs the
    family already carries ("aluminum") stay on their category tone, so this changes nothing
    for a run that never stated a colour.
    """
    named = _FINISH_BASE.get((solid.material or "").lower())
    if named is not None:
        return _hex_rgba(named)
    if solid.material:
        authored = next((m for m in model.plan.library.materials
                         if m.tag == solid.material and m.color), None)
        if authored is not None:
            return _authored_material_color(authored)
    # Which layer speaks for an assembly is ``assembly_material``'s rule, not a second copy
    # of it here — the resolver reads the same one when it stamps ``GPart.catalog``.
    layer_ref = assembly_structure_material(model.plan, solid.assembly)
    if layer_ref:
        material = next((m for m in model.plan.library.materials if m.tag == layer_ref), None)
        if material is not None:
            return _authored_material_color(material)
    return _color(solid.category)
