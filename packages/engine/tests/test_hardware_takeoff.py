"""Hardware quantities in the BOM — screws, hangers, anchors, ties, braces, straps.

Every count must be *derived*: the unit tests pin the rules on synthetic geometry, and the
catlin cases assert the rule fired on the real model rather than a memorised number.
"""

from __future__ import annotations

import pytest

from typehaus.hardware.catalog import (
    ROLE_EXPOSED_FASTENER_PANEL_SCREW,
    ROLE_EXTERIOR_INSULATION_SCREW,
    ROLE_GIRT_STANDOFF_SCREW,
    ROLE_KNEE_BRACE,
    ROLE_MUDSILL_ANCHOR,
    ROLE_PIPE_CLAMP,
    ROLE_SIDELAP_STITCH_SCREW,
    ROLE_SLAB_PLATE_PIN,
    ROLE_RIDGE_TIE_STRAP,
    ROLE_SLOPED_JOIST_HANGER,
    ROLE_THROUGH_PANEL_PIPE_STRAP,
    hardware_for_role,
    screw_for_required_length,
    structural_hardware_catalog,
)
from typehaus.hardware.config import (
    DEFAULT_HARDWARE_TAKEOFF_CONFIG as CONFIG,
)
from typehaus.hardware.config import FT_TO_M
from typehaus.joints.sills import anchored_sill_returns, pinned_partition_returns
from typehaus.model.enums import ConnectorKind
from typehaus.quantities import M_PER_IN, inch
from typehaus.resolve.model import (
    FramedMember,
    ResolvedConstructionReturn,
    ResolvedFloor,
    ResolvedModel,
    ResolvedSolid,
)
from typehaus.takeoff import hardware_takeoff
from typehaus.takeoff.anchors import knee_brace_rows, mudsill_anchor_rows
from typehaus.takeoff.fasteners import (
    exposed_fastener_cladding_screw_rows,
    _wall_layer_stack,
    exterior_insulation_fastening,
    fastener_grid_count,
)
from typehaus.takeoff.hangers import hung_connections

FASTENERS = CONFIG.exterior_insulation_fasteners
STRIP_SPACING_M = FASTENERS.strip_spacing_in * M_PER_IN
FASTENER_PITCH_M = FASTENERS.fastener_pitch_along_strip_in * M_PER_IN

# The catlin exterior wall stack, interior→exterior (function, thickness_m, name).
_CATLIN_EXT_STACK = [
    ("finish", 0.625 * M_PER_IN, "gwb-int"),
    ("structure", 5.5 * M_PER_IN, "stud"),
    ("sheathing", 0.5 * M_PER_IN, "sheathing"),
    ("membrane", 0.02 * M_PER_IN, "wrb"),
    ("insulation", 2.0 * M_PER_IN, "polyiso"),
    ("insulation", 2.0 * M_PER_IN, "eps"),
    ("furring", 0.5 * M_PER_IN, "furring"),
    ("cladding", 0.5 * M_PER_IN, "cladding"),
]
# A rainscreen batten straight over sheathing: nailed, not screwed through insulation.
_RAINSCREEN_OVER_SHEATHING_STACK = [
    ("structure", 5.5 * M_PER_IN, "stud"),
    ("sheathing", 1.5 * M_PER_IN, "zip-r"),
    ("furring", 0.375 * M_PER_IN, "rainscreen"),
    ("cladding", 0.5 * M_PER_IN, "cladding"),
]


def _floor_of(members) -> ResolvedFloor:
    return ResolvedFloor(uid="F1", tag="FS-T", storey="main", direction="x",
                         members=tuple(members))


def _member(child_key: str, category: str, p0, p1, z0_m: float, z1_m: float,
            profile: str = "2x8", **kwargs) -> FramedMember:
    return FramedMember(parent_uid="T", child_key=child_key, category=category,
                        profile=profile, p0=p0, p1=p1, z0_m=z0_m, z1_m=z1_m,
                        length_m=1.0, **kwargs)


# --- exterior-insulation screws ------------------------------------------------------


def test_screw_grid_over_a_known_wall_area() -> None:
    """An 18 ft x 10 ft wall: strips at 16 in o.c. (13 bays + 1), screws at 24 in (5 + 1)."""
    run_m, rise_m = 18.0 * FT_TO_M, 10.0 * FT_TO_M
    assert fastener_grid_count(run_m, rise_m, STRIP_SPACING_M, FASTENER_PITCH_M) == 14 * 6
    # Half a bay more of wall adds a strip, not a fraction of one.
    assert fastener_grid_count(run_m + STRIP_SPACING_M / 2, rise_m,
                               STRIP_SPACING_M, FASTENER_PITCH_M) == 15 * 6


def test_screw_length_follows_the_assembly_stack() -> None:
    wall = exterior_insulation_fastening(_CATLIN_EXT_STACK, FASTENERS)
    assert wall is not None and wall.fastened_layer == "furring"
    # sheathing 0.5 + wrb 0.02 + polyiso 2 + eps 2 + furring 0.5 = 5.02 in of penetration.
    assert wall.required_screw_length_in(FASTENERS) == pytest.approx(5.02 + 1.5, abs=1e-6)
    _, length_in, part_number = screw_for_required_length(
        ROLE_EXTERIOR_INSULATION_SCREW, wall.required_screw_length_in(FASTENERS))
    assert (length_in, part_number) == (8.0, "SDWS22800DB")


def test_batten_over_sheathing_is_not_a_structural_screw_condition() -> None:
    assert exterior_insulation_fastening(_RAINSCREEN_OVER_SHEATHING_STACK, FASTENERS) is None


def test_foam_bonded_to_its_panel_is_nailed_not_screwed() -> None:
    """ZIP-R goes up as one nailed sheet; the same foam loose would want the long screw."""
    from types import SimpleNamespace as NS

    layers = [NS(function="structure", thickness_m=5.5 * M_PER_IN, name="stud", material_ref="spf"),
              NS(function="insulation", thickness_m=0.5 * M_PER_IN, name="foam", material_ref="f"),
              NS(function="sheathing", thickness_m=0.4375 * M_PER_IN, name="zip", material_ref="z")]
    wall = NS(depth_layers=lambda: layers)

    def fastening(bonded: bool):
        library = NS(material=lambda tag: NS(bonded_to_sheathing=bonded and tag == "f"))
        return exterior_insulation_fastening(_wall_layer_stack(wall, library), FASTENERS)

    assert fastening(False) is not None and fastening(True) is None


def test_a_vented_mat_over_a_nailbase_deck_does_not_steal_the_screw() -> None:
    """The screws stop at the deck they fasten; the mat above it rides the cladding clips.

    A nailbase roof puts a SHEATHING layer where a vented roof puts its battens, and then
    rolls a ventilated mat on top of that. Both qualify as fastened layers by function, so
    the outermost-match rule alone would pick the mat and over-size the screw by the
    underlayment and the mat. The deck is the last layer whose path back to the foam crosses
    nothing but membranes, and that is what makes it the screwed one.
    """
    stack = [
        ("structure", 11.875 * M_PER_IN, "rafter"),
        ("sheathing", 0.5 * M_PER_IN, "zip"),
        ("membrane", 0.04 * M_PER_IN, "deck-vb"),
        ("insulation", 3.0 * M_PER_IN, "polyiso-1"),
        ("insulation", 3.0 * M_PER_IN, "polyiso-2"),
        ("sheathing", 0.625 * M_PER_IN, "top-deck"),
        ("membrane", 0.06 * M_PER_IN, "underlayment"),
        ("airgap", 0.25 * M_PER_IN, "vent-mat"),
        ("cladding", 0.5 * M_PER_IN, "roofing"),
    ]
    roof = exterior_insulation_fastening(stack, FASTENERS)
    assert roof is not None and roof.fastened_layer == "top-deck"
    assert roof.required_screw_length_in(FASTENERS) == pytest.approx(7.165 + 1.5, abs=1e-6)
    _, length_in, part_number = screw_for_required_length(
        ROLE_EXTERIOR_INSULATION_SCREW, roof.required_screw_length_in(FASTENERS))
    assert (length_in, part_number) == (10.0, "SDWH191000DB")


@pytest.mark.catlin
def test_catlin_bills_no_through_foam_screw_on_wall_or_roof(catlin_model) -> None:
    """NEITHER the wall nor the roof takes a through-foam screw any more.

    The roof has no outsulation or nailbase to screw through. That matters beyond the
    money: ``hardware/config.py``'s ``strip_spacing_in = 16.0`` is a HARD-CODED
    constant, not read from the roof's ``FramingSpec``, so a roof at 24" o.c. would keep
    ordering its screws on a 16 x 24 grid and nothing would say so. Deleting the nailbase
    removes that landmine rather than stepping on it, and this assertion is what confirms
    the fastener module has no roof consumer left.

    The truss wall has no screwed-strip condition anywhere in it. The outrigger is
    lap-screwed to a plywood tab, the tab to a block, and only the BLOCK is fastened back
    to the framing — through 1-1/2" of wood and the sheathing, with no foam in the path,
    because the foam is sprayed around the truss afterwards.

    So the wall line is billed off the resolved BLOCKS rather than off a grid, and this is
    what stops the grid walk from silently re-finding a screwed strip in the stack and
    ordering screws for a wall that needs none.

    **THE GARAGE ICF STEM IS THE ONE EXCEPTION SINCE 2026-09-02, AND IT IS DELIBERATE.**
    `GARAGE_ICF_6` gained an exterior protection band — a PVDF aluminium sheet on a 1/4"
    vented standoff over the stem's 2.5" of `eps-ext` — and an AIRGAP outboard of continuous
    insulation is exactly the signature `exterior_insulation_fastening` reads. The geometry
    is right and the row should exist: that sheet really is held 2.75" off the concrete by
    foam and really does need a long anchor. The PART is a proxy, and this is the place that
    fact is written down — the rule was authored for furring into WOOD STUDS
    (`minimum_structural_embedment_in = 1.5`), and an ICF has no stud: you fasten to the
    plastic webs or with a stainless masonry anchor into the core. The engine has no
    masonry-anchor concept, so quantity and length are usable and the part number is not a
    purchase instruction.

    The assertion therefore scopes to the WALL AND ROOF THIS TEST IS ABOUT — the truss wall
    and RF-HOUSE — rather than to the whole model, because "no through-foam screw anywhere"
    stopped being the true statement and quietly asserting it would have meant either
    deleting the garage's band or never noticing it had been billed.
    """
    from typehaus.resolve.framing.truss_wall import girt_block_tier

    all_rows = hardware_takeoff(catlin_model)
    # The eave blocking's toe screws are SDWS parts too, but wood-to-wood, not through foam.
    rows = [row for row in all_rows if row["role"] == ROLE_EXTERIOR_INSULATION_SCREW
            and not row["scope"].startswith("eave blocking")]
    # The girt crossing screw has its OWN role since 2026-09-12: it is selected on thread
    # length, which the length-ordered exterior-insulation ladder cannot see.
    girt_rows = [row for row in all_rows if row["role"] == ROLE_GIRT_STANDOFF_SCREW
                 and row["scope"] not in ("eave gutter girt standoffs",
                                          "girt door sill beam seats")]
    # ONE "exterior wall furring" row, and it is the garage ICF stem's protection band.
    # `GARAGE_ICF_6`'s stem walls are filed on `g-foundation` — the GARAGE's own frost-depth
    # storey since 2026-09-13, `basement` before that — which is what separates them from the
    # house's truss-wall storeys, so a row reaching `main`, `second` or `attic` means the
    # truss wall has grown a screwed strip through foam that nobody designed. That is the
    # thing this test has always been for, and the stem having a storey of its own rather
    # than lodging on the house's basement makes the separation structural instead of
    # incidental.
    furring = [row for row in rows if row["scope"] == "exterior wall furring"]
    assert len(furring) == 1, \
        "only the garage ICF stem's protection band takes a through-foam screw"
    assert set(furring[0]["by_storey"]) == {"g-foundation"}, \
        "a truss wall has no screwed furring strip — see takeoff/fasteners.py"
    # 5 in, not the girt wall's 8 in: 2.5 in of eps-ext + a 0.25 in vented standoff + 1.5 in
    # of embedment = 4.25 in required. The embedment is the rule's WOOD-STUD figure and the
    # stem has no stud — see this test's docstring on why the part number is a proxy.
    assert furring[0]["part_number"] == "SDWS22500DB" and furring[0]["size"] == "5 in"
    assert not [row for row in rows if row["scope"] == "roof top deck"], \
        "the nailbase and the 6 in of polyiso it was screwed through are both gone"

    # ONE row: the screw goes through everything in one pass and lands in the stud:
    #   1.5 girt + 4.5 block (3 plies) + 0.5 sheathing + 1.5 into the stud       = 8.00 in
    # Wood-to-wood the whole way with continuous lateral support.
    #
    # ** THE PART IS AUTHORED, NOT DERIVED (2026-09-12). ** The girt band's FramingSpec names
    # TLOK08, so the takeoff bills the screw `checks/structural/girt_fastening.py` graded rather than
    # re-deriving one from the stack — a BOM ordering a different screw from the one the
    # record stamped would put the two in silent disagreement. The SDWS22800DB the ladder
    # used to pick threads 3 in, as every SDWS22 of 5 in and longer does (ER-192 Table 1),
    # and leaves 1 in of that inside the 6.0 in clamped stack, which is why it left.
    row = next(r for r in girt_rows if r["scope"] == "girt wall blocks")
    assert row["size"] == "8 in" and row["part_number"] == "TLOK08"
    assert "2 in thread, all of it past the block" in row["basis"], row["basis"]
    assert not [r for r in girt_rows if r["scope"].startswith("girt wall block-")], \
        "the two-tier scopes are gone with the inner girt"
    # ONE screw per block, not two: the girt lying across the block is continuous and screwed
    # at every block along its run, so there is no rotation for a second to resist. And there
    # is no second fastener anywhere in this wall — the block bears the cladding's gravity in
    # direct compression, so this screw is a pure withdrawal element and it is the whole load
    # path.
    assert "1 per block" in row["basis"], row["basis"]
    assert "3 plies" in row["basis"], row["basis"]
    assert "32 in o.c." in row["basis"], row["basis"]
    assert "into the stud" in row["basis"], row["basis"]
    # basement since 2026-11-24: the court's LP walkout is the same girt wall (EXT_2X6).
    assert set(row["by_storey"]) == {"basement", "main", "second", "attic"}
    assert row["count"] == sum(row["by_storey"].values())

    # Counted off the resolved blocks, not off a grid — exactly one screw per block.
    # A door's sill course blocks bill their own row (takeoff/girt_sill_fasteners.py).
    blocks = sum(1 for w in catlin_model.walls for m in w.members
                 if m.category == "truss_block" and girt_block_tier(m.child_key) is not None
                 and not (m.connection or "").startswith("girt-sill-screws:"))
    assert row["count"] == blocks > 0
    # The two roles between them bill every structural screw through anything on this house
    # — the roof's 581 came out with the nailbase, and the inner tier's took the second wall
    # row with it. The 224 on the insulation role are the garage ICF stem's protection band
    # (see above), which is a different building.
    assert girt_rows == [row], "the girt crossing screw is one row and one part"
    # The gutter girt on RF-HOUSE's eaves takes the same screw, two per standoff, as its own row.
    eave = [r for r in all_rows if r["scope"] == "eave gutter girt standoffs"]
    standoffs = sum(1 for roof in catlin_model.roofs for m in roof.members
                    if m.child_key.split("-eave-girt-")[-1].startswith("block-"))
    assert len(eave) == 1 and eave[0]["part_number"] == "TLOK08"
    assert eave[0]["count"] == 2 * standoffs > 0
    assert furring[0]["count"] == sum(r["count"] for r in rows) > 0
    # 1114 since 2026-09-03: the garden/garage window work moved the openings the girt
    # courses pack around, and the block count follows the blocks, not a literal here — the
    # assertion above already ties it to the resolved model, and this one is the tripwire
    # that says a change of this size happened at all.
    # ** STILL 1114 AFTER 2026-09-06, AND THAT IS A COINCIDENCE, NOT A NO-OP. ** Two
    # changes landed that day and cancelled. First 1114 -> 1110: the north facade's four
    # windows moved onto one rectangle — WIN-A-N1 / WIN-S-STAIR-N 13'-4" -> 12'-0" and
    # WIN-A-N2 22'-8" / WIN-S-HALL-N 29'-4" -> 24'-0". No opening was added or removed and
    # no width changed, but a 30" RO packs girt blocks against its own jambs, so four
    # stations moving is four blocks fewer. Then 1110 -> 1114: WIN-S-BED3-N, a new WT-1424
    # at x 34'-0" on W-S-N1, whose 14" RO breaks no stud and takes no header but is still
    # packed around by the courses it crosses — four of them at its 4'-0" sill. (At a 3'-0"
    # sill the same unit crossed five and this read 1115, which is how we know the two are
    # independent.) The courses themselves never moved: structural.girt_course_spacing
    # passes and test_truss_girt_courses re-swept to 14 exact / 31 slivers on the same
    # course_offset of 0.
    # ** 1114 -> 1118 ON 2026-09-07, AND IT IS THE ATTIC RETYPE. ** `355c2073` took
    # WIN-A-S2 and WIN-A-S3 from WT-1448 to WT-1436 at the same 2'-8" sill. A 12"-shorter
    # unit is crossed by one course fewer but stops shadowing the one above it, so each
    # window's jambs pick up two more packed stations — +4, the same "a station moved"
    # arithmetic as the two entries above and not a new kind of change. Its cost is in
    # test_truss_girt_courses, which fell to 12 exact / 33 slivers and was re-swept there.
    # ** AND 221 -> 224 ON 2026-09-11, WHICH IS THE OPPOSITE AND IS REAL SCOPE. ** The
    # service door moved into the garage's SW corner and its stem GAP closed with the move:
    # `W-GF-S-DR` was a grade beam flush with the slab (so it carried no band, the band being
    # struck from 2" below grade upward) and is plain `_STEM` now, because the door's sill has
    # been +1'-0" over the stem top since the north-entry landing and nothing ever needed the
    # stem out of the way. That is 3'-6" of previously bare wall gaining the band: the takeoff
    # row moves 156.2 -> 162.7 SF and this grid picks up three fasteners. Nine runs still, one
    # of them no longer a gap. See houses/catlin/DESIGN-LOG.md.
    # ** THE GARAGE BAND WENT 224 -> 221 ON 2026-09-07, AND IT IS A ROUNDING, NOT A SAVING. **
    # The overhead door turned north, so the stem's gap moved off the east wall onto the
    # north: the east run merged from three segments into one unbroken W-GF-E and the north
    # split from one into three. The band's AREA is untouched at 156.2 SF (`haus takeoff`
    # confirms it either way) — what moved is that this row counts a
    # "16 in o.c. strips x 24 in o.c. fasteners" grid PER WALL RUN, and re-cutting the same
    # perimeter into differently-sized pieces re-rounds every strip. Nine runs where there
    # were ten. See notes/garage_orientation_lot.md.
    # ** 1118 -> 1127 ON 2026-09-11, AND IT IS THE TWO ERV PENETRATIONS. ** `AO-M-ERV-OA`
    # and `AO-S-ERV-EA` (plan/mep_erv_outdoor.py) put a 7" rough opening through W-M-W1B and
    # W-S-W1B, and an opening in a girt wall packs block stations at its jambs exactly as a
    # window does: W-M-W1B 14 -> 19, W-S-W1B 12 -> 16, +9 and nothing else in the house
    # moved. Same "a station moved" arithmetic as every entry above — a hole in a girt wall
    # is a hole whether a sash or a duct goes through it.
    # ** 1127 -> 1131 ON 2026-09-12, AND IT IS THE WEST FACE'S 14" SILLS. ** The four WT-1424
    # units on that face (WIN-M-BATH1-W, WIN-M-MUD, WIN-S-VANITY-W, WIN-S-BATH-W) came off a
    # 4'-0" sill onto 3'-6" so the small family reads centred on the 27" family rather than
    # hung from its head (guide/windows-facade.md, Columns, rows, head lines).
    # No opening was added, removed
    # or resized — but a 6" move re-phases which courses each RO crosses, and the courses pack
    # block stations against the jambs they cross, so four stations moving is +4. The same "a
    # station moved" arithmetic as every entry above, and the assertion tying this to the
    # resolved blocks is the one that proves it is only that. Its cost is in
    # test_truss_girt_courses, whose exact-hit floor fell 12 -> 8 and was re-swept there.
    # ** 1131 -> 1130 ON 2026-09-15, AND ONE CUT GIRT IS THE WHOLE OF IT. ** AO-M-ERV-OA
    # moved from W-M-W1B to W-M-N3B with its hood and rose 44 1/2" -> 55 1/2". On the west
    # wall it landed squarely on girt course 003 (z 48"..51 1/2"), breaking it in one bay and
    # buying the blocks that carry the two cut ends. On the north wall it sits in the clear
    # between that course and the 72" one — 4" under, 7 1/2" over — and cuts nothing.
    # ** 224 -> 198 ON 2026-09-23: W-GF-N-DR's 2" coil strip (grade to slab top) went with
    # the grade beam, and this row grids fasteners per wall run. **
    # WIN-M-LIV-S2 restores the west living-room window and its packed girt stations.
    # E1's 16" move north added four packed girt stations at its head and sill (2026-10-03).
    # ** 1142 -> 1134 ON 2026-10-04: WIN-M-BED-W1 / WIN-S-PLANT3 moved one 16" bay south. **
    # Their jambs now sit beside the 32" block module, so the jamb blocks take those
    # stations: W-M-W4 47 -> 43, W-S-W4 30 -> 26, max field gap 34.5" -> 32.8". The
    # mudroom's interior upper closure adds no exterior fastening.
    # Final living-east layout (2026-10-16): E1 is at 4'-0", STUDY3 stays at 5'-4", and
    # two field blocks support the girt courses beside the new 63" dining opening.
    # ** 1134 -> 1135 ON 2026-10-21: the second storey's three west 27" units grew to 27x54
    # for R310, and their ROs now cross one more course, which packs one more jamb station. **
    # Doubled exterior-door packs add one supported girt block on each south wall (2026-10-25).
    # The wider study RO removes one girt block; its centerline remains held.
    # 1136 -> 1164 on 2026-10-27: the BBD75 band's +17'-4" backing course packs 28 more
    # girt stations across the N/S walls. 1163 since the door holds released (2026-10-29):
    # D-M-PORCH's re-centred 63 5/16" RO packs one girt station fewer.
    # 1165 since the band moved to +19'-0" (2026-10-31): its course now runs unbroken past
    # the north window heads it used to stop at. 1157 on 2026-11-01: 8 rake-cut attic course
    # ends land on a stud that already has a block (`land_free_ends`).
    # 1160 on 2026-11-06 (decision #116): WIN-M-LIV-E1, -BED-W1/-W2 and -BATH2 take R602.7's
    # NJ 3, and the wider packs take one more jamb station on W-M-E1, -W3 and -W4 each.
    # 1156 on 2026-11-08: WIN-S-STUDY3's 16" south move drops its four packed stations.
    # 1164 on 2026-11-10: the 1-1/2" roof rise lifts the gable girts past one more course.
    # 1161 on 2026-11-14: the three door sill courses' blocks bill their own TLOK10 row.
    # 1159 on 2026-11-16: WIN-S-BED3's move and WIN-S-BED3-N's removal repack the girt blocks.
    # 1158 on 2026-11-19: the band drops to +10'-5 1/2", its course cut at D-S-BALCONY.
    # 1204 on 2026-11-24: the court's LP walkout is a girt wall, +46 blocks on W-B-S2-FR/S3-FR.
    # 1202: D-B-SUNKEN sits on its curb (sill_on_base), so its posts take no foot block.
    # 1215 on 2026-11-25: the court's LP walls close their girts to 16" (ESR-1301 Table 3B).
    # 1216 on 2026-12-25: over the fire niche a course takes a block on each cripple.
    # 1370 on 2026-12-27: every girt board, head and sill course takes a screw near both ends, and
    # a girt runs through a wall joint; the door sill beams stand on their seats alone.
    # 1379 on 2026-12-27: the north face goes from four windows to six and the south gable's outer
    # pair to 27 1/2"; the short girts between them are screwed to flat blocks.
    # 1365 on 2026-12-28: the south flankers are variant-only.
    assert row["count"] == 1365 and furring[0]["count"] == 198


# --- hangers -------------------------------------------------------------------------


def test_member_hung_in_a_beams_depth_needs_a_hanger() -> None:
    beam = _member("beam", "beam", (0.0, 0.0), (4.0, 0.0), z0_m=3.0, z1_m=3.3,
                   profile="2-2x10")
    hung = _member("j0", "joist", (2.0, 0.0), (2.0, 3.0), z0_m=3.02, z1_m=3.28)
    model = ResolvedModel(plan=None, floors=[_floor_of([beam, hung])])
    found = hung_connections(model, CONFIG.hanger_detection)
    assert [(item.member_key, item.sloped) for item in found] == [("T:j0", False)]


def test_member_bearing_on_top_of_a_beam_needs_no_hanger() -> None:
    beam = _member("beam", "beam", (0.0, 0.0), (4.0, 0.0), z0_m=3.0, z1_m=3.3,
                   profile="2-2x10")
    bearing = _member("j0", "joist", (2.0, 0.0), (2.0, 3.0), z0_m=3.3, z1_m=3.6)
    model = ResolvedModel(plan=None, floors=[_floor_of([beam, bearing])])
    assert hung_connections(model, CONFIG.hanger_detection) == []


def test_standalone_beam_solid_is_also_a_carrier() -> None:
    solid = ResolvedSolid(uid="B", tag="BM-1", storey="main", category="beam",
                          outline=[(0.0, 0.0), (4.0, 0.0), (4.0, 0.14), (0.0, 0.14)],
                          z0_m=3.0, z1_m=3.3)
    hung = _member("j0", "joist", (2.0, 0.07), (2.0, 3.0), z0_m=3.02, z1_m=3.28)
    model = ResolvedModel(plan=None, floors=[_floor_of([hung])], solids=[solid])
    assert [item.carrier_tag for item in hung_connections(model, CONFIG.hanger_detection)] \
        == ["BM-1"]


def test_the_hung_swap_back_hangs_every_rafter_off_the_ridge_beam(catlin_hung_model) -> None:
    connections = hung_connections(catlin_hung_model, CONFIG.hanger_detection)
    rafters = [item for item in connections if item.carrier_tag.endswith("ridge-beam")]
    ridge_rafters = [member for member in catlin_hung_model.all_members()
                     if member.category == "rafter"]
    # Every resolved rafter frames into the ridge beam's depth — one sloped hanger each.
    assert len(rafters) == len(ridge_rafters) > 0
    assert all(item.sloped for item in rafters)

    rows = hardware_takeoff(catlin_hung_model)
    row = next(row for row in rows
               if row["role"] == ROLE_SLOPED_JOIST_HANGER and "ridge-beam" in row["basis"])
    assert row["part_number"] == "LSSR2.37Z" and row["count"] == len(ridge_rafters)
    strap = next(row for row in rows if row["role"] == ROLE_RIDGE_TIE_STRAP)
    assert strap["part_number"] == "LSTA24" and strap["count"] == len(ridge_rafters) // 2


def test_catlin_seats_every_rafter_on_the_ridge_plate(catlin_model) -> None:
    connections = hung_connections(catlin_model, CONFIG.hanger_detection)
    assert not [item for item in connections if item.carrier_tag.endswith("ridge-beam")]

    # Every catlin floor joist *bears* — on a plate, or on top of a beam — with four
    # exceptions, all flush-framed on purpose and all of which must be billed a hanger each:
    #
    #  - the joists over each of the two hall LVLs — BM-S-HALL, which replaced 8'-6" of the
    #    second-storey centre wall, and BM-M-HALL, which replaced 4'-2" of the main-storey
    #    one under it. Both are flush so their storey keeps its 9' ceiling, which is exactly
    #    what makes the joists hang rather than bear;
    #  - the porch deck's joists at BOTH ends since 2026-09: FS-SG-PORCH runs east-west,
    #    hung ledger to ledger on BM-SG-LDGW/-LDGE (`Beam.ledger_on` the court walls), with
    #    no beam under it at all — twenty LUS210Z, ten per ledger;
    #  - the four FS-ATTIC joists over BM-S-BATH-E, which is the same case as
    #    BM-S-HALL one line up. It carries FO-A-HALL's west edge across the 4'-0" hall stub
    #    by the vanity, where the x=10'-0" bearing line has no wall under it and can never
    #    have one — a partition there would seal the hall bath off from the landing. Flush
    #    (`top_elevation=ft(20)`) so the stub keeps its unbroken 9'-0" ceiling, which is
    #    again exactly what makes the joists hang rather than bear.
    #  - floor-opening framing, since 2026-09-16: cut joists hang on the opening header and
    #    the header's ends hang on the trimmer packs (IRC R502.10; always on an I-joist deck).
    #
    # Nothing else may hang.
    # FS-BW-FLOOR left this list on 2026-09-10. Its joists hung flush IN three north-south
    # floor beams that themselves sat on two east-west seat beams — three tiers of framing
    # under a 5'-6" square landing. The middle tier went and the joists turned to run
    # north-south straight on the two seats, which is an ordinary bearing and buys no hanger.
    # The garage-landing carriers and FS-BW-GARAGE are gone (2026-10-13, the service door
    # swings out and the interior landing with them); BM-BW-FE stays as the deck's east edge
    # beam, bearing on the two seats.
    breezeway = next(f for f in catlin_model.floors if f.tag == "FS-BW-FLOOR")
    hung_keys = {item.member_key for item in connections}
    breezeway_joists = {f"{m.parent_uid}:{m.child_key}" for m in breezeway.members
                        if m.category == "joist"}
    # None hang. The joist beside BM-BW-FE (blocked and nailed to it) used to bill LUS28Z;
    # a member within `parallel_reject_deg` of a carrier runs beside it and never dies
    # into it (2026-09-24).
    assert not breezeway_joists & hung_keys, sorted(breezeway_joists & hung_keys)
    assert not any(f.tag == "FS-BW-GARAGE" for f in catlin_model.floors)
    # BM-SG-BLC (the balcony's hung centre line) retired with the centre support line in
    # 2026-09; the balcony joists bear on its two outer beams and hang in nothing. The porch
    # ledgers took its place in this list.
    flush_beams = ("BM-S-HALL", "BM-M-HALL", "BM-S-BATH-E", "BM-SG-LDGW", "BM-SG-LDGE",
                   "BM-S-GALLERY", "BM-S-NOOK-E", "BM-S-LAND-N", "BM-S-LAND-S")
    flush_beam_keys = {item.member_key for item in connections
                       if item.carrier_tag in flush_beams}
    for beam in flush_beams:
        assert any(item.carrier_tag == beam for item in connections), \
            f"the joists flush-framed into {beam} must hang in it"
    breezeway_keys = {f"{m.parent_uid}:{m.child_key}" for m in breezeway.members}
    bearing_keys = {f"{member.parent_uid}:{member.child_key}"
                    for floor in catlin_model.floors for member in floor.members
                    if floor.tag != "FS-BW-FLOOR"}
    assert bearing_keys
    opening_keys = {item.member_key for item in connections
                    if item.carrier_tag.split(":")[-1].startswith(("header-", "trimmer-"))}
    assert opening_keys, "FO-A-STAIR's tails and header hang"
    assert not (bearing_keys & hung_keys - flush_beam_keys - breezeway_keys - opening_keys)


# --- sill anchorage ------------------------------------------------------------------


def _sill_return(tag: str, length_m: float) -> ResolvedConstructionReturn:
    return ResolvedConstructionReturn(
        uid=tag, tag="CR-CONC-TO-FRAMED-SILL", storey="main", kind="bearing_plate",
        applies_to="stacking", takeoff_category=CONFIG.sill_plate_takeoff_category,
        material_ref="kdat", element_tags=(), z0_m=0.0, z1_m=0.04, thickness_m=0.14,
        length_m=length_m, lap_m=0.0,
        outline=[(0.0, 0.0), (length_m, 0.0), (length_m, 0.14), (0.0, 0.14)])


def test_mudsill_anchor_pitch_and_minimum_per_run() -> None:
    rules = CONFIG.sill_plate_anchors
    long_run = mudsill_anchor_rows(
        ResolvedModel(plan=None, construction_returns=[_sill_return("A", 40.0 * FT_TO_M)]),
        rules, CONFIG.sill_plate_takeoff_category)
    # 40 ft at 4 ft o.c. = 10 bays, anchored at both ends of every bay line.
    assert long_run[0]["count"] == 11
    assert long_run[0]["part_number"] == "MASAZ"

    short_run = mudsill_anchor_rows(
        ResolvedModel(plan=None, construction_returns=[_sill_return("B", 3.0 * FT_TO_M)]),
        rules, CONFIG.sill_plate_takeoff_category)
    # Shorter than one pitch, but no plate piece is anchored by fewer than two anchors.
    assert short_run[0]["count"] == rules.minimum_anchors_per_run == 2


def test_catlin_anchors_every_sill_plate_on_concrete(catlin_model) -> None:
    rows = hardware_takeoff(catlin_model)
    category = CONFIG.sill_plate_takeoff_category
    sill_runs = anchored_sill_returns(catlin_model, category)
    anchors = next(row for row in rows if row["role"] == ROLE_MUDSILL_ANCHOR)
    holdowns = next(row for row in rows if row["role"] == "embedded_strap_holdown"
                    and row["scope"] == "sill plate on concrete")

    assert sill_runs, "catlin frames walls on concrete, so it must resolve sill plates"
    assert anchors["count"] >= len(sill_runs) * CONFIG.sill_plate_anchors.minimum_anchors_per_run
    # Derived holdowns land only at exterior foundation corners.
    assert 0 < holdowns["count"] < len(sill_runs)


def test_catlin_cast_in_parts_stay_off_the_wrong_plates(catlin_solar_model) -> None:
    """No MASA under the brick veneer's grade beam, on a non-bearing slab partition, or
    on the walkout curb under anything but the framed wall standing on it."""
    category = CONFIG.sill_plate_takeoff_category
    anchored = anchored_sill_returns(catlin_solar_model, category)
    pinned = pinned_partition_returns(catlin_solar_model, category)
    assert not any("W-SG-BRKBM" in ret.element_tags for ret in anchored + pinned)
    curbs = {ret.element_tags[0]: ret.element_tags[1] for ret in anchored
             if ret.element_tags[0] in ("W-B-S2", "W-B-S3")}
    assert curbs == {"W-B-S2": "W-B-S2-FR", "W-B-S3": "W-B-S3-FR"}
    pinned_walls = {ret.element_tags[1] for ret in pinned}
    assert {"W-B-SA-W", "W-B-ESS-S", "W-B-BA-N"} <= pinned_walls
    assert not pinned_walls & {"W-B-CS", "W-B-STR", "W-B-STR3"}  # bearing, on footings
    pins = next(row for row in hardware_takeoff(catlin_solar_model)
                if row["role"] == ROLE_SLAB_PLATE_PIN)
    assert pins["count"] >= 2 * len(pinned)


def test_exterior_door_jambs_are_strapped_to_the_foundation(catlin_model) -> None:
    """The jambs of a main-storey exterior door take their own STHDs.

    ``strap_holdown_rows`` derives holdowns only at exterior foundation corners, which
    leaves the jamb studs beside a door punched through the middle of a run with no path
    to the concrete. The four authored connectors are that path, and they bill on their
    own ``modeled connector`` row rather than being folded into the derived count — same
    part number, different rule, and the split is what keeps "why 40?" answerable.
    """
    jamb_holdowns = [catlin_model.plan.by_tag(tag)
                     for tag in ("CN-M-HD-ENTRY-E", "CN-M-HD-ENTRY-W")]
    # The RJ: the strap crosses the main floor band (ESR-2920 Table 1).
    assert all(element.kind is ConnectorKind.HOLD_DOWN and element.size == "STHD14RJ"
               for element in jamb_holdowns)
    # The porch door stands on W-B-S3-FR, a framed wall on a curb: a strap across the
    # floor band into its studs, and an STHD14 cast into the curb under them. Never an
    # embedded part into wood.
    by_tag = {tag: catlin_model.plan.by_tag(tag) for tag in (
        "CN-M-HD-PORCH-W", "CN-M-HD-PORCH-E", "CN-B-HD-PORCH-W", "CN-B-HD-PORCH-E")}
    for tag in ("CN-M-HD-PORCH-W", "CN-M-HD-PORCH-E"):
        assert by_tag[tag].kind is ConnectorKind.TENSION_TIE and by_tag[tag].size == "MSTC52"
        assert by_tag[tag].connects == ("W-M-S2", "W-B-S3-FR")
    for tag in ("CN-B-HD-PORCH-W", "CN-B-HD-PORCH-E"):
        assert by_tag[tag].kind is ConnectorKind.HOLD_DOWN and by_tag[tag].size == "STHD14"
        assert by_tag[tag].connects == ("W-B-S3-FR", "W-B-S3")
    # Each one names the framed wall it straps and the foundation wall it is cast into.
    for element in jamb_holdowns:
        assert len(element.connects) == 2, element.tag
        framed, foundation = element.connects
        assert catlin_model.plan.by_tag(framed) is not None, framed
        assert catlin_model.plan.by_tag(foundation) is not None, foundation

    rows = [row for row in hardware_takeoff(catlin_model)
            if row["role"] == "embedded_strap_holdown"]
    assert any(row["scope"] == "modeled connector" and row["part_number"] == "STHD14RJ"
               for row in rows)
    # Derived corners are sized: the house's crosses the floor band and is the RJ. The
    # garage's three left 2026-11-20: no plumb Figure 1 entry in its 6" core.
    derived = {row["part_number"]: row["count"] for row in rows
               if row["scope"] == "sill plate on concrete"}
    assert derived == {"STHD14RJ": 3}


# --- knee braces, ties, straps, catalog ----------------------------------------------


def test_each_modeled_knee_brace_takes_two_connectors_one_per_end() -> None:
    """Two KBS1Z per brace the plan models — no per-JOINT multiplier the plan cannot see.

    The multiplier is a property of the HARDWARE, not of the braced *joint*: Simpson's
    KBS1Z installation is one connector at each end of the brace, and the F1 the code
    report publishes is measured through that pair, so billing one would order half the
    connection the capacity assumes. A post carrying two braces is one post and two braces,
    so a per-joint rule would double-bill.

    **This reads catlin no longer.** The reference house's eight balcony braces were deleted
    on 2026-09-03 when four cast concrete columns fixed at their bases became that deck's
    lateral system (``houses/catlin/notes/balcony_moment_columns.md``), so the rule is
    pinned against the config it lives in rather than against a house that happens to
    exercise it. ``knee_brace_rows`` returning nothing on a plan with no brace is the other
    half of the same contract and is asserted below.
    """
    from typehaus.hardware.catalog import hardware_for_role

    assert CONFIG.knee_braces.braces_per_location == 2
    # And the role still resolves to the rated part, so the two-per-brace rule is buying
    # two of something with a published F1 rather than two of anything.
    assert hardware_for_role(ROLE_KNEE_BRACE).model == "KBS1Z"


def test_a_plan_with_no_knee_brace_bills_no_knee_brace(catlin_model) -> None:
    """The derived row must not survive its braces. catlin has none since 2026-09-03, and a
    row appearing here would be eight braces' worth of hardware ordered for nothing."""
    from typehaus.model.structure import KneeBrace

    braces = [element for storey in catlin_model.plan.storeys
              for element in catlin_model.plan.storey_elements(storey.tag)
              if isinstance(element, KneeBrace)]
    assert braces == []
    assert knee_brace_rows(catlin_model, CONFIG.knee_braces) == []


def test_the_knee_brace_role_serves_a_part_with_a_published_capacity() -> None:
    """The substitution, pinned at the role rather than at the house.

    Any house authoring a knee brace gets whatever this role resolves to. Putting an unrated
    part back on it would silently un-brace every deck in the world that uses it."""
    from typehaus.hardware.catalog import hardware_for_role

    item = hardware_for_role(ROLE_KNEE_BRACE)
    assert item.allowable is not None
    assert item.allowable.lateral_f1_lb == 540.0   # ER-280 Table 7, type 2, 45 deg, SPF/HF


def test_the_balcony_is_braced_by_four_fixed_columns_and_no_braces(catlin_model) -> None:
    """The freestanding balcony's whole lateral system, and the hardware that follows it.

    It was eight knee braces — four corner pillars x two plan directions — until
    2026-09-03. It is now four 12" cast concrete columns FIXED at their bases, doweled into
    the wall tops they stand on, and the joint that carries the moment is a lapped splice
    made in the pour rather than a connector. So there is no brace hardware, no standoff
    base at those four posts, and no cast-in anchor under them: what a connector schedule
    can say about a doweled lap is nothing, and billing one would be a fiction.

    The two wood centre pillars (pinned ABU66SS bases, CCQ46SDS2.5 caps) retired with the
    centre support line in 2026-09: the four corners are the whole system now.
    """
    from typehaus.model.structure import KneeBrace, Post
    from typehaus.resolve.assembly_material import assembly_structure_material

    elements = [element for storey in catlin_model.plan.storeys
                for element in catlin_model.plan.storey_elements(storey.tag)]
    assert not [e for e in elements if isinstance(e, KneeBrace)]

    pillars = {e.tag: e for e in elements
               if isinstance(e, Post) and e.tag.startswith("PT-SG-B")}
    corners = {"PT-SG-BR1", "PT-SG-BR3", "PT-SG-BF1", "PT-SG-BF3"}
    assert set(pillars) == corners
    for tag in corners:
        assert assembly_structure_material(
            catlin_model.plan, pillars[tag].assembly) == "concrete"
        assert pillars[tag].size == "12 round"
        assert pillars[tag].vertical_reinforcement


def test_stud_plate_ties_are_sized_to_the_stud_they_tie(catlin_model) -> None:
    rows = [row for row in hardware_takeoff(catlin_model)
            if row["role"] == "stud_plate_tie"]
    # Every exterior storey frames 2x6, so the house's own tie is SP6 throughout. SP4 joined
    # it on 2026-09-10 with `W-BW-SCREEN`, the north entry's west screen panel — KDAT 2x4 at
    # 16" o.c., the only 2x4 exterior framing in the model — and that is the schedule doing
    # its job: the tie follows the stud, and a second stud size is a second part. Those
    # studs are treated, so the tie is the ZMAX SP4Z (R317.3.1).
    assert {row["part_number"] for row in rows} == {"SP4Z", "SP6"}
    assert {row["size"] for row in rows} == {"2x4", "2x6"}
    assert all(row["count"] > 0 for row in rows)


def test_coil_strap_is_ordered_by_the_coil(catlin_model) -> None:
    row = next(row for row in hardware_takeoff(catlin_model) if row["role"] == "coil_strap")
    assert row["unit"] == "coil" and row["count"] == row["coils"] >= 1
    assert row["length_ft"] > 0
    assert "straps" in row["basis"]


def test_pipe_fixings_bill_by_size_not_as_a_bare_family(catlin_model) -> None:
    """Every fixing holding a round pipe bills the sized part, on its own line.

    The bug this pins is a silent one. ``hardware_by_model`` falls back to a family-prefix
    match, so an authored size suffix could collapse into the bare family and print as it
    — a BOM that looked complete, priced fine, and would have arrived on site as brackets
    with nothing to hold the leaders in.

    The house walls are an exposed-fastener panel, so the leaders and the vent riser ride
    through-panel straps rather than CanDuit rings on seam clamps; the ring is still
    catalogued and still serves ROLE_PIPE_CLAMP for a seam-clad house (see the role test
    below), which is why this asks the model what it contains rather than asserting a part
    number the cladding decides.
    """
    rows = [row for row in hardware_takeoff(catlin_model)
            if row["role"] == "through_panel_pipe_strap"]
    assert rows, "the roof leaders and the vent riser are held by pipe straps"
    assert all(row["description"].startswith("316 stainless two-hole pipe strap")
               for row in rows)
    # Selected on the pipe's OD, so the size suffix is the part number and must reach the BOM.
    by_part = {row["part_number"]: row["count"] for row in rows}
    # Four #11: two on each of the stack's exterior pipes, on the 24' girt course and the rake
    # nailer (2026-11-12). The six #13
    # are the 3x4 leaders' CN-A-LEADER-* stations, standing in for a rectangular band.
    # Since 2026-11-19 the vent's two are sized for its 4" head (4.5" OD).
    assert by_part == {"SS316-STANDOFF-STRAP #11": 2, "SS316-STANDOFF-STRAP 4in": 2,
                       "SS316-STANDOFF-STRAP #13": 6}
    # And the strap reaches the wall by itself: nothing is carried under it.
    assert not [row for row in hardware_takeoff(catlin_model)
                if row["scope"] == "carried-mount" and "strap" in row["basis"]]


def test_snow_retention_run_bills_each_seam_support(catlin_model_ro) -> None:
    """The continuous canopy run bills four supports, without the old point allowances."""
    rows = hardware_takeoff(catlin_model_ro)
    run = [row for row in rows if row["scope"] == "snow-retention run"]
    counts = {row["part_number"]: row["count"] for row in run}
    assert counts["ColorGard 2.0 Unpunched"] == 1
    assert counts["S-5-N"] == counts["VersaClip 2.0"] == 4
    assert counts["SnoClip 2.0 II"] == 3
    assert not [row for row in rows if row["part_number"] == "S-5! ColorGard"]
    assert not [row for row in rows if row["scope"] == "carried-mount"
                and "ColorGard" in row["basis"]]


def test_every_hardware_row_is_a_purchasable_catalogued_line(catlin_model) -> None:
    for row in hardware_takeoff(catlin_model):
        assert row["count"] > 0
        assert row["part_number"], row
        assert row["source"], f"{row['part_number']} must cite a manufacturer source"
        assert row["basis"], f"{row['part_number']} must state the rule behind its count"


def test_library_hardware_tags_are_stable_and_sourced() -> None:
    catalog = structural_hardware_catalog()
    tags = [item.tag for item in catalog]
    assert len(tags) == len(set(tags))
    assert all(item.source and item.manufacturer and item.model for item in catalog)


# --- exposed-fastener panel screws ----------------------------------------------------


PANEL = CONFIG.exposed_fastener_cladding


class _FakeMaterial:
    def __init__(self, exposed_fastener: bool) -> None:
        self.exposed_fastener = exposed_fastener


class _FakeLibrary:
    def __init__(self, exposed: dict) -> None:
        self._exposed = exposed

    def material(self, ref):
        if ref not in self._exposed:
            return None
        return _FakeMaterial(self._exposed[ref])


class _FakePlan:
    def __init__(self, exposed: dict) -> None:
        self.library = _FakeLibrary(exposed)


class _FakeLayer:
    def __init__(self, function: str, material_ref: str) -> None:
        self.function, self.material_ref = function, material_ref
        self.name = function


class _FakeWall:
    """The three things the screw rule reads off a wall: its run, its rise, its cladding."""

    def __init__(self, run_ft: float, rise_ft: float, cladding_ref: str,
                 storey: str = "main") -> None:
        self.storey = storey
        self.uid = f"FAKE-{id(self)}"
        self.axis = ((0.0, 0.0), (run_ft * FT_TO_M, 0.0))
        self.z0_m, self.z1_m = 0.0, rise_ft * FT_TO_M
        self.top_z0_m = self.top_z1_m = None
        self._layers = (_FakeLayer("sheathing", "zip"),
                        _FakeLayer("cladding", cladding_ref))

    def depth_layers(self):
        return self._layers


def _panel_rows(walls, exposed: dict) -> list:
    model = ResolvedModel(plan=_FakePlan(exposed))
    model.walls.extend(walls)
    return exposed_fastener_cladding_screw_rows(model, PANEL)


def test_panel_screws_are_a_rib_by_support_grid_plus_a_sidelap_line() -> None:
    """A 36 ft x 24 ft wall, worked by hand so the row can be re-derived without the model.

    FIELD — screws land in the flats between 12 in major ribs, at every 24 in girt course.
    36 ft = 36 flats + 1 = 37 across; 24 ft = 12 courses + 1 = 13 up; 37 x 13 = 481.

    SIDELAP — one stitch line per 36 in of panel coverage. 36 ft of run is 12 panels, which
    lap at ELEVEN joints, not twelve — the end of the last panel is a corner, not a lap —
    each stitched at 24 in o.c. up 24 ft = 13 screws. 11 x 13 = 143.
    """
    rows = _panel_rows([_FakeWall(36.0, 24.0, "pbr")], {"pbr": True})
    by_scope = {row["scope"]: row for row in rows}
    assert by_scope["exposed-fastener panel field"]["count"] == 37 * 13 == 481
    assert by_scope["exposed-fastener panel sidelap"]["count"] == 11 * 13 == 143


def test_the_sidelap_bills_a_metal_to_metal_stitch_screw_not_the_panel_screw() -> None:
    """There is no wood behind a sidelap, so the wood-thread panel screw cannot bite there.
    The stitch is Metal Sales' 1/4-14 x 7/8 in self-drilling lap screw, stainless."""
    rows = _panel_rows([_FakeWall(36.0, 24.0, "pbr")], {"pbr": True})
    by_scope = {row["scope"]: row for row in rows}
    field = by_scope["exposed-fastener panel field"]
    sidelap = by_scope["exposed-fastener panel sidelap"]
    assert field["role"] == ROLE_EXPOSED_FASTENER_PANEL_SCREW
    assert sidelap["role"] == ROLE_SIDELAP_STITCH_SCREW
    assert sidelap["part_number"] == "SL2 #14 Bi-Met 300" and sidelap["size"] == "7/8 in"
    assert "304 Stainless" in hardware_for_role(ROLE_SIDELAP_STITCH_SCREW).source


def test_a_partial_last_panel_still_makes_a_joint() -> None:
    """4.5 panels of run is 5 panels and 4 laps: the rip is lapped like any other."""
    rows = _panel_rows([_FakeWall(13.5, 8.0, "pbr")], {"pbr": True})
    sidelap = next(r for r in rows if r["scope"].endswith("sidelap"))
    assert sidelap["count"] == 4 * 5


def test_a_run_one_panel_wide_has_a_field_but_no_sidelap() -> None:
    """The joint count floors. A single 36 in panel laps nothing, and billing it a stitch
    line would put screws down a seam that does not exist."""
    rows = _panel_rows([_FakeWall(3.0, 8.0, "pbr")], {"pbr": True})
    assert {row["scope"] for row in rows} == {"exposed-fastener panel field"}


def test_a_clipped_or_seamed_panel_bills_no_screws_at_all() -> None:
    """**The double-billing guard.** A concealed-fastener panel's fixings are already inside
    its $/SF cladding rate, so a wall whose material does not declare ``exposed_fastener``
    must emit NOTHING here — not a zero row, no row. An unknown material is the same case:
    absence of the declaration is the answer, never a default to True."""
    assert _panel_rows([_FakeWall(36.0, 24.0, "snaplock")], {"snaplock": False}) == []
    assert _panel_rows([_FakeWall(36.0, 24.0, "mystery")], {}) == []


def test_only_the_outermost_cladding_layer_decides() -> None:
    """A wall carrying an inboard cladding layer under the face panel is graded on the face.

    The gate reads the OUTERMOST cladding layer, because that is the one a screw is driven
    through. Reading any cladding layer would let a buried one opt a wall in.
    """
    wall = _FakeWall(36.0, 24.0, "snaplock")
    wall._layers = (_FakeLayer("cladding", "pbr"), _FakeLayer("cladding", "snaplock"))
    assert _panel_rows([wall], {"pbr": True, "snaplock": False}) == []


def test_panel_screw_length_takes_the_full_nailer_and_no_more() -> None:
    """1-1/2 in through a 0.02 in panel into the flat 1.5 in girt = ~1.4 in of embedment.

    Longer is not better: a screw that reached the WRB would put a second penetration in a
    plane meant to stay unbroken, which is why the rule asks for panel + nailer and nothing
    beyond it.
    """
    required_in = PANEL.panel_thickness_in + PANEL.support_embedment_in
    item, length_in, part_number = screw_for_required_length(
        ROLE_EXPOSED_FASTENER_PANEL_SCREW, required_in)
    assert (length_in, part_number) == (1.5, "T09150HWAM")
    assert item.manufacturer == "Simpson Strong-Tie"
    assert "316" in item.source and "EPDM" in item.source


def test_the_canduit_ring_is_still_the_one_part_serving_the_pipe_clamp_role() -> None:
    """The new strap role must not orphan or shadow the part kept for the swap back.

    ``hardware_for_role`` raises unless a role holds exactly one product, so adding the
    strap as a second ROLE_PIPE_CLAMP item would have broken the ring for every house — and
    the ring is what a reverted (or seam-clad) house orders. Two roles, two parts, keyed on
    how each one reaches the building.
    """
    ring = hardware_for_role(ROLE_PIPE_CLAMP)
    strap = hardware_for_role(ROLE_THROUGH_PANEL_PIPE_STRAP)
    assert ring.model == "S-5! CanDuit" and ring.requires_role is not None
    # The strap penetrates the panel itself, so unlike the ring it carries nothing under it.
    assert strap.requires_role is None
    assert ring.tag != strap.tag


@pytest.mark.catlin
def test_catlin_bills_panel_screws_on_the_house_and_garage_walls(catlin_model) -> None:
    """The house is PBR and the garage is 7/8" corrugated — both are exposed-fastener, both
    land on the same two SKUs (field screw, sidelap stitch), and both must appear here.

    The double-billing guard this test polices is that a CONCEALED-fastener material
    (``standing-seam-nailstrip-26``, still worn by the garage roof) must never appear here,
    not that any particular storey must not — nail strip's fixings are inside its $/SF rate.
    """
    rows = [row for row in hardware_takeoff(catlin_model)
            if row["role"] in (ROLE_EXPOSED_FASTENER_PANEL_SCREW, ROLE_SIDELAP_STITCH_SCREW)]
    assert {row["scope"] for row in rows} == {
        "exposed-fastener panel field", "exposed-fastener panel sidelap"}
    for row in rows:
        assert row["part_number"] in ("T09150HWAM", "SL2 #14 Bi-Met 300")
        assert row["count"] == sum(row["by_storey"].values()) > 0
        # Every storey with an exposed-fastener wall skin bills here, garage included.
        #
        # ** AND THE ATTIC IS NOT ONE. ** The house's north and south elevations are
        # `board-batten-24`, a CONCEALED-fastener panel, and the attic storey is nothing
        # BUT gable — both its wall lines face north and south, so it has no face-fastened
        # skin left at all. `main` and `second` still bill their east and west PBR. That is
        # this test's own guard from the other direction: a storey drops off these rows
        # when its last exposed-fastener panel goes, and the attic coming back would mean a
        # concealed panel was being screw-counted.
        # `entry-low` joined on 2026-09-13: W-BW-SCREEN-SKIRT's PBR, which was billed under
        # `garage` when the north entry had no storey of its own. Same 21 screws, named for
        # the structure that owns them.
        assert set(row["by_storey"]) == {"entry-low", "garage", "main", "second"}, \
            row["by_storey"]
    field = next(r for r in rows if r["scope"].endswith("field"))
    sidelap = next(r for r in rows if r["scope"].endswith("sidelap"))
    assert "12 in o.c." in field["basis"] and "24 in o.c." in field["basis"]
    assert "openings not deducted" in field["basis"]
    assert "36 in panel coverage" in sidelap["basis"]
    assert field["count"] > sidelap["count"] > 0
    # The house's PBR (east and west only: north and south are concealed-fastener board &
    # batten), the garage's corrugated and the entry screen's two faces. The garage count is a
    # known approximation: ``ExposedFastenerCladdingRules`` hard-codes PBR's 12" rib pitch and
    # 36" coverage, not corrugated's 2-2/3"/32" (prices.toml, `S-5-N` row).
    # Above the plates (#184): each garage gable half is 12' long at a 2' mean rise, 13 strips x
    # 2 rows x 4 = 104; the house's eave strips add one row at the girt return, 79.
    assert field["by_storey"]["garage"] == 500 + 104 and field["by_storey"]["entry-low"] == 21
    assert field["count"] == 1451 + 104 + 79
    assert sidelap["by_storey"]["garage"] == 140 + 32 and sidelap["by_storey"]["entry-low"] == 6
    assert sidelap["count"] == 374 + 32 + 21


# --- counted upgrade fasteners (decision #105) ----------------------------------------


def test_upgrade_fastener_counts_are_the_sheet_and_tributary_arithmetic() -> None:
    from typehaus.takeoff.panel_fasteners import panel_screw_count
    from typehaus.takeoff.sheathing_nails import nails_per_sheet

    # RSRS-01 on a 4x8 across 24" rafters: 5 support lines x 13 nails.
    assert nails_per_sheet(48, 96, 24, 4, 4) == 65
    # A blocked 4x8 shear panel on 16" studs: 50 edge + 18 field + 18 on the plates.
    assert nails_per_sheet(96, 48, 16, 4, 12, blocked=True) == 86
    # The blocked canopy deck, 6"/12" over 24" trusses read back off an authored inch(24).
    assert nails_per_sheet(48, 96, inch(24).inches, 6, 12, blocked=True) == 33 + 2 * 12
    # Board and batten: 1,679.5 SF at one screw per 12" x 24" is the guide's ~840.
    assert panel_screw_count(1679.5 * (12 * M_PER_IN) ** 2, 12, 24) == 840


def test_coated_and_stainless_connectors_carry_a_matching_fastener_schedule(catlin_model):
    """Every billed zinc-heavy or stainless connector has a schedule, and no joint mixes
    stainless with zinc (notes/north_entry_structure.md §6; L-F-SSNAILS line 1)."""
    import re

    from typehaus.hardware.catalog import EXPOSURE_TREATED, hardware_by_model
    from typehaus.hardware.connector_fastening import (
        STAINLESS_FINISHES,
        ZINC_FINISHES,
        connector_fastening,
    )

    # Parts that ARE fasteners or rigging, not connectors nailed to the wood.
    not_connectors = {"ledger_anchor", "post_base_anchor", "suspension_saddle",
                      "suspension_shackle", "bearing_standoff", "equipment_pad_anchor",
                      "through_panel_pipe_strap", "tie_block"}
    for row in hardware_takeoff(catlin_model):
        part, item = row["part_number"], hardware_by_model(row["part_number"])
        if item is None or item.role in not_connectors or item.finish is not None:
            continue
        coated = re.search(r"(Z|HDG|SS)$", part) or item.exposure == EXPOSURE_TREATED
        schedule = connector_fastening(part)
        if coated:
            assert schedule is not None, f"{part} has no fastener schedule"
        if schedule is None:
            continue
        # A schedule exists only for treated or coated contact, where G90 is the defect
        # (R317.3.1): the plain MASA carried one, so this lint passed it.
        assert schedule.finish != "g90", f"{part} is G90 in treated contact"
        for _count, model, _into in schedule.fasteners:
            fastener = hardware_by_model(model)
            assert fastener is not None and fastener.model == model, model
            # A zinc joint takes a hot-dip or mechanically galvanized nail, never G90/EG.
            allowed = (STAINLESS_FINISHES if schedule.finish in STAINLESS_FINISHES
                       else {"hdg", "mech_galv"} | STAINLESS_FINISHES)
            assert schedule.finish in STAINLESS_FINISHES | ZINC_FINISHES, part
            assert fastener.finish in allowed, f"{part} ({schedule.finish}) with {model}"


def test_panel_screws_follow_the_walls_girt_course_not_its_studs():
    from types import SimpleNamespace

    from typehaus.model.enums import LayerFunction
    from typehaus.takeoff.panel_fasteners import girt_pitch_in

    def layer(function, spacing=None, direction=None):
        framing = SimpleNamespace(spacing=inch(spacing), direction=direction) if spacing else None
        return SimpleNamespace(function=function, framing=framing)

    def pitch(*layers):
        assembly = SimpleNamespace(layers=layers)
        library = SimpleNamespace(resolve_assembly=lambda tag: assembly)
        return girt_pitch_in(SimpleNamespace(plan=SimpleNamespace(library=library)), "W", 24.0)

    stud = layer(LayerFunction.STRUCTURE, 16)
    assert pitch(stud, layer(LayerFunction.FURRING, 16, "horizontal")) == 16.0
    assert pitch(layer(LayerFunction.FURRING, 12), stud) == 24.0  # liner furring, inboard


def test_a_house_picks_the_part_that_serves_a_role():
    from types import SimpleNamespace

    from typehaus.hardware.catalog import hardware_for_role
    from typehaus.hardware.roles import ROLE_HURRICANE_TIE

    dry = hardware_for_role(ROLE_HURRICANE_TIE, exposure="dry")
    treated = hardware_for_role(ROLE_HURRICANE_TIE, exposure="treated")
    def house(*tags):
        return SimpleNamespace(library=SimpleNamespace(hardware_roles={ROLE_HURRICANE_TIE: tags}))

    picks = house(treated.tag)
    assert dry.tag != treated.tag
    assert hardware_for_role(ROLE_HURRICANE_TIE, exposure="treated", plan=picks) == treated
    assert hardware_for_role(ROLE_HURRICANE_TIE, plan=picks) == treated
    with pytest.raises(LookupError, match="names no item"):
        hardware_for_role(ROLE_HURRICANE_TIE, plan=house("X"))


def test_a_hanger_pick_that_cannot_fit_the_member_is_refused_not_ignored() -> None:
    from types import SimpleNamespace

    from typehaus.hardware.catalog import ROLE_CONCEALED_FLANGE_HANGER, structural_hardware_catalog
    from typehaus.joints.authored import hanger_part

    sized = next(i for i in structural_hardware_catalog()
                 if i.role == ROLE_CONCEALED_FLANGE_HANGER and i.fits_nominal)
    house = SimpleNamespace(library=SimpleNamespace(
        hardware_roles={ROLE_CONCEALED_FLANGE_HANGER: (sized.tag,)}))
    end = SimpleNamespace(carrier_tag="C", member_floor="F", sloped=False,
                          carrier_category="column", member_profile="4x99")
    with pytest.raises(LookupError, match="picks no item that fits"):
        hanger_part(end, {}, house)


def test_a_role_with_no_part_for_the_member_says_so_and_orders_none() -> None:
    from types import SimpleNamespace

    from typehaus.joints.authored import hanger_part

    end = SimpleNamespace(carrier_tag="C", member_floor="F", sloped=False,
                          carrier_category="column", member_profile="2x4")
    _role, item, part = hanger_part(end, {})
    assert part == item.model == "NO PART FOR 2x4" and item.allowable is None
    assert item.name == "No concealed flange hanger in the catalog fits a 2x4"
