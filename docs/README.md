# docs/ index

Format specs for what the `haus` commands write, plus engineering and process notes. Run
commands as `.venv/bin/haus <cmd> houses/catlin`. House-specific material is in
[../houses/catlin/README.md](../houses/catlin/README.md); decisions are in [../plans/01-decisions.md](../plans/01-decisions.md).

**New here? [new-house.md](new-house.md) takes you from `haus new` to a house that checks clean.**
[plan-source.md](plan-source.md) has the rules for ids and editable plan files, and
[library-presets.md](library-presets.md) the ready-made standards a house can take.

## How the engine works, by subject

[subsystems/](subsystems/): one file per subject (the root `CLAUDE.md` says which to read when), and
[authoring-traps.md](authoring-traps.md): mistakes a new house is likely to make.

## Quantities, bids, ordering, building

| Doc | What it covers |
|---|---|
| [prices-toml-format.md](prices-toml-format.md) | Price sheets and `prices.toml`: format, and which price wins (dollars are opt-in) |
| [variants.md](variants.md) | `variants.toml`: alternatives by area, combining them, the app's Variants panel |
| [bid-package-format.md](bid-package-format.md) | `haus bids`: one unpriced RFQ per crew, summary schedules |
| [order-list-format.md](order-list-format.md) | `haus order`: a retailer's shopping list in packs |
| [countertop-fabrication-format.md](countertop-fabrication-format.md) | `haus countertops`: DXF per piece, shop PDF, piece list |
| [site-state-format.md](site-state-format.md) | `tasks.toml` visits and `inspections.toml`; `haus schedule` / `inspections` |

## Drawings, permit, handoff

| Doc | What it covers |
|---|---|
| [mn-permit-guide.md](mn-permit-guide.md) | `haus permit-check` / `print`: the declared MN subset, trade packets, handoff sequence |
| [jurisdiction-toml-format.md](jurisdiction-toml-format.md) | `jurisdiction.toml`: a city, county or state the engine does not ship, and where each kind of local value belongs |
| [permit-prints.md](permit-prints.md) | How the drawing set is composed: views, sheet grouping, field prints, look rules |
| [permit_needs.md](permit_needs.md) | What a standard residential permit packet contains (background) |
| [review-exports.md](review-exports.md) | `haus render` SVG / PNG / PSD and the shared review-layer stack |
| [review-baseline-format.md](review-baseline-format.md) | `haus review`: the last-reviewed snapshot and the changes against it |
| [print3d.md](print3d.md) | `haus print3d`: lift-off storeys and furniture as 3MF |
| [furniture-ifc-smoke-tests.md](furniture-ifc-smoke-tests.md) | Revit / SketchUp IFC import checklist before a handoff |

## Engineering

| Doc | What it covers |
|---|---|
| [calc-package-format.md](calc-package-format.md) | `haus calcs`: the calculation package layout |
| [calc-sheet-pattern.md](calc-sheet-pattern.md) | How an engineered kind shows its working on a family sheet |
| [engineering-toml-format.md](engineering-toml-format.md) | The seal register (`engineering.toml`) |
| [handoff-bundle-format.md](handoff-bundle-format.md) | `haus handoff`: the bundle a PE receives |
| [routing.md](routing.md) | `haus route`: MEP proposals, diagnostics, acceptance |
| [routing-limits.md](routing-limits.md) | What the router cannot do, and its size caps |

## Geometry references

| Doc | What it covers |
|---|---|
| [simpson-connector-geometry.md](simpson-connector-geometry.md) | Simplified folded-steel connector models |
| [simpson-hanger-geometry.md](simpson-hanger-geometry.md) | Hanger shapes and sources |
| [simpson-tie-geometry.md](simpson-tie-geometry.md) | Tie datums and sources |
| [simpson-base-cap-geometry.md](simpson-base-cap-geometry.md) | Base, cap and heavy-angle meshes |
| [winder-stair-geometry.md](winder-stair-geometry.md) | Winder turn worked by hand: walkline, narrow ends, panels, boxes |

## Process and reference

| Doc | What it covers |
|---|---|
| [RENAME.md](RENAME.md) | Rebrand checklist |
| [design_patterns.md](design_patterns.md) | Alexander's 250 patterns (design reference) |
| [code-notes/](code-notes/) | Public NEC / NFPA paraphrases; whole code tables stay in the gitignored `local-code-notes/` |
