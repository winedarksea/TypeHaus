# Electrical and lighting

Read before you change this subject. Decision numbers point to `plans/01-decisions.md`.

## Device boxes

**Device boxes are derived from one `BoxStandard`** (decision #93): `resolve/device_boxes.py`
reads the host face (bare concrete/masonry → surface, framed cavity → flush, a box a raceway
reaches → `flush_raceway`) into `ResolvedModel.device_boxes`; a surface box gets a derived
3/4" EMT NM sleeve to the ceiling, and a `FloorHeat.thermostat_ref` its two ENT leads — both
`derived` `ResolvedConduitRun`s. Graded by `electrical.box_fill`, billed in `[electrical_boxes]`.
A `recessed_into_host_surface` device inside a blind `RoughOpening` takes a surface box on the
recess plane (finish face + `normal_gap`), fed from the framing beside it, so no sleeve.
Neighbouring flush devices on one face form a **gang bank** (`resolve/device_banks.py`): one
N-gang box, snapped to `gang_pitch`, and a derived `wall_plate` from `BoxStandard.plates`; every
box record is a bank (`device_tags`, `boxes_by_device`). A device symbol draws only its face
proud of the plate (`footprint` = face width x projection); the body is `rear_projection`.
A box solid carries a `body_mesh` (`resolve/device_box_mesh.py`: round, raised cover, mud ring)
and its colour from `BoxRow.material_ref`. Its mount is `BoxRow.support` (decision #149,
`resolve/box_supports.py`): a nail-on wall box is seated against the nearest clear stud face
(the bank moves), a bar spans joist face to face, and a mount that cannot reach FAILs
`electrical.box_support`; the mount is its own `electrical_box_support` solid.
A ceiling fixture or hardwired alarm head that mounts to a box (not a housing/wafer, not
PSU-fed) takes a `host="ceiling"` record (`resolve/ceiling_boxes.py`, decision #140; under a
bare deck, a surface box on the member over its point): never banked or sleeved, graded by
`electrical.ceiling_box_framing` (a clash moves the fixture) and `ceiling_box_support` (a
fan's row is `fan_rated`). A `remote_box` type (a knuckle flood on
its own plate) takes no box over its point: a surface junction box derives on the nearest
framing member beside it, within a 6 ft whip and inside the deck outline
(`resolve/remote_feed_box.py`).

## NEC labels

**NEC labels are derived, never authored** (decision #134): `resolve/electrical_labels.py` reads each
label's trigger (PV, a source circuit, the service, an ESS, a heating cable, a remote EVSE breaker) into
`ResolvedModel.electrical_labels`, wording from the paraphrase docs only. House inputs go on the one
`LabelStandard`; an unauthored one is UNKNOWN in `electrical.label_inputs`. Billed in
`[electrical_labels]`, printed on E-605.

## LED construction

**LED construction is derived from one `LedStandard`** (decision #137, `model/led.py`): a
strip type's `LedStrip` names its tape (width, feed limit, reel, rigid `modules`) and its
`LedChannel`; `resolve/led_sections.py` builds every run's section (body, tape, lens, end caps;
modules swept per piece) and emitters sweep it through `geometry.light_run_shells`.
`resolve/led_leads.py` derives driver→controller and controller→feed leads
(`ResolvedModel.led_leads`, functional route, gauge by drop, NEC Ch. 9 Table 8). Graded by
`electrical.light_run_fit`, `led_gear_access` (concealed gear needs an opening in reach),
`led_wiring` and `led_voltage_drop`; billed in `[light_run_materials]`. A driver is
`DeviceKind.LED_DRIVER`, sized on `rated_output_w`, loading its branch at `input_va`.
An exterior surface run along a corrugated soffit edge is hosted on the Sill to Soffit's
flange (`resolve/trim_led.py`, decision #143); a rake soffit takes that receiver too.

## Luminaire placement

A garage opener is found by `fixture_class` `GARAGE_DOOR_OPENER`, not its symbol.

**Luminaire placement is a derived advisory** (decision #151): `advisory.luminaire_placement` (`checks/mep/lighting_placement.py`) flags a ceiling fixture over a tall body, a can near a tall face, a hung service under a surface fixture, and the garage door's panel zone and opener rail line. A body is an Appliance/Equipment or `storage`/`work_surface` Furniture; thresholds are `MepPreferences.luminaire_*`.

## Backup power

`BackupStandard` states the house's backup gear; a circuit's `load_class` sorts it.

## PV yields

`[mep] pv_strong_day_kwh_per_kw` / `pv_december_day_kwh_per_kw` are house preferences.

## Placement

`advisory.body_in_wall` flags a placed body inside a wall (`checks/advisory/body_in_wall.py`).
