# Starter House — Design Brief

A plain two-storey family box, budget-first and detailed for long life (decision 167). It is
the `haus new` scaffold, so every element earns its place: a code line or a researched
default needs it. Its hand-worked numbers are in `notes/starter_basis.md`.

- **Form:** 26' x 36', two full storeys over a full basement. 8:12 raised-heel trusses with
  a flat ceiling and a vented attic; one gable dormer on the south slope, overframed on the
  truss deck over the cold attic (decision 168), with a fixed attic window. The stair is
  stacked and climbs west.
- **Program:**
  - main: south entry with boots, coats and laundry; living SW, dining SE, kitchen NE on the
    x = 20'-6" wet wall; a flex room NW (egress kept) and a 3/4 bath; an east side door
    (D-108, solid core, self-closing) into the attached garage;
    the kitchen is a U round an open floor, stock cabinets and laminate, the money in the sink,
    drawers and hood, carousel corners, and pantry and broom cupboards beside D-108 (decisions 181, 185);
  - garage: two cars, 24' x 22' on the east gable, unconditioned, two 9' x 7' overhead
    doors south, its floor 1'-9" below the main floor (decision 171). Two 9x7 doors are kept for
    appearance; one 16x7 door would be cheaper, by roughly $200-375 in materials before
    installation (retail, December 2026);
  - upper: two child rooms in the west corners, closets back to back; a shared tub bath; a
    study with a door; the primary with a framed walk-in and a private 3/4 bath, each
    reached from the bedroom (the walk-in's wall sits on y=14', not over BM-FLUSH at y=13', so the
    primary's ducts can reach it); linen at the landing;
  - basement: unfinished mechanical, laid out to be finished later (variant `finished-basement`), with a 36 x 42 egress window (Minn. R. 1309.0310) that opens
    south onto a small sunken patio: room for a lounger and a chair, a steel stair up to a gate, no
    engineering (decision 191).
- **Climate:** Minnesota, zone 6/7. Pg 50 psf; V_ult 115 mph, Exposure B, Risk Category II.
- **Envelope targets** (`preferences.toml`):
  - windows U-0.28: Polish double-pane tilt-turns (Aluplast Ideal 4000), 27 1/2 x 48 as the common size and
    matched across the front, sized from a room schedule, not a WWR rule;
  - 2.5 ACH50 (code 3.0);
  - 2x6 walls with insulated structural sheathing (ZIP-R) and unfaced batts behind a smart
    Class II membrane (Minn. R. 1309.0702); R-60 blown cellulose in the attic; R-10 under
    the slab; R-15 ci basement.
  - familiar walls (plain ZIP, OSB and housewrap, 2x4 with foam) are `variants.toml` rows.
- **Acoustics:** closets and baths as buffers, solid-core leaves on the bedroom, flex, study
  and bath doors, batts in the bed/bath partitions (`[acoustics] min_partition_stc = 36`),
  carpet and pad upstairs; bath exhaust rides the ERV.
- **Systems:** dual fuel (96% furnace plus a 2-ton heat pump), a heat-pump water heater, a
  ducted ERV on its own fan, and local exhaust to outdoors.
  - exhaust and vent terminals go out a sidewall or gable end where feasible and the code
    allows, before a roof penetration (a preference only; the plan is not changed for it).
- **Yard:** two small native rain gardens take all four downspouts, a sunny one by the front walk
  and one behind that takes sun or part shade. They should please people who do not know prairie
  plants: low care, dense enough to shade out weeds, flowers early and late, seed heads in fall and
  red stems in winter (decision 189, `notes/rain_gardens.md`).
- **Front walk:** one straight 3' concrete walk joins the drive, the front steps and the patio gate.
  Arctic Fire dogwoods screen the patio.
- **Budget:** lowest first cost that still lasts. Prefer retail parts, prescriptive table rows
  and plain details over engineered or custom work. The trusses are a supplier order: their
  criteria and reactions are on the drawings, not engineered here.
- **Parcel:** a placeholder lot. A real house replaces it with its certified survey (the one
  suppressed check).
