# Start a new house

From an empty folder to a house that builds and checks clean. You need this repository, Python
3.11 or newer and one install: `python3 -m venv .venv && .venv/bin/pip install -e packages/engine`.
Run every command from the repository folder.

## 1. Make the house

```bash
.venv/bin/haus new houses/maple --name "Maple Street"
```

This copies `houses/starter`: two storeys, a basement and a garage, fully drawn. Change it into
your house. To draw from nothing, add `--template empty`: one floor with no walls. An empty house
fails its checks until it has walls, rooms, a floor and smoke alarms.

| In the house folder | What it is |
|---|---|
| `brief.md` | What you want, in words. An agent reads it before it proposes anything. |
| `preferences.toml` | Targets and settings the checks read. |
| `plan/` | The house itself. `plan/manifest.py` joins the files and holds the project name. |
| `notes/` | Hand calculations and sources behind the plan. |
| `CLAUDE.md`, `.claude/skills/` | The guide for a coding agent, and two tasks it can run: add a room, bring in an architect's changes. |
| `variants.toml` | Alternatives to pick in the app or compare with `haus variants` ([variants.md](variants.md)). The empty template has none. |
| `out/` | Everything `haus` writes. Never edit it. |

## 2. Look, edit, check

```bash
.venv/bin/haus serve houses/maple --open        # draw in the browser (the first run needs Node 20)
.venv/bin/haus build houses/maple               # plan -> out/model.json and an IFC file
.venv/bin/haus check houses/maple               # what fails, and what cannot be judged yet
.venv/bin/haus render houses/maple --view plan  # pictures in out/render/
```

Repeat these after each change. A FAIL is a fault to fix. An UNKNOWN names a fact the house has not
stated. An advisory is a suggestion. `haus check` exits 0 when nothing fails.

## 3. Replace the example's facts

The starter stands on a made-up lot in Minneapolis. Change these before you trust a result. The empty
template leaves the lot's facts out, so their checks are UNKNOWN until you state them; its `lat`, `lon`,
`elevation` and parcel are stand-ins.

In `plan/site.py`:

| Field | Replace with |
|---|---|
| `lat`, `lon`, `true_north` | where the plan's (0, 0) stands, and the clockwise angle from up on the plan to true north |
| `parcel`, `setbacks`, `streets` | the lot corners, counter-clockwise, and the zoning distances |
| `parcel_basis` | `"plat"` for a recorded drawing; `"survey"` with `survey_by` and `survey_date` |
| `elevation`, `grade`, `spot_elevations` | the ground, from the survey |
| `utilities` | where sewer, water, gas and power come in |
| `design_temp_heating`, `design_temp_cooling`, `monthly_normals` | the local climate |
| `ground_snow_load_psf`, `design_wind_speed_mph`, `wind_exposure`, `topography` | the building department's figures |
| `soil_class`, `soil_bearing_psf` | the soils report, or the code's lowest class if there is none |
| `soil_basis` | where the class came from. A report is `SoilBasis(provenance="geotechnical", source="...", expansive=False)`; a clay site's footings stay open until `expansive` is stated |
| `backfill_class` | the soil placed against the foundation walls, only where it is not the site's own |
| `cast_well_soil_bearing_psf` | the owner's assumption for a cast window well's footing alone, where no soils report states one |
| `air_freezing_index_f_days` | the design index, only where a footing needs R403.3 frost insulation |
| `address`, `pin`, `zoning_district` | what the title block prints |
| `zoning_limits` | the district's coverage, height and paving caps and `yard_wall_setback_ft`; unstated ones print no limit |

In `preferences.toml`:

- `[project] jurisdiction` names the code. `mn-2020` (Minnesota) is the starter's. A city or county
  with its own values adds [jurisdiction.toml](jurisdiction-toml-format.md). A house in another state
  adds the same file with `extends = "model-2018"`, the model codes alone, states its place's values
  there, and sets or deletes this key to match.
- `[checks] suppress` hides one result: that the lot is not surveyed. Delete the line once
  `parcel_basis` is `"survey"`.

The notes in `notes/` explain numbers in the plan: rework a section when you change what it describes, and delete
`garage_reads.md` or `rain_gardens.md` if you remove the garage or the gardens. Then rewrite
`brief.md`, and cut from `CLAUDE.md` what is no longer true.

## 4. Edit the plan files

A file whose first line is `# haus: editable` can be changed by the browser, by an agent or by hand.
It accepts only a small part of Python:

- Imports from `typehaus` and `library`, named constants, lists, and calls with keyword arguments.
- Sizes as `ft(12, 6)` or `inch(5.5)`, never a bare number. These take plain arguments.
- No arithmetic, loops, conditions, functions or f-strings. Put those in a `params/` module that
  `plan/manifest.py` imports.
- No `uid=` on anything new. `haus fmt houses/maple` writes it. Never change one that exists.

```python
Door(tag="D-210", host="W-240", type_ref="DT-INT-SWING30",
     position=from_node("N-2H1", inch(6)), hinge="east", swing="north")
```

The full rules are in [plan-source.md](plan-source.md). Stock
walls, doors, windows, fixtures and hardware come from `packages/engine/src/typehaus/library/`.

### Pipes and ducts

Draw the few that decide the layout, then let `haus route --grow` propose the branches:
[routing.md](routing.md#start-a-new-house).

### A wall of your own

An `Assembly` you write for a wall says what the wall is in `role`: `exterior_wall`, `unheated_wall` (a
garage, a cold dormer), `partition`, `foundation_wall`, `frost_wall` (under an unheated wall), `icf_wall`,
`glazed_wall`, `veneer` or `lining`. The library's walls state theirs. The stock joint details
(`GENERIC_TRANSITIONS`) bind by role, never by the wall's name, and a wall that states none is reported
until it does. A `Transition` of your own goes ahead of them; its `condition_pattern` may name a tag
(`"opening_perimeter:MY_WALL"`) or a role (`"opening_perimeter:@partition"`). Bare block with an air gap
reads as a veneer unless its role says it is the wall.

### A house on a slab

Draw the frost walls (`FoundationWall`) and strips (`Footing`) either on `main`, with the walls' tops at
the floor, or on a storey of their own below it. Both grade the same: a storey holding only
foundation walls under 6'-8" (no room, slab or equipment at their foot) is not counted as a floor.
The floor is a `Slab` with `kind="pour"` on `main`. State its `edge_insulation_r` (0 for none), which the heating load needs. With no radon sump,
the radon `VentRun` starts in the stone under the slab and names it in `tee_under_slab`.

### An L-shaped house

A `FloorSystem` is one rectangle: give each arm its own, with its own `outline`. Two roofs may not run
through each other, since only a `Dormer` derives valleys: put one roof over both arms, or stop
the lower roof at a taller wall. The build names a floor or a pair of roofs that breaks either rule.

### A dormer

Give the dormer a gable `Roof` of its own bearing on its two cheek walls, and a `Dormer` that joins it
to the host. A shed dormer is not framed: the build refuses it. `framing="cut_in"` cuts host rafters,
`"overframed"` stands on a truss roof's deck.

### A brick front

Two walls: a framed one with no cladding, and the brick, a wall of its own 1" in front. Outdoors is on
the left of the brick wall's run, so a south front runs east to west. Its base stands on concrete: a
12" basement wall whose top reaches out under the brick, or a footing. Name the tie with a
`VeneerTieStandard` (the library has `VENEER_TIE_HB_213_2X`).

```python
Wall(tag="W-1S", start_node="N-1SW", end_node="N-1SE", alignment=face("stud-ext"),
     assembly="HOUSE_WALL_2X6_ZIPR_VENEER_BACKING", top=ft(9))
Node(tag="N-BR-E", position=pt(ft(24), inch(-1.5)), open_end=True)  # the face of the 1 1/2" ZIP-R
Node(tag="N-BR-W", position=pt(ft(0), inch(-1.5)), open_end=True)
Wall(tag="W-BRICK", start_node="N-BR-E", end_node="N-BR-W", assembly="BRICK_VENEER_4",
     alignment=face("air-gap-int"), top=ft(9))
```

Cut the brick at each window and door, and carry the brick over it on a steel angle: soffit on the
opening's head, 4" or more past each side, with a flashing strip on top. This is for a 30" x 48" window.

```python
RoughOpening(tag="O-BR-1", host="W-BRICK", position=from_node("N-BR-W", ft(4)),
             width=inch(30), height=inch(48), sill_height=ft(3))
Node(tag="N-L1-W", position=pt(inch(44), inch(-4.3)))
Node(tag="N-L1-E", position=pt(inch(82), inch(-4.3)))
Beam(tag="BM-L1", start_node="N-L1-W", end_node="N-L1-E", size="L3x3x0.25",
     top_elevation=inch(87), coating="galvanized")  # R703.8.3 asks for one
Flashing(tag="FL-L1", kind=TrimKind.WRB_COUNTERFLASHING, host_ref="W-BRICK", material="epdm",
         path=(pt(inch(44), inch(-4.3)), pt(inch(82), inch(-4.3))),
         top_elevation=inch(87.0625), depth=inch(2), thickness=inch(0.04))
```

### A winder stair

`winder_turn` draws the turn from the stair's `start`: the first number runs along the straight flight,
the second across it. A turn of three winders has four `riser_lines`, foot first, each from the inside
of the turn out. These sizes suit a 36" stair ([worked by hand](winder-stair-geometry.md)). The
`FloorOpening` is as long as the turn and the treads together: here 48 1/4" and twelve at 10".

```python
TURN = WinderTurnSpec(
    footprint=(pt(inch(0), inch(0)), pt(inch(0), inch(48.25)), pt(inch(48.25), inch(48.25)),
               pt(inch(48.25), inch(12.25)), pt(inch(36), inch(12.25)), pt(inch(36), inch(0))),
    inner_boundary=(pt(inch(36), inch(0)), pt(inch(36), inch(7.3125)), pt(inch(36), inch(12.25)),
                    pt(inch(40.9375), inch(12.25)), pt(inch(48.25), inch(12.25))),
    riser_lines=((pt(inch(36), inch(0)), pt(inch(0), inch(0))),
                 (pt(inch(36), inch(7.3125)), pt(inch(0), inch(27.3125))),
                 (pt(inch(40.9375), inch(12.25)), pt(inch(20.9375), inch(48.25))),
                 (pt(inch(48.25), inch(12.25)), pt(inch(48.25), inch(48.25)))))
Stair(tag="ST-MAIN", floor_opening="FO-STAIR", from_storey="main", to_storey="upper", width=ft(3),
      layout="right_angle_winder", turn_direction="right", winder_count=3, winder_turn=TURN,
      run_direction="x", run_reversed=True, start=pt(inch(264), inch(207.5)),
      tread_thickness=inch(1), riser_thickness=inch(0.75))
```

### A garage's fire board

The gypsum on the house wall an attached garage stands against is a `Wall` of its own, on the garage
storey. Its nodes, and the garage walls that end on it, lie past the house wall's sheathing by the
board's thickness. Draw it anywhere near and the build says how far to move it.

### Makeup air for a kitchen hood

A big ducted hood pulls in more air than the walls leak, and the code then asks for an opening
that lets the rest in. `code.MN_1346_0501_makeup_air` says when, and what size. The opening is a
`Register` on an outdoor-air duct drawn from its hood inward; the duct's diameter is its size:

```python
# the library's register_types
RegisterType(tag="REG-T-MAKEUP", name="Makeup-air opening", kind=DuctSystem.OUTDOOR_AIR,
             makeup_air="damper",                # or "passive" (open), or "powered" (a fan)
             needs=frozenset({Service.OUTDOOR_AIR}), footprint=(inch(12), inch(12)), height=inch(2),
             plan_symbol="register")
# the plan
DuctRun(tag="DU-MAKEUP", system=DuctSystem.OUTDOOR_AIR, diameter=inch(9), material="galv",
        path=(pt(inch(40), inch(346)), pt(inch(40), inch(300))),
        start_elevation=inch(60), end_elevation=inch(60))
Register(tag="REG-MAKEUP", kind=DuctSystem.OUTDOOR_AIR, type_ref="REG-T-MAKEUP", room="RM-KITCHEN",
         position=pt(inch(40), inch(300)), duct_ref="DU-MAKEUP",
         makeup_for="AP-HOOD")                   # the exhaust its damper or fan runs with
```

A powered one also states `design_cfm`, which must match the hood's.

### A hanger, connector or trim of your own

Use the shared library's first; a part another house could buy belongs there
([CONTRIBUTING.md](../CONTRIBUTING.md), "Promotion flow"). For one it does not hold, state the record in
your own `Library` and name it where it is used:

```python
from typehaus.authoring import AllowableLoads, HangerDimensions, StructuralHardware, TrimProfile

LIBRARY = Library(
    ...,
    hardware=(StructuralHardware(
        tag="house-forged-hanger", name="Forged 2x12 hanger", role="face_mount_joist_hanger",
        manufacturer="...", model="FORGED-212", source="the maker's drawing",
        hanger=HangerDimensions(1.5625, 8.0, 2.0, 14, 1.0),   # seat W, H, B; gauge; face flange
        allowable=AllowableLoads(download_lb=..., citation="...")),),
    trim_profiles={"SHOP_JOINT": TrimProfile(name="Shop joint flashing", maker="...", ...)},
)
```

A part is used only where the plan names it: a `Connector.size` gives its `model`, `hardware_roles` picks its
`tag` for a whole role, and a material's `trim_kit` names a profile's key. The roles are in
`typehaus/hardware/roles.py`. A name the shared library already has is refused. A hanger with no published
download reads UNKNOWN in `structural.hanger_seat_fit` until you state its load and where you read it, and
one with no `hanger` envelope is neither drawn to size nor checked for fit.

## 5. Preferences

Leave out a key to take the default. A misspelled key is an error.

| Table | What it holds |
|---|---|
| `[project]` | `jurisdiction` |
| `[envelope]` | window U-factor, airtightness (`ach50`, or `cfm50` from a test), indoor temperature and humidity |
| `[acoustics]` | `min_partition_stc`, the quietest-wall target between bedrooms and noisy rooms |
| `[framing]`, `[structural]`, `[plumbing]`, `[mep]` | limits and allowances for those checks |
| `[standards]` | what you want graded beyond the code, each off until you set it `true`: `garage_heat_alarm`, `energy_storage` (a battery's capacity, alarms, enclosure and separation), `fortified_roof` (the IBHS checklist) |
| `[checks]` | `suppress`: a check id, or `"check.id:TAG"` for every finding of that check that names the element, a clash with a second one included. Say why beside it. A permit line with a FAIL or UNKNOWN suppressed prints open, with the number set aside. |
| `[checks.staged]` | `"check.id" = "why"`: takes a check off this house's permit gate until somebody else's figure is in hand (the panel's fault current, a surge arrester's label, a spa nobody has chosen). The place's profile lists which checks may be. `haus new` copies none of the template's. |
| `[print]` | sheet grouping and stamps ([permit-prints.md](permit-prints.md)) |
| `[[underlay]]` | a scanned drawing shown behind a floor plan |

Every key and its default is in `packages/engine/src/typehaus/preferences/model.py`
(`Preferences` and the classes above it).

## 6. Files to add when you need them

| File | For | Format |
|---|---|---|
| `prices.toml`, `costs.toml` | your own prices, then what you paid | [prices-toml-format.md](prices-toml-format.md) |
| `tasks.toml`, `inspections.toml` | crews, visits, the calendar, inspections | [site-state-format.md](site-state-format.md) |
| `jurisdiction.toml` | your city's or county's own values and checklist lines | [jurisdiction-toml-format.md](jurisdiction-toml-format.md) |
| `engineering.toml` | an engineer's seals | [engineering-toml-format.md](engineering-toml-format.md) |
| `variants.toml` (empty template) | alternatives to compare with `haus variants` | copy `houses/starter/variants.toml` |

When the house is ready for the building department, go to [mn-permit-guide.md](mn-permit-guide.md).
