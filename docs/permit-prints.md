# Permit prints

`haus print houses/<name>` writes the drawing set. The sheets are drawn for 24x36
(`--paper arch-d`). `--paper ledger` is the same sheets at half size.

| Command | Output |
|---|---|
| `haus print <house> --paper arch-d` | the submittal: plans, structure, details and schedules a plan checker reviews |
| `--set full` | every sheet, trade plans and finish schedules included |
| `--sealed` | refuses unless every engineered item carries a current seal |
| `--split` | also one PDF per sheet |
| `--packet <crew>` | the sheets one crew works from, with their original numbers ([mn-permit-guide.md](mn-permit-guide.md)) |
| `--paper ledger --field` | 11x17 pages at the sheet's own scale, to read and scale from on site |
| `--packet <crew> --field` | one crew's sheets as those 11x17 pages, behind a front page of their own |

`--field` also prints task pages, `TASK-n` (`emit/draw/field/tasks/`): the plan part, schedule rows and details for one job, each taken from the numbered sheets, which govern; a job that fits no page is listed as lost when the print ends.

## US Letter house summary

`haus summary houses/<name>` writes `out/house_summary.pdf` for a home printer
in landscape orientation (11 × 8½ inches). The site page includes a floor index.
Each heated level gets a furnished plan and a room key. The last two pages show
all four elevations and a roof-to-foundation section with selected assemblies.
There is no separate garage page.

Room spans are the maximum inside width and depth, rounded to the nearest inch.
For an L-shaped room those measurements can come from different parts of the room.
Heated area follows the structural perimeter and excludes the garage.
The summary can be generated during design, independently of permit checks.
Use it for reference only. Do not scale it or use it for permits or construction.

## How a set is put together

1. **Views.** Everything drawn has a stable id: `plan.main`, `elevation.north`, `detail.<slice>`,
   `schedule.doors`, `notes.structural`. `emit/draw/view_index.py` gives every id its sheet and
   bubble before anything is drawn, so a reference on a sheet always names a sheet that prints. A
   view the set leaves out is not cited.
2. **Sheets.** Views read together share a sheet when they fit one at a readable scale: opposite
   elevations, the baths, doors with windows, energy with the ventilation certificate, stairs with
   guards, hardware with the engineering register, general notes with the open items (`GROUPS` in `emit/draw/sheet_groups.py`). A
   group that does not fit at its smallest scale stays apart. The shared sheet keeps its first number and no other
   sheet is renumbered. A view the house lists in `[[print.sheets]]` is left where the house puts
   it. Never write a sheet number into a note or a drawing: cite the view
   (`view_index(model).cite("schedule.doors")`). The set is bound G, C, A, S, P, M, E.
   Building sections are placed by rule (`emit/draw/section_cuts.py`): `section.center` always, and
   where the house draws no such cut itself, `section.cross` on a truss across the main roof's ridge
   (the centre cut itself where it already crosses the ridge)
   and `section.stair.<stair>` down each main stair no full cut runs down. A stair's cut goes beside
   the stair schedule when it fits at 3/8" or larger, else on A-320. `section.garage` (A-315) goes
   across the ridge of a garage no other section shows from footing to ridge (`section_garage.py`);
   in a house that lists its own `section.*` views it stays in the full set until listed.
   `section.walls.<wall>`
   (A-330) is a cut across the retaining and court walls no other section goes through
   (`section_walls.py`), marked on the foundation plan too (`foundation_cuts.py`): its stone, beds
   and fills are named by `section_stone.py`, its bars drawn by `section_bars.py`. Every section
   gives a foundation wall and footing their foundation plan marks. A stair cut's headroom, risers, landings
   and rails, and a truss roof's heel and overhang, are lettered by `section_marks.py`. A cut
   through a building beside the house prints that building's own levels (`section_own_levels.py`).
   Plans of one series print at one scale, the largest they all take, and plans at one scale put
   the same corner of the house at the same point of the paper, so sheets overlay
   (`emit/draw/plan_series.py`, the one place that decides either; a builder asks it `spot_of`).
   Heights print one way (`typography.py`): levels through `level_difference`, to 1/8"; a ceiling,
   beam or headroom height through `clear_height`, rounded down to 1/8"; stair rises to 1/16".
3. **Links.** Every sheet number printed on a page is a link, found as the page is saved
   (`emit/draw/sheet_references.py`); `7/A-501` opens that drawing. A number the set does not have
   is listed when the print ends. Never add a link by hand.
4. **Overflow.** Tables flow round the drawings; what does not fit goes on `<sheet>.1`, and the
   print warns.
5. **Issue gate.** The print lists what was lost, overlapped or moved. A set that lost a dimension
   someone builds from (overall, opening, set-out, foundation or framing layout) is written as
   `<name>_not_issued.pdf` and the command exits 1 (`cli/issue_gate.py`).

The cover's START HERE list, and the "First look" bookmarks, are one route of up to 12 sheets
(`emit/draw/reading_route.py`): site, main floor, the other floors, roof, elevations, section,
foundation, framing, door and window schedules, energy. In a bigger house the attic plan, the
energy sheet, the roof plan and the later elevations give way first; the roof framing, a braced
wall plan and the opening schedules always stay.

## What a house sets (`preferences.toml`)

```toml
[print]
issue = "ISSUED FOR PERMIT"      # the purpose line; the engine adds the engineering status under it
permit_add = []                  # view ids (or number prefixes) forced into the permit set
permit_drop = ["detail.SL-D-X"]  # and out of it

[[print.sheets]]                 # views that share a sheet, drawings and tables alike
number = "A-201"
title = "North and south elevations"
views = ["elevation.north", {id = "elevation.south", scale = "1/4"}]
```

To keep a view on a sheet of its own, list it alone. The energy certificate is posted at the
electrical panel: it prints as a boxed block to cut out, with everything Minn. R. 1322.0401
(R401.3) lists (`emit/draw/schedules/certificate.py`). A fact the model does not carry is a blank
on it and an open item beside it. This row takes it, with the ventilation
tables, off the energy sheet (add `--split` for a file of just that sheet).

```toml
[[print.sheets]]
number = "G-005"
title = "Energy code compliance certificate"
views = ["general.ventilation"]
```

The JSON beside the PDF carries an `issue_id`, the short name of one print: it changes when the
model or the sheet layout does.

An unknown id, a view listed twice or a number already taken stops the print and says which.

## Look

- IBM Plex Sans, embedded. Text roles and sizes are in `emit/draw/typography.py` and
  `sheet_style.py`, pens in `lineweights.py` and `pen_styles.py`. Pick a role; never pass a size.
- Color helps and never carries meaning alone: every sheet must read in gray.
- Sheets print names a builder knows, in US units. Model tags and check ids stay off the paper.
- A fact the model does not hold is an open item on the sheet it belongs to, with who closes it
  and when (one of the five phrases of `DUE`). `emit/draw/open_items.py` holds the type;
  `open_item_register.py` numbers every item of the house once, those only on full-set sheets
  last, so the permit set lists 1 to N. The sheet's list, the cover, the register sheet (`general.open_items`) and the
  empty cell (`open_cell(key)`, "Open item 14") all print that number. Nothing is guessed, and
  nothing is left out silently. Items of one `row` print as one that names each subject, and the
  register's SHEET column (`open_item_places.py`) has every sheet that prints the number. Items
  that differ by sheet need a key each and one `row`: two texts under one key print as the first,
  and the print report says so.
- A column or row with nothing in it is not printed (`schedules/table_facts.py`); a dash is for
  "does not apply here". Counts and lists for buying go on full-set sheets, not permit ones.
- `[print.review_stamp]` keeps the plan reviewer's stamp space blank on every 24x36 sheet.

## Marks

A mark means one thing across the whole set, and one schedule row. Framing is numbered once in
`emit/draw/framing_marks.py` (floors bottom up, then roofs), foundations in `foundation_marks.py`,
hardware in `hardware_marks.py`, wall types in `floor_sheet/wall_types.py`; sections key walls and
slabs by those same marks. `mark_key.py` lists every prefix, and G-003 prints the ones a set uses.
A new kind of mark takes a free prefix and a row there. `tests/test_set_marks.py` holds it.

## Trade packets

`takeoff/trade_sheets.py` says which views each trade works from. A detail the house authored goes
to the trades its `Slice.trades` names, or without any to every trade that takes the house's own
details. Framing is the exception: it takes a section or detail only when `Slice.trades` says so
(`takeoff/framing_views.py`), so mark the wall section a framer needs.

## Checking a change

Print the sheet, look at it in color and in gray, and follow one reference from it.
`tests/test_sheet_index.py` caps Catlin's permit set, so a new sheet needs a reason.
