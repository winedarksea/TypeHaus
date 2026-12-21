# HVAC filter and service access

**Scope:** the filters and service faces currently identifiable in the Catlin plan, plus the
Broan B210E75RT intake screen. The plan does not grade a ladder setup or service envelope;
these locations need to stay accessible in the construction layout.

## Access schedule

| Item | Service access | Design direction |
|---|---|---|
| `REG-S-HP-RET` — System 1 return | Stock 12 x 24 x 1 MERV 13 filter behind a hinged face that opens down; reachable from the hall floor. | Keep the entire grille face unobstructed for drop-down filter changes. No ladder or access panel is needed. |
| `EQ-B-ERV` — Broan B210E75RT | Internal MERV 8 washable filters (MERV 13 is an optional disposable filter). Its hinged cabinet door has two latches. The unit is exposed in `RM-B-WORKSHOP` by `FX-B-UTIL-SINK` (2026-11-21), hung with its case bottom at 40", door east facing `W-B-STR3B`. | Preserve the 13" between the east maintenance door and the wall and 3" on the south electrical-box side per Broan's drawing. The case is south of `D-B-CLOSET`'s swing, so the two doors no longer conflict. The condensate lines (`PR-B-ERV-COND`, `PR-B-ERV-EA-DRAIN`, `PR-M-COND-HP3`) run low along the wall and the HP3 drop stands at the south end of the gap. Service from the floor; do not enclose the unit or put storage in the service aisle. |
| `EQ-M-ERV-HOOD-OA` — outdoor intake | 8" RenewAire FA8-P basis hood (1/4" screen) on the WEST wall of the mud closet, `W-M-W1C` (since 2026-11-27): body base +0'-6" main datum, screen ~4'-1" over grade. Broan calls for quarterly inspection for leaves, twigs, ice and snow. | Reachable standing at grade; no ladder. Keep drifted snow and plantings off it. `ED-M-RSD-INIT` sits 12" north; do not store anything in either's working strip. |
| `EQ-S-ERV-HOOD-EA` — outdoor discharge | North wall, second storey: centre +17'-0" main datum, roughly 20' over the north grade. | Inspect from grade with binoculars; clean from an extension ladder or lift only when the airflow display flags it. |
| Gree indoor heads: `EQ-B-HP2-GYM`, `EQ-M-HP2-BED`, `EQ-M-HP2-LIVING`, `EQ-M-HP3-STAIR` | Each exposed wall head has a front filter face (`EQ-B-HP2-GYM` on the gym's west wall, `W-B-CS`, since 2026-11-14). The modeled bases are +6'-10", +7'-6", +7'-6", and +3'-0", respectively. Gree's owner manuals describe quarterly filter cleaning by lifting and pulling the filters forward. | Keep the faces and filter-removal path open. The three high heads require ladder access; the stair head is reachable from the floor. No access panels are needed while the heads remain surface-mounted. |

## ERV operating feedback

The pressure budget in `erv_static_budget.md` uses the clean-filter fan curve and does not
model the reserve consumed as filters load. Broan says VIRTUO maintains selected airflow
despite filter clogging in a typical installation. The unit's LCD reports real-time airflow
and diagnostics; its manual's low-airflow warnings direct the user to inspect the filters,
registers, intake/exhaust hoods, and ductwork. The sources describe no dedicated
filter-loading alarm. Keep quarterly cleaning on the maintenance schedule and check the
airflow display as a performance indicator.

## Before close-in

- Keep `EQ-B-ERV` exposed with its door 13" off `W-B-STR3B` and its electrical box south, toward
  `ED-B-ERV-RC`. Preserve Broan's 13" and 3" clearances at the installed orientation, and keep
  `DU-ERV-EA`'s drain-tee trap reachable for priming.
- Keep the west-wall intake screen clear of plantings and snow storage.
- Keep the System 1 return grilles (`REG-S-HP-RET` 12x24x1, the suite and attic 12x12x1, all
  MERV 13) clear of furnishings and casework.

## Manufacturer references

- [Broan B210E75RT specification sheet](https://broan-nutone.com/getmedia/9863cd5f-e206-478f-a30f-14d30c857c17/Spec_Sheet_B210E75RT_En_2.pdf?ext=.pdf): filter options, real-time airflow, VIRTUO, and service clearances.
- [Broan AI Series installation manual](https://www.broan-nutone.com/getmedia/26847653-1424-49e1-9415-6b2e8becf223/Installation_Guide_AI_2_Broan_En_1.pdf?ext=.pdf): quarterly filter and hood maintenance, hinged door, and airflow troubleshooting.
- [AAF PerfectPleat HC M8 product data sheet](https://aafterms.aafintl.com/-/media/files/aaf/commercial-and-industrial/us-products/pleated-filters/perfectpleat-hc-m8/perfectpleat-hc-m8_prod_mark_sht_afp-1-210.pdf): nominal and actual sizes, MERV 8 rating, airflow capacity, and pressure-drop data.
- [GREE Livo R32 indoor-unit manual](https://www.greecomfort.com/assets/our-products/livo-r32/documents/livo-r32-installation-owner-s-manual-indoor-a.pdf) and [GREE Sapphire R32 system documentation](https://www.greecomfort.com/system-documentation/): quarterly wall-head filter cleaning and access instructions.
