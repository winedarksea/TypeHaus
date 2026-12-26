# Site, grade, slabs and planting

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Ground facts

**Ground facts** (decision #212): the deepest stated frost depth governs; a storey of footings only is
not a floor (`resolve/foundation_storeys.py`); ask `resolve/ground_slabs.py` for slabs on grade.

## Falling and dished slabs

**A pour slab may fall or dish** (decisions #138, #148): `Slab.fall` (`SlabFall`) lifts top and
bottom on one plane and `top_elevation`/`z0_m`/`z1_m` are the low edge's; `Slab.drain_dishes`
(`DrainDish`) sinks a local fan to a floor drain inside a level rim, drawn as its own piece
(`<uid>-dish-<i>`, `ResolvedSolid.dish`, `resolve/slab_dish.py`) cut out of the slab's voids.
Read a point with `ResolvedSolid.top_at`/`lift_at`, never `z1_m`; both draw from
`slab_fall.solid_mesh`. `floor_outline` hides a dish piece (its slab covers it); `piece_at`
finds it under a slab tag. `Stair.foot_on` seats a flight's foot on a fall. A wall finish whose
foot lies in a falling pour rides its plane (`ResolvedLayer.bottom_plane`, `resolve/layer_seat.py`;
a dish never raises one): `layer_solids` makes those pieces `GBox`es, the viewer reads the
served plane, the takeoff bills the trapezoid. `mep_concrete.concrete_hosts` carries the solid.

## Finished grade

**Finished grade at a point is `resolve/site_surface.ground_surface`**: `Site.grade` at the
buildings, falling through the grade stations. The earth sheet is draped on it (glTF, IFC,
`site.earth_mesh`), plants and trellises stand on it, a window well's rim clears its highest
point. Frost cover, burial and exposure keep `site_earth.local_grade_elevation_m` (lowest
ground nearby); never size something that must stand proud of the soil off that one.

## Compass directions

**Compass direction goes through `resolve/compass.py`** (decision #153): plan coordinates are
project north; `Site.true_north` is read nowhere else (a lint), and a facade's name is
`compass.facade_name`. Plan-frame words (`SlabFall.toward`, eave `edges`) mean project north.

## Plants

**A plant's 3D shape is `PlantType.habit`, else its `form`** (decision #189): builders in
`resolve/plant_habits`, each under a triangle budget; shared types in `library/plants.py`. Draw
them with `scripts/plant_contact_sheet.py`. `PlantingBed.keep_clear` lists rings the bed's planting grid skips.

## Zoning and climate on the site

`Site.zoning_limits` and `air_freezing_index_f_days` print when stated, else "to be confirmed". `Site.setbacks` run to the buildings and to every wall not shown to be a yard wall; retaining and court walls and cast courts are listed apart and graded only against `zoning_limits.yard_wall_setback_ft`. `Site.topography` states K_zt (`flat` is 1.0). The deepest stated frost depth governs: state, `jurisdiction.toml`, `Site.frost_depth`.

## Profile citations

The state's wind, seismic and deck-load values sit on its profile: `statewide_wind_mph`, `wind_speed_rule`, `seismic_basis`, `deck_load_rule`.
