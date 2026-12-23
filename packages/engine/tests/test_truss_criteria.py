"""The truss criteria schedule against ``notes/canopy_truss_criteria.md`` (hand-worked)."""

from __future__ import annotations

import pytest

from typehaus.emit.draw.truss_lines import truss_line_marks


@pytest.fixture(scope="module")
def tables(catlin_ctx):
    from typehaus.emit.draw.schedules.truss_criteria import truss_criteria_tables

    return truss_criteria_tables(catlin_ctx.model, catlin_ctx.preferences)


@pytest.fixture(scope="module")
def by_roof(tables):
    """The requirement table's rows under each roof's section row."""
    out: dict[str, list] = {}
    for row in next(t for t in tables if t.title == "ROOF TRUSS REQUIREMENTS").rows:
        if isinstance(row, str):
            rows = out.setdefault(row, [])
        else:
            rows.append(row)
    return {roof: dict(rows) for roof, rows in out.items()}


def test_roof_reactions_follow_the_drift_triangle(tables) -> None:
    """§1: 1,464 / 2,353 / 2,052 lb on the canopy trusses; the first garage truss 1,916 lb."""
    rows = next(t for t in tables if t.title == "ROOF TRUSS LOADS").rows
    found = [(row[1], row[8], row[9]) for row in rows]
    assert found[:3] == [("Canopy roof", "88.5", "1,464"), ("Canopy roof", "78.2", "2,353"),
                         ("Canopy roof", "68.0", "2,052")]
    assert found[3:5] == [("Garage roof", "58.0", "1,916"), ("Garage roof", "48.0", "1,681")]


def test_a_wall_drawn_in_segments_is_one_bearing_line(catlin_ctx) -> None:
    """RF-HOUSE names four walls on two lines: each carries half the 37'-2 1/2" span."""
    from typehaus.engineering.truss_on_beam import half_span_ft

    roof = next(r for r in catlin_ctx.model.roofs if r.tag == "RF-HOUSE")
    assert half_span_ft(catlin_ctx.engineering.context, roof) == pytest.approx(18.604, abs=1e-3)


def test_uplift_is_specified_and_the_nail_is_on_the_schedule(by_roof) -> None:
    canopy, garage = by_roof["Canopy roof"], by_roof["Garage roof"]
    assert canopy["Net uplift"] == "450 lb at each heel, every truss"
    assert "H2.5ASS: 615 lb in SPF, all truss nails landing (0.73)" in canopy["Heel tie"]
    assert "SSA8D stainless ring-shank" in canopy["Heel tie"]
    # Simpson fn. 14: design 289 against the 260 lb three-nail row is 1.11 on the canopy.
    three = "Heel tie, three truss nails"
    assert canopy[three].startswith("260 lb") and "289 lb design uplift (1.11)" in canopy[three]
    assert canopy[three].endswith("passes only with all truss nails landing")
    assert "178 lb design uplift (0.68): passes either way" in garage[three]
    assert "only if the heel condition" in canopy["Structure under the trusses"]
    # The truss's own chord bearing is the supplier's, said aloud with the number it accepts.
    assert canopy["Chord bearing"].startswith("Supplier checks")
    assert '2,353 lb on 1.5" x 5.5" of beam = 285 psi' in canopy["Chord bearing"]
    assert canopy["Wind force in the top chord"].startswith("764 lb")


def test_floor_orders_carry_their_applied_loads(tables, catlin_ctx) -> None:
    """§2: line 316 per-ply West 118 / East 190; J12's line 272 east max 2,327 of 3,500."""
    ne, west = (dict(t.rows) for t in tables if t.title.startswith("FLOOR TRUSS ORDER"))
    marks = truss_line_marks(catlin_ctx.model)
    line = ne[f"{marks['FS-M-NE'][316.0]}, doubled"]
    assert "Adds 118 lb west and 190 lb east to each ply; most 753 lb west, 826 lb east" in line
    assert "most 1,236 lb west, 2,327 lb east" in west[marks['FS-S-WEST'][272.0]]
    assert west["Structure under the trusses"] == (
        "Passes: at most 2,327 lb against the maker's published 3,500 lb")


def test_the_two_statuses_never_merge(tables) -> None:
    rows = [row for table in tables for row in table.rows if not isinstance(row, str)]
    assert sum(row[0] == "Structure under the trusses" for row in rows) == 4
    assert sum(row[0] == "Truss design" and row[1].startswith("Open") for row in rows) == 4


def test_supporting_structure_closes_and_the_component_stays_open(catlin_ctx) -> None:
    """Decisions 20 and 24: RF-GARAGE's heel closes on its R802.11 178 lb even at the three-nail
    row; the canopy's 289 lb does NOT (260 lb, fn. 14) and stays UNKNOWN until the heel nailing is
    confirmed, never a PASS at the specified 450 lb. The supplier's design is UNKNOWN on both."""
    from typehaus.checks.structural.truss_reactions import truss_reactions
    from typehaus.checks.structural.uplift_path import uplift_capacity_items

    truss = truss_reactions(catlin_ctx)
    passed = [f for f in truss if f.result.name == "PASS"]
    assert len(passed) == 2 and all(f.element_tags == ("RF-GARAGE",) for f in passed)
    unknown = [f for f in truss if f.result.name == "UNKNOWN"]
    open_heel = [f for f in unknown if "NOT CLOSED until the heel condition" in f.message]
    assert len(open_heel) == 2 and all(f.element_tags == ("RF-BW-CANOPY",) for f in open_heel)
    assert all("1.11" in f.message and "SPF column" in f.message for f in open_heel)
    assert len([f for f in unknown if "NOT YET CONFIRMED" in f.message]) == 2
    uplift = [f for f in uplift_capacity_items(catlin_ctx) if "RF-GARAGE" in f.element_tags]
    assert any(f.result.name == "PASS" and "178 lb" in f.message for f in uplift)
