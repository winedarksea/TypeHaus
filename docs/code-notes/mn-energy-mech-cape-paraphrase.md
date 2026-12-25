# Energy, mechanical, fuel-gas and plumbing rules the Cape starter is graded against (Minn. R. 1322, 1346, 4714)

> Independent engineering notes for Type:Haus. Not published, endorsed or reviewed by the
> International Code Council, IAPMO or the State of Minnesota. This file contains no code
> text. Each entry is a summary in our own words, limited to what a check needs. It does not
> substitute for the code: read the edition your jurisdiction has adopted before relying on
> anything here.
>
> Summaries of rules the engine does not grade, and whole code tables, are kept out of the
> public repo; such an entry keeps its citation and Engine note, marked *(summary kept local)*.

Read 2026-12-17 for the starter Cape plan (decisions #163–#166). The editions in force:

- energy is the 2012 IECC residential chapters with Minn. R. 1322 (1322.0010);
- mechanical and fuel gas are the 2018 IMC/IFGC with Minn. R. 1346, which replaces IRC
  chapters 12–24 (1309.0010 subp. 3 C);
- plumbing is the 2018 UPC with Minn. R. 4714 (4714.0050).

Whole tables and the MN text read are in `docs/local-code-notes/mn-energy-mech-cape-paraphrase.md`.

## 1322.0402 envelope (MN Table R402.1.1 and R402.2.8)

- **Table R402.1.1, CZ 6.** Fenestration U 0.32, SHGC NR; ceiling R-49 (fn j: a 6" energy
  heel); wood wall R-20 or 13+5; basement wall R-15; slab R-10 to 3.5 ft (zone 7: 5 ft).
  The slab column names no heated or unheated slab; fn d only ends a heated slab's depth at the
  top of the footing (read again 2026-12-24). Graded: `mn_energy.py`.
- **R402.1.1 (MN) waterproofing.** Poured and block foundation walls are waterproofed per IRC
  R406, from the top interior edge over the top of the wall to the footing. A full-width
  closed-cell sill gasket counts as the top-of-wall part. Exposed waterproofing gets a rigid
  opaque cover to 6" below grade. Planned: P5 foundation assembly.
- **R402.1.1.4–.5 interior rigid insulation.** It must be ASTM C578 or C1289, in contact with
  the wall, with acoustic sealant at vertical edges and at top and bottom, and every joint,
  edge and penetration sealed. No frame-wall fasteners or utilities may pierce it. It must
  meet R402.4's air-barrier rules. A frame wall, if any, may not touch the concrete.
  Planned: P5.
- **R402.2.8 (MN).** Conditioned-basement walls are insulated from the top down to 10 ft below
  grade or to the footing, per the maker. Item a then requires R-15 installed per
  R402.1.1.1–.8 **and at least R-10 outboard**, with interior insulation other than ccSPF
  capped at R-11. Whether item a reaches conditioned basements is open read 4
  (`houses/starter/notes/cape_open_reads.md`).

## R402.4 air leakage (2012 IECC, not amended by 1322)

Testing is mandatory, at ≤ 3 ACH50 in CZ 3–8 (R402.4.1.2; value via the DOE BECP FAQ in
Sources). MN's R402.2.8 exception uses the same test at 2.6. Graded: preference `ach50`.

## 1322.0403 R403.5 ventilation (replaced)

- **Balanced, mandatory.** A balanced system within ±10% of design (R403.5, R403.5.5).
  Kitchen and bath fans outside the system are exempt. Conditioned basements get
  0.02 cfm/sf, or at least one supply and one return separated by half the basement diagonal.
  Intakes and exhausts are dampered.
- **Rates.** Total = 0.02 x conditioned sf (basement included) + 15 x (bedrooms + 1);
  continuous ≥ half of that and ≥ 40 cfm (R403.5.2–.3). Graded:
  `whole_house_ventilation.py`.
- **HRV/ERV.** It meets the HVI 920 72-hour −13°F cold test, or is PE-certified. The
  continuous rate is met at low speed and the total at high (R403.5.5).
- **Forced-air hook-up.** Outdoor air or exhaust may tie to the air handler, **not both**,
  unless controls run the blower with the ventilator (R403.5.9). Ducted to the system, the
  mixed air stays within the furnace maker's limit and the blower averages
  ≥ 0.075 cfm/sf (R403.5.6.1.1 b).
- **Intakes (R403.5.11).** Accessible, 1/4" screen, ≥ 12" above grade, located per 1346.
  Surface fans in the system are ≤ 1.0 sone continuous and ≤ 2.5 sone intermittent (R403.5.7).

## 1346.0501 makeup air (IMC 501.4, replaced)

IMC 505.2 as adopted sends a ducted domestic hood to 1346.0501 for makeup air, and IRC
M1503.6 is not in force (chapters 12–24 are deleted).

**Table 501.4.1 (new dwellings).**

1. Pick the column by the combustion appliances. Column A covers houses whose only
   combustion appliances are power-vented or direct-vented, or that have none.
2. Infiltration = the column's pressure factor x conditioned floor area, unfinished basement
   included. Column A's factor is 0.15 cfm/sf.
3. Exhaust = the dryer at 135 cfm + 80% of the largest exhaust. Column A does not count a
   second exhaust; an interlocked, matched powered makeup air drops the term.
4. Makeup air = exhaust − infiltration; negative means none.

**Table 501.4.2** sizes the opening. Above the passive sizes, a motorized damper or powered
makeup air is required, interlocked with the largest exhaust. A makeup intake is ≥ 12" above
grade, screened, clear of IMC 401.4 and IFGC 503.8. It may not land in a furnace return
plenum unless the furnace maker allows it (501.4.2.4). Planned:
`code.MN_1346_0501_makeup_air` (P6).

## Terminations: IFGC 503.8, IMC 401.4 and 501.3.1 (unamended)

- **Mechanical-draft vent, not direct vent** (a power-vent water heater, IFGC 503.8 item 2).
  ≥ 4 ft below, ≥ 4 ft horizontally from, or ≥ 1 ft above any door, operable window or
  gravity inlet. The terminal bottom is ≥ 12" above grade.
- **Any mechanical-draft vent** (item 1). ≥ 3 ft above any forced-air inlet within 10 ft. A
  direct-vent appliance's own combustion intake is exempt.
- **Direct-vent through the wall** (item 3, Table 503.8). Clearance from any air opening is
  9" for 10–50 kBtu/h and 12" for > 50–150 kBtu/h. Terminal and intake are ≥ 12" above
  grade. Condensing vents do not discharge over walkways (item 4).
- **Outdoor-air intakes** (IMC 401.4). ≥ 10 ft from lot lines and from other buildings on the
  lot. ≥ 10 ft from contaminant sources (vents, chimneys, plumbing vents, streets, parking),
  or ≥ 3 ft below a source within 10 ft.
- **Environmental exhaust** (IMC 501.3.1 item 3: bath fans, ERV exhaust). ≥ 3 ft from lot
  lines and operable openings, ≥ 10 ft from mechanical air intakes. Every exhaust goes
  outdoors with a backdraft damper, never into an attic or crawl (1346.0501 subp. 1).

Planned: `mep.vent_termination_clearance` (P6).

## Plumbing (Minn. R. 4714, 2018 UPC)

- **4715.2215 is repealed** (40 SR 71). The MN Plumbing Code is chapter 4714 on the 2018 UPC.
- **4714.0507.** Deletes UPC 507.6–507.11 and 507.14–507.23; the surviving 507 text was not
  read. *(summary kept local)*
- **4714.0608 (UPC 608.5 replaced).** T&P discharge has no valve or isolation and is full size,
  pointing down. It discharges by gravity through an air gap to a safe place **or within 18"
  of the floor**. It is never trapped, freezing, threaded at the end, into a crawl space, or
  into the heater's pan. Planned: P6 water-heater row.
- **UPC 608.3 expansion tank.** Not amended by 4714; text not read online (IAPMO). The tank is
  provided anyway (decision 42).

## Sources

- revisor.mn.gov/rules/1322.0010, 1322.0402 (published 2026-03-19, history 39 SR 232),
  1322.0403; 1346.0501; 1309.0010; 4714.0050, 4714.0507, 4714.0608; 4715.2215 (read 2026-12-17).
- UpCodes, Minnesota Mechanical Code 2020 (IMC 2018), chapters 4 and 5, and Minnesota Fuel Gas
  Code (IFGC 2018), chapter 5: https://up.codes/viewer/minnesota/imc-2018/chapter/5/exhaust-systems,
  …/imc-2018/chapter/4/ventilation, …/ifgc-2018/chapter/5/chimneys-and-vents (read 2026-12-17).
- DOE BECP FAQ, 2012 vs 2009 IECC air leakage:
  https://www.energycodes.gov/technical-assistance/faqs/were-provisions-air-leakage-changed-2012-iecc-compared-2009-iecc
- MN DLI, R402.2.8 rulemaking excerpt: https://www.dli.mn.gov/sites/default/files/pdf/section-R402-basement-walls.pdf
