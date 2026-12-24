---
title: "Sauna Basement Wall Detail Notes"
applied_to:
  - detail: sauna_basement_wall_detail
tags:
  - basement
  - sauna
  - slab
  - waterproofing
  - insulation
source:
  - sauna_basement_wall_detail.py
---

**Seating revision, 2026-11-25:** [sauna_seating.md](sauna_seating.md) supersedes earlier
bench layouts and heights. Two 80 9/16 × 28-inch decks run along the west wall, an upper
lying bench at 42 inches and a lower deck at 24 inches carrying the reading recliner; the
reading platform is retired. The room gave its north 2' to the bath and lost its shower
(2026-11-25). Finished ceiling is 84 1/16 inches AFF; use that surface for headroom and
heater checks.

## Sheet notes

### General
- Sauna liner: 2" foil-faced polyiso, taped seams, over the wall and the ceiling.
- Liner furring: 1/2" x 3-1/2" plywood strips. Fasten to framing per IRC Table R703.15.2.
- Liner finish: 3/4" shiplap, 5-1/2" face over 5". Basswood walls, aspen ceiling.
- Wall liner runs to 90", past the ceiling. Keep vapor control continuous.
- Sauna floor: 3-1/2" slab on R-10 XPS, 25 psi, on 10 mil poly. Edge: 1" XPS, 1/2" sealant.
- {storey_stack:rim:*|SAUNA_LINER_INT_*} Heater clearance (Harvia, Figure 5): 1.2" sides and back, 4" front, 32 1/2" above. Fence 4" off the front.
- Base: 6" fiber cement replaces shiplap and furring, foil flashed over its top.
- Foundation: pour and steel per the S-100 schedules, over washed stone.

### Keyed
- [K1 @ host#layer:liner-furring:out] Strips over the south curb: masonry anchors into the pour.
- {opening_perimeter:SAUNA_LINER_ON_*} [K2] South window: the 3 1/4" liner deepens the framed rough jamb. Line the jamb through it.
- [K3 @ host#layer:foil-polyiso:out] Return the foil facing into the jamb and seal it. Do not stop it short.
- [K4] Upper lying bench at 42 inches, lower deck at 24 inches and lighting rail at 16 inches AFF.
- [K5] Dropped ceiling: 2x10 at 16" o.c. below the floor joists, above the foil.
- [K6] Footing drain: perforated pipe in the stone beside the footing, not under.

### Spec 26 05 00
- Sauna heater: 240 V, 10.5 kW, on a 60 A two-pole breaker. Use #6 THHN in conduit, not NM-B cable. No GFCI breaker: follow the heater manual.

### Spec 07 21 00
- Sauna: tape each polyiso seam and each insulation-to-insulation junction at the wall and ceiling corner.
- Flash the polyiso over the top edge of the fiber cement base.
- Set heat-rated light strips on the framing rails 16" above the floor. Keep drivers and transformers out of the hot zone.
- Sauna air supply: the ceiling hatch over the heater. Keep the low west exhaust.
- Sauna: keep the benches clear of the grilles and plastic pipe behind the insulation.

### Spec 09 28 16
- Bath 2 shower walls: 1/2" glass-mat backer, ASTM C1178 (DensShield), floor to ceiling, gray face out, over the base flange.
- Set the backer corners in flexible sealant and mesh-tape the joints. Prime under the Swanstone adhesive. No liquid membrane.

# Notes

- Detail intent: schematic section showing sauna interior finishes, slab, and foundation bearing. Confirm all dimensions with the project plan set.

- Interior sauna liner (walls + ceiling): 2" foil-faced polyiso (taped seams). Polyiso is held in place with 1/2" x 3-1/2" plywood furring strips; fasten per IRC Table R703.15.2 (table is for exterior cladding attachment—verify applicability and embedment for interior concrete/framing substrates).

- Interior finish over furring: 4/4 **shiplap** boards (3/4" actual), rabbeted lap, 5-1/2" face over 5" coverage. Use low thermal conductivity species such as American basswood, Canadian poplar, or aspen — **the species is the burn-safety spec and does not change with the profile.** The lap is a simpler knife grind for the mill and a profile that moves more forgivingly through a 60 F to 190 F cycle than a tongue-and-groove profile would; it changes the board-feet ordered (a lap buries more face width than a tongue) and nothing else: same species, same 4/4 stock, same wall area, same installed $/SF.

- Wall/ceiling junction: detail as continuous layers (insulation meets insulation, wood meets wood). Tape/flash seams as required for vapor control and durability.

- Curb case (`SAUNA_LINER_ON_GARDEN_CURB`, `W-B-S2`): the south wall's bottom 7 1/4" is a 6" pour with no stud bay, so the plywood strips take masonry fasteners with an embedment verified for the substrate, not the R703.15.2 table above. Layer order, thickness and taping match the framed walls.

- South wall above the curb (`SAUNA_LINER_ON_EXT_2X6_LP`, `W-B-S2-FR`): the liner over 2x6 studs, fiberglass bays, ccSPF and LP panel outboard. The liner stops 90 inches above the slab, over the 84 1/16 inch finished ceiling. The east wall (`W-B-CS`, `SAUNA_LINER_INT_2X6_BRG`) is the 2x6 bearing wall; the west and north walls are `SAUNA_2X6`, mineral wool in the bays. The window jamb takes the 3 1/4" liner (`TR-CATLIN-SAUNA-OPENING`).

- Ceiling: the same liner (aspen boards) under a 10 1/4" service cavity framed with 2x10 at 16" o.c. below `FS-M-WEST` (11 7/8" I-joists at 16" o.c.). Pipes and the supply duct run in the cavity, outboard of the foil. `emit/draw/detail_components/sauna.py::ceiling_underside_over` reads the joist soffit.

- Benches + heater: independent 42" upper bench and 24" lower deck; see sauna_seating.md. Maintain the selected US heater listing and fence.

- **North wall (2026-11-25).** `W-B-SA-N` (2x6, `SAUNA_2X6`, y=95 3/8") is the sauna's north liner wall and the bath's wet wall: the sauna face is the general liner above, the bath face glass-mat board. It carries the bath's drains, vents and the condensate drop in its bays; no sauna-side tile, backer or valve pocket.

- Base: 6" fiber cement baseboard (or tile backer) at bottom of walls replaces T&G and furring. Provide flashing from polyiso over baseboard at top edge.

- Floor: 3-1/2" concrete slab over R-10 XPS (≥25 psi) and 10 mil (min) polyethylene sheet (radon/vapor barrier). Top of slab: sealed concrete dished to `FX-B-SAUNA-FD`; removable duckboards are an unmodelled owner option (`sauna_shower_basement_detail.md`).

- Thermal break / isolation joint: 1" XPS with 1/2" polyurethane sealant around sauna slab perimeter (shown schematically).

- Electrical: supply 240V, **60A** 2-pole breaker and wiring to a 10.5 kW sauna heater (Harvia Cilindro PC110E). 2026 NEC 424.5 makes this a continuous load at 125%: 43.75 A x 1.25 = 54.7 A, which a 50A breaker will not carry — the "50A / 10.5 kW max" this note used to print was never arithmetic that closed. Pull **#6 THHN in conduit**, not #8 NM-B: NEC 334.80 caps NM-B at the 60 °C column, making #8 a 40 A conductor. **No GFCI on the heater** — 210.8(A) governs receptacles, 210.8(D)'s appliance list excludes sauna heaters, and the manufacturers advise against it in writing because moisture in the elements' magnesium-oxide fill causes nuisance trips; a 2–4 hour dry burn-in before final inspection is the fix, and a 30 mA GFPE is the fallback if the AHJ insists. The sauna **lights** are on a separate circuit; 2026 210.8(A)(6) (basements) covers receptacles, not them, so their protection follows the luminaire listing. For gas/wood appliances, reference MPC Section 615 and the appliance listing.

- Lighting: Heat-rated 24V LED tape on the new framing rails at 16 inches AFF; no line voltage inside the hot room. Keep drivers/transformers outside it.

- Ventilation: retain the modeled ERV supply above the heater and the low west-wall exhaust at 4 inches AFF; both terminals are adjustable. Keep plastic vent pipe behind insulation.

- Indicators: provide an exterior “in use” light, tied to heater control or via current-sensing relay.

- Foundation: 6" curb pour on the south; reinforcement and footing per the S-100 schedules. Footing concrete 5000 psi. Footing bears on 6" compacted washed stone aggregate (wider than footing) with French drain located in the wider area, not under the footing. (Same pipe the model calls drain tile — see `basement_to_framed_wall_detail.md`; the two names do not describe two runs.)


## Local shower-wall exception — 2026-11-09 (RETIRED 2026-11-25)

The two tiled 36-inch spans, the Durock/packing build-up and the valve pocket left with the
sauna's shower. The sauna's wood liner now runs unbroken on every wall, and the temperature
qualification question is closed by removal. See [shower_assemblies.md](shower_assemblies.md)
for the basement bath's wet wall.
