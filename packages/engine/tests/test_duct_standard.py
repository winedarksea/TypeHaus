"""DuctStandard (decision #114): lookup, branch derivation, hanger spacing, the catlin pin.

The hanger and seam arithmetic is oracled in houses/catlin/notes/air_distribution_products.md,
"DuctStandard".
"""

from __future__ import annotations

from types import SimpleNamespace

from typehaus.model.ducts import (
    DuctElbowRow,
    DuctPartRow,
    DuctStandard,
    DuctSupportRow,
    duct_size_text,
)
from typehaus.quantities import M_PER_IN, ft, inch
from typehaus.resolve.duct_branches import branch_parts
from typehaus.resolve.duct_standard import _read, duct_elbow_key, set_down_spec
from typehaus.resolve.duct_supports import stations

FT = 0.3048


def _standard(**kw) -> DuctStandard:
    return DuctStandard(**{"tag": "DS", "pressure_class_in_wg": 0.5, "seal_class": "x", **kw})


def _plan(*elements, products=()):
    library = SimpleNamespace(product=lambda ref: ref if ref in products else None,
                              equipment_types=())
    return SimpleNamespace(all_elements=lambda: list(elements), library=library)


def test_one_standard_and_real_products():
    assert _read(_plan())[0] is None
    _, two = _read(_plan(_standard(), _standard(tag="DS2")))
    assert two and "at most one" in two[0].message
    named = _standard(sealant_product_ref="PROD-X")
    standard, findings = _read(_plan(named))
    assert standard is None and "names no product 'PROD-X'" in findings[0].message
    assert _read(_plan(named, products=("PROD-X",)))[0] is named


def _duct(tag, path, z, diameter_in=None, w_in=0.0, d_in=0.0):
    d = diameter_in * M_PER_IN if diameter_in else None
    return SimpleNamespace(tag=tag, storey="S", path=tuple(path), z_m=tuple(z),
                           diameter_m=d, width_m=d or w_in * M_PER_IN,
                           depth_m=d or d_in * M_PER_IN)


def test_takeoff_tee_and_reducer():
    main = _duct("MAIN", [(0, 0), (3, 0)], [2, 2], diameter_in=8)
    tap = _duct("TAP", [(1, 0), (1, 1)], [2, 2], diameter_in=4)
    tee = _duct("TEE", [(2, 0), (2, -1)], [2, 2], diameter_in=8)
    tail = _duct("TAIL", [(3, 0), (4, 0)], [2, 2], diameter_in=6)
    std = _standard(parts=(DuctPartRow(kind="takeoff", size="8in", branch="4in",
                                       product_ref="SADDLE"),))
    parts = {p.other: p for p in branch_parts(SimpleNamespace(ducts=[main, tap, tee, tail]),
                                              std)}
    assert (parts["TAP"].kind, parts["TAP"].product_ref) == ("takeoff", "SADDLE")
    assert parts["TEE"].kind == "tee" and parts["TEE"].gap is not None
    assert (parts["TAIL"].kind, parts["TAIL"].size, parts["TAIL"].branch) == (
        "reducer", "8in", "6in")


def test_hanger_stations_by_hand():
    # 30' straight, 2' from each end, 12' max: 26' between end hangers = 3 gaps, 4 hangers.
    points = stations((0, 0, 2), (30 * FT, 0, 2), 2 * FT, 12 * FT)
    assert len(points) == 4
    assert abs(points[0][0] - 2 * FT) < 1e-9 and abs(points[-1][0] - 28 * FT) < 1e-9
    assert stations((0, 0, 0), (0, 0, 3), 2 * FT, 12 * FT) == []  # a riser takes none
    assert len(stations((0, 0, 2), (3 * FT, 0, 2), 2 * FT, 12 * FT)) == 1


def test_elbow_key_reads_the_bought_angles_and_rect_sizes():
    from typehaus.model.ducts import DuctElbowRow

    std = _standard(elbows=(DuctElbowRow(diameter=inch(4), product_ref="E",
                                         angles=(90.0, 45.0)),))
    assert duct_elbow_key(std, 30.0, "4in") == "elbow-45-4in"
    assert duct_elbow_key(std, 88.0, "4in") == "elbow-90-4in"
    assert duct_elbow_key(std, 120.0, "4in").startswith("bend-")
    assert duct_size_text(None, 10 * M_PER_IN, 6 * M_PER_IN) == "10x6"
    assert _standard(supports=(DuctSupportRow(section="rectangular", max_size=inch(30),
                                              spacing=ft(10)),)).support_for(
        "rectangular", 26 * M_PER_IN) is not None


def test_catlin_branch_census(catlin_model_ro):
    """M4-102: five 4" take-offs on the flat level-2 extract trunk (VANITY's and BED2's went
    2026-11-20), MUD's on its neck (PLANT is the trunk's end transition), and ten System 1
    taps (BED3's return on DU-S-HP-RET; the three attic boot rises since 2026-11-12)."""
    takeoffs = [p for p in catlin_model_ro.duct_parts if p.kind == "takeoff"]
    assert sum(p.run_tag == "DU-M-ERV-EXH-TRUNK" for p in takeoffs) == 5
    assert sum(p.run_tag == "DU-M-ERV-EXH-NECK" for p in takeoffs) == 1
    # 10 since Study 2's south grille sits on DU-S-HP-SOUTH's own end (2026-12-21).
    assert sum(p.run_tag.startswith("DU-S-HP-") for p in takeoffs) == 10


def test_a_saddle_row_is_only_a_fallback():
    """Owner, 2026-11-07: the hung row by default; a saddle only where nothing is overhead."""
    std = _standard(supports=(
        DuctSupportRow(max_size=inch(10), spacing=ft(12), hanger="saddle"),
        DuctSupportRow(max_size=inch(10), spacing=ft(12)),))
    assert std.support_for("round", 4 * M_PER_IN).hanger == "strap"
    assert std.support_for("round", 4 * M_PER_IN, "saddle").hanger == "saddle"


def test_a_saddle_bears_on_its_sleeper_where_the_duct_stands_off_the_deck(catlin_model_ro):
    """HP-FEED's north leg rides 1" off the deck for the mixing box's collar land (2026-11-17):
    both its saddles take the row's 3/4" sleeper, billed by the piece; a duct on the deck none."""
    from typehaus.takeoff.duct_parts import duct_support_takeoff

    saddles = [s for s in catlin_model_ro.duct_supports if s.hanger == "saddle"]
    feed = [s for s in saddles if s.run_tag == "DU-S-ERV-HP-FEED"]
    assert len(feed) == 2 and all(s.sleeper_m == inch(0.75).meters and s.hangs_from
                                  for s in feed)
    assert all(not s.sleeper_m for s in saddles if s.run_tag != "DU-S-ERV-HP-FEED")
    blocks = [r for r in duct_support_takeoff(catlin_model_ro) if r["hanger"] == "sleeper"]
    assert [(r["product"], r["count"]) for r in blocks] == [("PROD-DUCT-SLEEPER", 2)]


def test_an_adjustable_elbow_makes_any_turn_and_reads_its_own_k():
    """Set down to 15 or 70 degrees (between the catalog's 30/45/90 windows): graded as the
    bought 90, K linear through the row's authored points. A stamped row never sets down."""
    k = ((30.0, 0.45), (45.0, 0.60), (90.0, 1.0))
    row = DuctElbowRow(diameter=inch(4), product_ref="E", angles=(90.0,), loss_c=0.37,
                       angle_k=k)
    assert [row.k_at(a) for a in (0, 15, 30, 37.5, 45, 67.5, 90, 120)] == [
        0.0, 0.225, 0.45, 0.525, 0.60, 0.80, 1.0, 1.0]
    assert DuctElbowRow(diameter=inch(4), product_ref="E").k_at(30) is None
    adj, stamped = _standard(elbows=(row,)), _standard(
        elbows=(DuctElbowRow(diameter=inch(4), product_ref="S", kind="stamped"),))
    for angle in (15.0, 70.0):
        spec, gap = set_down_spec(adj, inch(4).meters, angle, "gap")
        assert spec.angle_deg == 90.0 and gap is None
        assert set_down_spec(stamped, inch(4).meters, angle, "gap") == (None, "gap")


def test_a_bought_elbows_radius_is_its_centre_to_face_else_its_radius_in_diameters():
    """Linx sells a 1.0 or 1.5 D stamped elbow and publishes no centre-to-face."""
    assert DuctElbowRow(diameter=inch(4), product_ref="S", kind="stamped",
                        radius_diameters=1.0).radius_m() == inch(4).meters
    assert DuctElbowRow(diameter=inch(4), product_ref="A", center_to_face=inch(4.75),
                        radius_diameters=1.0).radius_m() == inch(4.75).meters
    assert DuctElbowRow(diameter=inch(4), product_ref="S", kind="stamped").radius_m() is None


def test_part_lookup_takes_the_entry_row_then_the_wildcard():
    wild = DuctPartRow(kind="boot", size="6in", branch="12x6", product_ref="ANY")
    end = DuctPartRow(kind="boot", size="6in", branch="12x6", entry="end",
                      product_ref="END", collar_length=inch(2))
    std = _standard(parts=(wild, end))
    assert std.part("boot", "6in", "12x6").product_ref == "ANY"
    assert std.part("boot", "6in", "12x6", entry="end").product_ref == "END"
    assert std.part("boot", "6in", "12x6", entry="side").product_ref == "ANY"
    assert _standard(parts=(end,)).part("boot", "6in", "12x6") is None


def test_a_clashing_end_strap_is_dropped_where_the_next_leg_holds_the_fitting(catlin_model_ro):
    """DU-ERV-EA's strap 2 ft south of its y=34'-10 1/2" elbow stood in DU-M-ERV-SUP-FEED's
    elbow; the west leg's hanger 15" past the corner holds it. A clear end strap stays."""
    ea = [tuple(round(c / M_PER_IN, 1) for c in s.point)
          for s in catlin_model_ro.duct_supports if s.run_tag == "DU-ERV-EA"]
    assert not any(x == 55.2 and 394.0 <= y <= 395.0 for x, y, _ in ea)
    assert any(x == 55.2 and abs(y - 374.5) < 0.1 for x, y, _ in ea)
    assert any(abs(x - 39.9) < 0.1 and y == 418.5 for x, y, _ in ea)
