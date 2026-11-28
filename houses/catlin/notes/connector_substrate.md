# Connector fastener substrate — hand basis

**House:** catlin
**Written:** 2026-11-28.
**Oracle for:** `checks/structural/connector_substrate.py`, reported by
`structural.connector_substrate`; reproduced by `tests/test_connector_substrate.py`.
**Schedules:** `library/hardware/connector_schedules.py` (`CONNECTOR_FASTENERS`,
`FASTENER_SUBSTRATES`); fields on `ConnectorFastening` in `hardware/connector_fastening.py`.

## 1. The installation requirement

Simpson Strong-Tie publishes a wood connector's fasteners as nails and Connector Screws set
into wood, and does not publish a row that puts them into anything else.

- C-C-2026 "offers fastener information for every Simpson Strong-Tie connector used in wood
  construction" (Simpson Structural Engineering Blog, *Fastener Substitutions in Connectors*,
  seblog.strongtie.com/tag/nails/).
- Connectors "have been designed and tested for use with specific types and sizes of nails"
  and Simpson Strong-Tie Connector Screws; Simpson "will not guarantee connector performance
  when alternate fasteners are used" (Simpson Strong-Tie news release, *The Hidden Costs of
  Saving on Fasteners*, news.strongtie.com/469184-...).
- "Other types of screws shall not be substituted" for SD screws, and a connector takes
  nails or screws, not both unless its load table says so (seblog.strongtie.com/2016/09/
  pick-connector-series-selecting-fasteners/).
- Concrete is a different product family: a Titen HD screw anchor is "installed into cracked
  and uncracked normalweight concrete ... f'c 2,500 to 8,500 psi" (ICC-ES ESR-2713 s.2.0,
  read from the PDF). Its masonry recognition is ESR-1056, **not read here**, so the table
  rates Titen HD into concrete only.

Not found: a verbatim General Note reading "do not nail into concrete". The rule graded is
the absence of any published row: a nail or SD screw schedule is a wood schedule, and a
landing in concrete or masonry has no manufacturer row to open (IRC R104.11 alternative
methods then fall to the engineer, which the engine does not grade). The C-C-2026 General
Notes were not opened.

## 2. What is graded

For each connector solid whose part has a schedule that names a fastener (or a lag):

1. every body the solid touches within 1/8 in. is a **landing**: framed members, sill-plate
   solids and wood construction returns are *wood*; concrete or masonry wall layers, pours
   (slab, footing, pad) and piers/grade beams are *concrete* or *masonry*;
2. a **cast-in** schedule (`cast_in`: MASAZ, HETA20Z) or a `connector_embedded` solid is
   anchored in the pour by design, so its contact with the pour is pardoned;
3. a `seats_on_plate` base (ABU44) resting on a body's top face is bearing, pardoned;
4. a landing whose class no fastener of the schedule is rated into is a FAIL; a solid with
   no landing at all is UNKNOWN. `FASTENER_SUBSTRATES` rates a model; the default is wood.

## 3. Catlin by hand

Scouting (wave 1, and a probe of every scheduled solid) found no scheduled connector whose
solid touches a wall layer or pour other than the two cast-in families. 307 scheduled solids:

| part | count | landings | verdict |
|---|---|---|---|
| A35Z | 122 | joist/trimmer, sill plate, plate: wood only | clear |
| MASAZ | 77 | sill (pt-syp return/solid): wood; foundation wall: cast end | clear |
| HETA20Z | 12 | beam: wood; pier: cast end (the leg "takes none") | clear |
| H10ASS, H2.5ASS/AZ, LUS*/LUC*, KBS1Z, LTP4Z, ACE6Z, MSTA49Z, ABU44, HL43HDG | 88 | wood | clear |

Expected: 307 clear, 0 FAIL, 0 UNKNOWN. A35Z on a joist end against a bare concrete wall
(no sill) lands its second leg in concrete and FAILs; the unit test pins that case.

## 4. Not graded

Parts with no schedule (LTP4, H8, LSTA, HTT4, STHD, ...) and schedules naming no fastener
(CBSTQ66Z-SDS2, DTT2Z: screws ship in the box) are outside this read.
