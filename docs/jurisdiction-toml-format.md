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
| `[climate]` | `ceiling_r`, `floor_r`, `basement_wall_r`, `slab_r`, `window_u_max`, `door_u_max`; all six when the place it extends has no climate table. Also `zone`, `neighbour_zone`, `wall_u_max`, `ach50_max`, and the `code` and `table` the sheets cite |
| `[[permit_items]]` | `label` and `check_ids` required; `code_refs`; `blocking = false` prints the line without holding up the print; `when_found = true` leaves the line out where its checks find nothing to grade; `plain`, the line in a homeowner's words; `closed_by`, who settles it and when |

The file is refused, by name and key, when it holds an unknown key, a wrong type, a shipped place's
name, a second line with a label the checklist already has, or a check id no check has. `name` and
`[project] jurisdiction` must agree when `preferences.toml` states one: write either this `name` or the
place it extends, or leave the key out. The code editions are not values here, because the rules are
read from one edition of each code. `--profile` still picks a shipped place for one run.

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
effect. A place whose state adopts no depth uses what the site or the file states.

## The books

A check whose rule comes from a code book names that book (`@check(requires=)`), and a place lists the
books it adopts (`JurisdictionProfile.books`). `typehaus/jurisdictions/books.py` holds the list: the
2018 IRC, IMC and UPC, the 2026 NEC, the 2012 IECC, and Minnesota's own rules.

- **One edition of each.** A place on another edition leaves the book off its list. Its rules then do
  not run for that place.
- **A rule that does not run is never a pass.** `haus check`, the viewer's findings and the
  calculation package's scope page each name it once a book, and its line on the permit checklist
  stays open.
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
a shipped one. Books, editions, citations, local rules, the one-call law and the inspections are read
from Python only.

`tests/test_testland.py` moves the starter to Testland, a made-up place that adopts the model books
alone, and fails on any line that names Minnesota. It reads the findings, checklist, permit set,
calculations, handoff bundle, bill, one bid package, schedule and inspections; its docstring lists
what it does not read. Run it after adding a rule or a printed line that cites a code.
