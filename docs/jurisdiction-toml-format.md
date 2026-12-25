# `jurisdiction.toml`: a place the engine does not ship

`preferences.toml` names one of the engine's places in `[project] jurisdiction`. A house in a city or
county the engine does not ship adds `houses/<name>/jurisdiction.toml`, which extends a shipped place
with its own values and checklist lines. It cannot add or change a rule: a rule is code.

Two places can be extended:

| Place | For |
|---|---|
| `mn-2020` | a city or county in Minnesota: the state's books, values, checklist and inspections |
| `model-2018` | anywhere else: the model codes alone (2018 IRC, IMC and UPC, 2026 NEC, 2012 IECC), with no local value |

What `model-2018` leaves out prints nothing and grades UNKNOWN until the file states it: frost depth,
soil, seismic category, climate table, weathering, ice barrier, seal wording and deferral rule. It has
no statewide wind rule, radon rule, one-call law, state form or inspection list, and a file cannot
state those. Snow and wind are the lot's, on `Site`.

A checklist line whose rule is in no book the place adopts prints open, in red, as "not graded here", and
does not hold up `haus print`. Another failure or unknown on the same line still does.

```toml
extends = "model-2018"           # a shipped place
name = "river-county"            # what every report and sheet calls this one
enforced_code = "2021 State Residential Code"   # the place's own code, by name
books = ["irc-2018", "imc-2018", "nec-2026", "iecc-2012"]   # the ones it keeps: no UPC here

[values]                         # any of these; the rest come from the place it extends
frost_depth_in = 18
soil_bearing_psf = 2000
seismic_design_category = "B"

[climate]                        # the place's prescriptive envelope table; made-up figures here
zone = "4A"
ceiling_r = 40
floor_r = 20
basement_wall_r = 10
slab_r = 10
window_u_max = 0.33
door_u_max = 0.33

[[permit_items]]                 # one more line on the permit checklist
label = "Tree preservation"
check_ids = ["code.R401_3_grading"]
code_refs = ["River City Code 12.4"]
```

| Table | Keys |
|---|---|
| top | `extends`, `name`; both required. `enforced_code`, the code the place enforces where it is not the edition the rules are read from. `books`, the base's books the place keeps; it cannot add one |
| `[values]` | `effective_date`, `frost_depth_in`, `soil_bearing_psf`, `soil_class`, `seismic_design_category`, `weathering`, `ice_barrier`, `seal_certification`, `deferral_rule` |
| `[climate]` | `ceiling_r`, `floor_r`, `basement_wall_r`, `slab_r`, `window_u_max`, `door_u_max`; all six when the place it extends has no climate table. Also `zone`, `neighbour_zone`, `wall_u_max`, `ach50_max`, and the `code` and `table` the sheets cite. A `zone` other than the base's needs all six, `wall_u_max` and `ach50_max` beside it |
| `[[permit_items]]` | `label` and `check_ids` required; `code_refs`; `blocking = false` prints the line without holding up the print; `when_found = true` leaves the line out where its checks find nothing to grade; `plain`, the line in a homeowner's words; `closed_by`, who settles it and when |

The file is refused, by name and key, when it holds an unknown key, a wrong type, a shipped place's
name, a second line with a label the checklist already has, or a check id no check has. `name` and
`[project] jurisdiction` must agree when `preferences.toml` states one: write either this `name` or the
place it extends, or leave the key out. The code editions are not values here, because the rules are
read from one edition of each code. `enforced_code` is words only: the cover, the calculation package
and `haus permit-check` print "checked against the 2018 International Residential Code; river-county
enforces the 2021 State Residential Code; the differences have not been examined". `--profile` still picks a shipped place for one run.

## Where a local value belongs

| The value | Belongs in |
|---|---|
| What a state adopts or states: code books and editions, local rules by subject, the one-call law, its own forms, climate table, seismic category, statewide wind speed and its rule, the deck-load rule, weathering, regional frost depth, presumptive soil, citations, notice times, the seal's wording, the deferral rule, the checklist, the inspections | the state's folder in `typehaus/jurisdictions/`, as fields of its `JurisdictionProfile` |
| What a city adds: lot limits (setbacks, coverage, height, paving), its own checklist lines, a frost depth it sets by ordinance | the city's file in `typehaus/jurisdictions/`, which extends the state's profile |
| The same, for a place the engine does not ship | `houses/<name>/jurisdiction.toml` |
| A fact about one lot: survey, zoning district, snow load, wind speed, exposure and topography, soil report, frost depth, true north, utilities | `Site`, in `plan/site.py` |
| What the owner wants beyond the code | `preferences.toml` |
| Who to phone, and an extra inspection one office asks for | `inspections.toml` |

The lot's own soil report wins over the place's presumptive soil. A field no profile states prints nothing and
grades UNKNOWN; it never falls back to another state's.

Frost depth is the exception to "the lot wins". `Site.frost_depth` and `[values] frost_depth_in` can
each deepen the state's depth, and the deepest one governs: a shallower figure is read and has no
effect, and the frost finding says so. On `model-2018`, which adopts no depth, the figure the file or
the site states governs, however shallow.

## The books

A check whose rule comes from a code book names that book (`@check(requires=)`), and a place lists the
books it adopts (`JurisdictionProfile.books`). `typehaus/jurisdictions/books.py` holds the list: the
2018 IRC, IMC and UPC, the 2026 NEC, the 2012 IECC, and Minnesota's own rules.

- **One edition of each.** A place on another edition leaves the book off its list. Its rules then do
  not run for that place.
- **A rule that does not run is never a pass.** `haus check`, the viewer's findings and the
  calculation package's scope page each name it once a book, and its line on the permit checklist
  prints open, in red. That line does not block unless something else on it is open too.
- **A model rule that a state only renumbers belongs to the model book.** The profile's `citations`
  give the state's words for it. A rule the state wrote or rewrote belongs to the state's book.
- **A local value inside a model rule** is a field of `LocalRules`: the law that asks for a CO alarm in
  every house, a radon system, the wall-top tie. Where a place states none, nothing cites one.

A `Tier.CODE` check that names no book needs the IRC. Any other check that names none runs everywhere,
and most structural and MEP checks are like that by design: they compute, or read a maker's table, and
cite the IRC, ACI and UPC sections behind them. A place that has not adopted one of those still sees
the citation.

## Shipping a place

Add a Python module to `typehaus/jurisdictions/` beside `minnesota/`, and name it in
`registry._PLACES` after the place it extends. The module calls `register_profile` with a
`JurisdictionProfile`: its editions, books, climate table, citations, `LocalRules`, one-call law
(`LocateRule`), checklist and inspections. A city's is `dataclasses.replace(STATE, name=..., ...)`.

`jurisdiction.toml` cannot do this. It states the values in the table above for a place that extends
a shipped one, and may leave a book off. Editions, citations, local rules, the one-call law and the
inspections are read from Python only.

`tests/test_testland.py` moves the starter to Testland, `model-2018` with made-up values, and fails on
any line that names Minnesota. It reads the findings, checklist, permit set, calculations, handoff
bundle, bill, one bid package, schedule and inspections; its docstring lists what it does not read.
Run it after adding a rule or a printed line that cites a code.
