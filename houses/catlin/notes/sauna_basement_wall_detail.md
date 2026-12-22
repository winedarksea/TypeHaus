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
- Liner furring: 1/2" plywood strips. Fasten to framing per IRC Table R703.15.2.
- Liner finish: 5/4 shiplap, 5-1/2" face over 5". Basswood, poplar or aspen.
- Wall liner is banded to 90 inches AFF above the finished ceiling at 84 1/16 inches; keep the ceiling/wall vapor-control junction continuous.
- Sauna floor: 3-1/2" slab on R-10 XPS at 25 psi on 10 mil polyethylene.
- Slab perimeter isolation joint: 1" XPS with 1/2" polyurethane sealant.
- {storey_stack:rim:*|SAUNA_LINER_INT_*} Heater clearances, Harvia HPCS11U1H manual Figure 5: 1.2" sides and back, 4" front, 32 1/2" above; room 78" high min. Fence below the rock line, 4" off the front.
- Base: 6" fiber cement replaces shiplap and furring, membrane lapped up it.
- Foundation: pour and steel per the S-100 schedules, over washed stone.

### Keyed
- [K1 @ host#layer:liner-furring:out] Furring to the pour: masonry anchors, embedment verified for the substrate.
- {opening_perimeter:SAUNA_LINER_ON_*} [K2] South window: the 3 1/4" liner deepens the framed rough jamb. Line the jamb through it.
- [K3 @ host#layer:foil-polyiso:out] Return the foil facing into the jamb and seal it. Do not stop it short.
- [K4] Upper lying bench at 42 inches, lower deck at 24 inches and lighting rail at 16 inches AFF.
- [K5] Drop framing: 2x4 wall on the pour, 2x4 ceiling hung from the I-joists.
- [K6] Footing drain: perforated pipe in the stone beside the footing, not under.

### Spec 26 05 00
- Sauna heater: 240 V, 10.5 kW, on a 60 A two-pole breaker. Use #6 THHN in conduit, not NM-B cable. No GFCI breaker: follow the heater manual.

### Spec 07 21 00
- Sauna: tape each polyiso seam and each insulation-to-insulation junction at the wall and ceiling corner.
- Lap the liquid floor membrane up the fiber cement base and flash the polyiso over its top edge.
- Set heat-rated light strips on the framing rails 16" above the floor. Keep drivers and transformers out of the hot zone.
- Sauna air supply: the ceiling hatch over the heater. Keep the low west exhaust.
- Sauna: keep the benches clear of the grilles and plastic pipe behind the insulation.

### Spec 09 28 16
- Bath 2 shower walls: 1/2" glass-mat backer, ASTM C1178 (DensShield), floor to ceiling, grey face out, over the base flange.
- Set the backer corners in flexible sealant and mesh-tape the joints. Prime under the Swanstone adhesive. No liquid membrane.

# Notes

- Detail intent: schematic section showing sauna interior finishes, slab, and foundation bearing. Confirm all dimensions with the project plan set.

- Interior sauna liner (walls + ceiling): 2" foil-faced polyiso (taped seams). Polyiso is held in place with 1/2" plywood furring strips; fasten per IRC Table R703.15.2 (table is for exterior cladding attachment—verify applicability and embedment for interior concrete/framing substrates).

- Interior finish over furring: 5/4 **shiplap** boards (1" actual), rabbeted lap, 5-1/2" face over 5" coverage. Use low thermal conductivity species such as American basswood, Canadian poplar, or aspen — **the species is the burn-safety spec and does not change with the profile.** The lap is a simpler knife grind for the mill and a profile that moves more forgivingly through a 60 F to 190 F cycle than a tongue-and-groove profile would; it changes the board-feet ordered (a lap buries more face width than a tongue) and nothing else: same species, same 5/4 stock, same wall area, same installed $/SF.

- Wall/ceiling junction: detail as continuous layers (insulation meets insulation, wood meets wood). Tape/flash seams as required for vapor control and durability.

- Concrete-substrate case (`SAUNA_LINER_ON_CONCRETE`, `SAUNA_LINER_ON_BASEMENT_8_GARDEN`): on the east face (the center bearing wall) and the south face (the sunken-garden foundation wall) there is no stud bay behind the liner — the 1/2" plywood furring is fastened to the pour itself, so use masonry fasteners with an embedment verified for the substrate rather than the R703.15.2 table cited above, which is written for framing. Layer order, thickness and taping are otherwise identical to the framed case. Consequences to draw: the south wall's rough jamb is 11 1/2" deep — the 8" pour plus the 3 1/2" liner — rather than the bare 8", so the window buck deepens with it, and the foil facing returns into that jamb per `TR-CATLIN-SAUNA-OPENING` rather than dying at the opening. The liner is banded to 90 inches AFF on the south face (`LayerExtent` relative to `LINE_BASE`), above the finished ceiling at 84 1/16 inches because the foundation wall runs its full storey height — 9'-4", so the basement storey can carry a 12 5/8" deck and keep its headroom. The band uses the layout-line slab datum so curb-supported and floor-supported walls terminate at the same elevation. The basement ceiling is joists over the gym and the whole west half — the sauna included, since it sits at x 8'-10" to 18', west of the band — and drywalled everywhere.

- **The south wall is 8".** A 12" pour is needed only to seat a cast concrete deck; the only cast deck in the house, `SL-M-DECK`, lands on the east wall and the centre line, not this one. The south wall (`BASEMENT_8_GARDEN`, and `SAUNA_LINER_ON_BASEMENT_8_GARDEN` here) carries the vertical steel the S-100 schedule gives, per IRC Table R404.1.2(8) at 8" against 45 psf/ft GM soil on a 10' unsupported wall retaining 7' — where 12" and 10" both read NR. Its footing is on the S-100 footing schedule.

- Support framing: 2x4 wall framed against concrete supports the dropped 2x4 ceiling. The primary structure above this room is joists, not a deck — `FS-M-WEST`, 11 7/8" I-joists at 16" o.c. spanning east-west. Hang the drop framing from the joists (the concrete band is east of x=18' and does not reach this room). `emit/draw/detail_components/sauna.py::ceiling_underside_over` reads a joist soffit as readily as a slab's.

- Benches + heater: independent 42" upper bench and 24" lower deck; see sauna_seating.md. Maintain the selected US heater listing and fence.

- **North wall (2026-11-25).** `W-B-SA-N` (2x6, `SAUNA_2X6`, y=95 3/8") is the sauna's north liner wall and the bath's wet wall: the sauna face is the general liner above, the bath face glass-mat board. It carries the bath's drains, vents and the condensate drop in its bays; no sauna-side tile, backer or valve pocket.

- Base: 6" fiber cement baseboard (or tile backer) at bottom of walls replaces T&G and furring. Provide flashing from polyiso over baseboard at top edge. Liquid floor membrane extends up the fiber cement baseboard.

- Floor: 3-1/2" concrete slab over R-10 XPS (≥25 psi) and 10 mil (min) polyethylene sheet (radon/vapor barrier). Top of slab: liquid membrane plus removable duckboards on rubber feet; stainless fasteners. **Superseded for the floor finish:** the model is sealed concrete dished to `FX-B-SAUNA-FD`, duckboards an unmodelled owner option (`sauna_shower_basement_detail.md`).

- Thermal break / isolation joint: 1" XPS with 1/2" polyurethane sealant around sauna slab perimeter (shown schematically).

- Electrical: supply 240V, **60A** 2-pole breaker and wiring to a 10.5 kW sauna heater (Harvia Cilindro PC110E). 2026 NEC 424.5 makes this a continuous load at 125%: 43.75 A x 1.25 = 54.7 A, which a 50A breaker will not carry — the "50A / 10.5 kW max" this note used to print was never arithmetic that closed. Pull **#6 THHN in conduit**, not #8 NM-B: NEC 334.80 caps NM-B at the 60 °C column, making #8 a 40 A conductor. **No GFCI on the heater** — 210.8(A) governs receptacles, 210.8(D)'s appliance list excludes sauna heaters, and the manufacturers advise against it in writing because moisture in the elements' magnesium-oxide fill causes nuisance trips; a 2–4 hour dry burn-in before final inspection is the fix, and a 30 mA GFPE is the fallback if the AHJ insists. The sauna **lights** are on a separate circuit; 2026 210.8(A)(6) (basements) covers receptacles, not them, so their protection follows the luminaire listing. For gas/wood appliances, reference MPC Section 615 and the appliance listing.

- Lighting: Heat-rated 24V LED tape on the new framing rails at 16 inches AFF; no line voltage inside the hot room. Keep drivers/transformers outside it.

- Ventilation: retain the modeled ERV supply above the heater and the low west-wall exhaust at 4 inches AFF; both terminals are adjustable. Keep plastic vent pipe behind insulation.

- Indicators: provide an exterior “in use” light, tied to heater control or via current-sensing relay.

- Foundation: 8" concrete wall; reinforcement and footing per the S-100 schedules. Footing concrete 5000 psi. Footing bears on 6" compacted washed stone aggregate (wider than footing) with French drain located in the wider area, not under the footing. (Same pipe the model calls drain tile — see `basement_to_framed_wall_detail.md`; the two names do not describe two runs.)


## Local shower-wall exception — 2026-11-09 (RETIRED 2026-11-25)

The two tiled 36-inch spans, the Durock/packing build-up and the valve pocket left with the
sauna's shower. The sauna's wood liner now runs unbroken on every wall, and the temperature
qualification question is closed by removal. See [shower_assemblies.md](shower_assemblies.md)
for the basement bath's wet wall.
