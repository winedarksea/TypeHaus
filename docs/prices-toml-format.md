# Price sheets and `prices.toml`

The engine ships no prices. A house prices itself from:

| File | Holds |
|---|---|
| `houses/<name>/prices.toml` | choices and policy (`[book]`, `[pins]`, `[basis]`, waste, tax, markup), and any row that should override every sheet |
| `houses/<name>/prices/*.toml` | this house's own dated sheets: quotes, guesses, allowances |
| `prices/*.toml` (repo root) | sheets any house can use |
| `private/*.toml` inside either sheet folder | the same format, gitignored |

A house with only a `prices.toml`, and no `[book]`, works exactly as it did before sheets.

## A price sheet

```toml
[sheet]                          # defaults; any row may override a field
kind   = "retail"                # required: retail | list | guide | quote | paid | guess
seller = "Home Depot"
date   = 2026-12-24              # when the price was read
place  = "US"                    # "US-MN", "US-MN-55112": more segments = more local
# optional: url, valid_until, ref (a quote number), tax_included, note

[hardware]                       # the sections and keys below
"LUS210" = { material = { low = 1.6, high = 2.1 }, note = "contractor pack" }
"SCREW"  = { material = 57.99, buys = "250 ea" }     # the price as sold; the engine divides
[framing]
"2x6"    = { material = 0.95, labour = { low = 1.1, high = 2 } }
[concrete]
"slab:PATIO" = { installed = { low = 9, high = 14 }, unit = "SF" }
```

- A row gives `material`, `labour`, both, or one `installed` price nobody can split.
- `buys` divides `material` or `installed`. Labour is always per billed unit.
- `labour = 0` says the labour is billed elsewhere.
- `low` is a good price after asking widely, about one bid in four (p25), not the lowest bidder.
  `high` is a price nine in ten would beat (p90), not the worst case.
- A shop page states no labour, so the labour on a `retail` or `list` row counts as a guess.
  `labour_kind = "guide"` (or any other kind) says where it did come from.
- Prices are US dollars before sales tax. A converted price says so in its `note`; a price
  with tax already in it says `tax_included = true`.
- A yard rate in `[concrete]` or `[wall_structure]` never includes its rebar.
- `[allowances]` is one house's own scope, so only that house's sheets may carry it.
- Name a sheet for its date and subject, `2026-12-24-menards-lumber.toml`. A new price goes in
  a new sheet; the old one stays as history.

## Which price wins

```toml
[book]                           # in the house's prices.toml
use = ["../../prices"]           # any folders, relative to the house or absolute
as_of = 2026-12-24               # sheets dated later are not used yet
place = "US-MN"

[pins]
"hardware:LUS210" = "2026-10-29-menards"   # a sheet's file name, without .toml
```

1. A row in `prices.toml`, then a pin, then the house's own sourced price, a shared sourced
   price, the house's guess, a shared guess. A source always beats a guess; pin a guess to keep it.
2. Within each: the nearest place, then the newest date on or before `as_of` (a row with no date
   takes its file name's), then the last file name. Two different prices that tie down to the file
   name are reported.
3. A sheet for a different place (`US-CA` for a `US-MN` house) is used only when pinned.

Material and labour are chosen separately, so a new shelf price keeps the old labour. A lone
half never replaces an `installed` price until the other half exists too. The two halves must
be in the same unit, and a narrow key with only material beside a broad key with labour
(`2x4:kdat` and `2x4`) is an error rather than lost labour.

A `use` folder or pinned sheet that is not there is a notice at the top of the estimate, and
the rows it priced fall to the next price or to unpriced. A malformed sheet is an error.

The low and high totals add every row's low and every row's high, which no real job does. The
**likely range** beside them (`pricing/likely_range.py`) is the p25 and p90 of the whole: rows of
one trade move together, and two trades only partly.

`haus takeoff` and the Estimate page print what the total rests on: shares by kind and age,
expired quotes, ties and undated rows. `haus takeoff --csv` ends with each price's date,
seller, kind and place. A house with no prices gets every row of its bill with the money
columns blank, ready to send out for a quote.

## Rows in `prices.toml` itself

The section-by-section grammar, loaded by `typehaus.pricing.price_file.load_prices`. The sections
and keys are the same in a sheet.

Every section is optional, and in `prices.toml` every value is either a single number (an exact unit
price) or an inline table `{ low = ..., high = ... }` (a $-range, e.g. quotes from two
yards):

```toml
[framing]        # $ per lineal foot of ORDERED stock, keyed by lumber profile
"2x4" = 0.72
"2x6" = { low = 0.95, high = 1.35 }

[sheet_goods]    # $ per sheet (the row's `sheet` size, 4x8 unless the layer states `sheet_length`), keyed by material tag
osb = 22.50
zip-r = { low = 42.0, high = 55.0 }

[hardware]       # $ per takeoff unit (usually each), keyed by part number
LUS210 = 1.85
"SSA8D" = { low = 0.20, high = 0.27 }   # counted nails and screws are priced PER PIECE (box / count)

[concrete]       # $ per cubic yard placed, keyed by solid category (slab, footing, ...)
slab = { low = 180, high = 240 }

[site]           # stormwater, planting and aggregate solids by the yard (drain_tile, drywell, ...)
drywell = { low = 150, high = 350 }

[planting]       # $ per plant (or LF of wire), keyed by the plant type's tag; inside the total
"PT-PAN-NORTHWIND" = { material = { low = 9, high = 16 }, labour = { low = 6, high = 12 } }

[solids]         # every other solid; a row with a material needs a "category:assembly" key
"glazing:GLAZED_WALL_MULTIWALL_16MM" = { low = 7200, high = 12000 }

[steel_members]  # $ per LINEAL FOOT of a rolled steel member, keyed by its AISC section
"L3.5x3.5x0.25" = { material = { low = 14, high = 24 }, labour = { low = 20, high = 45 } }

[floor_heat]     # $ per lineal foot of element/wire, keyed by system name
electric = 12.0

[placeables]     # $ each, keyed by catalog type tag
wolf-range-36 = { low = 9500, high = 12500 }

[shelving]       # $ per square foot of ordered factory shelf stock, keyed by material tag
factory-oak-shelf = { material = 8.50 }

[furnishings]    # $ each, keyed by catalog type tag — the same rows [placeables]
ikea-sofa-84 = { low = 700, high = 2400 }   # reads, but reported beside the total

[conduit]        # $ per lineal foot of raceway: a bare size is EMT, else "ENT 0.5" / "PVC 1"
"0.75" = { material = { low = 0.9, high = 1.8 }, labour = { low = 4, high = 8.5 } }

[conduit_fittings]  # $ each, keyed "<kind> <MATERIAL> <size>"; $0 elbows = field bends
"strap EMT 0.75" = { low = 0.20, high = 0.50 }

[electrical_boxes]  # $ each, keyed by the BoxStandard row's box or cover Product tag (or <tag>:<mounting>)
"PROD-RACO-232" = { material = { low = 3, high = 6 }, labour = { low = 15, high = 35 } }

[conductors]     # $ per CONDUCTOR-foot of branch wire, keyed by circuit pole count
"1" = { material = { low = 0.20, high = 0.35 }, labour = { low = 0.30, high = 0.75 } }

[solar_modules]  # $ per WATT DC, keyed by module product — modules, racking, rapid shutdown
"Aptos 440 W module" = { low = 3.00, high = 5.20 }

[data_raceways]  # $ per lineal foot of low-voltage raceway, keyed by service (data / spare)
data = { low = 2.80, high = 6.40 }
```

`structural_solids` prices in four sections, and each row lands in exactly one
(`takeoff/solid_sections.py`): `[concrete]` (cast concrete), `[timber]` (engineered and
treated lumber), `[site]` (the drainage, landscaping and earth trades) and `[solids]` (the
rest). A rate authored in the wrong one is a hard error naming the right one.

`[steel_members]` is the one family `[concrete]` and `[timber]` cannot buy, and it is worth
saying why it is not a row of either. Both of those price a `structural_solids` row by the
CUBIC YARD, keyed on the solid's category. A steel angle fits neither: `[timber]` refuses it
on material, `[concrete]` would sell it at a ready-mix rate, and in practice a lintel simply
billed **$0** — a silent under-estimate rather than a visible gap. Steel is bought by the foot
of a NAMED SECTION, and the name is load-bearing: an `L3.5x3.5x0.25` and an `L3.5x3.5x0.375`
share a bounding box and are different purchases, which no volume can distinguish. So the key
is the member's own `size` string, in the decimal AISC spelling the plan authors (the fraction
spelling is deliberately not parsed — `integrity.member_profile_parses` reports it rather than
guessing), and `takeoff/steel.py` takes those members OUT of `structural_solids` so a house
that prices them here cannot also price them there. `ea` is available as an alternate unit for
a shop-fabricated piece bought as one part.

## Driven allowances

`[allowances]` is the one section with no BOM table behind it: a flat lump sum for scope the
model does not resolve, synthesised as a row at quantity 1 with unit `ls`. A row may instead
name a **driver** — a numeric field on a BOM table the model *does* resolve — and become
`rate x model quantity` without leaving the table:

```toml
[allowances]
# undriven: quantity 1, unit "ls", the number written is the line total
site-general-conditions = { low = 35000, high = 80000 }

# driven: the rate is $/SF and the SF comes from the model
roof-ventilated-underlayment-mat = { low = 1.00, high = 1.85, unit = "SF",
                                     driver = "envelope_layers.net_area_sqft[material=standing-seam]" }
finish-door-hardware = { low = 84, high = 306, unit = "ea",
                         driver = "openings.count[kind=door]" }
electrical-afci-gfci-breakers = { low = 39, high = 81, unit = "ea",
                                  driver = "panel_schedule.rows" }
envelope-air-sealing-and-blower-door = { low = 0.50, high = 1.20, unit = "SF",
                                         driver = "space_summary.gross_sf" }
```

Grammar: `"<bom_table>.<field>"`, summed over the table, with an optional
`[<field>=<value>,...]` filter whose clauses are ANDed. Two extras:

- the pseudo-field **`rows`** counts rows, for a table that carries no count column (a panel
  schedule is one row per circuit);
- **`space_summary.conditioned_sf`** and **`space_summary.gross_sf`** are the two addressable
  scalars, read from the `areas` mapping the caller supplies.

Five rules the loader and the estimate enforce:

1. Only `[allowances]` may carry a `driver`. Every other section already joins the BOM
   through `ESTIMATE_PLANS`, and a second per-row quantity source would shadow it silently.
2. A driver that cannot be resolved — unknown table, a field no row carries, a scalar with no
   `areas` behind it — is a hard error naming the key. It never becomes zero.
3. A driver that resolves *to* zero reports the row as **unpriced**, not as a $0 line.
4. A filter compares **typed** off the row's value — a bool reads `true`/`True`, a number
   compares numerically (`diameter_in=3` matches `3.0`), anything else as exact text — and
   `field!=value` **excludes** (`openings.count[kind=door,operation!=pocket]`).
5. `envelope_layers` reports a **layer, not a plane**, so `[scope=roof]` sums every stacked
   layer. Two filters (`[scope=roof,function=cladding]`) are usually what you want.

`haus takeoff` lists every driven allowance whose quantity was measured off BOM rows another
section also **priced**. It is a finding, not an error — measuring a roof vent mat off the
standing seam's area is right, billing the standing seam twice is wrong, and the two drivers
are the same shape — but it is the only automatic check `[allowances]`'s "must be scope no
other section prices" rule has ever had.

Unpriced rows are never silently dropped from a total: every estimate carries the list of
quantity rows it could not price, so a partial catalog reads as a partial estimate rather
than a low bid.

Nor are they silently *added*: what a sofa costs is not what the house costs. Sections in
`EXCLUDED_FROM_TOTAL` are priced and reported like any other and then summed into
`excluded_total` rather than `total`, which is why there is a `[furnishings]` table with
the same keys as `[placeables]` — where the line falls between built-in and loose is the
owner's call, made by which table a type is written into, and no type may sit in both.
