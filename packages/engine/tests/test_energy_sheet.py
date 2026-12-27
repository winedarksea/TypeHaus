"""Honest EN-1 — prescriptive envelope, WWR, block load (→ Permit-ready plan set Phase 7)."""

from __future__ import annotations

import pytest

from typehaus.checks.code.mn_energy import evaluate_envelope
from typehaus.jurisdictions.minnesota import MN_ZONE_6

# ``slow`` (→ pyproject.toml, AGENTS.md §3): the permit-set PDF: 21 s to render the
# energy sheet. `scripts/verify.sh --fast` deselects it; the full gate still runs it.
pytestmark = pytest.mark.slow


def test_prescriptive_rows_cover_every_envelope_role(catlin_model):
    rows = evaluate_envelope(catlin_model, catlin_model.plan, MN_ZONE_6)
    roles = {row.role for row in rows}
    assert {"roof", "above-grade wall", "foundation wall", "window"} <= roles


def test_interior_deck_and_detached_garage_slabs_are_scoped_out(catlin_model):
    """Not every slab is an envelope slab. SL-M-DECK has conditioned space on both faces
    (basement below, main floor above) and SL-G-FLOOR floors the detached, unheated garage,
    so neither earns a prescriptive row — reporting them would assert a requirement the
    code does not make. The slabs that *are* in the envelope must still show up."""
    rows = evaluate_envelope(catlin_model, catlin_model.plan, MN_ZONE_6)
    components = {row.component for row in rows}
    assert "SL-M-DECK" not in components
    assert "SL-G-FLOOR" not in components
    assert "SL-B-FLOOR" in components


def test_no_envelope_component_is_left_unknown(catlin_model):
    """The tri-state contract still forbids a silent pass — this asserts the *other* half:
    every component the table does claim to evaluate has a real number behind it."""
    rows = evaluate_envelope(catlin_model, catlin_model.plan, MN_ZONE_6)
    unknown = [row for row in rows if row.verdict == "unknown"]
    assert not unknown, [(row.component, row.provided) for row in unknown]


@pytest.mark.catlin
def test_catlin_window_types_pass_u_factor(catlin_model):
    rows = evaluate_envelope(catlin_model, catlin_model.plan, MN_ZONE_6)
    window_rows = [row for row in rows if row.role == "window"]
    assert window_rows
    assert all(row.verdict == "pass" for row in window_rows)


def test_unconditioned_garage_excluded(catlin_model):
    rows = evaluate_envelope(catlin_model, catlin_model.plan, MN_ZONE_6)
    tags = {row.component for row in rows}
    assert "GARAGE_ROOF" not in tags
    assert "GARAGE_WALL_2X6" not in tags


def test_block_load_and_wwr_appear_on_sheet(catlin_model, catlin_permit_set):
    from typehaus.checks.building_science.wwr import wwr_summary
    from typehaus.checks.registry import Preferences
    from typehaus.energy import estimate_block_load

    load = estimate_block_load(catlin_model, Preferences())
    assert load.heating_load_btu_per_hour != 0.0 or load.unknown_inputs
    wwr = wwr_summary(catlin_model)
    assert 0.0 <= wwr["overall"] <= 1.0
    assert len(wwr["per_facade"]) == 4

    # The shared render (→ ``catlin_permit_set``), not a second one: this module was
    # composing the whole permit set — 69 s, the single most expensive call in it — to
    # assert the file is not empty, which `test_sheet_index.py` already asserts. The
    # numbers above are what this test actually owns.
    path, _ = catlin_permit_set
    assert path.stat().st_size > 0


def test_basement_slab_below_slab_xps_passes_prescriptive_r(catlin_model):
    """SL-B-FLOOR carries a real assembly (3" below-slab XPS, R-15 @ 40 psi) — the
    tri-state contract's honest-PASS side, not just the always-UNKNOWN deck."""
    rows = evaluate_envelope(catlin_model, catlin_model.plan, MN_ZONE_6)
    slab_rows = [row for row in rows if row.component == "SL-B-FLOOR"]
    assert slab_rows
    assert all(row.verdict == "pass" for row in slab_rows)


def test_under_code_slab_assembly_fails_not_silent_pass():
    """A bare, uninsulated slab is genuinely under MN zone-6's R-10 slab requirement —
    exercised with ``assembly_r_value``, the same primitive ``evaluate_envelope`` calls,
    covering the tri-state contract's FAIL side (not just UNKNOWN/PASS)."""
    from typehaus.analysis import assembly_r_value
    from typehaus.model.assembly import Assembly, Layer
    from typehaus.model.enums import LayerFunction
    from typehaus.model.materials import Material
    from typehaus.model.plan import Library
    from typehaus.quantities import inch

    bare_slab = Assembly(tag="BARE_SLAB", layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(3.5),
             function=LayerFunction.STRUCTURE),
    ))
    library = Library(materials=(Material(tag="concrete", name="concrete", r_per_inch=0.08),))
    result = assembly_r_value(bare_slab, library)
    assert result.value is not None
    assert result.value.r_us < MN_ZONE_6.slab_r


def test_block_load_counts_only_the_envelope(catlin_model):
    """A block load sums the thermal boundary. Interior partitions and the closet doors
    hosted in them separate two rooms at the same setpoint: counting them against the
    outdoor design temperature inflates the load and fills ``unknown_inputs`` with doors
    that never see outdoor air."""
    from typehaus.checks.building_science.wwr import _wall_length
    from typehaus.checks.registry import Preferences
    from typehaus.energy import _is_envelope_wall, estimate_block_load

    load = estimate_block_load(catlin_model, Preferences())
    walls = next(component for component in load.components if component.kind == "walls")
    clad_wall_area_ft2 = sum(
        _wall_length(wall) * (wall.z1_m - wall.z0_m) * 10.7639104167
        for wall in catlin_model.walls
        if not wall.is_foundation
        and any(layer.function == "cladding" for layer in wall.layers)
    )
    # Gross clad area less its openings; never the whole (partition-inclusive) wall stock.
    assert 0 < walls.area_ft2 <= clad_wall_area_ft2

    envelope_wall_tags = {wall.tag for wall in catlin_model.walls
                          if _is_envelope_wall(wall, catlin_model)}
    interior_door_tags = {opening.tag for opening in catlin_model.openings
                          if opening.is_door and opening.host_wall not in envelope_wall_tags}
    assert interior_door_tags  # catlin has interior doors, so this is a real exclusion
    assert not any(tag in item for tag in interior_door_tags for item in load.unknown_inputs)


def test_wall_comparison_pairs_the_authored_wall_variants(catlin_model):
    """The M5 acceptance is a *wall* 2x4 -> 2x6 swap. The library also holds 2x4-framed
    roofs, and a variant assembly stores no layers of its own, so both the scoping and the
    variant resolution have to be right for this pair to appear."""
    from typehaus.checks.registry import Preferences
    from typehaus.energy import estimate_block_load

    comparison = estimate_block_load(catlin_model, Preferences()).wall_comparison
    assert comparison is not None
    # The exterior stack is 2x6 on every storey, so the only remaining authored 2x4-framed
    # wall stock is the interior partition family.
    assert comparison["baseline_assembly"] == "INT_2X4_PARTITION_HALF_SINGLE_PLATE"
    # Most built area wins: the N/S gables put board-and-batten ahead of E/W PBR.
    assert comparison["upgrade_assembly"] == "EXT_2X6_BOARD_BATTEN"
    assert comparison["heating_savings_btu_per_hour"] > 0


# --- G-004 / G-005: one summary, two consumers ------------------------------------------


def test_g004_states_the_compliance_path_and_the_air_leakage_target(catlin_model, tmp_path):
    """The two statements a reviewer opens G-004 to find, read off the composed figure.

    Asserted against what is DRAWN, not against the source, so a block that stops being
    lettered fails here even while its code still exists.
    """
    from typehaus.checks.registry import Preferences
    from typehaus.emit.draw.schedules.energy import energy_blocks

    printed = _sheet_text(energy_blocks, catlin_model, "G-004",
                          "Energy compliance summary", tmp_path)
    assert "PRESCRIPTIVE" in printed
    assert "MN 1322" in printed
    assert "ENVELOPE AIR LEAKAGE" in printed
    leakage = _air_leakage(Preferences())
    assert f"{leakage.max_ach50:g} ACH50 at 50 Pa" in printed
    assert "blower-door test is required" in printed


def test_g005_worksheet_is_the_check_s_own_numbers(catlin_model, tmp_path):
    """MN 1322 R403.5's TVR and CVR, and the sheet may not restate either.

    One function, two consumers: the worksheet is built from ``whole_house_summary``, so a
    rate printed here and a rate graded by the check cannot disagree.
    """
    from typehaus.checks.code.residential.whole_house_ventilation import whole_house_summary
    from typehaus.emit.draw.schedules.ventilation import ventilation_blocks

    vent = whole_house_summary(catlin_model, catlin_model.plan)
    assert vent is not None
    printed = _sheet_text(ventilation_blocks, catlin_model, "G-005",
                          "Ventilation and energy certificate", tmp_path)
    assert f"{vent.total_rate_cfm:.0f} cfm" in printed
    assert f"{vent.continuous_rate_cfm:.0f} cfm" in printed
    assert "0.02 cfm/sf + 15 cfm x (bedrooms + 1)" in printed
    assert vent.provided_cfm is not None and f"{vent.provided_cfm:.0f} cfm" in printed


def test_g005_certificate_rules_its_field_blanks_and_names_radon(catlin_model, tmp_path):
    """The certificate is posted at the panel and its blanks are FIELD acts.

    A tested ACH50 and an installer's signature are things a person does; an engine that
    filled them in would be forging them. And the radon cross-reference has to be on the
    sheet a reviewer reads for mechanical systems, not only on S-100.
    """
    from typehaus.emit.draw.schedules.ventilation import ventilation_blocks

    printed = _sheet_text(ventilation_blocks, catlin_model, "G-005",
                          "Ventilation and energy certificate", tmp_path)
    assert "TO BE POSTED AT THE PANEL" in printed.replace(" | ", " ")
    assert "TESTED ENVELOPE LEAKAGE | ____________ ACH50" in printed
    assert "CONTRACTOR / INSTALLER" in printed and "SIGNED" in printed
    assert "RADON CONTROL PER MN 1303.2400 — SEE S-100." in printed


def test_the_posted_certificate_carries_every_item_r401_3_lists(catlin_model):
    """Minn. R. 1322.0401, all inside the one boxed block; what the model lacks is a blank there
    and an open item beside it."""
    from typehaus.emit.draw.schedules.energy import _equipment_rows, ventilation_blocks

    blocks = ventilation_blocks(catlin_model)
    box = next(block for block in blocks if getattr(block, "boxed", False))
    rows = [row for row in box.rows if not isinstance(row, str)]
    said = {row[0]: row[1] for row in rows}
    assert said["HOUSE"] == catlin_model.plan.project.name
    assert said["ADDRESS"] and "License no." in said["CONTRACTOR / INSTALLER"]
    assert {"DATE POSTED", "RIM JOIST", "SLAB", "DUCTS OUTSIDE HEATED SPACE",
            "TESTED DUCT LEAKAGE", "TESTED ENVELOPE LEAKAGE", "CALCULATED HEAT LOSS",
            "CALCULATED COOLING LOAD", "CALCULATED HEAT GAIN", "MECHANICAL VENTILATION",
            "VENTILATION RATES", "MAKEUP AIR", "RADON FAN"} <= set(said)
    assert "SHGC" in said["WINDOWS"] and " to " not in said["WINDOWS"]
    text = " ".join(row[1] for row in rows)
    machines = _equipment_rows(catlin_model)
    assert machines and all(machine.name in text for machine in machines)
    blank = next(row for row in rows if row[0] == "WATER HEATER")
    assert "Input ____" in blank[1] and blank[2] == "Equipment supplier"
    items = " ".join(row[1] for row in blocks[-1].rows)
    assert "Input rating not stated" in items and "Rated efficiency not stated" in items


def test_g005_never_invents_an_efficiency(catlin_model):
    """A type that publishes no HSPF2/SEER2/AFUE says so, and a type that
    does prints what it publishes. A certificate that states an efficiency nobody measured
    is worse than one that says the number is missing."""
    from typehaus.emit.draw.schedules.energy import _equipment_rows

    rows = _equipment_rows(catlin_model)
    assert rows
    efficiencies = {row[0]: row[-1] for row in rows}
    assert "Not stated" in efficiencies.values()
    rated = [value for value in efficiencies.values() if value != "Not stated"]
    assert rated, "catlin authors at least one rated unit"
    assert all(value in ("Rated with its outdoor unit", "Electric resistance")
               or any(token in value for token in ("HSPF2", "SEER2", "AFUE", "SRE"))
               for value in rated)


def test_a602_prints_u_factor_and_never_defaults_shgc(catlin_model, tmp_path):
    """The column a reviewer looks for first, and the one that must stay honest.

    Catlin authors a U-factor on every window type and an SHGC on none, so the schedule has
    to print both truthfully: a defaulted SHGC on a permit schedule is a compliance claim
    nobody made.
    """
    from typehaus.emit.draw.schedules.openings import energy_columns

    types = {item.tag: item for item in catlin_model.plan.library.window_types}
    assert types
    columns = [energy_columns(spec, False) for spec in types.values()]
    assert all(len(c) == 5 for c in columns)
    assert all(c[0] != "—" for c in columns), "every catlin window type states a U-factor"
    doors = {item.tag: item for item in catlin_model.plan.library.door_types}
    # A-601 carries the same five energy columns as A-602: a glazed door is fenestration
    # under R202, and the table would not zip against its headers if the arities differed.
    assert all(len(energy_columns(spec, True)) == 5 for spec in doors.values())
    # A glazed door that states an SHGC prints it; every other door prints a dash, and the
    # dash is never filled in.
    for spec in doors.values():
        shgc_text, vt_text = energy_columns(spec, True)[1:3]
        if spec.glazed and spec.shgc is not None:
            assert shgc_text == f"{spec.shgc:.2f}"
        else:
            assert shgc_text == "—"
        assert vt_text == (f"{spec.vt:.2f}" if spec.glazed and spec.vt is not None else "—")
    solid = next(spec for spec in doors.values() if not spec.glazed)
    # Absence, not a missing number: a solid leaf prints a dash even with a number on the
    # type, because there is no glazing for an SHGC to be a property of.
    assert energy_columns(solid.model_copy(update={"shgc": 0.3, "vt": 0.5}),
                           True)[1:3] == ("—", "—")


class _Capture:
    """Stands in for a ``PdfPages``. ``schedule_sheet`` closes the figure right after it
    saves, so the only moment the lettering exists is inside ``savefig``."""

    def __init__(self) -> None:
        self.printed: list[str] = []

    def savefig(self, fig) -> None:
        self.printed.extend(t.get_text() for t in fig.texts)


def _sheet_text(blocks, model, number: str, name: str, tmp_path) -> str:
    """Compose one table page and return everything it lettered."""
    from typehaus.checks.registry import Preferences
    from typehaus.emit.draw.paper import ARCH_D
    from typehaus.emit.draw.schedules.paged_tables import write_tables
    from typehaus.emit.draw.sheet_writer import set_paper

    pdf = _Capture()
    with set_paper(ARCH_D):
        write_tables(pdf, model, number, name, blocks(model, preferences=Preferences()))
    return " | ".join(pdf.printed)


def _air_leakage(prefs):
    from typehaus.checks.code.mn_energy import air_leakage_summary

    return air_leakage_summary(prefs, MN_ZONE_6)


def test_a_rim_joist_is_held_to_the_walls_own_row():
    from typehaus.emit.draw.schedules.certificate_rim import RimEdge

    assert all(RimEdge("s", inside, outside).enough(MN_ZONE_6)
               for inside, outside in ((20, 0), (13, 5), (0, 26)))
    assert not any(RimEdge("s", inside, outside).enough(MN_ZONE_6)
                   for inside, outside in ((12.2, 3), (0, 3), (0, 0)))
