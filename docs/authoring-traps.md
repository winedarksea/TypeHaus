# Authoring traps

Engine behaviour that has caught an author of a real house. Each was checked on the current code
when written down.

- **A free wall end needs `open_end=True`** on its `Node`. A node with one wall edge and no
  `open_end` is a gap error.
- **A renamed layer can move a wall.** `alignment=face("sheathing-ext")` finds a layer by exact
  name, then by its first word. A face no layer matches is the ERROR `integrity.wall_alignment`,
  but a different layer that shares the first word is picked without a word. Swap a sheathing and
  check the wall's position.
- **A wall more than 1/2" off the axis below it does not stack.** `resolve/stacking.py` makes no
  stack edge and says nothing. Do not fix an alignment by moving foundation stem nodes.
- **An open run of walls has no inside.** The outdoor side of a chain that closes no loop is the
  authored left (a foundation run faces away from the ground it bends round). Name
  `interior_room`, or `FoundationWall.retained_side`, and look at the layers.
- **A slab landing on a floor needs `top_elevation`.** A storey's datum is the top of its joists,
  not the finished floor.
- **A `Slab` used as a stair draws no riser or handrail finding.** Those rules read `Stair`s.
- **A blind `RoughOpening` (`depth=`) is skipped by the envelope checks** (window-to-wall ratio,
  energy, solar, reveal alignment, truss-wall jamb support) and takes no sheathing or cladding
  deduction. It still removes studs. A depth that reaches through the wall is
  `integrity.blind_opening_depth`.
- **A duct or machine inside a `Soffit` names it with `soffit_ref`.** The clear section is derived
  from the soffit's drop, framing, lining and hanger gap; never author a clear width.
- **A duct run with no authored elevation sits in its soffit or joist bay, else on the storey datum.** Give an exposed run its elevation.
