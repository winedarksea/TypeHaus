# `jurisdiction.toml`: a place the engine does not ship

`preferences.toml` names one of the engine's places in `[project] jurisdiction`. A house in a city or
county the engine does not ship adds `houses/<name>/jurisdiction.toml`, which extends a shipped place
with its own values and checklist lines. It cannot add, change or switch off a rule: a rule is code.

```toml
extends = "mn-2020"              # a shipped place
name = "mn-2020 river-city"      # what every report and sheet calls this one

[values]                         # any of these; the rest come from the place it extends
frost_depth_in = 50
soil_bearing_psf = 2000
seismic_design_category = "B"

[climate]                        # any of the prescriptive envelope limits
window_u_max = 0.28

[[permit_items]]                 # one more line on the permit checklist
label = "Tree preservation"
check_ids = ["code.R401_3_grading"]
code_refs = ["River City Code 12.4"]
```

| Table | Keys |
|---|---|
| top | `extends`, `name`; both required |
| `[values]` | `effective_date`, `frost_depth_in`, `soil_bearing_psf`, `soil_class`, `seismic_design_category`, `weathering`, `ice_barrier`, `seal_certification`, `deferral_rule` |
| `[climate]` | `ceiling_r`, `floor_r`, `basement_wall_r`, `slab_r`, `window_u_max`, `door_u_max`; all six when the place it extends has no climate table |
| `[[permit_items]]` | `label` and `check_ids` required; `code_refs`; `blocking = false` prints the line without holding up the print; `when_found = true` leaves the line out where its checks find nothing to grade |

The file is refused, by name and key, when it holds an unknown key, a wrong type, a shipped place's
name, a second line with a label the checklist already has, or a check id no check has. `name` and
`[project] jurisdiction` must agree when `preferences.toml` states one: write either this `name` or the
place it extends, or leave the key out. The code editions are not values here, because the rules are
read from one edition of each code. `--profile` still picks a shipped place for one run.

## Where a local value belongs

| The value | Belongs in |
|---|---|
| What a state adopts or states: code editions, climate table, seismic category, statewide wind speed and its rule, the deck-load rule, weathering, regional frost depth, presumptive soil, citations, notice times, the seal's wording, the deferral rule, the checklist, the inspections | the state's folder in `typehaus/jurisdictions/`, as fields of its `JurisdictionProfile` |
| What a city adds: lot limits (setbacks, coverage, height, paving), its own checklist lines, a frost depth it sets by ordinance | the city's file in `typehaus/jurisdictions/`, which extends the state's profile |
| The same, for a place the engine does not ship | `houses/<name>/jurisdiction.toml` |
| A fact about one lot: survey, zoning district, snow load, wind speed, exposure and topography, soil report, frost depth, true north, utilities | `Site`, in `plan/site.py` |
| What the owner wants beyond the code | `preferences.toml` |
| Who to phone, and an extra inspection one office asks for | `inspections.toml` |

The lot's own soil report wins over the place's presumptive soil. A field no profile states prints nothing and
grades UNKNOWN; it never falls back to another state's.

Frost depth is the exception to "the lot wins". `Site.frost_depth` and `[values] frost_depth_in` can
each deepen the state's depth, and the deepest one governs: a shallower figure is read and has no
effect. A place whose state adopts no depth uses what the site or the file states.

To ship a place, add a module to `typehaus/jurisdictions/` that calls `register_profile`, and name it
in `registry._PLACES` after the place it extends. A city's is `dataclasses.replace(STATE, name=...,
...)`.
