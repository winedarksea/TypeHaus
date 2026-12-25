# Interior finishes

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Base and door casing

**Base and door casing are derived from one `TrimStandard`** (decision #85): records on
`ResolvedModel.base_runs` / `door_casings`, drawn by `geometry_millwork`, billed by the LF in
`interior_trim`. The base kind is the floor's `Material.base_detail`; the stock's
`requires_custom_milling` decides whether it is milled or bought.

## Drywall accessories

**Drywall accessories are derived from one `DrywallStandard`** (decision #103):
`resolve/drywall_trims.py` finds outside corners, J-bead terminations, tile-stop reveals,
trimless-door L-bead and window-return beads (a window with no stool returns its sill too,
#176) off the host faces into
`ResolvedModel.drywall_trims`, billed by the LF in `[drywall_trims]`. Its `led_profile`
(a `ShadowGapProfile`) puts a light run in a gypsum ceiling or soffit in a `shadow_gap`
(`resolve/drywall_led.py`): each leg moved onto the reveal's centre off the washed gypsum
face (`integrity.light_run_host`), the reveal cut from the board, `z_m` on the board face,
the Z bead's depth graded by `mep.plaster_in_depth`. The run's swept section is served to
the viewer, never copied there.
A house that authors none takes `DEFAULT_DRYWALL_STANDARD` (generic beads), so passages and
wall ends are always wrapped.
A free wall end with gypsum on both faces takes a board, its coat and two corner beads
(`resolve/wall_ends.py`, `ResolvedModel.wall_ends`), over the height nothing else occupies.

## Paint

**Paint is derived from one `PaintStandard`** (decision #113, `model/paint.py`): rooms take its
`walls`/`ceilings`/`wet` system through `resolve/room_paint.py`, swapping default coats only;
trim and doors bill in `takeoff/trim_paint.py`; `Material.paint` + `Product.equals` feed A-604.

## The room owns its paint

**The room owns its paint** (`resolve/room_paint.py`, decision #104): `Room.paint` swaps an
authored coat and is the coat added to bare gypsum facing a used room; `Room.unpainted`
strips coatings from its faces and ceiling. An envelope wall's room-face paint (its Class III
retarder) always stays. Paint is resolved, so model and bill agree: walls bill off their
layers, ceilings off `model.ceilings` (`takeoff/coating_areas.py`).

**A coating takes no depth** (`resolve/coatings.py`): `ResolvedLayer.thickness_m` is 0 and
its ring is zero-width on its host face; emitters draw it as a skin or a stroke, never a solid.
