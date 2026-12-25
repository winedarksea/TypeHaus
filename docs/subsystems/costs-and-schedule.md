# Costs and schedule

Prices live in dated **price sheets** (decision #193, `docs/prices-toml-format.md`): shared ones in
`prices/`, a house's own in `houses/<name>/prices/`, either's `private/` gitignored. To re-price,
add a new sheet with its kind, date, place and seller; never edit an old number or put research in a
comment. `cli/price_sheets.py` picks one per half (house before shared, sourced before `guess`,
nearest place, newest by `[book] as_of`); each estimate row carries its `sources`.
Dollars are opt-in: `houses/<name>/prices.toml` holds the choices (`[book]`, `[pins]`,
`[basis]` / `[waste]` / `[contingency]` / `[markup]` / `[tax]`), `costs.toml` (what was
actually paid), `tasks.toml` (work-package status). The engine ships no price data, ever.

- `cli/price_file.py` owns the file format; `cli/prices.py` owns the join to the BOM.
- `takeoff/cost_model.py` is the `net -> waste -> ordered -> contingency -> markup -> tax`
  ladder. A `merged` (installed, split unknown) subtotal is never divided.
- **A trade is the smallest scope some house bids alone; a crew is the house's grouping**
  (decision #115): `[crews]` in `tasks.toml` joins trades for one sub or marks them
  `self_performed`, and `haus bids` writes one package per crew. Trades file by fact in
  `takeoff/cost_facts.py`; never add a trade to fit one house — add a crew.
- `takeoff/tasks.py` derives work packages at (trade x storey), ordered by
  `emit/trades.CONSTRUCTION_SEQUENCE`. Task ids are stable GlobalIds, so re-exporting
  updates rather than duplicates. No durations, crew sizes or dates — the model cannot know
  them.
- **The room owns its paint** (`resolve/room_paint.py`, decision #104): `Room.paint` swaps an
  authored coat and is the coat added to bare gypsum facing a used room; `Room.unpainted`
  strips coatings from its faces and ceiling. An envelope wall's room-face paint (its Class III
  retarder) always stays. Paint is resolved, so model and bill agree: walls bill off their
  layers, ceilings off `model.ceilings` (`takeoff/coating_areas.py`).
- **A coating takes no depth** (`resolve/coatings.py`): `ResolvedLayer.thickness_m` is 0 and
  its ring is zero-width on its host face; emitters draw it as a skin or a stroke, never a solid.
