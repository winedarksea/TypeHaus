"""Minnesota's permit checklist, second half: spans, plumbing, mechanical and engineered items.

A line's order here is its order on the checklist.
"""

from __future__ import annotations

from typehaus.jurisdictions.engineered_items import permit_items as engineered_permit_items
from typehaus.jurisdictions.plain_words import BRACING, HEADERS, LATERAL, SHEATHING, TRUSS_DESIGN
from typehaus.jurisdictions.profile import PermitItemSpec

SYSTEMS_ITEMS: tuple[PermitItemSpec, ...] = (
    PermitItemSpec("Floor joist span table", ("structural.ijoist_span",),
                   ("manufacturer span table",)),
    PermitItemSpec("Plumbing sleeve alignment", ("mep.sleeve_alignment",), ()),
    # Grouped, because they are two halves of one line on the reviewer's list and two
    # complements in the engine: `drain_slope` grades a run by its FLATTEST segment
    # (where the water stops) and `drain_offset_geometry` by its steepest (where the
    # geometry stops being a fitting).
    #
    # ** THE CITATION WAS IRC P3005.3 AND MINNESOTA DELETED IT. ** Minn. R. 1309.0010
    # subp. 3.D strikes IRC chapters 25-33; P3005 is in chapter 30. The sizing and
    # trap-arm items below already cite ch. 4714 correctly, so this line was the one
    # place the profile disagreed with itself about which plumbing code applies.
    # UPC 708.0 is 1/4"/ft at every size and 706.3 governs a change in direction.
    # `drain_tie_in` joins this line rather than earning its own: a reviewer asks
    # "does this drainage system fall correctly and are its fittings right" as ONE
    # question, and a new label would need a staging entry and a MAX_NON_BLOCKING_ITEMS
    # bump — a ratchet moving the wrong way for no gain. This item is already
    # blocking=True, so neither ratchet moves.
    PermitItemSpec("Plumbing drain slope and offsets",
                   ("mep.drain_slope", "mep.drain_offset_geometry",
                    "mep.drain_tie_in", "mep.vent_grade", "mep.drain_cleanouts"),
                   ("MN Plumbing Code (ch. 4714) 708.0",
                    "MN Plumbing Code (ch. 4714) 706.3",
                    "MN Plumbing Code (ch. 4714) 905.1",
                    "MN Plumbing Code (ch. 4714) 707.4")),
    # Every one of these plumbing checks answers a line a plan reviewer actually asks
    # about, so they go on the checklist rather than into the exclusion list — the
    # pour-day sleeve schedule most of all, since it is the one item that cannot be
    # corrected after the fact.
    PermitItemSpec("Cast-in sleeve coverage", ("mep.sleeve_coverage",), ()),
    # Grouped: both answer "is the pipe in this wall, and can the wall still do its job".
    PermitItemSpec("Plumbing in framed walls",
                   ("mep.wet_wall_occupancy", "structural.wet_wall_bearing"), ()),
    # Grouped as one line for the same reason: pipe against concrete below grade.
    # `under_slab_burial` contributes nothing on a house with no under-slab drainage,
    # which is why it is not a line of its own — an item with no findings at all grades
    # UNKNOWN, and "this house routes its basement main at the ceiling" is not an
    # unevaluated permit question.
    #
    # ** THE CITATION WAS IRC P2604 AND MINNESOTA DELETED IT TOO. ** The comment above
    # called P3005.3 "the one place the profile disagreed with itself". It was not:
    # 1309.0010 subp. 3.D strikes IRC ch. 25-33 and P2604 is in ch. 26. The governing
    # text is UPC ch. 3, incorporated at Minn. R. 4714.0050 — 314.1 is the 45 degree
    # influence line off "the bottom exterior edge of the footing" that
    # `footing_clearance` measures, 314.4 the bedding `under_slab_burial` grades.
    # Minn. R. 4714.0314 once deleted UPC 314.0-314.4 outright; 45 SR 1007 (2021-09-27)
    # REPEALED that deletion, so ch. 3 applies unamended. The rule is here because a
    # repeal put it back — the kind of thing a stale citation hides.
    # The finding prose in `checks/mep/plumbing_concrete.py`, `resolve/mep_sleeves.py`
    # and the catlin plan files was swept to match on 2026-09-19; nothing in the
    # plumbing band says "IRC P2604" any more.
    # A sump pit is not a trench, so 314.1 does not reach it: `mep.pit_footing_clearance`
    # is an integrity clash (pit vs footing concrete) and is not on this item.
    PermitItemSpec("Pipe below and beside concrete",
                   ("mep.under_slab_burial", "mep.footing_clearance"),
                   ("MN Plumbing Code (ch. 4714) 314.1",
                    "MN Plumbing Code (ch. 4714) 314.4")),
    PermitItemSpec("Building sewer invert at the exit sleeve",
                   ("mep.sewer_exit_invert",), ()),
    PermitItemSpec("Drain and supply pipe sizing", ("mep.pipe_sizing",),
                   ("MN Plumbing Code (ch. 4714) Tables 702.1, 703.2, 610.3, 610.4",)),
    PermitItemSpec("Trap-arm length", ("mep.trap_arm_length",),
                   ("MN Plumbing Code (ch. 4714) Table 1002.2",)),
    PermitItemSpec("Aggregate vent area", ("mep.vent_aggregate_area",),
                   ("MN Plumbing Code (ch. 4714) 904.1 (4714.0050, unamended)",)),
    # Grouped as one line because a reviewer asks them as one question — "how is the
    # potable supply controlled and protected" — and because two of the three are
    # contingent on what the house contains: a plan with no hose connection produces no
    # backflow findings and one with no washer no arrestor findings, and either alone
    # would grade an item UNKNOWN for the honest reason that the house has nothing to
    # evaluate.
    #
    # ** THE CITATIONS WERE IRC P2902 / P2903.5 / P2903.9.1 AND MINNESOTA DELETED
    # THEM. ** Same strike, 1309.0010 subp. 3.D. What a Minnesota reviewer opens is
    # UPC 606.2 (the fullway valve on the building supply) with 606.6 (access to it),
    # 603.5.7 (a backflow preventer or vacuum breaker at every hose thread), and
    # 609.10 (a water-hammer arrester where a quick-acting valve is installed).
    PermitItemSpec("Water supply protection and shutoff",
                   ("mep.main_shutoff", "mep.backflow_prevention",
                    "mep.water_hammer_arrestor"),
                   ("MN Plumbing Code (ch. 4714) 606.2",
                    "MN Plumbing Code (ch. 4714) 606.6",
                    "MN Plumbing Code (ch. 4714) 603.5.7",
                    "MN Plumbing Code (ch. 4714) 609.10")),
    # A control valve immediately ahead of each appliance and slip-joint supply, or a
    # valved port on a readily accessible home-run manifold (notes/supply_isolation_basis.md).
    PermitItemSpec("Fixture and appliance control valves", ("mep.fixture_control_valve",),
                   ("MN Plumbing Code (ch. 4714) 606.5",
                    "MN Plumbing Code (ch. 4714) 606.6")),
    PermitItemSpec("Hot-water pipe insulation", ("mep.pipe_insulation",),
                   ("MN Rules 1322.0010 (2012 IECC) R403.4.2",)),
    PermitItemSpec("Duct and plenum insulation", ("mep.duct_insulation",),
                   ("MN Rules 1322.0403 Table R403.2.1",)),
    # A balanced ventilator's outdoor-side terminations. A plan reviewer
    # does look at these — an intake within ten feet of a discharge short-circuits the
    # machine, and one within three feet of a plumbing vent draws sewer gas into every
    # room the supply side feeds — and both are distances measured off the elevation
    # rather than judgment. Non-blocking: the third thing the check grades, hood height
    # above drifted snow, is a cold-climate rule of thumb with no section behind it.
    # These four items gate only because Result.NOT_APPLICABLE exists: a house with no
    # battery / PV / ventilator / glass guard has its checks resolve N/A rather than
    # UNKNOWN, so the line can gate without failing a house that owns none of the
    # equipment.
    PermitItemSpec("ERV outdoor-air intake and exhaust terminations",
                   ("mep.erv_outdoor_terminals", "mep.erv_terminal_lot_lines"),
                   ("IMC 401.4", "IMC 501.3.1")),
    # Decisions #165-#166 (starter Cape P6).
    PermitItemSpec("Vent terminal clearances", ("mep.vent_termination_clearance",),
                   ("IFGC 503.8", "Minn. R. 1322.0403 R403.5.11")),
    # Decision #179: a burner's own pipes, read against its installation manual.
    PermitItemSpec("Appliance vent and combustion-air piping",
                   ("mep.appliance_vent_reach", "mep.appliance_vent_length",
                    "mep.appliance_vent_slope", "mep.appliance_vent_material"),
                   ("IFGC 2018 503.2.3", "IFGC 2018 503.4.1", "IFGC 2018 503.9")),
    PermitItemSpec("Kitchen makeup air", ("code.MN_1346_0501_makeup_air",),
                   ("Minn. R. 1346.0501 Table 501.4.1",)),

    # --- Engineered design ----------------------------------------------------------
    #
    # Five requirements this house's geometry puts *outside* the prescriptive tables: a
    # 10' cantilever retaining wall, two round columns on belled piers, an I-joist rafter
    # and a trussed garage roof are all STRUCTURAL, so coverage scoped to Tier.CODE alone
    # would miss them. `test_permit_coverage.py` enforces that any finding carrying
    # `Authority.ENGINEERED` is on one of these lines or explicitly excluded.
    #
    # Whether a given house's version of one of these is engineered at all is decided
    # by the house, not by the profile — 10 feet of unbalanced fill here, 3 feet next
    # door — which is why PermitItemSpec carries no `engineered` flag and
    # PermitChecklistItem.authority is derived from the matched findings instead.
    #
    # With no calculation registered for a kind, every one of its findings is UNKNOWN —
    # `engineered()`'s NO_CALC branch — so an item stays non-blocking until the commit
    # that registers its calculation flips it to blocking; `haus engineering` is the
    # worklist. Retaining walls are BLOCKING: `engineering/retaining_wall` and
    # `engineering/retaining_system` are registered, so a regression on
    # `structural.foundation_unbalanced_fill` now stops the permit set instead of passing
    # quietly in a non-gating lane.
    #
    # This moves the DRAFT gate only. `--sealed` is untouched: these items carry no
    # professional signoff and `PermitChecklistItem.sealed` still says so, which is the
    # honest reading of a screening on presumptive values with no geotechnical report.
    PermitItemSpec("Retaining walls outside the prescriptive path",
                   ("structural.foundation_unbalanced_fill",),
                   ("IRC R404.1.1", "IRC R404.4"),
                   plain="Retaining walls"),
    # BLOCKING since 2026-09-11. The item was non-blocking on the standing rule that a
    # kind with no registered calculation reports UNKNOWN and cannot gate. It no longer
    # has that excuse: a wide opening's header is answered by the beam supplier's own
    # published table, and `structural.header_prescriptive` grades an authored
    # `Door.published_span` against the model. A house that authors neither the beam nor
    # the row still gets UNKNOWN — which now correctly stops the permit set, because the
    # missing thing is authoring, not somebody else's seal.
    PermitItemSpec("Headers over wide openings (published table)",
                   ("structural.header_prescriptive",),
                   ("IRC R602.7", "manufacturer's published header table")),
    # NON-BLOCKING until the house triages its UNKNOWNs: every header up to 8' read off
    # 2018 R602.7(1)/(2) at its derived load (decision #116). An interior wall carrying
    # roof, a point load in a span or a bearing wall with nothing derivable on it has no
    # row and stays UNKNOWN until a header-guide row, a move or an engineered item.
    PermitItemSpec("Headers up to 8' (IRC R602.7 tables) and wall roles",
                   ("structural.header_span", "structural.wall_role_load",
                    "structural.flat_2x4_nonbearing_header",
                    "structural.stacked_line_ladder", "structural.point_load_on_plate",
                    "structural.floor_beam_span"),
                   ("IRC R602.7", "IRC R602.7.4", "IRC Table R602.7(1)",
                    "IRC Table R602.7(2)", "IRC R602.3.2", "IRC R602.3.3"),
                   blocking=False,
                   plain=HEADERS),
    # A deck hung off a wall: the ledger, its anchors and the wall face. On concrete the
    # anchor spacing is the anchor maker's, so the verdict there is UNKNOWN until read.
    PermitItemSpec("Deck ledgers and their attachment",
                   ("structural.deck_ledger",),
                   ("IRC R507.9", "AWC DCA6 ledger attachment")),
    PermitItemSpec("Deck and porch posts and their footings",
                   ("structural.deck_post_size", "structural.deck_footing_size"),
                   ("IRC R507.3", "IRC R507.4"), blocking=False,
                   plain="Deck and porch posts, with their footings"),
    # A post standing on FRAMING rather than on the ground. R507 sizes the section and
    # the footing under it; what neither table publishes is the cross-grain bearing where
    # a 6x6 lands on the flat of a joist, which is the limit state that actually governs
    # there and is an NDS §3.10 calculation. Its own item, not folded into the one above:
    # it cites a different document and it is a different joint.
    PermitItemSpec("Posts bearing on framing (cross-grain bearing)",
                   ("structural.deck_post_bearing",),
                   ("AWC NDS 2018 §3.10", "IRC R507.1"), blocking=False),
    # Two lines added 2026-09-03 with the catlin balcony redesign, and both are here for
    # the same reason the item above is: R507's tables publish sawn lumber, and a member
    # the table has no row for is engineered work a plan reviewer has to be able to see
    # on the checklist.
    #
    # `structural.deck_beam_span` reaches this when a deck beam is a glulam, an LVL or
    # any section outside Table R507.5(1)'s 2x8-2x12 plies.
    # BLOCKING since 2026-09-11, for the same reason and in the same commit as the
    # header line above: the supplier publishes a deck-guide row for the glulam IRC
    # Table R507.5(1) has none for, so this is a table read and not a deferral.
    #
    # ** IT IS BOTH A TABLE READ AND A DESIGN AGAIN, SINCE 2026-09-18. ** The supplier's
    # row is published DRY-USE and these beams stand in weather, so the row is refused
    # on `PublishedSpan.service_condition` and `engineering/glulam_beam` carries the
    # verdict as a registered kind. A reviewer following this line reaches a record with
    # a fingerprint and an oracle, which is what it should have reached all along.
    PermitItemSpec("Deck beams outside the beam span table",
                   ("structural.deck_beam_span",),
                   ("IRC R507.5", "supplier's published deck beam span table",
                    "AWC NDS 2018 Ch. 3 and 5 (wet service)"),
                   plain="Deck beams outside the code span table"),
    # ** WALL BRACING IS A PERMIT LINE, AND IT IS ENGINEERED WHERE THE HOUSE SAYS SO. **
    # R602.10 is prescriptive and Minnesota adopts it unamended (decision #79), so the
    # three checks below are ordinary table reads — except on a line whose walls carry a
    # `ShearPanelSpec`, where the verdict is N/A with `Authority.ENGINEERED` and the item
    # is the lateral system's. A reviewer has to be able to see that hand-off on the
    # checklist, which is what puts this line here rather than only on the braced-wall
    # inspection.
    PermitItemSpec("Wall bracing — braced wall lines, panels and end conditions",
                   ("structural.braced_wall_line_spacing",
                    "structural.braced_wall_panels",
                    "structural.braced_wall_panel_rules"),
                   ("IRC R602.10", "IRC Table R602.10.3(1)", "IRC Table R602.10.5"),
                   plain=BRACING),
    # NON-BLOCKING until the house triages its UNKNOWNs (decision #146): every vertical
    # sheathing joint read off the sheet layout. Two floor bands with no rim modelled
    # behind the joint and the walls that state no `sheet_length` stay UNKNOWN.
    PermitItemSpec("Wall sheathing joints on framing",
                   ("structural.sheathing_edge_support",),
                   ("IRC R602.10.4.4", "IRC R602.3"), blocking=False,
                   plain=SHEATHING),
    # Every cast-in STHD against the ESR-2920 Table 1 row it is installed at: stem,
    # embedment, end distance, clear span, the No. 4 bar, spacing (added 2026-11-20).
    PermitItemSpec("Cast-in strap hold-downs (ESR-2920)",
                   ("structural.strap_hold_down_embedment",),
                   ("IRC R104.11", "ICC-ES ESR-2920 Table 1")),
    # A scheduled connector's nails and screws against the substrate its solid lands in
    # (wood fasteners never into concrete or masonry; added 2026-11-28).
    PermitItemSpec("Connector fasteners land in a rated substrate (Simpson C-C-2026)",
                   ("structural.connector_substrate",),
                   ("IRC R104.11", "Simpson Strong-Tie C-C-2026")),
    # A bolted hold-down (HTT) on its cast-in SSTB: the tie's row and the anchor's
    # stem-wall row, the lesser governing (added 2026-11-20).
    PermitItemSpec("Bolted hold-downs on cast-in anchors (Simpson C-C-2026)",
                   ("structural.anchor_rod_hold_down",),
                   ("IRC R104.11", "Simpson C-C-2026 pp. 43, 63")),
    # `structural.lateral_racking` reaches it when a freestanding deck's lateral system
    # is a cast column FIXED at its base rather than knee braces — R507 grades neither,
    # and a braceless deck at storey height is exactly the thing a reviewer should be
    # told is an engineer's.
    PermitItemSpec("Freestanding deck lateral resistance",
                   ("structural.lateral_racking",),
                   ("IRC R301.1.3", "IRC R507.9"), blocking=False,
                   plain="Sway resistance of the freestanding deck"),
    # ** AND WHAT MAKES A FIXED BASE FIXED IS THE GROUND, WHICH IS A SECOND QUESTION AND
    # A BLOCKING ONE. ** The line above is about the column's SECTION carrying the base
    # moment — `deck_post`'s arithmetic, advisory because a leaning column in a braced
    # structure is an ordinary thing a reviewer can wave through. This one is about the
    # EMBEDMENT that lets the base deliver a moment at all (IBC 1807.3.2.1,
    # `engineering/column_base.py`, added 2026-09-18). It blocks because a column whose
    # base cannot turn its own shear around is not a detailing question: the frame has
    # no lateral system, and the drawing says it does.
    #
    # ** IT TOOK ITS OWN CHECK ID ON 2026-09-20, AND THAT IS WHAT MADE THE ADVISORY
    # LINE ABOVE TRUE. ** `_item_from_findings` matches by `check_id` alone, so while
    # both lines declared `structural.lateral_racking` every UNKNOWN on the advisory
    # question — `deck_post`'s axial arithmetic — went red on the BLOCKING line here
    # too, and `blocking=False` above bought nothing. `structural.column_base` now
    # carries only the embedment findings (`lateral_racking.column_base_fixity`,
    # walking the same `_moment_column_carriers` so the two cannot name different
    # members). The diaphragm question hit this first and solved it the same way.
    PermitItemSpec("Fixed column base embedment",
                   ("structural.column_base",),
                   ("IBC 2018 §1807.3.2.1", "IBC 2018 §1806.2")),
    # ** AND THE HORIZONTAL HALF OF THE SAME SYSTEM, ADDED 2026-09-19. ** The two lines
    # above are both about a COLUMN. This one is about the member that decides how much
    # of the frame's shear reaches it: a deck declared as a diaphragm (`Roof.diaphragm`)
    # sharing the load out to the lines that resist it, per IBC 2018 §1604.4. Declaring
    # one halves a cast column's base moment, so it has to be graded or the reduction is
    # a claim — aspect ratio against SDPWS Table 4.2.4, unit shear against the row it was
    # read at, and each panel's own shear, aspect ratio and hold-down. Blocking, because
    # a deck that cannot carry the shear it was credited with leaves the frame with no
    # lateral system at all while every drawing says it has one.
    PermitItemSpec("Roof diaphragm and shear panel load path",
                   ("structural.roof_diaphragm",),
                   ("IBC 2018 §1604.4", "AWC SDPWS-2015 §4.2", "AWC SDPWS-2015 §4.3"),
                   plain=LATERAL),
    # Added 2026-09-11 with the column reactions. A cast column fixed at its base
    # delivers an axial load AND a base moment into whatever it stands on, and where
    # that is a foundation WALL TOP the receiving concrete is graded by nobody here:
    # Table R404.1.2(8) publishes no surcharge column and `spread_footing` scopes off
    # a shared wall footing. Blocking since 2026-09-20, when `column_support` became a
    # computed kind (engineering/column_support.py), as this comment always promised.
    PermitItemSpec("Column reactions on a foundation wall top",
                   ("structural.column_on_wall_support",),
                   ("IRC R404.1.2", "ACI 318-19 §22.8.3", "ACI 318-19 §22.9",
                    "ACI 318-19 §25.4.2"),
                   plain="Columns bearing on foundation walls"),
    # One line per `jurisdictions/engineered_items.ROWS` entry: blocking iff the kind has a
    # registered, non-deferred calculation, so no edit here when one lands.
    *engineered_permit_items(),
    # Added 2026-09-22, when `wall_panel` left the register as a manufacturer read:
    # without a line the question would vanish from every register.
    PermitItemSpec("Exterior wall covering — wind pressure",
                   ("structural.cladding_wind", "structural.cladding_fastener",
                    "structural.girt_fastening"),
                   ("IRC R703.1.2", "ASCE 7-16 §30.3", "ICC-ES ESR-1078")),
    # Added 2026-11-22, when the `tiered_retaining` walls Table 1.3 describes left the
    # register as a manufacturer read (the same shape as the cladding line above).
    PermitItemSpec("Segmental gravity retaining walls — published chart row",
                   ("structural.srw_gravity_chart",),
                   ("IRC R404.4", "Allan Block Commercial Installation Manual Table 1.3")),
    PermitItemSpec("Roof framing outside the rafter span table",
                   ("structural.rafter_span",),
                   ("IRC R802.4",), blocking=False,
                   plain=TRUSS_DESIGN),
    # The uplift and anchorage CAPACITY questions, hoisted out of coverage-only UNKNOWNs
    # (decision #64's refinement). The coverage rules — `structural.uplift_path_coverage`,
    # `mep.deck_equipment_support_coverage` — now PASS honestly under names that say what
    # they grade, and what an engineer still owes is these two lines instead of a
    # disclaimer at the end of every passing row.
    # `truss_reactions` rides this line under its own id: the chain below a trussed
    # roof's heel, graded against the fabricator's published reactions.
    PermitItemSpec("Uplift connection capacity",
                   ("structural.uplift_capacity", "structural.truss_reactions"),
                   ("IRC R802.11", "ASCE 7-16 §26-30"), blocking=False,
                   plain="Truss uplift reactions and hold-down connections",
                   closed_by="Truss supplier and engineer"),
    PermitItemSpec("Deck equipment anchorage capacity",
                   ("mep.deck_equipment_anchorage_capacity",),
                   ("IMC 301.15", "IMC 304.1", "ASCE 7-16 §29"), blocking=False),
)
